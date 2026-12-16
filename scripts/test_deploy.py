import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import deploy


class RetagSimulation(unittest.TestCase):
    def test_power_waits_for_first_sample(self):
        from contextlib import nullcontext
        from urllib.error import HTTPError

        details = [{'Image': 'fixture', 'State': {}, 'Config': {}}]
        unavailable = HTTPError('http://127.0.0.1:9110/api/power', 503, 'waiting', None, None)
        with (patch.object(deploy, 'run', side_effect=['container', json.dumps(details)]),
              patch.object(deploy, 'urlopen', side_effect=[unavailable, nullcontext()]) as probe,
              patch.object(deploy.time, 'sleep') as sleep):
            result = deploy.retag_container('power', 'fixture')
        self.assertEqual(result, details[0])
        self.assertEqual(probe.call_count, 2)
        sleep.assert_called_once_with(2)

    def run_retag(self, topology_change=False, fail_recreate=False):
        image = 'sha256:' + '1' * 64
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            overlay = Path('compose.auth.yaml')
            (root / overlay).write_bytes(b'previous layout')
            (root / 'VERSION').write_bytes(b'6.1.0\n')
            files = {overlay: b'candidate layout', Path('VERSION'): b'6.1.1\n'}
            previous = 'auroralab-auth:6.0-ha-sso'
            target = 'auroralab-auth:6.1.0'

            def container(name, expected):
                self.assertEqual((name, expected), ('auth', image))
                configured = target if (root / overlay).read_bytes() == files[overlay] else previous
                return {'Config': {'Image': configured, 'Labels': {
                    'com.docker.compose.project': 'auroralab',
                    'com.docker.compose.project.config_files': str(root / 'compose.stale.yaml')}}}

            def docker(*args, capture=False):
                if 'config' in args:
                    if '--environment' in args:
                        return 'COMPOSE_FILE=compose.auth.yaml'
                    candidate = '-f' in args and Path(args[args.index('-f')+1]).read_bytes() == files[overlay]
                    return json.dumps({'services': {'auth': {'image': target if candidate else previous,
                        'network_mode': 'host' if candidate and topology_change else 'bridge'}}})
                if args[:3] == ('docker', 'image', 'inspect'):
                    return image
                return ''

            def recreate(name):
                if fail_recreate and (root / overlay).read_bytes() == files[overlay]:
                    raise RuntimeError('fixture erro no healthcheck')

            temporary = tempfile.mkdtemp

            def backup_directory(*args, **kwargs):
                if kwargs.get('dir') == '/var/backups':
                    kwargs['dir'] = root
                return temporary(*args, **kwargs)

            with (patch.object(deploy, 'package_files', return_value=files),
                  patch.object(deploy, 'run', side_effect=docker) as run,
                  patch.object(deploy, 'retag_container', side_effect=container),
                  patch.object(deploy, 'deployment_health'),
                  patch.object(deploy, 'prepare_backup', return_value='fixture') as backup,
                  patch.object(deploy.tempfile, 'mkdtemp', side_effect=backup_directory),
                  patch.object(deploy, 'recreate_services', side_effect=recreate) as recreate_mock):
                if topology_change:
                    with self.assertRaisesRegex(RuntimeError, 'só pode alterar'):
                        deploy.deploy_retag(root, 'auth', '6.1.1', True, root, 'sha', image)
                    backup.assert_not_called()
                    recreate_mock.assert_not_called()
                else:
                    deploy.deploy_retag(root, 'auth', '6.1.1', True, root, 'sha', image)
                    backup.assert_not_called()
                    if fail_recreate:
                        with self.assertRaisesRegex(RuntimeError, 'fixture erro'):
                            deploy.deploy_retag(root, 'auth', '6.1.1', False, root, 'sha', image)
                        self.assertEqual((root / overlay).read_bytes(), b'previous layout')
                        self.assertEqual((root / 'VERSION').read_bytes(), b'6.1.0\n')
                        self.assertEqual(recreate_mock.call_count, 2)
                    else:
                        deploy.deploy_retag(root, 'auth', '6.1.1', False, root, 'sha', image)
                        self.assertEqual((root / 'VERSION').read_bytes(), files[Path('VERSION')])
                        recreate_mock.assert_called_once_with('auth')
                    backup.assert_called_once_with(root)
                    run.assert_any_call('docker', 'image', 'tag', image, target)

    def test_preserves_image_id_and_recreates_one_service(self):
        self.run_retag()

    def test_rejects_topology_change(self):
        self.run_retag(topology_change=True)

    def test_recovers_old_compose_and_version_on_failure(self):
        self.run_retag(fail_recreate=True)


