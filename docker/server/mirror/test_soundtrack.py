import datetime as dt
import hashlib
import io
import json
from pathlib import Path
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from unittest.mock import Mock

from api import handler
from soundtrack import Soundtracks, period_key, soundtrack_year, track_key


# MPEG-1 Layer III frame headers with silent frame payloads.
AUDIO = (bytes.fromhex('fffb9064') + bytes(413)) * 3
TOKEN = 'fixture-app-token'
MONTHS = ('Janeiro Fevereiro Março Abril Maio Junho Julho Agosto Setembro Outubro Novembro Dezembro').split()


def dav_entry(name, size, sha=''):
    from urllib.parse import quote
    return f'''<d:response><d:href>/remote.php/dav/spaces/test/Aurora/Insights/Trilhas/{quote(name)}</d:href>
    <d:propstat><d:status>HTTP/1.1 200 OK</d:status><d:prop><d:getcontentlength>{size}</d:getcontentlength>
    <oc:checksums><oc:checksum>{sha}</oc:checksum></oc:checksums></d:prop></d:propstat></d:response>'''


class SoundtrackTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        secret = root / 'config'
        secret.write_text(json.dumps({'space_url':'https://fixture.invalid/remote.php/dav/spaces/test',
                                      'username':'reader','token':TOKEN}))
        self.tracks = Soundtracks(root/'tracks',secret)

    def test_months_year_and_week_that_crosses_month(self):
        for month, name in enumerate(MONTHS,1):
            self.assertEqual(track_key(name.upper()+' 2026'),f'2026-{month:02d}')
        self.assertEqual(track_key('Marco 2026'),'2026-03')
        self.assertEqual(track_key('Ano 2026'),'2026')
        self.assertEqual(track_key('2026'),'2026')
        self.assertEqual(track_key('Minha faixa - Março 2026'),'2026-03')
        self.assertEqual(track_key('04_Minha faixa (ABRIL-2026)'),'2026-04')
        self.assertEqual(track_key('Retrospectiva - Ano 2026'),'2026')
        self.assertIsNone(track_key('Março 2026 - versão longa'))
        self.assertIsNone(track_key('Mix 2026'))
        self.assertEqual(period_key('semana','2026',dt.date(2026,12,1)),'2026-11')
        self.assertEqual(period_key('mes','2026',dt.date(2026,12,1)),'2026-12')

    def test_explicit_month_selects_historical_track(self):
        self.assertEqual(period_key('mes', '2025', month='11'), '2025-11')
        self.assertEqual(period_key('ano', '2025'), '2025')
        for period, month in (('ano', '11'), ('mes', '13'), ('semana', '11'), ('mes', '')):
            with self.assertRaises(ValueError):
                period_key(period, '2025', month=month)

    def test_numbered_tracks_require_a_unique_library_year_and_matching_month(self):
        stems = [f'{number}_{name}' for number, name in enumerate(MONTHS, 1)]
        year = soundtrack_year(stems + ['Ano_2026'])
        self.assertEqual(year, '2026')
        self.assertEqual([track_key(stem, year) for stem in stems],
                         [f'2026-{number:02d}' for number in range(1, 13)])
        self.assertIsNone(track_key('4_Marco', year))
        self.assertIsNone(track_key('3_Marco'))
        self.assertIsNone(soundtrack_year(stems + ['Ano_2026', 'Ano_2027']))
        self.assertEqual(track_key('03_Marco', year),'2026-03')

    def test_sync_limits_duplicate_unsafe_names_and_preserves_audio_when_unavailable(self):
        checksum = hashlib.sha256(AUDIO).hexdigest()
        entries = (dav_entry('Março 2026.mp3',len(AUDIO),'SHA256:'+checksum)
                   +dav_entry('Janeiro 2026.wav',50)+dav_entry('Fevereiro 2026.mp3',30_000_001)
                   +dav_entry('Abril 2026.m4a',100)+dav_entry('ABRIL 2026.ogg',100)
                   +dav_entry('../Maio 2026.mp3',100))
        xml = f'<d:multistatus xmlns:d="DAV:" xmlns:oc="http://owncloud.org/ns">{entries}</d:multistatus>'
        self.tracks.opener = Mock()
        self.tracks.opener.open.side_effect = [io.BytesIO(xml.encode()),io.BytesIO(AUDIO)]
        self.tracks.sync()
        self.assertEqual(self.tracks.status['warnings'],{'unsupported':1,'size':1,'duplicate':1})
        requests = [call.args[0] for call in self.tracks.opener.open.call_args_list]
        self.assertEqual([request.get_method() for request in requests],['PROPFIND','GET'])
        self.assertTrue(requests[-1].full_url.endswith('/Mar%C3%A7o%202026.mp3'))
        self.assertNotIn(TOKEN,json.dumps(self.tracks.status))
        file = self.tracks.directory/'2026-03.mp3'
        self.assertEqual(file.read_bytes(),AUDIO)
        self.tracks.opener.open.side_effect = OSError(TOKEN)
        self.tracks.sync()
        self.assertEqual(self.tracks.status,{'state':'unavailable','warnings':{}})
        self.assertEqual(file.read_bytes(),AUDIO)
        self.assertIsNone(self.tracks.open_track('2026-01'))

    def test_range_and_status_include_no_source_metadata(self):
        from http.server import ThreadingHTTPServer
        self.tracks.directory.mkdir()
        (self.tracks.directory/'2026.mp3').write_bytes(AUDIO)
        credential = 'fixture-internal'
        server = ThreadingHTTPServer(('127.0.0.1',0), handler(None,{'token':credential},self.tracks))
        thread = threading.Thread(target=server.serve_forever,daemon=True)
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        base = f'http://127.0.0.1:{server.server_port}/insights/trilha'
        def get(url, **extra):
            return urllib.request.urlopen(urllib.request.Request(url,
                headers={'Authorization':'Bearer '+credential,**extra}))
        with get(base+'?periodo=ano&year=2026', Range='bytes=3-7') as response:
            self.assertEqual(response.status,206)
            self.assertEqual(response.headers['Content-Range'],f'bytes 3-7/{len(AUDIO)}')
            self.assertEqual(response.headers['Content-Type'],'audio/mpeg')
            self.assertEqual(response.read(),AUDIO[3:8])
        with self.assertRaises(urllib.error.HTTPError) as invalid:
            get(base+'?periodo=ano&year=2026', Range='bytes=99999-')
        self.assertEqual(invalid.exception.code,416)
        with self.assertRaises(urllib.error.HTTPError) as missing:
            get(base+'?periodo=ano&year=2025')
        self.assertEqual(missing.exception.code,404)
        with get(base+'s-status?periodo=ano&year=2026') as response:
            body = response.read().decode()
            self.assertTrue(json.loads(body)['available'])
            self.assertNotIn(TOKEN,body)
            self.assertNotIn('2026.mp3',body)
