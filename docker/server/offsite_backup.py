"""Publish a verified age backup and verify the offsite copy on the Windows PC."""
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile


ARCHIVE = re.compile(r'auroralab-data-(\d{8})-(\d{6})\.tar\.gz')


def digest(path):
    with path.open('rb') as handle:
        return hashlib.file_digest(handle, 'sha256').hexdigest()


def save(path, data):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as output:
        temporary = Path(output.name)
    try:
        temporary.write_text(json.dumps(data), encoding='utf-8')
        if os.name != 'nt':
            temporary.chmod(0o644)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def validate(data):
    if not (ARCHIVE.fullmatch(data['archive']) and re.fullmatch(r'[a-f0-9]{64}', data['sha256'])):
        raise ValueError('Identificação ou SHA-256 inválido')


def retention(names):
    daily, weekly, monthly = {}, {}, {}
    for name in sorted(names, reverse=True):
        match = ARCHIVE.fullmatch(name)
        date = dt.datetime.strptime(match[1], '%Y%m%d').date()
        daily.setdefault(date, name)
        week = date.isocalendar()
        weekly.setdefault((week.year, week.week), name)
        monthly.setdefault((date.year, date.month), name)
    return set(list(daily.values())[:7] + list(weekly.values())[:4] + list(monthly.values())[:6])


def prune(directory, suffix, companions):
    names = [path.name.removesuffix(suffix) for path in directory.glob(f'*{suffix}')
             if path.is_file() and ARCHIVE.fullmatch(path.name.removesuffix(suffix))]
    for name in set(names) - retention(names):
        for extension in (suffix, *companions):
            (directory / (name + extension)).unlink(missing_ok=True)


def publish(args):
    status, backups = args.root / 'data/backup-status', args.root / 'backups'
    verified = load(status / 'fitness-backup.json')
    restore = load(status / 'restore-check.json')
    data = {'archive': verified['file'], 'sha256': verified['sha256']}
    validate(data)
    if not (verified.get('status') == 'ok' and verified.get('verified') is True
            and restore.get('status') == 'ok' and restore.get('isolated') is True
            and restore.get('archive') == data['archive'] and restore.get('sha256') == data['sha256']):
        raise ValueError('Backup e restauração local ainda não coincidem')
    source = backups / data['archive']
    encrypted = args.exchange / (source.name + '.age')
    manifest = args.exchange / 'latest.json'
    previous = load(manifest) if manifest.exists() else {}
    if previous.get('archive') != source.name or not encrypted.exists():
        if digest(source) != data['sha256']:
            raise ValueError('SHA-256 da origem divergiu')
        with tempfile.TemporaryDirectory(dir=args.exchange) as directory:
            candidate = Path(directory) / encrypted.name
            subprocess.run([args.age, '-R', args.key, '-o', candidate, source], check=True)
            candidate.chmod(0o644)
            candidate.replace(encrypted)
    data['bytes'] = encrypted.stat().st_size
    save(manifest, data)
    receipt = args.inbox / 'receipt.json'
    if receipt.exists():
        received = load(receipt)
        validate(received)
        published = args.exchange / (received['archive'] + '.age')
        if published.is_file() and received['bytes'] == published.stat().st_size:
            observed = dt.datetime.fromisoformat(received['time'])
            public = {'time': observed.isoformat(), 'bytes': received['bytes'], 'status': 'ok'}
            save(status / 'offsite.json', public)
        if all(received.get(key) == data[key] for key in ('archive', 'bytes', 'sha256')):
            prune(backups, '', ('.sha256',))
            prune(args.exchange, '.age', ())


def receive(args):
    destination = args.root
    transport = ['-F', str(args.ssh_config), '-o', 'BatchMode=yes', '-o', 'ServerAliveInterval=15',
                 '-o', 'ServerAliveCountMax=3']
    ssh = ['ssh', *transport, 'AuroraServer']
    metadata = json.loads(subprocess.check_output([*ssh, 'cat', '/var/lib/aurora-offsite/latest.json']))
    validate(metadata)
    name = metadata['archive']
    encrypted = destination / (name + '.age')
    previous = destination / 'receipt.json'
    receipt = load(previous) if previous.exists() else {}
    now = dt.datetime.now(dt.timezone.utc)
    month = now.strftime('%Y-%m')
    if receipt.get('archive') != name or not encrypted.exists() or encrypted.stat().st_size != metadata['bytes'] or receipt.get('tested_month') != month:
        with tempfile.TemporaryDirectory(prefix='verify-', dir=destination) as directory:
            temporary = Path(directory)
            candidate = encrypted
            if not encrypted.exists() or encrypted.stat().st_size != metadata['bytes']:
                candidate = encrypted.with_suffix('.age.partial')
                if candidate.exists() and candidate.stat().st_size > metadata['bytes']:
                    candidate.unlink()
                if not candidate.exists() or candidate.stat().st_size != metadata['bytes']:
                    local = candidate.as_posix()
                    if any(character in local for character in '"\r\n'):
                        raise ValueError('Caminho de destino inválido para SFTP')
                    command = f'get -a /var/lib/aurora-offsite/{encrypted.name} "{local}"\n'
                    subprocess.run(['sftp', *transport, '-b', '-', 'AuroraServer'], input=command, text=True,
                                   check=True, timeout=7200)
                if candidate.stat().st_size != metadata['bytes']:
                    raise ValueError('Cópia criptografada incompleta')
            plaintext = temporary / name
            try:
                subprocess.run([args.age, '-d', '-i', args.key, '-o', plaintext, candidate], check=True)
                if digest(plaintext) != metadata['sha256']:
                    raise ValueError('SHA-256 da cópia descriptografada divergiu')
            except (subprocess.CalledProcessError, ValueError):
                if candidate != encrypted:
                    candidate.unlink(missing_ok=True)
                raise
            tested_month = receipt.get('tested_month')
            if tested_month != month:
                subprocess.run([sys.executable, args.restore, plaintext, metadata['sha256'], '--report',
                                destination / (name + '.restore.json')], check=True,
                               env=dict(os.environ, TMP=directory, TEMP=directory), stdout=subprocess.DEVNULL)
                tested_month = month
            if candidate != encrypted:
                candidate.replace(encrypted)
            receipt = {**metadata, 'time': now.isoformat(), 'tested_month': tested_month}
            save(previous, receipt)
    subprocess.run([*ssh, 'umask 077; cat > ~/aurora-offsite-receipts/receipt.tmp && mv ~/aurora-offsite-receipts/receipt.tmp ~/aurora-offsite-receipts/receipt.json'],
                   input=json.dumps(receipt), text=True, check=True)
    prune(destination, '.age', ('.sha256', '.restore.json'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=('publish', 'receive'))
    for argument in ('root', 'age', 'key', 'exchange', 'inbox', 'ssh-config', 'restore'):
        parser.add_argument('--' + argument, type=Path)
    arguments = parser.parse_args()
    (publish if arguments.mode == 'publish' else receive)(arguments)