class MonitorMigration(unittest.TestCase):
    def test_legacy_monitor_requires_a_live_probe_and_explicit_package_path(self):
        services = {'backup': {}, 'monitor': {'build': {'context': './monitor'}}}
        details = [{'Config': {'Image': 'auroralab-monitor'}, 'State': {},
                    'Image': 'sha256:previous'}]
        with patch.object(deploy, 'run', side_effect=['running-monitor', json.dumps(details), None]) as run:
            images = deploy.running_images(services, ('monitor',), allow_legacy_monitor=True)
        self.assertEqual(images, {'auroralab-monitor': 'sha256:previous'})
        self.assertEqual(run.call_args.args[:5], ('docker', 'exec', 'running-monitor', 'python', '-I'))
        with self.assertRaisesRegex(RuntimeError, 'tag de imagem'):
            deploy.running_images(services, ('monitor',))

    def test_versioned_monitor_cannot_skip_its_healthcheck_after_recreate(self):
        services = {'backup': {}, 'monitor': {'build': {'context': './monitor'},
                                              'image': 'auroralab-monitor:6.1.0'}}
        details = [{'Config': {'Image': 'auroralab-monitor:6.1.0'}, 'State': {},
                    'Image': 'sha256:candidate'}]
        with patch.object(deploy, 'run', side_effect=['running-monitor', json.dumps(details)]):
            with self.assertRaisesRegex(RuntimeError, 'healthcheck'):
                deploy.running_images(services, ('monitor',))


class OpenGymWebMigration(unittest.TestCase):
    def test_only_the_migration_can_probe_a_container_without_healthcheck(self):
        services = {'backup': {}, 'opengym-web': {'build': './opengym', 'image': 'auroralab-opengym-web:6.1.0'}}
        details = [{'Config': {}, 'State': {}, 'Image': 'sha256:previous'}]
        responses = ['old-web', json.dumps(details)]
        with patch.object(deploy, 'run', side_effect=[*responses, None, None]) as probe:
            images = deploy.running_images(services, ('opengym-web',), allow_legacy_opengym_web=True)
        self.assertEqual(images, {'auroralab-opengym-web:6.1.0': 'sha256:previous'})
        probe.assert_any_call('docker', 'exec', 'old-web', 'nginx', '-t')
        probe.assert_any_call('docker', 'exec', 'old-web', 'wget', '-q', '-O', '/dev/null', 'http://127.0.0.1:80/')
        with patch.object(deploy, 'run', side_effect=responses):
            with self.assertRaisesRegex(RuntimeError, 'healthcheck'):
                deploy.running_images(services, ('opengym-web',))


