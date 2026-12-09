from alerts import AlertStore, NtfyDelivery, ntfy_sender
import datetime as dt
import json
import hmac
import os
import pathlib
import shutil
import socket
import subprocess
import struct
import fcntl
import ipaddress
from concurrent.futures import ThreadPoolExecutor
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse
from urllib.request import urlopen, Request
from urllib.error import HTTPError, URLError

# Optional SSO overlay protects the direct monitor port as well as the public gateway.
MONITOR_SECRET_FILE = os.environ.get('AURORA_MONITOR_SECRET_FILE')
MONITOR_SECRET = pathlib.Path(MONITOR_SECRET_FILE).read_text().strip() if MONITOR_SECRET_FILE else None
if MONITOR_SECRET_FILE and (not MONITOR_SECRET or len(MONITOR_SECRET) < 32):
    raise RuntimeError('Configure the private monitor proxy secret before enabling SSO')

PROC = pathlib.Path('/host/proc')
STATE = pathlib.Path('/state')
alerts = AlertStore(STATE/'alerts.json')
delivery = None
if os.environ.get('AURORA_NTFY_CONFIG'):
    try:
        config = json.loads(pathlib.Path(os.environ['AURORA_NTFY_CONFIG']).read_text(encoding='utf-8'))
        delivery = NtfyDelivery(STATE / 'ntfy-delivery.json', ntfy_sender(**config))
    except (OSError, ValueError, TypeError):
        print('Publicador ntfy indisponível. Revise a configuração privada.', flush=True)
lock = threading.Lock()
latest = {}
history = []
previous = None
network_state = {'devices': [], 'total': 0, 'online': 0, 'offline': 0}

def text(path, default=''):
    try:
        return pathlib.Path(path).read_text().strip()
    except OSError:
        return default

def online(host, port):
    try:
        with socket.create_connection((host, port), timeout=0.4):
            return 'online'
    except OSError:
        return 'offline'

def atomic(path, value):
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(value, ensure_ascii=False))
    tmp.replace(path)

