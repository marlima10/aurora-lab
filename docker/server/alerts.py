"""Persistent portal alerts and optional ntfy delivery."""
import datetime as dt
import json
from pathlib import Path

class AlertStore:
    def __init__(self, path):
        self.path = Path(path)
        try: self.state = json.loads(self.path.read_text(encoding='utf-8'))
        except (OSError, ValueError): self.state = {}
        self.state.setdefault('active', {}); self.state.setdefault('events', [])
        self.pending = {}; self.started = None

    def update(self, status, backup, now, restore=None):
        self.started = self.started if self.started is not None else now
        desired = {}
        names = {'nginx':'Portal','samba':'Arquivos Samba','cockpit':'Cockpit','opengym':'openGym','manyfold':'Manyfold','mealie':'Mealie','actual':'Actual Budget'}
        for key, name in names.items():
            if status.get(key) == 'offline': desired['service:'+key] = ('critical',name+' está indisponível.')
        battery = status.get('battery')
        ac_online = battery.get('ac_online') if isinstance(battery, dict) else None
        if ac_online is False and battery.get('present'):
            desired['power:ac'] = ('warning', 'Aurora Server está funcionando na bateria.')
            percent = battery.get('percent')
            if isinstance(percent, (int, float)) and 0 <= percent <= 15:
                desired['power:low'] = ('warning', f'Bateria do Aurora Server em {percent:g}%.')
        elif ac_online is None:
            for key, item in self.state['active'].items():
                if key.startswith('power:'):
                    desired[key] = (item['level'], item['message'])
        disk = status.get('disk')
        if isinstance(disk,(int,float)) and disk >= 80: desired['disk'] = ('critical' if disk >= 90 else 'warning',f'Disco com {disk}% de uso; revise o espaço livre.')
        if backup.get('status') == 'error': desired['backup'] = ('critical','A última tentativa de backup falhou. Confira Backup & Dados.')
        else:
            try: age = now - dt.datetime.fromisoformat(backup.get('time','')).timestamp()
            except (ValueError,TypeError): age = None
            if (age is None and now-self.started >= 300) or (age is not None and age > 36*3600): desired['backup'] = ('warning','Backup ausente ou atrasado há mais de 36 horas.')
        if restore and restore.get('status') == 'error': desired['restore'] = ('critical','O teste de restauração do backup falhou. Confira Backup & Dados.')
        changed = False
        for key in set(self.pending) - set(desired): self.pending.pop(key,None)
        for key,(level,message) in desired.items():
            since = self.pending.setdefault(key,now)
            if now-since < 30: continue
            old = self.state['active'].get(key)
            # Text values can change every sample; alert once per severity transition.
            if not old or old['level'] != level:
                item = {'id':key,'level':level,'message':message,'time':dt.datetime.fromtimestamp(now,dt.timezone.utc).isoformat(),'state':'active'}
                self.state['active'][key]=item;self.state['events'].append(item.copy());changed=True
        for key in list(self.state['active']):
            if key not in desired:
                old = self.state['active'].pop(key)
                item = old | {'time':dt.datetime.fromtimestamp(now,dt.timezone.utc).isoformat(),'state':'resolved','message':'Resolvido: '+old['message']}
                self.state['events'].append(item);changed=True
        self.state['events'] = self.state['events'][-200:]
        if changed:
            tmp=self.path.with_suffix('.tmp');tmp.write_text(json.dumps(self.state,ensure_ascii=False),encoding='utf-8');tmp.replace(self.path)
        return self.view(now)

    def view(self, now):
        return {'generated':dt.datetime.fromtimestamp(now,dt.timezone.utc).isoformat(),'active':list(self.state['active'].values()),'events':list(reversed(self.state['events'])),'delivery':'portal','confirmation_seconds':30}


class NtfyDelivery:
    """Send confirmed monitor alerts and persist per-transition cooldowns."""

    def __init__(self, path, sender):
        self.path = Path(path)
        self.sender = sender
        try:
            self.state = json.loads(self.path.read_text(encoding='utf-8'))
        except (OSError, ValueError):
            self.state = {}
        self.retry_at = 0

    def update(self, active, pending, now):
        if now < self.retry_at:
            return
        desired = {}
        for item in active:
            key = item['id']
            if key.startswith('service:') and now - pending.get(key, now) >= 120:
                desired[key] = item['message']
            elif key.startswith('power:') or key == 'backup' or (key == 'disk' and item['level'] == 'critical'):
                desired[key] = item['message']
        for key in sorted(self.state.keys() | desired.keys()):
            record = self.state.setdefault(key, {})
            if key.startswith('service:') and key in pending and key not in desired:
                continue
            reports_recovery = key.startswith(('service:', 'power:'))
            if key not in desired and (not record.get('active') or not reports_recovery):
                if record.get('active') and not reports_recovery:
                    record['active'] = False
                    self.save()
                continue
            if key in desired and record.get('active'):
                continue
            transition = 'alerted_at' if key in desired else 'recovered_at'
            if transition in record and now - record[transition] < 3600:
                continue
            message = desired.get(key)
            if key not in desired:
                message = ('Energia restabelecida no Aurora Server.' if key == 'power:ac' else
                           f'Resolvido: {record["message"]}')
            try:
                self.sender(message)
            except OSError:
                self.retry_at = now + 60
                return
            record.update(active=key in desired, message=message)
            record[transition] = now
            self.save()

    def save(self):
        temporary = self.path.with_suffix('.tmp')
        temporary.write_text(json.dumps(self.state, ensure_ascii=False), encoding='utf-8')
        temporary.replace(self.path)


def ntfy_sender(address, topic, token):
    import re
    from urllib.parse import urlsplit
    from urllib.request import ProxyHandler, HTTPRedirectHandler, Request, build_opener

    url = urlsplit(address)
    # Only the Compose service and host loopback can receive the publisher token.
    if (url.scheme != 'http' or url.hostname not in ('127.0.0.1', 'ntfy') or not url.port
            or url.netloc != f'{url.hostname}:{url.port}' or url.path not in ('', '/') or url.query or url.fragment
            or not re.fullmatch(r'[a-zA-Z0-9_-]{8,64}', topic)
            or not re.fullmatch(r'tk_[a-zA-Z0-9]+', token)):
        raise ValueError('Configuração do publicador ntfy inválida.')

    class NoRedirect(HTTPRedirectHandler):
        def redirect_request(self, *args, **kwargs):
            return None

    opener = build_opener(ProxyHandler({}), NoRedirect())

    def send(message):
        request = Request(f'{address.rstrip("/")}/{topic}', data=message.encode('utf-8'), method='POST',
                          headers={'Authorization': f'Bearer {token}', 'Title': 'Aurora LAB',
                                   'Content-Type': 'text/plain; charset=utf-8'})
        with opener.open(request, timeout=4):
            pass

    return send