class SeparateProjectSimulation(unittest.TestCase):
    def exercise_project(self, name, fail=False, change_network=False):
        previous_id = 'sha256:' + 'a' * 64
        candidate_id = 'sha256:' + 'b' * 64
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            data = root / 'data' / name
            data.mkdir(parents=True)
            fixture = data / 'fixture'
            fixture.write_text('original')
            package = root / 'package'
            package.mkdir()
            overlay = f'compose.{name}.yaml'
            (root / 'VERSION').write_text('6.1.0')
            (root / overlay).write_text('previous config')
            contents = {'VERSION': b'6.1.1\n', overlay: b'candidate config'}
            manifest = ''
            for filename, content in contents.items():
                (package / filename).write_bytes(content)
                manifest += f'{hashlib.sha256(content).hexdigest()}  {filename}\n'
            (package / 'SHA256SUMS').write_text(manifest)
            checksum = hashlib.sha256(manifest.encode()).hexdigest()
            calls = []
            active_image = previous_id

            def docker(*args, capture=False):
                nonlocal active_image
                calls.append(args)
                if args[0] in ('cp', 'diff'):
                    return subprocess.run(args, check=True)
                if 'config' in args:
                    candidate = args[args.index('-f') + 1] != str(root / overlay)
                    config = {'image': 'example/project:1@' + (candidate_id if candidate else previous_id),
                              'healthcheck': {'test': ['CMD', 'true']},
                              'volumes': [{'type': 'bind', 'source': str(data)}]}
                    if candidate and change_network:
                        config['network_mode'] = 'host'
                    return json.dumps({'name': f'auroralab-{name}', 'services': {name: config}})
                if 'ps' in args:
                    return 'fixture-container'
                if args[:2] == ('docker', 'inspect'):
                    return json.dumps([{'Image': active_image, 'State': {'Health': {'Status': 'healthy'}}}])
                if args[:3] == ('docker', 'image', 'inspect'):
                    return args[-1].rsplit('@', 1)[1]
                if 'up' in args:
                    if (root / overlay).read_text() == 'candidate config':
                        fixture.write_text('migrated')
                        active_image = candidate_id
                        if fail:
                            raise subprocess.CalledProcessError(1, args)
                    else:
                        active_image = previous_id

            with (patch.object(deploy, 'run', side_effect=docker),
                  patch.object(deploy, 'prepare_backup', return_value='fixture') as backup):
                if change_network:
                    with self.assertRaisesRegex(RuntimeError, 'altera configuração'):
                        deploy.deploy_separate_project(root, name, '6.1.1', True, package, checksum)
                    backup.assert_not_called()
                    self.assertFalse(any('up' in call for call in calls))
                    return
                deploy.deploy_separate_project(root, name, '6.1.1', True, package, checksum)
                backup.assert_not_called()
                self.assertFalse(any('pull' in call or 'stop' in call for call in calls))
                if fail:
                    with self.assertRaises(subprocess.CalledProcessError):
                        deploy.deploy_separate_project(root, name, '6.1.1', False, package, checksum)
                    self.assertEqual((root / 'VERSION').read_text(), '6.1.0')
                    self.assertEqual(fixture.read_text(), 'original')
                    self.assertEqual((root / overlay).read_text(), 'previous config')
                else:
                    deploy.deploy_separate_project(root, name, '6.1.1', False, package, checksum)
                    self.assertEqual((root / 'VERSION').read_text().strip(), '6.1.1')
                    self.assertEqual(fixture.read_text(), 'migrated')
                backup.assert_called_once_with(root)
                self.assertTrue(all(f'auroralab-{name}' in call for call in calls
                                    if call[:2] == deploy.COMPOSE and name in call))

    def test_opencloud_package_keeps_its_separate_project(self):
        self.exercise_project('opencloud')

    def test_home_assistant_restores_its_data_if_recreation_fails(self):
        self.exercise_project('homeassistant', fail=True)

    def test_package_rejects_a_topology_change_in_dry_run(self):
        self.exercise_project('opencloud', change_network=True)


