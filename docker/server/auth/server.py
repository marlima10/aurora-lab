"""Private authentication service behind a validating reverse proxy; no public TCP listener."""
import argparse
import getpass
import json
import os
import re
import secrets
import threading
from http.cookies import SimpleCookie, CookieError
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
import urllib.error
import urllib.request

from store import Store, AccessError, SESSION_SECONDS, username
from mirror import query as mirror_query, upload as mirror_upload, image as mirror_image, MAX_IMAGE_BYTES

COOKIE = '__Host-aurora_session'
APP_PORTS = {'mealie':9925,'actual':5006,'opengym':8081,'homeassistant':8124,'cockpit':9090}


class BoundedHTTPServer(ThreadingHTTPServer):
    """Queue browser asset bursts while staying below the container PID limit."""
    daemon_threads = True
    request_queue_size = 128

    def __init__(self, *args, **kwargs):
        self.slots = threading.BoundedSemaphore(24)
        super().__init__(*args, **kwargs)

    def process_request(self, request, address):
        if not self.slots.acquire(timeout=15):
            self.shutdown_request(request)
            return
        try:
            super().process_request(request, address)
        except BaseException:
            self.slots.release()
            raise

    def process_request_thread(self, request, address):
        try:
            super().process_request_thread(request, address)
        finally:
            self.slots.release()


