"""Collect the Docker and rollback inventory for AUR-061 and AUR-062."""
import argparse
import datetime as dt
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
from urllib.request import urlopen


ORPHAN_VOLUME = 'd7626976a55603b435cc88a58fefe5c98a84bcfc2f795e5f37baa072fa11908d'


def docker(*args):
    return subprocess.check_output(['docker', *args], text=True)


def inspect(kind, identifiers):
    return json.loads(docker(kind, 'inspect', *identifiers)) if identifiers else []


def docker_inventory():
    identifiers = sorted(set(docker('image', 'ls', '--all', '--no-trunc', '--quiet').split()))
    images = []
    for image in inspect('image', identifiers):
        images.append({
            'id': image['Id'],
            'tags': sorted(image.get('RepoTags') or []),
            'digests': sorted(image.get('RepoDigests') or []),
            'created': image['Created'],
            'bytes': image['Size'],
        })
    containers = []
    for container in inspect('container', docker('ps', '--all', '--quiet').split()):
        labels = container['Config'].get('Labels') or {}
        containers.append({
            'name': container['Name'].lstrip('/'),
            'project': labels.get('com.docker.compose.project'),
            'service': labels.get('com.docker.compose.service'),
            'configured_image': container['Config']['Image'],
            'image_id': container['Image'],
            'state': container['State']['Status'],
            'health': container['State'].get('Health', {}).get('Status'),
        })
    return {'images': images, 'containers': containers}


def orphan_inventory():
    identifiers = docker('volume', 'ls', '--filter', 'dangling=true', '--quiet').split()
    result = {'unattached': sorted(identifiers)}
    if ORPHAN_VOLUME not in identifiers:
        return result
    [volume] = inspect('volume', [ORPHAN_VOLUME])
    mount = Path(volume['Mountpoint'])
    if volume['Driver'] != 'local' or mount.is_symlink() or not mount.is_dir():
        return result | {'inspection': 'volume sem caminho local elegível'}
    entries = []
    for current, dirs, files in os.walk(mount, followlinks=False):
        folder = Path(current)
        for name in sorted(dirs + files):
            path = folder / name
            info = path.lstat()
            kind = 'arquivo' if stat.S_ISREG(info.st_mode) else 'diretório' if stat.S_ISDIR(info.st_mode) else 'outro'
            entries.append({
                'name': path.relative_to(mount).as_posix(),
                'kind': kind,
                'bytes': info.st_size if kind == 'arquivo' else None,
            })
    return result | {'volume': ORPHAN_VOLUME, 'entries': sorted(entries, key=lambda entry: entry['name'])}


def backup_inventory(directory):
    # Disk use and metadata only. Files are not opened and symlinks are not followed.
    entries = []
    for path in sorted(directory.glob('aurora-*')):
        info = path.lstat()
        size = subprocess.check_output(['du', '-sxB1', '--', str(path)], text=True).split()[0]
        entries.append({
            'name': path.name,
            'modified': dt.datetime.fromtimestamp(info.st_mtime, dt.timezone.utc).isoformat(),
            'allocated_bytes': int(size),
            'kind': 'diretório' if stat.S_ISDIR(info.st_mode) else 'arquivo ou link',
        })
    return entries


def collect(root):
    report = docker_inventory()
    with urlopen('http://127.0.0.1:9101/health', timeout=5) as response:
        health = {'monitor_http': response.status}
    for project in ('homeassistant', 'opencloud'):
        matches = [container for container in report['containers']
                   if container['project'] == f'auroralab-{project}' and container['service'] == project
                   and container['state'] == 'running']
        health[project] = matches[0]['health'] if len(matches) == 1 else 'indeterminado'
    report.update({
        'collected': dt.datetime.now(dt.timezone.utc).isoformat(),
        'version': (root / 'VERSION').read_text().strip(),
        'disk_used_bytes': shutil.disk_usage(root).used,
        'health': health,
        'orphans': orphan_inventory(),
        'backup_entries': backup_inventory(Path('/var/backups')),
    })
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prepare-backup', action='store_true')
    args = parser.parse_args()
    root = Path('/srv/auroralab')
    os.chdir(root)
    if args.prepare_backup:
        import fcntl

        with (root / 'data/.aurora-deploy.lock').open('a') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            # Reuse production's backup and isolated-restore checks and keep JSON stdout clean.
            subprocess.run([sys.executable, '-I', '-c',
                            "from pathlib import Path; import runpy; "
                            "print(runpy.run_path('scripts/deploy.py')['prepare_backup'](Path.cwd()))"],
                           stdout=sys.stderr, check=True)
            report = collect(root)
            restoration = json.loads((root / 'data/backup-status/restore-check.json').read_text())
            report['verified_backup'] = {key: restoration[key] for key in ('archive', 'status', 'isolated', 'time')}
    else:
        report = collect(root)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