class OverlaySimulation(unittest.TestCase):
    def test_bootstrap_keeps_version_and_data_on_failure(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            package = root / 'package'
            data = root / 'data/opencloud'
            package.mkdir()
            data.mkdir(parents=True)
            (data / 'fixture').write_text('preservado')
            contents = {'VERSION': b'5.9.1\n', 'compose.opencloud.yaml': b'services: {}\n'}
            (root / 'VERSION').write_bytes(contents['VERSION'])
            records = []
            for filename, content in contents.items():
                (package / filename).write_bytes(content)
                records.append(f'{hashlib.sha256(content).hexdigest()}  {filename}\n')
            manifest = ''.join(records).encode()
            (package / 'SHA256SUMS').write_bytes(manifest)
            candidate = {'services': {'opencloud': {
                'image': 'example/opencloud:1@sha256:' + 'a' * 64,
                'healthcheck': {'test': ['CMD', 'true']}, 'mem_limit': 512 * 2**20,
                'ports': [{'host_ip': '127.0.0.1'}],
                'volumes': [{'type': 'bind', 'source': str(data)}],
            }}}
            calls = []

            def docker(*args, capture=False):
                calls.append(args)
                if 'config' in args:
                    return json.dumps(candidate)
                if 'up' in args:
                    raise subprocess.CalledProcessError(1, args)

            with (patch.object(deploy, 'run', side_effect=docker),
                  patch.object(deploy, 'prepare_backup', return_value='fixture') as backup,
                  self.assertRaises(subprocess.CalledProcessError)):
                deploy.bootstrap_overlay(root, 'opencloud', '5.9.1', False, package,
                                         hashlib.sha256(manifest).hexdigest())
            backup.assert_called_once_with(root)
            self.assertIn('down', calls[-1])
            self.assertNotIn('-v', calls[-1])
            self.assertFalse((root / 'compose.opencloud.yaml').exists())
            self.assertEqual((root / 'VERSION').read_bytes(), contents['VERSION'])
            self.assertEqual((data / 'fixture').read_text(), 'preservado')


class DockerSimulation(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        (self.root / 'VERSION').write_text('5.5.0\n', encoding='utf-8')
        self.calls = []
        self.failure = None
        self.package = None
        self.recreated = False
        runner = patch.object(deploy, 'run', side_effect=self.run_command)
        self.addCleanup(runner.stop)
        runner.start()
        backup = patch.object(deploy, 'prepare_backup', side_effect=self.backup)
        self.addCleanup(backup.stop)
        backup.start()
        for stream in (contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO())):
            self.enterContext(stream)

    def backup(self, root):
        if self.package:
            self.assertEqual(self.config.read_text(), 'previous config')
        self.calls.append(('verified-backup',))
        return 'auroralab-data-20261129-001536.tar.gz'

    def run_command(self, *command, capture=False):
        self.calls.append(command)
        if command[:2] == ('git', 'status'):
            return ' M local' if self.failure == 'dirty' else ''
        if command[:3] == ('docker', 'compose', 'config'):
            service = {'build': '.', 'image': 'aurora-auth:stable'}
            if self.package:
                service['volumes'] = [{'type': 'bind', 'source': str(self.data)}]
            return json.dumps({'services': {'backup': {}, 'auth': service}})
        if command[:3] == ('docker', 'compose', 'ps'):
            return 'auth-container'
        if self.package and command[:3] == ('docker', 'compose', 'up') and command[-1] == 'auth':
            if not self.recreated:
                self.assertEqual((self.root / 'VERSION').read_text().strip(), '5.5.0')
                self.assertEqual(self.config.read_text(), 'candidate config')
                self.database.write_text('migrated')
                self.recreated = True
        if self.package and command[0] in ('cp', 'diff'):
            return subprocess.run(command, check=True)
        if command[:3] == ('docker', 'inspect', 'auth-container'):
            if self.package and self.recreated and len(self.recreations()) == 1:
                self.assertEqual((self.root / 'VERSION').read_text().strip(), '5.5.0')
                if self.failure == 'package-health':
                    return json.dumps([{'Config': {}, 'State': {}}])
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



    def prepare_package(self):
        self.package = self.root / 'package'
        self.package.mkdir()
        self.config = self.root / 'compose.auth.yaml'
        self.config.write_text('previous config')
        self.data = self.root / 'data' / 'auth'
        self.data.mkdir(parents=True)
        self.database = self.data / 'state'
        self.database.write_text('previous data')
        (self.package / 'VERSION').write_text('5.8.0\n')
        (self.package / self.config.name).write_text('candidate config')
        self.manifest = {
            name: hashlib.sha256((self.package / name).read_bytes()).hexdigest()
            for name in ('VERSION', self.config.name)
        }

    def package_command(self, *, checksum=None, version='5.8.0', extra=(), flags=None):
        manifest = ''.join(f'{digest}  {name}\n' for name, digest in self.manifest.items()).encode()
        (self.package / 'SHA256SUMS').write_bytes(manifest)
        if checksum is None:
            checksum = hashlib.sha256(manifest).hexdigest()
        if flags is None:
            flags = ['--package', str(self.package), '--manifest-sha256', checksum]
        args = ['deploy.sh', *flags, *extra, 'auth', version]
        cwd = Path.cwd()
        try:
            with (patch.object(sys, 'argv', args),
                  patch.object(deploy, '__file__', str(self.root / 'scripts/deploy.py')),
                  patch.object(deploy.signal, 'signal')):
                deploy.main()
        finally:
            os.chdir(cwd)

    def assert_original_files(self):
        self.assertEqual((self.root / 'VERSION').read_text().strip(), '5.5.0')
        self.assertEqual(self.config.read_text(), 'previous config')
        self.assertEqual(self.database.read_text(), 'previous data')

    def assert_no_operations(self):
        mutations = {'build', 'stop', 'up', 'restart'}
        self.assertFalse(any(command == ('verified-backup',) or command[0] in ('cp', 'diff')
                             or command[:2] == ('docker', 'tag')
                             or (command[:2] == ('docker', 'compose') and command[2] in mutations)
                             for command in self.calls))
        self.assert_original_files()

    def test_package_success(self):
        self.prepare_package()
        self.package_command()
        self.assertLess(self.calls.index(('verified-backup',)),
                        self.calls.index(('docker', 'compose', 'build', 'auth')))
        [recreated] = self.recreations()
        self.assertIn('--no-deps', recreated)
        timeout = recreated.index('--wait-timeout')
        self.assertEqual(recreated[timeout + 2:], ('auth',))
        self.assertEqual((self.root / 'VERSION').read_text().strip(), '5.8.0')
        self.assertEqual(self.config.read_text(), 'candidate config')
        self.assertEqual(self.database.read_text(), 'migrated')

    def test_package_wrong_manifest_digest(self):
        self.prepare_package()
        with self.assertRaises(SystemExit) as error:
            self.package_command(checksum='0' * 64)
        self.assertEqual(error.exception.code, 1)
        self.assert_no_operations()

    def test_package_changed_file(self):
        self.prepare_package()
        (self.package / self.config.name).write_text('changed after verification')
        with self.assertRaises(SystemExit) as error:
            self.package_command()
        self.assertEqual(error.exception.code, 1)
        self.assert_no_operations()

    def test_package_forbidden_paths(self):
        self.prepare_package()
        outside = self.root / 'outside.txt'
        outside.write_text('outside')
        (self.package / self.config.name).unlink()
        (self.package / self.config.name).symlink_to(outside)
        for name in ('docker/../outside.txt', outside.as_posix(), 'data/auth/state',
                     'secrets/credentials', self.config.name):
            with self.subTest(name=name):
                original = self.manifest
                self.manifest = {'VERSION': original['VERSION'], name: hashlib.sha256(outside.read_bytes()).hexdigest()}
                try:
                    with self.assertRaises(SystemExit) as error:
                        self.package_command()
                    self.assertEqual(error.exception.code, 1)
                    self.assert_no_operations()
                    self.assertEqual(outside.read_text(), 'outside')
                finally:
                    self.manifest = original

    def test_package_failed_health_restores_files_data_and_images(self):
        self.prepare_package()
        self.failure = 'package-health'
        with self.assertRaises(SystemExit) as error:
            self.package_command()
        self.assertEqual(error.exception.code, 1)
        self.assert_original_files()
        self.assertEqual([command[-1] for command in self.recreations()], ['auth', 'auth', 'backup'])
        tags = [command for command in self.calls if command[:2] == ('docker', 'tag')]
        [pin, restore] = tags
        self.assertEqual(pin[2], 'sha256:previous')
        self.assertEqual(restore[2:], (pin[3], 'aurora-auth:stable'))
        self.assertLess(self.calls.index(restore), self.calls.index(self.recreations()[-1]))

    def test_wrapped_module_may_be_added_only_by_its_selected_service(self):
        self.prepare_package()
        new = Path('docker/server/garmin/wrapped.py')
        (self.package / new).parent.mkdir(parents=True)
        (self.root / new).parent.mkdir(parents=True)
        (self.package / new).write_bytes(b'fixture')
        self.manifest[new.as_posix()] = hashlib.sha256(b'fixture').hexdigest()
        ignore = new.parent / '.dockerignore'
        (self.package / ignore).write_bytes(b'!wrapped.py\n')
        (self.root / ignore).write_bytes(b'*\n')
        self.manifest[ignore.as_posix()] = hashlib.sha256(b'!wrapped.py\n').hexdigest()
        manifest = ''.join(f'{digest}  {name}\n' for name, digest in self.manifest.items()).encode()
        (self.package / 'SHA256SUMS').write_bytes(manifest)
        checksum = hashlib.sha256(manifest).hexdigest()
        with self.assertRaisesRegex(ValueError, 'ausente'):
            deploy.deploy_package(self.root, ('auth',), '5.8.0', True, self.package, checksum)
        with (patch.object(deploy, 'compose_services', return_value={}),
              patch.object(deploy, 'running_images', return_value={}),
              patch.object(deploy, 'data_paths', return_value=[])):
            deploy.deploy_package(self.root, ('opengym-garmin',), '5.8.0', True, self.package, checksum)
        self.assertFalse((self.root / new).exists())

    def test_package_dry_run(self):
        self.prepare_package()
        self.package_command(extra=['--dry-run'])
        self.assert_no_operations()

    def test_package_arguments_required_together(self):
        self.prepare_package()
        for flags in (['--package', str(self.package)], ['--manifest-sha256', '0' * 64]):
            with self.subTest(flags=flags), self.assertRaises(SystemExit) as error:
                self.package_command(flags=flags)
            self.assertEqual(error.exception.code, 2)
        self.assert_no_operations()

    def test_same_version_reapply_requires_explicit_flag(self):
        self.prepare_package()
        version_file = self.package / 'VERSION'
        version_file.write_bytes(b'5.5.0\n')
        self.manifest['VERSION'] = hashlib.sha256(version_file.read_bytes()).hexdigest()
        with self.assertRaises(SystemExit):
            self.package_command(version='5.5.0')
        self.assert_no_operations()
        self.package_command(version='5.5.0', extra=['--reapply'])
        self.assertEqual(self.database.read_text(), 'migrated')
        self.assertEqual((self.root / 'VERSION').read_text().strip(), '5.5.0')

    def test_package_version_mismatch(self):
        self.prepare_package()
        with self.assertRaises(SystemExit) as error:
            self.package_command(version='5.9.0')
        self.assertEqual(error.exception.code, 1)
        self.assert_no_operations()


if __name__ == '__main__':
    unittest.main()

class SoundtrackCacheMigration(unittest.TestCase):
    def test_only_the_empty_soundtrack_cache_may_extend_existing_data_paths(self):
        for occupied in (False, True):
            with self.subTest(occupied=occupied), tempfile.TemporaryDirectory() as folder:
                root = Path(folder)
                data = root / 'data' / 'mirror'
                data.mkdir(parents=True)
                cache = root / 'data' / 'insights'
                cache.mkdir()
                if occupied:
                    (cache / 'unexpected').touch()
                (root / 'VERSION').write_text('6.1.6')
                current = {'mirror-api': {}}
                candidate = {'mirror-api': {'volumes': [{'source': str(cache), 'target': '/data/insights'}]}}
                build_error = subprocess.CalledProcessError(1, ['docker', 'compose', 'build'])

                def run(*command):
                    if command[:3] == ('docker', 'compose', 'build'):
                        raise build_error

                with (patch.object(deploy, 'package_files', return_value={Path('VERSION'): b'6.1.7'}),
                      patch.object(deploy, 'compose_services', side_effect=[current, candidate]),
                      patch.object(deploy, 'running_images', return_value={}),
                      patch.object(deploy, 'data_paths', side_effect=[[data], [cache, data]]),
                      patch.object(deploy, 'prepare_backup', return_value='fixture'),
                      patch.object(deploy, 'run', side_effect=run)):
                    if occupied:
                        with self.assertRaisesRegex(RuntimeError, 'caminhos de dados'):
                            deploy.deploy_package(root, ('mirror-api',), '6.1.7', False, root, '')
                    else:
                        with self.assertRaises(subprocess.CalledProcessError) as error:
                            deploy.deploy_package(root, ('mirror-api',), '6.1.7', False, root, '')
                        self.assertIs(error.exception, build_error)
                self.assertEqual((root / 'VERSION').read_text(), '6.1.6')
