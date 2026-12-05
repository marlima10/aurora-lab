"""Regression checks for non-interactive server preparation."""
import os
from pathlib import Path
import shutil
import stat
import subprocess
import tempfile
import unittest


@unittest.skipUnless(os.name == 'posix' and hasattr(os, 'geteuid') and os.geteuid() == 0,
                     'Execute em Linux como root, em ambiente isolado.')
class PrepareTests(unittest.TestCase):
    def setUp(self):
        folder = self.enterContext(tempfile.TemporaryDirectory(prefix='aurora-prepare-test-'))
        self.root = Path(folder)
        script = self.root / 'docker/server/prepare.sh'
        script.parent.mkdir(parents=True)
        shutil.copyfile(Path(__file__).with_name('prepare.sh'), script)
        self.command = ['sh', str(script)]
        self.env = self.root / '.env'
        (self.root / '.env.example').write_text('SERVER_IP=192.0.2.1\n')

    def prepare(self):
        return subprocess.run(self.command, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=10)

    def test_empty_bind_directory_replaced_by_env_file(self):
        self.env.mkdir()
        prepared = self.prepare()
        self.assertEqual(prepared.returncode, 0, prepared.stderr)
        self.assertEqual(self.env.read_text(), 'SERVER_IP=192.0.2.1\n')
        self.assertEqual(stat.S_IMODE(self.env.stat().st_mode), 0o600)

    def test_nonempty_bind_directory_preserved(self):
        self.env.mkdir()
        original = self.env / 'keep.txt'
        original.write_text('preserve')
        self.assertNotEqual(self.prepare().returncode, 0)
        self.assertEqual(original.read_text(), 'preserve')

    def test_preserves_existing_env_and_archives(self):
        self.env.write_text('SERVER_IP=192.0.2.77\n')
        samba = self.root / 'data/samba/private/passdb.tdb'
        samba.parent.mkdir(parents=True)
        samba.write_bytes(b'existing-database')
        for _ in range(2):
            self.assertEqual(self.prepare().returncode, 0)
        self.assertEqual(self.env.read_text(), 'SERVER_IP=192.0.2.77\n')
        self.assertEqual(samba.read_bytes(), b'existing-database')

    def test_prepares_without_legacy_credentials(self):
        prepared = self.prepare()
        self.assertEqual(prepared.returncode, 0, prepared.stderr)
        self.assertTrue((self.root / 'data/opencloud-snapshot').is_dir())
        self.assertFalse((self.root / 'secrets/samba-users.txt').exists())

    def test_symlink_rejected_without_modifying_target(self):
        original = self.root / 'original.txt'
        original.write_text('original')
        self.env.symlink_to(original)
        self.assertNotEqual(self.prepare().returncode, 0)
        self.assertEqual(original.read_text(), 'original')

    def test_special_file_rejected(self):
        os.mkfifo(self.env)
        self.assertNotEqual(self.prepare().returncode, 0)
        self.assertTrue(stat.S_ISFIFO(self.env.stat().st_mode))


if __name__ == '__main__':
    unittest.main()
