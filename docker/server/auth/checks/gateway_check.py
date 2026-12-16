"""Exercise the real Nginx gateway using local fixtures on an isolated test runner.

All identities, keys and upstreams are fixtures. No production app is contacted.
The runner replaces only upstream addresses in a rendered gateway configuration.
"""
import http.client
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import re
import subprocess
from pathlib import Path
import tempfile
import threading
import time

from render_gateway import render
from server import COOKIE, handler, APP_PORTS
from store import ADMIN_EMAIL, Store

ORIGIN = 'https://portal.example.test'
SECRET = 'fixture-only-private-native-secret-000000'
MUSE_BEARER = 'Bearer ogt_fixture-only'
MUSE_PATHS = ('/api/token/me', '/api/token/data')


def run():
    checks = 0

    def expect(value, message):
        nonlocal checks
        assert value, message
        checks += 1

    class Echo(BaseHTTPRequestHandler):
        def do_GET(self):
            payload = json.dumps(dict(self.headers)).encode()
            authorized = self.path not in MUSE_PATHS or self.headers.get('Authorization') == MUSE_BEARER
            self.send_response(200 if authorized else 401)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
        do_POST = do_GET
        def log_message(self, *args):
            pass

    with tempfile.TemporaryDirectory() as temporary:
        store = Store(Path(temporary) / 'auth.sqlite3')
        password = 'fixture-only-password'
        store.initialize(password)
        grants = {app: ('rafael' if app == 'cockpit' else 'fixture') for app in APP_PORTS}
        config = {app: {'ready': True, 'identities': {identity: '198.18.0.10'}, 'secret': SECRET,
                        'local_user': 'rafael'} for app, identity in grants.items()}
        config['_power_secret'] = SECRET
        store.issue(ADMIN_EMAIL, 'aurora', None, grants)
        token, _ = store.authenticate('aurora', password, 'fixture')
        cookie = COOKIE + '=' + token
        store.issue(ADMIN_EMAIL, 'person', password, {})
        person_token, _ = store.authenticate('person', password, 'fixture')
        auth = ThreadingHTTPServer(('127.0.0.1', 7777), handler(store, ORIGIN, apps_config=config))
        echo = ThreadingHTTPServer(('127.0.0.1', 18081), Echo)
        for service in (auth, echo):
            threading.Thread(target=service.serve_forever, daemon=True).start()

        def request(port=8080, path='/', session=None, method='GET', extra=None):
            headers = {'Host': 'portal.example.test'}
            if session:
                headers['Cookie'] = session
            headers.update(extra or {})
            client = http.client.HTTPConnection('127.0.0.1', port, timeout=5)
            client.request(method, path, headers=headers)
            response = client.getresponse()
            result = response.status, dict(response.getheaders()), response.read()
            client.close()
            return result

        fixture = Path(temporary) / 'nginx.conf'
        nginx_config = re.sub(r'http://(?:web|mealie|actual|opengym-web|ha-sso):\d+|http://unix:/run/auroralab-cockpit/sso.sock:',
                        'http://127.0.0.1:18081', render(ORIGIN))
        nginx_config = nginx_config.replace('http://auth:7777', 'http://127.0.0.1:7777')
        nginx_config = re.sub(r'\blisten (\d+);', r'listen 127.0.0.1:\1;', nginx_config)
        temp_paths = ' '.join(f'{kind}_temp_path "{temporary}/{kind}";'
                              for kind in ('client_body', 'proxy', 'fastcgi', 'uwsgi', 'scgi'))
        fixture.write_text(
            f'error_log stderr; pid "{temporary}/nginx.pid"; events {{}} '
            f'http {{ access_log off; {temp_paths} {nginx_config} }}',
            encoding='utf-8',
        )
        nginx = subprocess.Popen(['nginx', '-e', 'stderr', '-c', str(fixture), '-g', 'daemon off;'],
                                 stdout=subprocess.DEVNULL)

        try:
            for _ in range(40):
                if nginx.poll() is not None:
                    raise RuntimeError('Nginx fixture failed to start.')
                try:
                    request()
                    break
                except OSError:
                    time.sleep(.1)
            for app, port in {'portal':8080, **APP_PORTS}.items():
                status, headers, _ = request(port)
                expect(status == 302 and headers['Location'] == ORIGIN + '/auth/', app + ' anonymous access')
                status, _, data = request(port, session=cookie, extra={'X-Aurora-Identity':'forged', 'X-Aurora-Proxy-Secret':'forged'})
                native = json.loads(data)
                expect(status == 200 and native['X-Aurora-Identity'] == grants.get(app, ADMIN_EMAIL), app + ' native identity')
                expect(COOKIE not in native.get('Cookie', ''), app + ' session cookie not leaked')
                if app not in ('portal', 'cockpit'):
                    expect(native['X-Aurora-Proxy-Secret'] == SECRET, app + ' trusted proxy secret')
            for original, expected in [(cookie+'; native=one', 'native=one'),
                                       ('native=one; '+cookie, 'native=one'),
                                       ('native=one; '+cookie+'; next=two', 'native=one; next=two')]:
                _, _, data = request(session=original)
                expect(json.loads(data)['Cookie'] == expected, 'native cookies preserved')
            expect(request(path='/auth/check', session=cookie)[0] == 404, 'private check endpoint')
            expect(request(path='/_aurora_verify', session=cookie)[0] == 404, 'private subrequest endpoint')
            expect(request(session=cookie, extra={'Host':'attacker.example.test'})[0] == 421, 'fixed host')
            expect(request(8088)[1]['Location'] == ORIGIN + '/', 'HTTP redirects to HTTPS')
            expect(request(5006, session=COOKIE+'='+person_token)[0] == 403, 'app grant required')
            expect(request(path='/api/power/set', method='POST', session=COOKIE+'='+person_token,
                           extra={'Origin':ORIGIN})[0] == 403, 'power requires admin')
            expect(request(path='/api/power/set', method='POST', session=cookie,
                           extra={'Origin':'https://portal.example.test:9925'})[0] == 403, 'sibling app CSRF denied')
            status, _, data = request(path='/api/power/set', method='POST', session=cookie, extra={'Origin':ORIGIN})
            expect(status == 200 and json.loads(data)['Authorization'] == 'Bearer '+SECRET, 'power credential stays behind gateway')
            for path in MUSE_PATHS:
                status, headers, _ = request(8081, path)
                expect(status == 401 and headers['Content-Type'] == 'application/json',
                       path + ' returns native 401 JSON')
                status, _, data = request(8081, path, session=cookie, extra={
                    'Authorization':MUSE_BEARER, 'X-Aurora-Identity':'forged',
                    'X-Aurora-Proxy-Secret':'forged', 'X-Forwarded-User':'forged'})
                upstream = json.loads(data)
                expect(status == 200 and upstream['Authorization'] == MUSE_BEARER, path + ' forwards bearer')
                expect(not {'cookie', 'x-aurora-identity', 'x-aurora-proxy-secret', 'x-forwarded-user'}
                       & {name.lower() for name in upstream}, path + ' drops caller identity')
                for method in ('HEAD', 'POST', 'PUT', 'OPTIONS'):
                    expect(request(8081, path, method=method, extra={'Authorization':MUSE_BEARER})[0] == 405,
                           path + ' rejects ' + method)
                expect(request(8081, path + '?extra=1', extra={'Authorization':MUSE_BEARER})[0] == 404,
                       path + ' rejects noncanonical request target')
            for port, path in ((8080, '/api/token/data'), (8081, '/api/token/data/rev'),
                               (8081, '/api/pair/redeem')):
                status, headers, _ = request(port, path, extra={'Authorization':MUSE_BEARER})
                expect(status == 302 and headers['Location'] == ORIGIN + '/auth/', path + ' stays under SSO')
            config['mealie']['ready'] = False
            expect(request(9925, session=cookie)[0] == 500, 'unverified native integration fails closed')
            expect(request(path='/manyfold', session=cookie)[0] == 410, 'retired Manyfold route')
            store.issue(ADMIN_EMAIL, 'aurora', 'new-fixture-password', grants)
            expect(request(session=cookie)[0] == 302, 'password rotation invalidates next gateway request')
        finally:
            nginx.terminate()
            nginx.wait(timeout=5)
            auth.shutdown(); echo.shutdown()
            auth.server_close(); echo.server_close()
    print(json.dumps({'gateway_assertions': checks, 'personal_data_used': False}))


if __name__ == '__main__':
    run()