def handler(store, origin, assets=None, apps_config=None):
    parsed = urlsplit(origin)
    if parsed.scheme != 'https' or not parsed.hostname or parsed.username or parsed.password or parsed.path or parsed.query or parsed.fragment:
        raise ValueError('Configure a origem HTTPS exata, sem caminho.')
    assets = assets or Path(__file__).parent / 'static'
    apps_config = apps_config or {}

    family = apps_config.get('_family', {})
    configured_tablets = family.get('tablets', [])
    if not isinstance(configured_tablets, list):
        raise ValueError('Configure os tablets como uma lista de usuários.')
    tablets = {username(account) for account in configured_tablets}
    if family.get('tablet'):
        tablets.add(username(family['tablet']))
    members = {username(account): label for account, label in family.get('members', {}).items()}
    if (tablets & ({'aurora'} | store.administrators | members.keys()) or len(members) > 12
            or any(not isinstance(label, str) or not 1 <= len(label) <= 40 for label in members.values())):
        raise ValueError('Configuração de família inválida.')

    meal_accounts = family.get('mealAccounts', [])
    if not isinstance(meal_accounts, list):
        raise ValueError('Configure as contas Mealie como uma lista de usuários.')
    meal_accounts = {username(account) for account in meal_accounts}
    if family.get('mealAccount'):
        meal_accounts.add(username(family['mealAccount']))

    upload_slots=threading.BoundedSemaphore(1)
    audio_slots=threading.BoundedSemaphore(3)

    class Handler(BaseHTTPRequestHandler):
        server_version = 'AuroraAuth'

        def log_message(self, *args):
            pass  # Login bodies, cookies and generated keys must never reach access logs.

        def setup(self):
            super().setup()
            self.connection.settimeout(15)

        def send(self, status, value=None, headers=None, content_type='application/json; charset=utf-8'):
            raw = value if isinstance(value, bytes) else json.dumps(value or {}, ensure_ascii=False).encode()
            self.send_response(status)
            response_headers = {'Content-Type': content_type, 'Content-Length': str(len(raw)), 'Cache-Control': 'no-store',
                              'Pragma': 'no-cache', 'X-Content-Type-Options': 'nosniff',
                              'X-Frame-Options': 'DENY', 'Referrer-Policy': 'no-referrer',
                              'Content-Security-Policy': "default-src 'self'; script-src 'self'; style-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'"}
            for name, val in (response_headers | (headers or {})).items():
                self.send_header(name, val)
            self.end_headers()
            self.wfile.write(raw)

        def token(self):
            raw = self.headers.get('Cookie', '')
            # Reject shadow cookies rather than choose an attacker-controlled duplicate.
            if sum(part.strip().startswith(COOKIE + '=') for part in raw.split(';')) != 1:
                raise AccessError('Autenticação necessária.')
            cookie = SimpleCookie()
            try:
                cookie.load(raw)
                return cookie[COOKIE].value
            except (CookieError, KeyError):
                raise AccessError('Autenticação necessária.')

        def current(self, csrf=False, admin=False):
            session = store.session(self.token())
            if csrf and not secrets.compare_digest(session['csrf'].encode(), self.headers.get('X-Aurora-CSRF', '').encode()):
                raise AccessError('Confirmação de sessão inválida. Recarregue a página.')
            path = urlsplit(self.path).path
            if session['username'] in tablets:
                if path not in ('/auth/session', '/auth/logout', '/auth/familia', '/auth/family/agenda', '/auth/insights/wrapped', '/auth/insights/trilha', '/auth/insights/trilhas-status'):
                    raise AccessError('A conta do tablet tem acesso apenas ao painel Família.')
                session = session | {'grants': {'portal': session['email']}, 'tablet': True}
            if admin and not session['admin']:
                raise AccessError('Somente o administrador pode gerenciar acessos.')
            return session

        def family_member(self, session):
            if session['username'] not in members or 'portal' not in session['grants']:
                raise AccessError('Perfil individual da família não autorizado.')

        def insights_audio(self, path):
            session = self.current()
            if 'portal' not in session['grants']:
                raise AccessError('Portal não autorizado.')
            key = apps_config.get('_mirror_secret', '')
            if len(key) < 32:
                return self.send(503, {})
            args = parse_qs(urlsplit(self.path).query, keep_blank_values=True)
            periods, years = args.get('periodo', ['ano']), args.get('year', [])
            months = args.get('month', [])
            if (len(periods) != 1 or periods[0] not in ('ano', 'mes', 'semana') or len(years) != 1
                    or not re.fullmatch(r'[1-9][0-9]{3}', years[0])):
                return self.send(400, {})
            if months and (len(months) != 1 or periods[0] != 'mes' or not re.fullmatch(r'0[1-9]|1[0-2]', months[0])):
                return self.send(400, {})
            query = {'periodo': periods[0], 'year': years[0]}
            if months:
                query['month'] = months[0]
            headers = {'Authorization': 'Bearer ' + key}
            range_header = self.headers.get('Range')
            if path.endswith('/trilha') and range_header:
                if len(range_header) > 32:
                    return self.send(416, {})
                headers['Range'] = range_header
            upstream = urllib.request.Request('http://mirror-api:8000' + path.removeprefix('/auth') +
                                              '?' + urllib.parse.urlencode(query), headers=headers)
            if not audio_slots.acquire(False):
                return self.send(503, {})
            try:
                try:
                    response = urllib.request.urlopen(upstream, timeout=6)
                except urllib.error.HTTPError as error:
                    with error:
                        if error.code == 416:
                            headers = {'Cache-Control': 'private, no-store'}
                            content_range = error.headers.get('Content-Range', '')
                            if re.fullmatch(r'bytes \*/[0-9]{1,8}', content_range):
                                headers['Content-Range'] = content_range
                            return self.send(416, b'', headers)
                        return self.send(error.code if error.code in (400, 404) else 503, {})
                except OSError:
                    return self.send(503, {})
                with response:
                    if path.endswith('-status'):
                        raw = response.read(4097)
                        return self.send(200, raw, {'Cache-Control': 'private, no-store'}) if len(raw) <= 4096 else self.send(503, {})
                    content_type = response.headers.get('Content-Type', '')
                    length = response.headers.get('Content-Length', '')
                    content_range = response.headers.get('Content-Range', '')
                    if (response.status not in (200, 206) or content_type not in
                            ('audio/mpeg', 'audio/mp4', 'audio/aac', 'audio/ogg') or
                            not re.fullmatch(r'[0-9]{1,8}', length) or not 0 < int(length) <= 30_000_000
                            or response.status == 206 and not re.fullmatch(r'bytes [0-9]+-[0-9]+/[0-9]+', content_range)):
                        return self.send(503, {})
                    self.send_response(response.status)
                    for name, value in {'Content-Type': content_type, 'Content-Length': length,
                                        'Accept-Ranges': 'bytes', 'Cache-Control': 'private, no-store',
                                        'X-Content-Type-Options': 'nosniff'}.items():
                        self.send_header(name, value)
                    if response.status == 206:
                        self.send_header('Content-Range', content_range)
                    self.end_headers()
                    try:
                        while block := response.read(65536):
                            self.wfile.write(block)
                    except OSError:
                        self.close_connection = True
            finally:
                audio_slots.release()

        def do_GET(self):
            path = urlsplit(self.path).path
            try:
                if path == '/health':
                    return self.send(200, {'status': 'ok'})
                if path == '/auth/internal/ha-feed-identity':
                    secret = apps_config.get('_mirror_secret', '')
                    account = self.headers.get('X-Aurora-Feed-Account', '')
                    supplied = self.headers.get('Authorization', '')
                    if (len(secret) < 32 or not secrets.compare_digest(supplied.encode(), ('Bearer ' + secret).encode())
                            or account not in apps_config.get('_ha_export_users', [])):
                        return self.send(404)
                    owner = store.principal(account)
                    if not owner or not store.active_app_identity(owner, 'portal'):
                        return self.send(404)
                    return self.send(200, {'owner': owner,
                                           'identity': store.active_app_identity(owner, 'opengym'),
                                           'mealieIdentity': store.active_app_identity(owner, 'mealie')})
                if path in ('/auth/', '/auth/admin'):
                    if path == '/auth/admin':
                        self.current(admin=True)
                    return self.send(200, (assets / 'index.html').read_bytes(), content_type='text/html; charset=utf-8')
                for name, mime in (('app.js', 'text/javascript; charset=utf-8'), ('app.css', 'text/css; charset=utf-8')):
                    if path == '/auth/' + name:
                        return self.send(200, (assets / name).read_bytes(), content_type=mime)
                if path in ('/auth/familia', '/auth/individual'):
                    try:
                        session = self.current()
                    except AccessError:
                        return self.send(302, b'', {'Location': '/auth/'})
                    if path == '/auth/individual':
                        self.family_member(session)
                    elif session['username'] not in tablets:
                        self.family_member(session)
                    return self.send(200, (assets/'family.html').read_bytes(), content_type='text/html; charset=utf-8')
                for name, mime in (('family.js', 'text/javascript'), ('family.css', 'text/css')):
                    if path == '/auth/' + name:
                        return self.send(200, (assets/name).read_bytes(), content_type=mime + '; charset=utf-8')
                if path == '/auth/family/preferences':
                    session = self.current()
                    self.family_member(session)
                    status, result = mirror_query(session, apps_config, 'family-prefs')
                    return self.send(status, result)
                if path == '/auth/mirror/configurar':
                    try:session=self.current()
                    except AccessError:return self.send(302,b'',{'Location':'/auth/'})
                    if not session['admin']:raise AccessError('Somente o administrador pode configurar a tela.')
                    return self.send(200,(assets/'mirror-config.html').read_bytes(),content_type='text/html; charset=utf-8')
                for name,mime in (('mirror-config.js','text/javascript; charset=utf-8'),('mirror-config.css','text/css; charset=utf-8')):
                    if path == '/auth/mirror/'+name:
                        self.current(admin=True)
                        return self.send(200,(assets/name).read_bytes(),content_type=mime)
                if path == '/auth/mirror/settings':
                    status,result=mirror_query(self.current(admin=True),apps_config,'settings-get')
                    return self.send(status,result)
                if path == '/auth/mirror/backgrounds':
                    status,result=mirror_query(self.current(admin=True),apps_config,'backgrounds')
                    return self.send(status,result)
                if path.startswith('/auth/mirror/backgrounds/'):
                    parts=path.split('/')
                    if len(parts) not in (5,6) or (len(parts)==6 and parts[5]!='thumb'):return self.send(404,{})
                    status,raw=mirror_image(self.current(),apps_config,parts[4],len(parts)==6)
                    return self.send(status,raw,content_type='image/jpeg')
                if path in ('/auth/insights/trilha', '/auth/insights/trilhas-status'):
                    return self.insights_audio(path)
                if path == '/auth/insights/wrapped':
                    session = self.current()
                    if 'portal' not in session['grants']:
                        raise AccessError('Portal não autorizado.')
                    args = parse_qs(urlsplit(self.path).query, keep_blank_values=True)
                    years = args.get('year', [])
                    privacy = {'Cache-Control': 'private, no-store', 'Vary': 'Cookie'}
                    if len(years) != 1 or not re.fullmatch(r'[0-9]{4}', years[0]):
                        return self.send(400, {'error': 'Ano inválido.'}, privacy)
                    periods = args.get('periodo', ['ano'])
                    if len(periods) != 1 or periods[0] not in ('semana', 'mes', 'ano'):
                        return self.send(400, {'error': 'Período inválido.'}, privacy)
                    key = apps_config.get('opengym', {}).get('secret', '')
                    if len(key) < 32:
                        return self.send(503, {'error': 'Insights ainda não configurado.'}, privacy)
                    payload = {'year': int(years[0]), 'identity': session['grants'].get('opengym'),
                               'family': store.active_opengym_identities()}
                    if periods[0] != 'ano':
                        payload['periodo'] = periods[0]
                    request = urllib.request.Request('http://opengym-garmin:8080/internal/insights/wrapped',
                              data=json.dumps(payload).encode(), headers={'Content-Type': 'application/json',
                                                                    'X-Aurora-Insights-Key': key})
                    try:
                        with urllib.request.urlopen(request, timeout=5) as response:
                            result = json.loads(response.read(65536))
                            return self.send(response.status, result, privacy)
                    except urllib.error.HTTPError as error:
                        if error.code == 400:
                            return self.send(400, {'error': 'Ano inválido.'}, privacy)
                        return self.send(503, {'error': 'Insights indisponível no momento.'}, privacy)
                    except (OSError, ValueError):
                        return self.send(503, {'error': 'Insights indisponível no momento.'}, privacy)
                if path == '/auth/session':
                    session = self.current()
                    session['familyMember'] = session['username'] in members
                    session['grants'] = {app: True for app in session['grants']}
                    return self.send(200, {key: value for key, value in session.items() if key != 'email'})
                if path in ('/auth/mirror/state','/auth/mirror/news'):
                    status,result=mirror_query(self.current(),apps_config,path.rsplit('/',1)[1])
                    return self.send(status,result)
                if path == '/auth/users':
                    return self.send(200, {'users': store.users(self.current(admin=True)['email'])})
                if path == '/auth/apps':
                    self.current(admin=True)
                    return self.send(200, {'adminOnly': ['cockpit'], 'apps': {app: [{'identity':key, 'label':config.get('labels', {}).get(key, key)} for key in config.get('identities', {})]
                                                  for app, config in apps_config.items() if app in APP_PORTS}})
                if path == '/auth/check':
                    session = self.current()
                    app = self.headers.get('X-Aurora-App', '')
                    if app not in session['grants']:
                        return self.send(403, {'error': 'Aplicativo não autorizado.'})
                    method = self.headers.get('X-Aurora-Method', 'GET')
                    if self.headers.get('X-Aurora-Require-Javis') == '1':
                        return self.send(403, {'error': 'Integração desativada.'})
                    expected_origin = origin if app == 'portal' else f'https://{parsed.hostname}:{APP_PORTS[app]}'
                    supplied_origin = self.headers.get('X-Aurora-Original-Origin')
                    if (supplied_origin and supplied_origin != expected_origin) or (method not in ('GET', 'HEAD', 'OPTIONS') and supplied_origin != expected_origin):
                        return self.send(403, {'error': 'Origem da operação não autorizada.'})
                    extra = {}
                    if self.headers.get('X-Aurora-Require-Admin') == '1':
                        if not session['admin']:
                            return self.send(403, {'error': 'Operação reservada ao administrador.'})
                    if self.headers.get('X-Aurora-Require-Power') == '1':
                        if not session['admin']:
                            return self.send(403, {'error': 'Somente o administrador pode alterar a energia.'})
                        power_key = apps_config.get('_power_secret', '')
                        if len(power_key) < 32 or '\r' in power_key or '\n' in power_key:
                            return self.send(503, {'error': 'Configure a integração privada de energia.'})
                        extra['X-Aurora-Power-Key'] = power_key
                    if app != 'portal':
                        config = apps_config.get(app, {})
                        identity = session['grants'][app]
                        if not config.get('ready') or identity not in config.get('identities', {}):
                            return self.send(503, {'error': 'Integração SSO ainda não validada para esta identidade.'})
                        if app == 'cockpit':
                            if not session['admin'] or identity != config.get('local_user'):
                                return self.send(403, {'error': 'Administração não autorizada.'})
                        else:
                            secret = config.get('secret', '')
                            if len(secret) < 32 or '\r' in secret or '\n' in secret:
                                return self.send(503, {'error': 'Configure o segredo privado do adaptador.'})
                            extra['X-Aurora-App-Secret'] = secret
                        if app == 'homeassistant':
                            alias = config['identities'][identity]
                            if not re.fullmatch(r'198\.18\.0\.(?:[1-9]|[1-9][0-9]|1[0-9]{2}|2[0-4][0-9]|25[0-4])', alias):
                                return self.send(503, {'error': 'Configure o endereço de identidade do Home Assistant.'})
                            extra['X-Aurora-HA-IP'] = alias
                    return self.send(200, {}, extra | {'X-Aurora-Email': session['email'], 'X-Aurora-Identity': session['grants'][app],
                                              'X-Aurora-Admin': '1' if session['admin'] else '0'})
                return self.send(404, {'error': 'Página não encontrada.'})
            except AccessError as error:
                return self.send(401 if path in ('/auth/check', '/auth/session') else 403, {'error': str(error)})

        def do_POST(self):
            path = urlsplit(self.path).path
            try:
                # Auth API is same-origin, including the port; a sibling app cannot manage keys.
                if self.headers.get('Transfer-Encoding'):
                    return self.send(400, {'error': 'Formato de corpo não aceito.'})
                size = int(self.headers.get('Content-Length', '0'))
                if path != '/auth/mirror/backgrounds/upload' and not 0 < size <= 8192:
                    return self.send(413, {'error': 'Conteúdo excede o limite.'})
                if path == '/auth/admin/ntfy-test':
                    self.connection.settimeout(5)
                    self.rfile.read(size)
                    self.current(csrf=True, admin=True)
                    if self.headers.get('Origin') != origin:
                        return self.send(403, {'error': 'Origem não autorizada.'})
                    config_path = os.environ.get('AURORA_NTFY_CONFIG')
                    if not config_path:
                        return self.send(503, {'error': 'ntfy ainda não configurado.'})
                    try:
                        from alerts import ntfy_sender
                        with open(config_path, encoding='utf-8') as config_file:
                            config = json.load(config_file)
                        ntfy_sender('http://ntfy:80', config['topic'], config['token'])('Aviso de teste do Aurora LAB.')
                    except (OSError, ImportError, ValueError, KeyError, TypeError):
                        return self.send(503, {'error': 'Não foi possível enviar o aviso de teste.'})
                    return self.send(200, {'ok': True})
                if path == '/auth/mirror/backgrounds/upload':
                    session=self.current(csrf=True,admin=True)
                    if self.headers.get('Origin')!=origin:return self.send(403,{'error':'Origem não autorizada.'})
                    self.connection.settimeout(60)
                    content_type=self.headers.get('Content-Type','')
                    if not 0<size<=MAX_IMAGE_BYTES:return self.send(413,{'error':'Envie uma imagem de até 12 MB.'})
                    if content_type not in ('image/jpeg','image/png','image/webp'):return self.send(400,{'error':'Use JPG, PNG ou WebP.'})
                    if not upload_slots.acquire(False):return self.send(503,{'error':'Aguarde o envio atual terminar.'})
                    try:
                        status,result=mirror_upload(session,apps_config,self.rfile.read(size),content_type,self.headers.get('X-Image-Name','imagem')[:800])
                        return self.send(status,result)
                    finally:upload_slots.release()
                raw = self.rfile.read(size)
                if self.headers.get('Origin') != origin or self.headers.get('Content-Type', '').split(';')[0] != 'application/json':
                    return self.send(403, {'error': 'Origem não autorizada.'})
                data = json.loads(raw)
                if not isinstance(data, dict):
                    raise ValueError('Corpo JSON inválido.')
                if path == '/auth/insights/trilhas-atualizar':
                    session = self.current(csrf=True, admin=True)
                    key = apps_config.get('_mirror_secret', '')
                    if 'portal' not in session['grants'] or len(key) < 32:
                        return self.send(403, {})
                    request = urllib.request.Request('http://mirror-api:8000/insights/trilhas-atualizar', data=b'{}',
                              headers={'Authorization': 'Bearer ' + key, 'X-Aurora-Admin': '1'})
                    try:
                        with urllib.request.urlopen(request, timeout=4):
                            return self.send(202, {'status': 'pending'})
                    except OSError:
                        return self.send(503, {})
                if path == '/auth/login':
                    # Trusted gateway replaces this header; the auth container is never published.
                    token, csrf = store.authenticate(data.get('username'), data.get('password'), self.headers.get('X-Aurora-Client-IP', self.client_address[0]))
                    return self.send(200, {'ok': True, 'csrf': csrf}, {'Set-Cookie': COOKIE + '=' + token + '; Path=/; Secure; HttpOnly; SameSite=Lax; Max-Age=' + str(SESSION_SECONDS)})
                session = self.current(csrf=True)
                if path == '/auth/family/preferences':
                    self.family_member(session)
                    status, result = mirror_query(session, apps_config, 'family-share', data)
                    return self.send(status, result)
                if path == '/auth/family/agenda':
                    if session['username'] not in tablets:
                        self.family_member(session)
                    roster = [{'owner': account, 'label': label,
                               'identity': store.active_app_identity(account, 'opengym')}
                              for member, label in members.items()
                              if (account := store.principal(member)) and store.active_app_identity(account, 'portal')]
                    meal_identities = sorted({
                        identity for account in meal_accounts & members.keys()
                        if (identity := store.active_app_identity(store.principal(account), 'mealie'))
                    })
                    status, result = mirror_query(session, apps_config, 'family-agenda', {
                        'start': data.get('start'), 'end': data.get('end'), 'members': roster,
                        'mealIdentities': meal_identities})
                    return self.send(status, result)
                if path == '/auth/mirror/locations':
                    status,result=mirror_query(self.current(csrf=True,admin=True),apps_config,'locations',data)
                    return self.send(status,result)
                if path == '/auth/mirror/settings':
                    status,result=mirror_query(self.current(csrf=True,admin=True),apps_config,'settings-save',data)
                    return self.send(status,result)
                if path in ('/auth/mirror/save','/auth/mirror/weather','/auth/mirror/agenda'):
                    status,result=mirror_query(session,apps_config,path.rsplit('/',1)[1],data)
                    return self.send(status,result)
                if path == '/auth/logout':
                    store.logout(self.token())
                    return self.send(200, {'ok': True}, {'Set-Cookie': COOKIE + '=; Path=/; Secure; HttpOnly; SameSite=Lax; Max-Age=0'})
                if not session['admin']:
                    raise AccessError('Somente o administrador pode gerenciar acessos.')
                if path == '/auth/issue':
                    grants = data.get('grants')
                    if grants is not None:
                        if not isinstance(grants, dict):
                            raise ValueError('Permissões inválidas.')
                        for app, identity in grants.items():
                            if app != 'portal' and identity not in apps_config.get(app, {}).get('identities', {}):
                                raise ValueError('Escolha uma identidade nativa conhecida.')
                    store.issue(session['email'], data.get('username'), data.get('password') or None, grants)
                    return self.send(200, {'ok': True})
                if path == '/auth/delete':
                    store.disable(session['email'], data.get('username'), delete=True)
                    return self.send(200, {'ok': True})
                if path == '/auth/revoke':
                    store.disable(session['email'], data.get('username'))
                    return self.send(200, {'ok': True})
                return self.send(404, {'error': 'Operação não encontrada.'})
            except AccessError as error:
                return self.send(403, {'error': str(error)})
            except (ValueError, UnicodeError, TypeError):
                return self.send(400, {'error': 'Confira os dados informados.'})

    return Handler


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--initialize', action='store_true')
    parser.add_argument('--set-admin-password', action='store_true')
    parser.add_argument('--data', type=Path, default=Path(os.environ.get('AUTH_DATA', '/data')))
    args = parser.parse_args()
    os.umask(0o077)
    if args.initialize or args.set_admin_password:
        if not os.isatty(0):
            raise SystemExit('Use um terminal interativo para definir a senha.')
        password = getpass.getpass('Senha para aurora: ')
        if password != getpass.getpass('Confirme a senha: '):
            raise SystemExit('As senhas não coincidem.')
        store = Store(args.data / 'auth.sqlite3')
        if args.initialize:
            store.initialize(password)
        else:
            store.set_admin_password(password)
        print('Senha do administrador configurada.')
    else:
        origin = os.environ['AUTH_ORIGIN'].rstrip('/')
        apps_config = json.loads(Path(os.environ['AUTH_APP_CONFIG']).read_text())
        administrators = apps_config.get('_administrators', [])
        if not isinstance(administrators, list):
            raise ValueError('Configure os administradores como uma lista de usuários.')
        store = Store(args.data / 'auth.sqlite3', administrators=administrators)
        BoundedHTTPServer(('0.0.0.0', 7777), handler(store, origin, apps_config=apps_config)).serve_forever()
