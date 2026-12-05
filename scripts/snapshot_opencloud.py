"""Save an offline OpenCloud snapshot with filesystem metadata and verify its restore."""
import fcntl
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile


def run(*args):
    subprocess.run(args, check=True)


def snapshot(root):
    source = root / 'data/opencloud'
    output = root / 'data/opencloud-snapshot'
    output.mkdir(mode=0o700, exist_ok=True)
    compose = ('docker', 'compose', '-p', 'auroralab-opencloud', '-f',
               str(root / 'compose.opencloud.yaml'))
    flags = ('--acls', '--xattrs', '--xattrs-include=*', '--numeric-owner')
    with tempfile.TemporaryDirectory(prefix='.opencloud-snapshot-', dir=root / 'data') as work:
        staging = Path(work)
        archive = staging / 'opencloud.tar.gz'
        isolated = staging / 'restore'
        isolated.mkdir()
        validated = staging / 'validate'
        validated.mkdir()
        run(*compose, 'stop', '-t', '60', 'opencloud')
        try:
            for name in ('data', 'config'):
                run('cp', '-aT', str(source / name), str(staging / name))
        finally:
            run(*compose, 'start', 'opencloud')
        run('tar', *flags, '-C', str(staging), '-czf', str(archive), 'config', 'data')
        with tarfile.open(archive) as backup:
            backup.extractall(validated, filter='data')
        # GNU tar restores PosixFS extended attributes. Only the archive of the
        # offline copy, after validation of member paths, is read by GNU tar.
        run('tar', *flags, '-C', str(isolated), '-xzf', str(archive))
        run('tar', *flags, '-C', str(isolated), '--compare', '-zf', str(archive))
        if not (isolated / 'config/opencloud.yaml').is_file():
            raise RuntimeError('Configuração do OpenCloud ausente da restauração.')
        archive.replace(output / archive.name)
        print('Snapshot do OpenCloud restaurado e verificado.', flush=True)


if __name__ == '__main__':
    os.umask(0o077)
    root = Path(sys.argv[1]).resolve(strict=True)
    with (root / 'data/.aurora-deploy.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        snapshot(root)
