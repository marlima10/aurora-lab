"""Read-only synchronization and playback of the Insights soundtrack."""
import base64
from collections import Counter
import datetime as dt
import hashlib
import json
from pathlib import Path
import re
import tempfile
import threading
import time
from unicodedata import combining, normalize
from urllib.parse import quote, unquote, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from xml.etree import ElementTree as ET

from agenda import ZONE


MIME = {'.mp3': 'audio/mpeg', '.m4a': 'audio/mp4', '.aac': 'audio/aac',
        '.ogg': 'audio/ogg', '.opus': 'audio/ogg'}
MONTHS = 'janeiro fevereiro marco abril maio junho julho agosto setembro outubro novembro dezembro'.split()
MAX_TRACK = 30_000_000
MAX_TOTAL = 300_000_000
BLOCK = 65536
INTERVAL = 6 * 3600
DAV = {'d': 'DAV:', 'oc': 'http://owncloud.org/ns'}
PROPERTIES = b'<d:propfind xmlns:d="DAV:" xmlns:oc="http://owncloud.org/ns"><d:prop><d:resourcetype/><d:getcontentlength/><oc:checksums/></d:prop></d:propfind>'


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def track_key(stem, library_year=None):
    name = ''.join(c for c in normalize('NFKD', stem.casefold()) if not combining(c))
    name = name.strip()
    if re.fullmatch(r'[1-9][0-9]{3}', name):
        return name
    match = re.search(r'(?:^|[^a-z0-9])(ano|' + '|'.join(MONTHS) +
                      r')[\s_.-]+([1-9][0-9]{3})[)\] ]*$', name)
    if match:
        prefix, year = match.groups()
        return f'{year}-{MONTHS.index(prefix)+1:02d}' if prefix in MONTHS else year
    numbered = re.fullmatch(r'(0?[1-9]|1[0-2])[\s_.-]+(' + '|'.join(MONTHS) + r')', name)
    if numbered and library_year:
        number, month = numbered.groups()
        index = MONTHS.index(month) + 1
        if int(number) == index:
            return f'{library_year}-{index:02d}'
    return None


def soundtrack_year(stems):
    years = {key for stem in stems if (key := track_key(stem)) and len(key) == 4}
    return years.pop() if len(years) == 1 else None


def period_key(period, year, today=None, month=None):
    if month is not None:
        if period != 'mes' or not re.fullmatch(r'[1-9][0-9]{3}', year) or not re.fullmatch(r'0[1-9]|1[0-2]', month):
            raise ValueError('Mês inválido')
        return f'{year}-{month}'
    today = today or dt.datetime.now(ZONE).date()
    if period == 'ano' and re.fullmatch(r'[1-9][0-9]{3}', year):
        return year
    if period == 'semana':
        today -= dt.timedelta(days=today.weekday())
    elif period != 'mes':
        raise ValueError('Período inválido')
    return today.isoformat()[:7]


def byte_range(header, size):
    if not header:
        return 0, size - 1
    match = re.fullmatch(r'bytes=([0-9]{0,12})-([0-9]{0,12})', header)
    if not match or not any(match.groups()):
        raise ValueError('Faixa de bytes inválida')
    start, end = match.groups()
    if not start:
        if not int(end):
            raise ValueError('Faixa de bytes vazia')
        return max(0, size-int(end)), size-1
    first, last = int(start), min(int(end), size-1) if end else size-1
    if first > last:
        raise ValueError('Faixa de bytes fora do arquivo')
    return first, last