def collect():
    global previous
    now = dt.datetime.now(dt.timezone.utc).isoformat()
    mem = {row.split(':')[0]: int(row.split()[1]) for row in text(PROC/'meminfo').splitlines() if len(row.split()) >= 2 and row.split()[1].isdigit()}
    cpu = [int(v) for v in text(PROC/'stat').splitlines()[0].split()[1:9]]
    total, idle = sum(cpu), cpu[3]+cpu[4]
    usage = 0
    if previous and total > previous[0]:
        usage = round(100 * (1-(idle-previous[1])/(total-previous[0])), 1)
    previous = total, idle
    disk = shutil.disk_usage(STATE)
    temperatures = []
    for sensor in pathlib.Path('/host/sys/class/thermal').glob('thermal_zone*/temp'):
        try: temperatures.append(float(sensor.read_text())/1000)
        except (OSError, ValueError): pass
    temp = max((v for v in temperatures if 0 < v < 120), default=0)
    total_mem = mem.get('MemTotal', 1)
    available = mem.get('MemAvailable', mem.get('MemFree', 0))
    swap_total = mem.get('SwapTotal', 0)
    swap_used = swap_total-mem.get('SwapFree', 0)
    services = {name: online(host, port) for name,host,port in [('nginx','127.0.0.1',80),('opencloud','127.0.0.1',9200),('homeassistant','127.0.0.1',8123),('cockpit','127.0.0.1',9090),('opengym','127.0.0.1',8081)]}
    data = dict(generated=now, hostname='AuroraServer', local_ip=os.environ.get('SERVER_IP','192.168.0.71'), tailscale_ip='Offline', uptime=f'{int(float(text(PROC/"uptime","0").split()[0])//3600)} h', os='Debian GNU/Linux 13 / containers', kernel=text(PROC/'sys/kernel/osrelease'), arch='x86_64', cpu_model=next((r.split(':',1)[1].strip() for r in text(PROC/'cpuinfo').splitlines() if r.startswith('model name')), 'Intel'), cores=os.cpu_count(), cpu=usage, memory=round(100*(total_mem-available)/total_mem), memory_total=total_mem//1024, memory_used=(total_mem-available)//1024, swap=round(100*swap_used/swap_total) if swap_total else 0, swap_total=swap_total//1024, swap_used=swap_used//1024, disk=round(100*disk.used/disk.total), disk_total=f'{disk.total/2**30:.1f} GiB', disk_used=f'{disk.used/2**30:.1f} GiB', disk_free=f'{disk.free/2**30:.1f} GiB', temperature=temp, load=text(PROC/'loadavg').split()[0], thresholds={'temperature':{'warn':75,'crit':85},'disk':{'warn':80,'crit':90}}, **services)
    for name,port in [('mealie',9925),('actual',5006)]:
        if os.environ.get(name.upper()+'_ENABLED')=='1': data[name]=online('127.0.0.1',port)
    data['opengym_url'] = os.environ.get('OPENGYM_ORIGIN','')
    data['tailscale'] = 'offline'
    for key in ('prints','system_logs','apt_cache'):
        data[key] = 'Não medido'
    try:
        with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as s:
            addr=fcntl.ioctl(s.fileno(),0x8915,struct.pack('256s',b'tailscale0'))
            data['tailscale_ip']=socket.inet_ntoa(addr[20:24])
            data['tailscale']='online'
    except OSError: pass
    return data

def scan_network():
    global network_state
    known={}
    try:
        saved=json.loads(text(STATE/'network.json','{}'))
        known={d['ip']:d for d in saved.get('devices',[])}
    except (ValueError,KeyError): pass
    subnet=ipaddress.ip_network(os.environ.get('SERVER_IP','192.168.0.71')+'/24',strict=False)
    def ping(ip):
        try:
            return ip,subprocess.run(['ping','-c','1','-W','1',str(ip)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=2).returncode==0
        except (OSError,subprocess.TimeoutExpired): return ip,False
    while True:
        now=dt.datetime.now(dt.timezone.utc).isoformat()
        try:
            with ThreadPoolExecutor(max_workers=24) as pool:
                live={str(ip) for ip,alive in pool.map(ping,subnet.hosts()) if alive}
            neighbors=json.loads(subprocess.check_output(['ip','-j','neigh','show'],timeout=5))
            macs={d['dst']:d.get('lladdr','—') for d in neighbors if ipaddress.ip_address(d['dst']) in subnet}
            for ip in live:
                item=known.get(ip,{'ip':ip,'name':'','mac':'—'})
                item.update(online=True,last_seen=now,mac=macs.get(ip,item.get('mac','—')))
                if ip==os.environ.get('SERVER_IP'): item['name']='AuroraServer'
                known[ip]=item
            for ip,item in known.items(): item['online']=ip in live
            devices=sorted(known.values(),key=lambda d:ipaddress.ip_address(d['ip']))
            value={'generated':now,'subnet':str(subnet),'devices':devices,'total':len(devices),'online':len(live),'offline':len(devices)-len(live),'method':'ICMP; dispositivos que bloqueiam ping podem nao aparecer'}
            atomic(STATE/'network.json',value)
            with lock: network_state=value
        except Exception as exc: print('Falha na descoberta:',type(exc).__name__,flush=True)
        time.sleep(120)

def loop():
    global latest, history
    try:
        stored=json.loads(text(STATE/'history.json','[]'))
        history=stored if isinstance(stored,list) else []
    except ValueError: pass
    last_sample = 0
    while True:
        try:
            value = collect()
            try:
                with urlopen('http://127.0.0.1:9110/api/power', timeout=1) as response:
                    value['battery'] = json.load(response).get('battery')
            except (OSError, ValueError):
                pass
            with lock:
                latest = value
                try: backup_state = json.loads(text('/backup-status/fitness-backup.json','{}'))
                except ValueError: backup_state = {}
                try: restore_state = json.loads(text('/backup-status/restore-check.json','{}'))
                except ValueError: restore_state = {}
                now = time.time()
                alert_view = alerts.update(value, backup_state, now, restore_state)
                if time.monotonic()-last_sample >= 60:
                    history.append(dict(time=value['generated'],cpu=value['cpu'],memory=value['memory'],swap=value['swap'],disk=value['disk'],temp=value['temperature'],load=value['load']))
                    history=history[-1440:]
                    atomic(STATE/'history.json', history)
                    last_sample = time.monotonic()
            if delivery:
                delivery.update(alert_view['active'], alerts.pending, now)
        except Exception as exc:
            print('Falha na coleta:', type(exc).__name__, flush=True)
        time.sleep(5)

# The configured VPN name keeps certificates valid even when the portal is opened by IP.
SERVICE_ROUTES = {
    '/mealie': ('OPENGYM_ORIGIN',8081,9925,'/'),
    '/actual': ('OPENGYM_ORIGIN',8081,5006,'/'),
    '/opengym': ('OPENGYM_ORIGIN', 8081, 8081, ''),
    '/garmin': ('OPENGYM_ORIGIN', 8081, 8081, '/garmin/'),
    '/cockpit': ('OPENGYM_ORIGIN', 8081, 9090, '/'),
}

def service_redirect_url(path):
    variable, source_port, target_port, suffix = SERVICE_ROUTES[path]
    origin = os.environ.get(variable, '')
    if any(ord(c) < 33 or ord(c) == 127 for c in origin):
        raise ValueError('Invalid origin')
    url = urlparse(origin)
    if not (url.scheme == 'https' and url.hostname and url.hostname.endswith('.ts.net')
            and url.port == source_port and not url.username and not url.password
            and url.path in ('', '/') and not url.query and not url.fragment):
        raise ValueError('Invalid origin')
    return f'https://{url.hostname}:{target_port}{suffix}'

class Handler(BaseHTTPRequestHandler):
    def power_proxy(self):
        path = self.path.split('?', 1)[0]
        if path not in ('/api/power', '/api/power/settings'):
            self.send_error(404)
            return
        headers = {}
        body = None
        if self.command == 'POST':
            try:
                length = int(self.headers.get('Content-Length', '0'))
            except ValueError:
                self.send_error(400)
                return
            if not 0 < length <= 1024:
                self.send_error(413)
                return
            body = self.rfile.read(length)
            headers = {'Content-Type': self.headers.get('Content-Type', ''), 'Authorization': self.headers.get('Authorization', '')}
        request = Request('http://127.0.0.1:9110' + path, data=body, headers=headers, method=self.command)
        try:
            response = urlopen(request, timeout=10)
        except HTTPError as exc:
            response = exc
        except (URLError, TimeoutError):
            payload = b'{"error":"Monitor de energia indisponivel."}'
            self.send_response(503)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Cache-Control', 'no-store')
            self.send_header('Content-Length', str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
            return
        with response:
            payload = response.read(1000000)
            self.send_response(response.code)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Cache-Control', 'no-store')
            self.send_header('Content-Length', str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

    def do_POST(self):
        if MONITOR_SECRET and not hmac.compare_digest(self.headers.get('X-Aurora-Monitor-Secret','').encode(),MONITOR_SECRET.encode()):
            self.send_error(403); return
        self.power_proxy()

    def do_GET(self):
        if self.path == '/health' and self.client_address[0] == '127.0.0.1':
            with lock:
                ready = bool(latest.get('generated'))
            self.send_response(200 if ready else 503)
            self.send_header('Content-Length', '0')
            self.end_headers()
            return
        if MONITOR_SECRET and not hmac.compare_digest(self.headers.get('X-Aurora-Monitor-Secret','').encode(),MONITOR_SECRET.encode()):
            self.send_error(403); return
        path = self.path.split('?', 1)[0]
        if path in SERVICE_ROUTES:
            try:
                target = service_redirect_url(path)
            except ValueError:
                self.send_error(503, 'Origem HTTPS privada nao configurada')
                return
            self.send_response(302)
            self.send_header('Location', target)
            self.send_header('Cache-Control', 'no-store')
            self.send_header('Content-Length', '0')
            self.end_headers()
            return
        if self.path.split('?', 1)[0].startswith('/api/power'):
            self.power_proxy()
            return
        name=self.path.split('?',1)[0].rsplit('/',1)[-1]
        with lock:
            if name=='alerts.json': result=alerts.view(time.time())
            elif name=='restore-check.json':
                try: result=json.loads(text('/backup-status/restore-check.json','{}'))
                except ValueError: result={}
            elif name=='status.json': result=latest.copy()
            elif name=='history.json': result=list(history)
            elif name=='network.json':
                result=network_state.copy()
            elif name=='diagnostics.json': result={'kernel':latest.get('kernel',''),'usb':'Dispositivos verificados na implantação.','serial':'Integração de impressão removida.'}
            elif name=='fitness-backup.json':
                try: result=json.loads(text('/backup-status/fitness-backup.json','{}'))
                except ValueError: result={}
                if result:
                    try: result['offsite']=json.loads(text('/backup-status/offsite.json','{}'))
                    except ValueError: result['offsite']={}
            else:
                self.send_error(404); return
        body=json.dumps(result,ensure_ascii=False).encode()
        self.send_response(200 if result else 503)
        self.send_header('Content-Type','application/json; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Length',str(len(body)))
        self.end_headers(); self.wfile.write(body)
    def log_message(self,*args): pass

if __name__ == '__main__':
    threading.Thread(target=loop,daemon=True).start()
    threading.Thread(target=scan_network,daemon=True).start()
    ThreadingHTTPServer(('0.0.0.0',9101),Handler).serve_forever()
