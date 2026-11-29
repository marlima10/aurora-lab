import contextlib
import io
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import deploy


class DockerSimulation(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        (self.root / 'VERSION').write_text('5.5.0\n', encoding='utf-8')
        self.calls = []
        self.failure = None
        runner = patch.object(deploy, 'run', side_effect=self.run_command)
        self.addCleanup(runner.stop)
        runner.start()
        backup = patch.object(deploy, 'prepare_backup', side_effect=self.backup)
        self.addCleanup(backup.stop)
        backup.start()
        for stream in (contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO())):
            self.enterContext(stream)

    def backup(self, root):
        self.calls.append(('verified-backup',))
        return 'auroralab-data-20261129-001536.tar.gz'

    def run_command(self, *command, capture=False):
        self.calls.append(command)
        if command[:2] == ('git', 'status'):
            return ' M local' if self.failure == 'dirty' else ''
        if command[:3] == ('docker', 'compose', 'config'):
            return json.dumps({'services': {'backup': {}, 'auth': {'build': '.', 'image': 'aurora-auth:stable'}}})
        if command[:3] == ('docker', 'compose', 'ps'):
            return 'auth-container'
        if command[:3] == ('docker', 'inspect', 'auth-container'):
            return json.dumps([{'Config': {'Healthcheck': {'Test': ['CMD', 'check']}}, 'Image': 'sha256:previous',
                                'State': {'Health': {'Status': 'healthy'}}}])
        if command[:3] == ('docker', 'compose', 'build') and self.failure == 'build':
            raise subprocess.CalledProcessError(1, command)
        if command[:3] == ('docker', 'inspect', '--format'):
            return 'unhealthy' if self.failure == 'health' else 'healthy'
        return ''

    def deploy(self, dry_run=False):
        deploy.deploy(self.root, ('auth',), '5.5.0', dry_run)

    def recreations(self):
        return [command for command in self.calls if command[:3] == ('docker', 'compose', 'up')]

    def test_verified_backup_precedes_build_and_only_selected_service_is_recreated(self):
        self.deploy()
        self.assertLess(self.calls.index(('verified-backup',)),
                        self.calls.index(('docker', 'compose', 'build', 'auth')))
        [command] = self.recreations()
        self.assertIn('--no-deps', command)
        self.assertEqual(command[-1], 'auth')

    def test_failed_health_restores_pinned_image_before_recreating(self):
        self.failure = 'health'
        with self.assertRaisesRegex(RuntimeError, 'unhealthy'):
            self.deploy()
        self.assertEqual(len(self.recreations()), 2)
        self.assertEqual(self.calls[-2][-1], 'aurora-auth:stable')
        self.assertTrue(self.calls[-2][-2].startswith('aurora-deploy-rollback:'))

    def test_failed_build_restores_tags_without_recreating(self):
        self.failure = 'build'
        with self.assertRaises(subprocess.CalledProcessError):
            self.deploy()
        self.assertEqual(self.recreations(), [])
        self.assertEqual(self.calls[-1][-1], 'aurora-auth:stable')

    def test_dry_run_and_dirty_checkout_perform_no_mutations(self):
        self.deploy(dry_run=True)
        self.failure = 'dirty'
        with self.assertRaisesRegex(RuntimeError, 'alterações locais'):
            self.deploy()
        self.assertNotIn(('verified-backup',), self.calls)
        self.assertFalse(self.recreations())


if __name__ == '__main__':
    unittest.main()