class Soundtracks:
    def __init__(self, directory, secret):
        self.directory = Path(directory)
        self.secret = Path(secret)
        self.opener = build_opener(NoRedirect())
        self.event = threading.Event()
        self.lock = threading.Lock()
        self.status = {'state': 'waiting', 'warnings': {}}

    def start(self):
        threading.Thread(target=self.loop, name='insights-soundtracks', daemon=True).start()

    def request_refresh(self):
        with self.lock:
            self.status = self.status | {'state': 'syncing'}
        self.event.set()

    def loop(self):
        while True:
            self.event.clear()
            self.sync()
            self.event.wait(INTERVAL)

    def sync(self):
        try:
            config = json.loads(self.secret.read_text(encoding='utf-8'))
            if not isinstance(config, dict) or not isinstance(config.get('space_url'), str):
                raise ValueError('Configuração inválida')
            base = config['space_url'].rstrip('/')
            url = urlsplit(base)
            if (url.scheme != 'https' or not url.hostname or url.username or url.password
                    or url.query or url.fragment or not re.fullmatch(
                        r'/remote\.php/dav/spaces/[A-Za-z0-9!%$._-]+', url.path)
                    or not isinstance(config['username'], str) or ':' in config['username']
                    or not isinstance(config['token'], str) or not config['token']):
                raise ValueError('Configuração inválida')
            auth = base64.b64encode((config['username'] + ':' + config['token']).encode()).decode()
            folder = base + '/Aurora/Insights/Trilhas/'
            warnings = self.update(folder, {'Authorization': 'Basic '+auth, 'Accept-Encoding': 'identity'})
            status = {'state': 'ok', 'warnings': dict(warnings), 'updated': int(time.time())}
        except FileNotFoundError:
            status = {'state': 'unconfigured', 'warnings': {}}
        except (OSError, ValueError, TypeError, KeyError, ET.ParseError):
            status = {'state': 'unavailable', 'warnings': {}}
        with self.lock:
            self.status = status

    def local_tracks(self):
        return {file.stem: file for file in self.directory.iterdir()
                if file.is_file() and file.suffix in MIME and re.fullmatch(r'[1-9][0-9]{3}(?:-(?:0[1-9]|1[0-2]))?', file.stem)}

    def update(self, folder, auth):
        request = Request(folder, method='PROPFIND', data=PROPERTIES,
                          headers=auth | {'Depth': '1', 'Content-Type': 'application/xml'})
        with self.opener.open(request, timeout=10) as response:
            xml = response.read(1_000_001)
        if len(xml) > 1_000_000 or b'\x00' in xml or b'<!DOCTYPE' in xml.upper():
            raise ValueError('Listagem inválida')
        tree = ET.fromstring(xml)
        if tree.tag != '{DAV:}multistatus':
            raise ValueError('Listagem inválida')
        warnings, candidates, seen = Counter(), {}, set()
        parent = unquote(urlsplit(folder).path)
        supported = []
        for response in tree.findall('d:response', DAV):
            href = unquote(urlsplit(response.findtext('d:href', '', DAV)).path)
            if not href.startswith(parent):
                continue
            name = href.removeprefix(parent)
            if not name or '/' in name or '\\' in name or name in ('.', '..') or '\x00' in name:
                continue
            for propstat in response.findall('d:propstat', DAV):
                if ' 200 ' in propstat.findtext('d:status', '', DAV):
                    prop = propstat.find('d:prop', DAV)
                    break
            else:
                continue
            if prop is None or prop.find('d:resourcetype/d:collection', DAV) is not None:
                continue
            file = Path(name)
            extension = file.suffix.lower()
            if extension not in MIME:
                warnings['unsupported'] += 1
                continue
            supported.append((file, extension, prop))
        year = soundtrack_year(file.stem for file, _, _ in supported)
        for file, extension, prop in supported:
            key = track_key(file.stem, year)
            if not key:
                warnings['unsupported'] += 1
                continue
            if key in seen:
                warnings['duplicate'] += 1
                candidates.pop(key, None)
                continue
            seen.add(key)
            length = prop.findtext('d:getcontentlength', '', DAV)
            if not re.fullmatch(r'[0-9]{1,12}', length) or not 0 < int(length) <= MAX_TRACK:
                warnings['size'] += 1
                continue
            checksum = ' '.join(prop.find('oc:checksums', DAV).itertext()) if prop.find('oc:checksums', DAV) is not None else ''
            digest = re.search(r'\bSHA-?256:([a-f0-9]{64})\b', checksum, re.I)
            candidates[key] = (file.name, extension, int(length), digest[1].lower() if digest else None)
        self.directory.mkdir(mode=0o700, parents=True, exist_ok=True)
        with self.lock:
            existing = self.local_tracks()
            total = sum(file.stat().st_size for file in existing.values())
        for key, (name, extension, size, digest) in sorted(candidates.items()):
            previous = existing.get(key)
            old_size = previous.stat().st_size if previous else 0
            if total - old_size + size > MAX_TOTAL:
                warnings['size'] += 1
                continue
            if previous and previous.suffix == extension and digest and self.digest(previous) == digest:
                continue
            self.copy(folder + quote(name, safe=''), auth, size, digest, self.directory / (key+extension), previous)
            total += size - old_size
        # Treat a completed listing as authoritative. Failed updates leave cached tracks in place.
        with self.lock:
            for key, file in existing.items():
                if key not in seen:
                    file.unlink(missing_ok=True)
        return warnings

    @staticmethod
    def digest(path):
        with path.open('rb') as stream:
            return hashlib.file_digest(stream, 'sha256').hexdigest()

    def copy(self, url, auth, size, expected, target, previous):
        with tempfile.NamedTemporaryFile(dir=self.directory, prefix='.partial-', delete=False) as stream:
            partial = Path(stream.name)
            try:
                checksum, count = hashlib.sha256(), 0
                with self.opener.open(Request(url, headers=auth, method='GET'), timeout=12) as response:
                    while block := response.read(BLOCK):
                        count += len(block)
                        if count > size:
                            raise ValueError('Tamanho divergente')
                        checksum.update(block)
                        stream.write(block)
                stream.close()
                actual = checksum.hexdigest()
                if count != size or (expected and expected != actual) or self.digest(partial) != actual:
                    raise ValueError('Integridade divergente')
                with self.lock:
                    partial.replace(target)
                    if previous and previous != target:
                        previous.unlink(missing_ok=True)
            finally:
                stream.close()
                partial.unlink(missing_ok=True)

    def open_track(self, key):
        with self.lock:
            try:
                file = self.local_tracks().get(key)
                return (file.open('rb'), MIME[file.suffix]) if file else None
            except FileNotFoundError:
                return None
