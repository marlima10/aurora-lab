"""Rebuild selected Compose services after a verified backup."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import time
from uuid import uuid4


COMPOSE = ('docker', 'compose')


def run(*command, capture=False):
    result = subprocess.run(command, check=True, text=True,
                            stdout=subprocess.PIPE if capture else None)
    return result.stdout.strip() if capture else None


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def prepare_backup(root):
    directory = root / 'data/backup-status'
    report = directory / 'restore-check.json'
    before = report.stat().st_mtime_ns if report.exists() else None
    run(*COMPOSE, 'restart', 'backup')
    deadline = time.monotonic() + 900
    while time.monotonic() < deadline:
        if report.exists() and report.stat().st_mtime_ns != before:
            restored = read_json(report)
            status = read_json(directory / 'fitness-backup.json')
            name, expected = status.get('file', ''), status.get('sha256', '')
            if (status.get('status') != 'ok' or status.get('verified') is not True
                    or restored.get('status') != 'ok' or restored.get('isolated') is not True
                    or restored.get('archive') != name or restored.get('sha256') != expected
                    or not re.fullmatch(r'auroralab-data-\d{8}-\d{6}\.tar\.gz', name)
                    or not re.fullmatch(r'[a-f0-9]{64}', expected)):
                raise RuntimeError('O novo backup não passou na restauração isolada.')
            with (root / 'backups' / name).open('rb') as archive:
                if hashlib.file_digest(archive, 'sha256').hexdigest() != expected:
                    raise RuntimeError('SHA-256 do backup divergiu.')
            return name
        time.sleep(5)
    raise RuntimeError('O backup verificado não ficou pronto em 15 minutos.')


def current(root, names, version):
    if run('git', 'status', '--porcelain', '--untracked-files=all', capture=True):
        raise RuntimeError('O checkout tem alterações locais. Revise git status antes de implantar.')
    if (root / 'VERSION').read_text(encoding='utf-8').strip() != version:
        raise RuntimeError('A versão informada difere do arquivo VERSION do checkout.')
    services = json.loads(run(*COMPOSE, 'config', '--format', 'json', capture=True))['services']
    if 'backup' not in services or 'backup' in names:
        raise RuntimeError('O backup deve estar configurado e ficar fora da seleção de implantação.')
    images = {}
    for name in names:
        service = services.get(name, {})
        image = service.get('image', '')
        if not service.get('build') or not image or '@' in image:
            raise RuntimeError(f'{name} exige build e uma tag de imagem explícita no Compose.')
        container = run(*COMPOSE, 'ps', '--status', 'running', '-q', name, capture=True).splitlines()
        if len(container) != 1:
            raise RuntimeError(f'{name} deve ter exatamente um contêiner em execução.')
        [details] = json.loads(run('docker', 'inspect', container[0], capture=True))
        if not details['Config'].get('Healthcheck') or details['State'].get('Health', {}).get('Status') != 'healthy':
            raise RuntimeError(f'{name} deve estar saudável e declarar um healthcheck no contêiner.')
        if image in images and images[image] != details['Image']:
            raise RuntimeError(f'Imagens anteriores divergentes para a tag compartilhada {image}.')
        images[image] = details['Image']
    return images


def deploy(root, names, version, dry_run):
    images = current(root, names, version)
    print(f'Versão {version} | Serviços: {", ".join(names)}', flush=True)
    if dry_run:
        print('Simulação: backup e restauração isolada, build, recriação, healthcheck e retorno em caso de falha.')
        return
    backup = prepare_backup(root)
    rollback = {}
    for index, (name, previous) in enumerate(images.items()):
        tag = f'aurora-deploy-rollback:{uuid4().hex}-{index}'
        run('docker', 'tag', previous, tag)
        rollback[name] = tag
    recreate = (*COMPOSE, 'up', '-d', '--no-deps', '--no-build', '--pull', 'never', '--force-recreate', '--wait',
                '--wait-timeout', '180', *names)
    build_completed = False
    try:
        run(*COMPOSE, 'build', *names)
        build_completed = True
        run(*recreate)
        for service in names:
            container = run(*COMPOSE, 'ps', '-q', service, capture=True)
            health = run('docker', 'inspect', '--format', '{{.State.Health.Status}}', container, capture=True)
            if health != 'healthy':
                raise RuntimeError(f'Healthcheck de {service}: {health}')
    except (subprocess.CalledProcessError, RuntimeError, KeyboardInterrupt):
        try:
            for target, preserved in rollback.items():
                run('docker', 'tag', preserved, target)
            if build_completed:
                run(*recreate)
        except subprocess.CalledProcessError:
            print(f'Retorno incompleto. Imagens preservadas: {rollback}', file=sys.stderr)
            raise
        print('Retorno concluído.' if build_completed else 'Build falhou. Tags anteriores restauradas.', file=sys.stderr)
        raise
    print(f'- Implantação {version}: {", ".join(names)} saudáveis. Backup e restauração verificados: {backup}.')
    print(f'- Imagens de retorno: {rollback}.')


def main():
    import fcntl

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('services', nargs='+')
    parser.add_argument('version')
    args = parser.parse_args()
    if not re.fullmatch(r'\d+\.\d+\.\d+', args.version):
        parser.error('Use uma versão no formato X.Y.Z.')
    if any(not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9_.-]*', name) for name in args.services):
        parser.error('Nome de serviço inválido.')
    root = Path(__file__).resolve().parents[1]
    os.chdir(root)
    try:
        lock_path = run('git', 'rev-parse', '--git-path', 'aurora-deploy.lock', capture=True)
        with open(lock_path, 'a', encoding='utf-8') as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError as error:
                raise RuntimeError('Outra implantação está em andamento.') from error
            signal.signal(signal.SIGTERM, signal.getsignal(signal.SIGINT))
            deploy(root, tuple(dict.fromkeys(args.services)), args.version, args.dry_run)
    except (OSError, ValueError, KeyError, RuntimeError, subprocess.CalledProcessError) as error:
        parser.exit(1, f'Implantação interrompida: {error}\n')


if __name__ == '__main__':
    main()
