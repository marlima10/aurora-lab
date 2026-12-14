"""Read-only Garmin Personal API client; credentials never leave the official host."""
import datetime as dt
import json
import urllib.error
import urllib.parse
import urllib.request

BASE = 'https://personal.connectapi.garmin.com'
TOKEN_PATH = '/personalapitoken-service/personal-api/personal-api-key/token'
ACTIVITIES_PATH = '/activitylist-service/activities/search/activities'
SLEEP_PATH = '/sleep-service/sleep/dailySleepSummariesByDate'
BODY_BATTERY_PATH = '/wellness-service/wellness/bodyBattery/reports/daily'

class PersonalAPIError(Exception):
    def __init__(self,message,http_status=None,phase=None):
        super().__init__(message)
        self.http_status=http_status
        self.phase=phase

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def valid_secret(value):
    return isinstance(value, str) and 1 <= len(value) <= 8192 and all(33 <= ord(c) < 127 for c in value)

class PersonalAPI:
    def __init__(self, api_key):
        if not valid_secret(api_key):
            raise PersonalAPIError('Informe a chave pessoal Garmin, sem espacos ou quebras de linha.')
        self.api_key = api_key
        self.access_token = None
        self.opener = urllib.request.build_opener(NoRedirect())

    def request(self, path, authorization, method='GET'):
        request = urllib.request.Request(BASE + path, data=None,
            method=method, headers={'Authorization': authorization, 'Accept': '*/*' if path == TOKEN_PATH else 'application/json'})
        try:
            with self.opener.open(request, timeout=30) as response:
                raw = response.read(8 * 1024 * 1024 + 1)
            if len(raw) > 8 * 1024 * 1024:
                raise PersonalAPIError('Resposta Garmin excedeu o limite permitido.')
            try:
                return json.loads(raw)
            except (ValueError, UnicodeError):
                if path == TOKEN_PATH:
                    token=raw.decode('ascii').strip()
                    if valid_secret(token): return token
                raise
        except urllib.error.HTTPError as error:
            phase, step = {
                TOKEN_PATH: ('token', 'gerar o token'),
                SLEEP_PATH: ('sleep', 'consultar o sono'),
                BODY_BATTERY_PATH: ('body-battery', 'consultar o Body Battery'),
            }.get(path.partition('?')[0], ('activities', 'consultar atividades'))
            if error.code in (400, 401, 403):
                message=f'A Garmin recusou o pedido ao {step} (HTTP {error.code}). Confira a chave pessoal e sua validade.'
            elif error.code == 429:
                message='A Garmin limitou as consultas (HTTP 429). Aguarde antes de tentar novamente.'
            else:
                message=f'A API Garmin retornou HTTP {error.code} ao {step}. O diagnostico foi registrado sem credenciais.'
            raise PersonalAPIError(message,http_status=error.code,phase=phase) from None
        except (urllib.error.URLError, TimeoutError, OSError):
            raise PersonalAPIError('Nao foi possivel acessar a API oficial Garmin. Seus treinos foram preservados.') from None
        except (ValueError, UnicodeError):
            raise PersonalAPIError('Formato de resposta da API Garmin nao reconhecido.') from None

    def authenticate(self):
        result = self.request(TOKEN_PATH, 'ApiKey ' + self.api_key, 'POST')
        token = (result.get('access_token') or result.get('accessToken')) if isinstance(result, dict) else result if isinstance(result,str) else None
        if not valid_secret(token):
            raise PersonalAPIError('Resposta do token Garmin nao reconhecida. A chave anterior foi preservada.')
        self.access_token = token

    def activities(self, start, limit, first=None, last=None):
        if self.access_token is None:
            self.authenticate()
        query = {'start': start, 'limit': limit, 'sortOrder': 'desc', 'sortBy': 'startLocal', 'excludeChildren': 'true'}
        if first: query['startDate'] = first
        if last: query['endDate'] = last
        result = self.request(ACTIVITIES_PATH + '?' + urllib.parse.urlencode(query), 'Bearer ' + self.access_token)
        if not isinstance(result, list) or any(not isinstance(row, dict) for row in result):
            raise PersonalAPIError('Resposta de atividades Garmin nao reconhecida.')
        return result


    def sleep_summaries(self, first, last):
        return self._daily_reports(SLEEP_PATH, first, last)

    def body_battery_reports(self, first, last):
        return self._daily_reports(BODY_BATTERY_PATH, first, last)

    def _daily_reports(self, path, first, last):
        try:
            first_date, last_date = dt.date.fromisoformat(first), dt.date.fromisoformat(last)
        except (TypeError, ValueError):
            raise PersonalAPIError('Período Garmin inválido.') from None
        if not 0 <= (last_date - first_date).days < 31:
            raise PersonalAPIError('Consulte até 31 dias por vez.', phase='date-range')
        if self.access_token is None:
            self.authenticate()
        query = urllib.parse.urlencode({'startDate': first_date, 'endDate': last_date})
        result = self.request(path + '?' + query, 'Bearer ' + self.access_token)
        if not isinstance(result, list) or any(not isinstance(row, dict) for row in result):
            raise PersonalAPIError('Resposta diária Garmin não reconhecida.')
        return result
