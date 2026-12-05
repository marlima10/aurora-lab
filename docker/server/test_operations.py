from contextlib import closing
import hashlib, importlib.util, io, json, pathlib, sqlite3, tarfile, tempfile, unittest
from alerts import AlertStore
from restore_check import BACKUP_MANIFEST, check_archive
class OperationsTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=pathlib.Path(self.tmp.name)
    def tearDown(self): self.tmp.cleanup()
    def test_alert_confirmation_no_flood_recovery_and_persistence(self):
        a=AlertStore(self.root/'alerts.json');s={'opengym':'offline','disk':85};b={'status':'ok','time':'1970-01-01T00:00:00+00:00'}
        self.assertEqual(a.update(s,b,0)['active'],[]);self.assertEqual(len(a.update(s,b,30)['active']),2)
        self.assertEqual(len(a.update(s|{'disk':86},b,60)['events']),2)
        self.assertEqual(len(AlertStore(self.root/'alerts.json').view(61)['active']),2)
        self.assertEqual(a.update({'opengym':'online','disk':70},b,62)['active'],[]);self.assertEqual(len(a.view(62)['events']),4)
    def test_transient_failure_is_not_alerted_and_stale_backup_is(self):
        a=AlertStore(self.root/'a.json');a.update({'opengym':'offline'},{},0);a.update({'opengym':'online'},{},20);self.assertEqual(a.view(20)['events'],[])
        a.update({}, {},300);self.assertEqual(len(a.update({}, {},330)['active']),1)
    def archive(self, extra=None, fitness_manifest=None, include_fitness=True):
        db=self.root/'source.sqlite3'
        with closing(sqlite3.connect(db)) as c:c.execute('create table if not exists fixture (id integer)');c.commit()
        archive=self.root/'backup.tar.gz'
        with tarfile.open(archive,'w:gz') as t:
            if include_fitness:
                t.add(db, arcname='sqlite-snapshots/fitness/fitness.sqlite3')
            else:
                t.add(db, arcname='sqlite-snapshots/auth/fixture.sqlite3')
            if fitness_manifest is not None:
                manifest = json.dumps({'fitness_enabled': fitness_manifest}).encode()
                item = tarfile.TarInfo(BACKUP_MANIFEST)
                item.size = len(manifest)
                t.addfile(item, io.BytesIO(manifest))
            value=b'{"workouts": [{"id": "fixture"}]}'
            item=tarfile.TarInfo('opengym/data/fixture.json');item.size=len(value);t.addfile(item,io.BytesIO(value))
            if extra:
                item=tarfile.TarInfo(extra);item.size=1;t.addfile(item,io.BytesIO(b'x'))
        return archive,hashlib.sha256(archive.read_bytes()).hexdigest()
    def test_restore_checks_bytes_sqlite_json_maps_snapshots_and_cleans_temporary(self):
        p,h=self.archive();seen=[]
        def probe(root):
            self.assertTrue((root/'fitness/fitness.sqlite3').exists());self.assertEqual(json.loads((root/'opengym/data/fixture.json').read_text())['workouts'][0]['id'],'fixture');seen.append(root);return {'health':True}
        result=check_archive(p,h,probe);self.assertEqual(result['sqlite_verified'],1);self.assertEqual(result['opengym_json_verified'],1);self.assertTrue(result['application_probe']['health']);self.assertFalse(seen[0].exists())
    def test_restore_requires_explicit_manifest_to_accept_backup_without_fitness(self):
        archive, digest = self.archive(fitness_manifest=False, include_fitness=False)
        self.assertEqual(check_archive(archive, digest)['sqlite_verified'], 1)
        for expected in (None, True, 'false'):
            with self.subTest(expected=expected):
                archive, digest = self.archive(fitness_manifest=expected, include_fitness=False)
                with self.assertRaises(ValueError):
                    check_archive(archive, digest)

    def test_restore_refuses_bad_hash_and_traversal(self):
        p,h=self.archive();self.assertRaises(ValueError,check_archive,p,'0'*64)
        p,h=self.archive('../escape');self.assertRaises(ValueError,check_archive,p,h);self.assertFalse((self.root/'escape').exists())
    def test_restore_refuses_links_duplicate_and_invalid_json(self):
        for name,kind in [('link','link'),('opengym/data/fixture.json','duplicate'),('bad.json','json')]:
            p,h=self.archive()
            with tarfile.open(p,'r:gz') as t:members=[(m,t.extractfile(m).read()) for m in t if m.isfile()]
            with tarfile.open(p,'w:gz') as t:
                for m,value in members:t.addfile(m,io.BytesIO(value))
                m=tarfile.TarInfo(name)
                if kind=='link':m.type=tarfile.SYMTYPE;m.linkname='/etc/passwd';t.addfile(m)
                else:m.size=1;t.addfile(m,io.BytesIO(b'x'))
            h=hashlib.sha256(p.read_bytes()).hexdigest();self.assertRaises((ValueError,json.JSONDecodeError),check_archive,p,h)
    def test_restore_requires_database_for_each_declared_new_app(self):
        p,h=self.archive()
        with tarfile.open(p,'r:gz') as t: rows=[(m,t.extractfile(m).read()) for m in t if m.isfile()]
        with tarfile.open(p,'w:gz') as t:
            for m,value in rows:t.addfile(m,io.BytesIO(value))
            for app in ('manyfold','mealie','actual','auth'):
                value=b'services: {}';m=tarfile.TarInfo('config/compose.'+app+'.yaml');m.size=len(value);t.addfile(m,io.BytesIO(value))
                m=tarfile.TarInfo('sqlite-snapshots/'+app+'/fixture.sqlite3');value=(self.root/'source.sqlite3').read_bytes();m.size=len(value);t.addfile(m,io.BytesIO(value))
        h=hashlib.sha256(p.read_bytes()).hexdigest();result=check_archive(p,h);self.assertEqual(set(result['apps_verified']),{'manyfold','mealie','actual','auth'})
        with tarfile.open(p,'r:gz') as t:rows=[(m,t.extractfile(m).read()) for m in t if m.isfile() and not m.name.startswith('sqlite-snapshots/auth/')]
        with tarfile.open(p,'w:gz') as t:
            for m,value in rows:t.addfile(m,io.BytesIO(value))
        h=hashlib.sha256(p.read_bytes()).hexdigest();self.assertRaises(ValueError,check_archive,p,h)

    def jsonl_archive(self, name, value):
        p,_=self.archive()
        with tarfile.open(p,'r:gz') as t:rows=[(m,t.extractfile(m).read()) for m in t if m.isfile()]
        with tarfile.open(p,'w:gz') as t:
            for m,data in rows:t.addfile(m,io.BytesIO(data))
            m=tarfile.TarInfo(name);m.size=len(value);t.addfile(m,io.BytesIO(value))
        return p,hashlib.sha256(p.read_bytes()).hexdigest()

    def test_restore_checks_opencloud_snapshot_layout(self):
        with self.subTest('valid snapshot'):
            inner = io.BytesIO()
            with tarfile.open(fileobj=inner, mode='w:gz') as archive:
                for name in ('config/opencloud.yaml', 'data/example.txt'):
                    entry = tarfile.TarInfo(name)
                    entry.size = 1
                    archive.addfile(entry, io.BytesIO(b'x'))
            path, digest = self.jsonl_archive('opencloud-snapshot/opencloud.tar.gz', inner.getvalue())
            self.assertTrue(check_archive(path, digest)['apps_verified']['opencloud']['snapshot_verified'])
        with self.subTest('missing snapshot'):
            path, digest = self.jsonl_archive('opencloud-snapshot/other.txt', b'x')
            with self.assertRaisesRegex(ValueError, 'Snapshot do OpenCloud ausente'):
                check_archive(path, digest)
    def test_restore_validates_native_claude_jsonl_without_skipping_lines(self):
        name='javis-claude-auth/telemetry/1p_failed_events.abc-123.def-456.json'
        p,h=self.jsonl_archive(name,b'{"event":"fixture-one"}\n{"event":"fixture-two"}\n')
        result=check_archive(p,h);self.assertEqual(result['jsonl_verified'],1);self.assertEqual(result['sqlite_verified'],1)
        for data in (b'{"event":"ok"}\ninvalid',b'{}\n42',b''):
            p,h=self.jsonl_archive(name,data);self.assertRaises(ValueError,check_archive,p,h)
    def test_restore_still_rejects_jsonl_in_config_or_unknown_log_paths(self):
        for name in ('javis-app/state/settings.json','opengym/data/other.json','javis-claude-auth/telemetry/unknown.json'):
            p,h=self.jsonl_archive(name,b'{"event":1}\n{"event":2}\n');self.assertRaises(json.JSONDecodeError,check_archive,p,h)

if __name__=='__main__':unittest.main()
