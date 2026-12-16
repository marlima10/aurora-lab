"""Rebuild selected Compose services after a verified backup."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import tarfile
import tempfile
import time
from urllib.request import urlopen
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
    return running_images(compose_services(), names)


def compose_services():
    return json.loads(run(*COMPOSE, 'config', '--format', 'json', capture=True))['services']


MONITOR_PROBE = """
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen

path = os.getenv('AURORA_MONITOR_SECRET_FILE')
headers = {'X-Aurora-Monitor-Secret': Path(path).read_text().strip()} if path else {}
request = Request('http://127.0.0.1:9101/status.json', headers=headers)
with urlopen(request, timeout=5) as response:
    if not json.load(response).get('generated'):
        raise SystemExit('Monitor sem amostra de saúde')
"""


def running_images(services, names, allow_legacy_monitor=False, allow_legacy_opengym_web=False):
    if 'backup' not in services or 'backup' in names:
        raise RuntimeError('O backup deve estar configurado e ficar fora da seleção de implantação.')
    images = {}
    for name in names:
        service = services.get(name, {})
        image = service.get('image', '')
        legacy_allowed = allow_legacy_monitor and name == 'monitor'
        if not service.get('build') or (not image and not legacy_allowed) or '@' in image:
            raise RuntimeError(f'{name} exige build e uma tag de imagem explícita no Compose.')
        container = run(*COMPOSE, 'ps', '--status', 'running', '-q', name, capture=True).splitlines()
        if len(container) != 1:
            raise RuntimeError(f'{name} deve ter exatamente um contêiner em execução.')
        [details] = json.loads(run('docker', 'inspect', container[0], capture=True))
        config = details['Config']
        health = details['State'].get('Health', {}).get('Status')
        if legacy_allowed and not config.get('Healthcheck') and config.get('Image') in ('auroralab-monitor', 'auroralab-monitor:latest'):
            run('docker', 'exec', container[0], 'python', '-I', '-c', MONITOR_PROBE)
            image = image or config['Image']
        elif allow_legacy_opengym_web and name == 'opengym-web' and not config.get('Healthcheck'):
            run('docker', 'exec', container[0], 'nginx', '-t')
            run('docker', 'exec', container[0], 'wget', '-q', '-O', '/dev/null', 'http://127.0.0.1:80/')
        elif not image or not config.get('Healthcheck') or health != 'healthy':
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


def package_files(root, package, checksum, version, new_file=None, new_files=()):
    manifest = (package / 'SHA256SUMS').read_bytes()
    if hashlib.sha256(manifest).hexdigest() != checksum:
        raise RuntimeError('SHA-256 do manifesto divergiu.')
    files = {}
    for line in manifest.decode('utf-8').splitlines():
        match = re.fullmatch(r'([a-f0-9]{64})  ([a-zA-Z0-9_./-]+)', line)
        if not match:
            raise ValueError('Entrada inválida no manifesto.')
        digest, name = match.groups()
        path = Path(name)
        allowed = (name == 'VERSION' or re.fullmatch(r'compose(?:\.[\w-]+)?\.yaml', name)
                   or path.parts[0] in ('docker', 'site'))
        hidden = any(part.startswith('.') for part in path.parts)
        if (not allowed or path.as_posix() != name
                or (hidden and name != 'docker/server/garmin/.dockerignore')):
            raise ValueError(f'Caminho não permitido no pacote: {name}')
        source, target = package / path, root / path
        valid_target = (not target.exists() if path == new_file or path in new_files
                        else target.is_file() and target.stat().st_nlink == 1)
        if (path in files or source.resolve() != source or not source.is_file()
                or target.resolve() != target or not valid_target):
            raise ValueError(f'Arquivo duplicado, inseguro ou ausente na instalação: {name}')
        content = source.read_bytes()
        if hashlib.sha256(content).hexdigest() != digest:
            raise RuntimeError(f'SHA-256 divergente: {name}')
        files[path] = content
    if files.get(Path('VERSION'), b'').decode('utf-8').strip() != version:
        raise RuntimeError('A versão do pacote difere da versão solicitada.')
    return files


def data_paths(root, services, names):
    paths = set()
    for name in names:
        for volume in services[name].get('volumes', []):
            if volume.get('read_only') or volume['type'] == 'tmpfs':
                continue
            source = Path(volume.get('source', ''))
            if (volume['type'] != 'bind' or source.parent != root / 'data'
                    or source.resolve() != source or not source.is_dir() or source.is_mount()):
                raise RuntimeError(f'Volume gravável fora do formato de retorno: {name}')
            paths.add(source)
    for name, service in services.items():
        if name in names:
            continue
        for volume in service.get('volumes', []):
            if volume['type'] != 'bind' or (name == 'backup' and volume.get('read_only')):
                continue
            source = Path(volume['source']).resolve()
            if any(source == path or source in path.parents or path in source.parents for path in paths):
                raise RuntimeError(f'Outro serviço também monta os dados selecionados: {name}')
    return sorted(paths)


def recreate_services(*names):
    run(*COMPOSE, 'up', '-d', '--no-deps', '--no-build', '--pull', 'never',
        '--force-recreate', '--wait', '--wait-timeout', '240', *names)


def bootstrap_overlay(root, name, version, dry_run, package, checksum):
    overlay = Path(f'compose.{name}.yaml')
    files = package_files(root, package, checksum, version, new_file=overlay)
    if files.keys() != {overlay, Path('VERSION')}:
        raise ValueError('O pacote inicial deve conter a versão e um único overlay novo.')
    if (root / 'VERSION').read_text(encoding='utf-8').strip() != version:
        raise ValueError('A etapa inicial usa a versão em execução.')
    target = root / overlay
    args = (*COMPOSE, '--project-directory', str(root), '-p', f'auroralab-{name}', '-f')
    with tempfile.TemporaryDirectory(prefix='aurora-overlay-') as staging:
        staged = Path(staging) / overlay
        staged.write_bytes(files[overlay])
        candidate = json.loads(run(*args, str(staged), 'config', '--format', 'json', capture=True))
    if set(candidate['services']) != {name}:
        raise ValueError('O overlay inicial deve declarar apenas o serviço solicitado.')
    service = candidate['services'][name]
    if (not re.search(r':[\w.-]+@sha256:[a-f0-9]{64}$', service.get('image', ''))
            or not service.get('healthcheck') or not service.get('mem_limit')
            or service.get('network_mode') or service.get('privileged') or service.get('build')
            or service.get('container_name') or not service.get('ports')
            or any(port.get('host_ip') != '127.0.0.1' for port in service['ports'])):
        raise ValueError('O serviço precisa de imagem fixada, healthcheck, memória limitada e portas locais.')
    data_root = root / 'data' / name
    for volume in service.get('volumes', ()):
        source = Path(volume.get('source', ''))
        if (volume['type'] != 'bind' or source.resolve() != source or not source.is_dir()
                or not source.is_relative_to(data_root)):
            raise ValueError('O overlay deve usar somente diretórios preparados na pasta de dados do serviço.')
    command = (*args, str(target))
    print(f'Overlay {overlay} validado para {version}.', flush=True)
    if dry_run:
        return
    print(f'Backup verificado: {prepare_backup(root)}', flush=True)
    with target.open('xb') as output:
        output.write(files[overlay])
    try:
        run(*command, 'up', '-d', '--pull', 'never', '--wait', '--wait-timeout', '240', name)
    except (Exception, KeyboardInterrupt):
        run(*command, 'down')
        target.unlink()
        raise
    print(f'Serviço {name} saudável.', flush=True)


SEPARATE_PROJECTS = {'homeassistant', 'opencloud'}


def deploy_separate_project(root, name, version, dry_run, package, checksum):
    overlay = Path(f'compose.{name}.yaml')
    files = package_files(root, package, checksum, version)
    if files.keys() != {overlay, Path('VERSION')}:
        raise RuntimeError('O pacote do projeto separado deve conter somente o Compose e VERSION.')
    version_file = root / 'VERSION'
    installed = version_file.read_text(encoding='utf-8').strip()
    if not re.fullmatch(r'\d+\.\d+\.\d+', installed):
        raise RuntimeError('O arquivo VERSION da instalação é inválido.')
    if tuple(map(int, version.split('.'))) <= tuple(map(int, installed.split('.'))):
        if not dry_run or version != installed:
            raise RuntimeError('O pacote deve atualizar para uma versão superior.')

    project = (*COMPOSE, '--project-directory', str(root), '-p', f'auroralab-{name}', '-f')
    active = (*project, str(root / overlay))
    # Parse the verified bytes, rather than reopening a source that could have changed.
    with tempfile.TemporaryDirectory(prefix='aurora-compose-check-') as directory:
        config_file = Path(directory) / overlay
        config_file.write_bytes(files[overlay])
        candidate = json.loads(run(*project, str(config_file), 'config', '--format', 'json', capture=True))
    previous = json.loads(run(*active, 'config', '--format', 'json', capture=True))
    previous_service = previous['services'][name]
    service = candidate['services'][name]
    old_image = previous_service.get('image', '')
    image = service.get('image', '')
    pinned_image = r'[^@\s]+@sha256:[a-f0-9]{64}'
    if (not re.fullmatch(pinned_image, old_image) or not re.fullmatch(pinned_image, image)
            or not service.get('healthcheck', {}).get('test') or service.get('build')):
        raise RuntimeError('O projeto exige imagens fixadas por digest e um healthcheck.')
    # Standalone packages can upgrade the image without modifying the established topology.
    service['image'] = old_image
    if candidate != previous or previous['services'].keys() != {name}:
        raise RuntimeError('O pacote altera configuração além da imagem do projeto separado.')

    data = root / 'data' / name
    if not data.is_dir() or data.resolve() != data or data.is_mount():
        raise RuntimeError('Diretório de dados inelegível para retorno.')
    for volume in service.get('volumes', ()):
        if volume.get('read_only') or volume['type'] == 'tmpfs':
            continue
        source = Path(volume.get('source', ''))
        if (volume['type'] != 'bind' or not source.is_dir() or source.resolve() != source
                or source.is_mount() or not source.is_relative_to(data)):
            raise RuntimeError('O projeto monta dados graváveis fora do diretório de retorno.')

    def healthy_image():
        container = run(*active, 'ps', '--status', 'running', '-q', name, capture=True).splitlines()
        if len(container) != 1:
            raise RuntimeError(f'{name} deve ter exatamente um contêiner em execução.')
        [details] = json.loads(run('docker', 'inspect', container[0], capture=True))
        if details['State'].get('Health', {}).get('Status') != 'healthy':
            raise RuntimeError(f'{name} deve passar no healthcheck.')
        return details['Image']

    def recreate():
        run(*active, 'up', '-d', '--no-deps', '--no-build', '--pull', 'never',
            '--force-recreate', '--wait', '--wait-timeout', '240', name)
        return healthy_image()

    previous_id = healthy_image()
    if run('docker', 'image', 'inspect', '--format', '{{.Id}}', old_image, capture=True) != previous_id:
        raise RuntimeError('A imagem de retorno difere do contêiner atual.')
    print(f'Pacote {version} | Instalação {installed} | Projeto: auroralab-{name}', flush=True)
    if dry_run:
        print('Manifesto, configuração, imagem de retorno, contêiner e volumes conferidos.')
        return

    backup = prepare_backup(root)
    saved = Path(tempfile.mkdtemp(prefix=f'.deploy-{name}-rollback-', dir=root / 'data'))
    print(f'Backup verificado: {backup}. Cópia de retorno: {saved}', flush=True)
    shutil.copy2(root / overlay, saved / overlay)
    shutil.copy2(version_file, saved / 'VERSION')
    run('docker', 'pull', image)
    candidate_id = run('docker', 'image', 'inspect', '--format', '{{.Id}}', image, capture=True)
    if not re.fullmatch(r'sha256:[a-f0-9]{64}', candidate_id):
        raise RuntimeError('O Docker não confirmou o ID da imagem candidata.')

    snapshot_ready = False
    attempted = False
    try:
        run(*active, 'stop', '-t', '60', name)
        run('cp', '-aT', str(data), str(saved / 'data'))
        run('diff', '-qr', '--no-dereference', str(data), str(saved / 'data'))
        snapshot_ready = True
        (root / overlay).write_bytes(files[overlay])
        attempted = True
        if recreate() != candidate_id:
            raise RuntimeError('O contêiner saudável não usa a imagem candidata.')
        version_file.write_bytes(files[Path('VERSION')])
    except (Exception, KeyboardInterrupt):
        print('Implantação falhou. Restaurando o projeto separado.', file=sys.stderr, flush=True)
        if attempted and snapshot_ready:
            run(*active, 'stop', '-t', '60', name)
            run('cp', '-aT', str(saved / 'data'), str(saved / 'restored'))
            data.rename(saved / 'failed-data')
            (saved / 'restored').rename(data)
        (root / overlay).write_bytes((saved / overlay).read_bytes())
        version_file.write_bytes((saved / 'VERSION').read_bytes())
        if recreate() != previous_id:
            raise RuntimeError('A imagem após o retorno difere da imagem original.')
        if name == 'homeassistant' and attempted:
            recreate_services('backup')
        raise
    print(f'Versão {version} implantada. Projeto saudável: auroralab-{name}.', flush=True)


def deploy_package(root, names, version, dry_run, package, checksum, reapply=False):
    additions = {'opengym-garmin': Path('docker/server/garmin/wrapped.py'),
                 'mirror-api': Path('docker/server/mirror/soundtrack.py')}
    new_files = {path for service, path in additions.items() if service in names and not (root / path).exists()}
    files = package_files(root, package, checksum, version, new_files=new_files)
    services = compose_services()
    migrate_monitor = 'monitor' in names and not services.get('monitor', {}).get('image')
    migrate_opengym_web = 'opengym-web' in names and not services.get('opengym-web', {}).get('healthcheck')
    images = running_images(services, names, allow_legacy_monitor=migrate_monitor,
                            allow_legacy_opengym_web=migrate_opengym_web)
    paths = data_paths(root, services, names)
    current_version = (root / 'VERSION').read_text(encoding='utf-8').strip()
    if not re.fullmatch(r'\d+\.\d+\.\d+', current_version):
        raise RuntimeError('O arquivo VERSION da instalação é inválido.')
    if reapply and version != current_version:
        raise RuntimeError('--reapply exige a versão atual da instalação.')
    if tuple(map(int, version.split('.'))) <= tuple(map(int, current_version.split('.'))):
        if version != current_version or not (dry_run or reapply):
            raise RuntimeError('O pacote deve atualizar para uma versão superior.')
    print(f'Pacote {version} | Instalação {current_version} | Serviços: {", ".join(names)}', flush=True)
    if dry_run:
        print('Manifesto, arquivos de destino, contêineres atuais e volumes conferidos.')
        return

    backup = prepare_backup(root)
    saved = Path(tempfile.mkdtemp(prefix='.deploy-rollback-', dir=root / 'data'))
    print(f'Backup verificado: {backup}. Cópia de retorno: {saved}', flush=True)
    rollback = {}
    for tag, image in images.items():
        alias = f'aurora-deploy-rollback:{uuid4().hex}'
        run('docker', 'tag', image, alias)
        rollback[tag] = alias
    (saved / 'images.json').write_text(json.dumps(rollback), encoding='utf-8')
    for path in files.keys() - new_files:
        target = saved / 'files' / path
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(root / path, target)

    stopped = attempted = False
    try:
        for path, content in files.items():
            if path != Path('VERSION'):
                (root / path).write_bytes(content)
        candidate = compose_services()
        if {key: value for key, value in candidate.items() if key not in names} != {
                key: value for key, value in services.items() if key not in names}:
            raise RuntimeError('O pacote altera a configuração de serviços fora da seleção.')
        candidate_paths = data_paths(root, candidate, names)
        if candidate_paths != paths:
            soundtrack_cache = root / 'data' / 'insights'
            volumes = candidate.get('mirror-api', {}).get('volumes', [])
            adds_empty_cache = (
                'mirror-api' in names and set(candidate_paths) == set(paths) | {soundtrack_cache}
                and not any(soundtrack_cache.iterdir())
                and any(volume.get('source') == str(soundtrack_cache) and volume.get('target') == '/data/insights'
                        for volume in volumes)
            )
            if not adds_empty_cache:
                raise RuntimeError('O pacote alterou os caminhos de dados dos serviços selecionados.')
            paths = candidate_paths
        if migrate_monitor and (not candidate['monitor'].get('image') or
                                not candidate['monitor'].get('healthcheck', {}).get('test')):
            raise RuntimeError('A migração do Monitor exige tag explícita e healthcheck no pacote.')
        if migrate_opengym_web and not candidate['opengym-web'].get('healthcheck', {}).get('test'):
            raise RuntimeError('A migração do openGym Web exige healthcheck no pacote.')
        running_images(candidate, names, allow_legacy_monitor=migrate_monitor,
                       allow_legacy_opengym_web=migrate_opengym_web)
        run(*COMPOSE, 'build', *names)
        stopped = True
        run(*COMPOSE, 'stop', '-t', '60', *names)
        for path in paths:
            snapshot = saved / 'data' / path.name
            snapshot.parent.mkdir(exist_ok=True)
            run('cp', '-aT', str(path), str(snapshot))
            run('diff', '-qr', '--no-dereference', str(path), str(snapshot))
        attempted = True
        recreate_services(*names)
        running_images(candidate, names)
        (root / 'VERSION').write_bytes(files[Path('VERSION')])
    except (Exception, KeyboardInterrupt):
        print('Implantação falhou. Restaurando a versão anterior.', file=sys.stderr, flush=True)
        if attempted:
            run(*COMPOSE, 'stop', '-t', '60', *names)
            for path in paths:
                restored = saved / f'{path.name}-restored'
                run('cp', '-aT', str(saved / 'data' / path.name), str(restored))
                path.rename(saved / f'{path.name}-migrated')
                restored.rename(path)
        for path in files:
            if path in new_files:
                (root / path).unlink(missing_ok=True)
            else:
                (root / path).write_bytes((saved / 'files' / path).read_bytes())
        for tag, alias in rollback.items():
            run('docker', 'tag', alias, tag)
        if stopped:
            recreate_services(*names)
        if attempted and paths:
            recreate_services('backup')
        print('Retorno concluído.', file=sys.stderr, flush=True)
        raise
    print(f'Versão {version} implantada. Serviços saudáveis: {", ".join(names)}.', flush=True)



def retag_container(name, image_id):
    ids = run(*COMPOSE, 'ps', '--status', 'running', '-q', name, capture=True).splitlines()
    if len(ids) != 1:
        raise RuntimeError(f'{name} deve ter um único contêiner em execução.')
    [details] = json.loads(run('docker', 'inspect', ids[0], capture=True))
    health = details['State'].get('Health')
    if details['Image'] != image_id or (health and health.get('Status') != 'healthy'):
        raise RuntimeError(f'{name} não está saudável com o ID aprovado.')
    if not health and name == 'auth-gateway':
        run('docker', 'exec', ids[0], 'nginx', '-t')
    if not health and name == 'power':
        # The sensor API starts listening before it has collected the first sample.
        deadline = time.monotonic() + 45
        while True:
            try:
                with urlopen('http://127.0.0.1:9110/api/power', timeout=5):
                    break
            except OSError as error:
                if time.monotonic() >= deadline:
                    raise RuntimeError('Power não publicou a primeira amostra.') from error
                time.sleep(2)
    return details


def deployment_health():
    with urlopen('http://127.0.0.1:9101/health', timeout=5) as response:
        if response.status != 200:
            raise RuntimeError('Monitor não saudável.')
    for name in ('opencloud', 'homeassistant'):
        ids = run(*COMPOSE, '-p', f'auroralab-{name}', '-f', f'compose.{name}.yaml',
                  'ps', '--status', 'running', '-q', name, capture=True).splitlines()
        if len(ids) != 1:
            raise RuntimeError(f'{name} não está em execução.')
        [details] = json.loads(run('docker', 'inspect', ids[0], capture=True))
        if details['State'].get('Health', {}).get('Status') != 'healthy':
            raise RuntimeError(f'{name} não passou no healthcheck.')


def deploy_retag(root, name, version, dry_run, package, checksum, image_id):
    files = package_files(root, package, checksum, version)
    version_file = Path('VERSION')
    overlays = files.keys() - {version_file}
    if len(overlays) != 1 or not next(iter(overlays)).name.startswith('compose.'):
        raise RuntimeError('A retag exige VERSION e um arquivo Compose.')
    [overlay] = overlays
    installed = (root / version_file).read_text(encoding='utf-8').strip()
    if version != '6.1.1' or installed not in ('6.1.0', version):
        raise RuntimeError('A retag da 6.1 exige instalação 6.1.0 ou 6.1.1.')
    tag = f'auroralab-{name}:6.1.0'
    previous_container = retag_container(name, image_id)
    docker_config = previous_container['Config']
    previous_image = docker_config.get('Image', '')
    if not previous_image.startswith('auroralab-') or '@' in previous_image:
        raise RuntimeError('A retag exige uma imagem própria do Aurora LAB.')
    labels = docker_config.get('Labels') or {}
    if labels.get('com.docker.compose.project') != 'auroralab':
        raise RuntimeError('A retag exige um serviço do projeto auroralab.')
    environment = {}
    for line in run(*COMPOSE, 'config', '--environment', capture=True).splitlines():
        key, separator, value = line.partition('=')
        if separator and key in ('COMPOSE_FILE', 'COMPOSE_PATH_SEPARATOR'):
            environment[key] = value
    if environment.get('COMPOSE_FILE'):
        names = environment['COMPOSE_FILE'].split(environment.get('COMPOSE_PATH_SEPARATOR') or os.pathsep)
    else:
        names = labels.get('com.docker.compose.project.config_files', '').split(',')
    compose_paths = [root / Path(value) for value in names if value]
    if (root / overlay not in compose_paths or any(
            path.parent != root or not path.is_file() or path.resolve() != path for path in compose_paths)):
        raise RuntimeError('Os arquivos Compose ativos diferem do pacote.')

    def render(paths):
        args = tuple(argument for path in paths for argument in ('-f', str(path)))
        return json.loads(run(*COMPOSE, '--project-directory', str(root), '-p', 'auroralab',
                              *args, 'config', '--format', 'json', capture=True))

    previous = render(compose_paths)
    effective = json.loads(run(*COMPOSE, 'config', '--format', 'json', capture=True))
    if previous != effective:
        raise RuntimeError('A lista de arquivos não reproduz o Compose efetivo.')
    with tempfile.TemporaryDirectory(prefix='aurora-retag-') as directory:
        staged = Path(directory) / overlay
        staged.write_bytes(files[overlay])
        candidate = render([staged if path == root / overlay else path for path in compose_paths])
    if candidate['services'][name].pop('image', None) != tag:
        raise RuntimeError(f'O pacote deve selecionar {tag}.')
    previous['services'][name].pop('image', None)
    if candidate != previous:
        raise RuntimeError('A retag só pode alterar a referência da imagem de um serviço.')
    if run('docker', 'image', 'inspect', '--format', '{{.Id}}', previous_image, capture=True) != image_id:
        raise RuntimeError('A referência de retorno não aponta para o ID aprovado.')
    tags = json.loads(run('docker', 'image', 'ls', '--no-trunc', '--format', 'json', tag, capture=True) or '[]')
    if tags and tags['ID'] != image_id:
        raise RuntimeError(f'A tag {tag} já aponta para outro ID.')
    deployment_health()
    print(f'Retag {name}: {previous_image} → {tag} ({image_id})', flush=True)
    if dry_run:
        return

    backup = prepare_backup(root)
    saved = Path(tempfile.mkdtemp(prefix='aurora-retag-', dir='/var/backups'))
    archive_path = saved / 'config.tar.gz'
    originals = {path: (root / path).read_bytes() for path in files}
    with tarfile.open(archive_path, 'w:gz') as archive:
        for path in files:
            archive.add(root / path, arcname=path.as_posix())
    with tarfile.open(archive_path, 'r:gz') as archive:
        for path, content in originals.items():
            with archive.extractfile(path.as_posix()) as entry:
                if entry.read() != content:
                    raise RuntimeError('A cópia de retorno não confere.')
    with archive_path.open('rb') as archive:
        digest = hashlib.file_digest(archive, 'sha256').hexdigest()
    (saved / 'SHA256SUMS').write_text(f'{digest}  {archive_path.name}\n', encoding='utf-8')
    with archive_path.open('rb') as archive:
        if hashlib.file_digest(archive, 'sha256').hexdigest() != digest:
            raise RuntimeError('O SHA-256 da cópia de retorno divergiu.')
    print(f'Backup e restauração: {backup}. Retorno: {saved}', flush=True)

    run('docker', 'image', 'tag', image_id, tag)
    try:
        (root / overlay).write_bytes(files[overlay])
        recreate_services(name)
        details = retag_container(name, image_id)
        if details['Config']['Image'] != tag:
            raise RuntimeError('O contêiner não está usando a tag padronizada.')
        deployment_health()
        (root / version_file).write_bytes(files[version_file])
    except (Exception, KeyboardInterrupt):
        for path, content in originals.items():
            (root / path).write_bytes(content)
        recreate_services(name)
        retag_container(name, image_id)
        raise
    print(f'Retag validada: {name} ({tag}).', flush=True)


def main():
    import fcntl

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--package', type=Path, help='Diretório da release com SHA256SUMS')
    parser.add_argument('--manifest-sha256', help='SHA-256 publicado para o manifesto do pacote')
    parser.add_argument('--retag-image-id', help='ID SHA-256 original para retag por pacote da 6.1')
    parser.add_argument('--bootstrap-overlay', action='store_true', help='Ativa um novo serviço isolado sem alterar VERSION')
    parser.add_argument('--reapply', action='store_true', help='Reaplica a mesma versão por pacote, com backup e retorno')
    parser.add_argument('services', nargs='+')
    parser.add_argument('version')
    args = parser.parse_args()
    if not re.fullmatch(r'\d+\.\d+\.\d+', args.version):
        parser.error('Use uma versão no formato X.Y.Z.')
    if any(not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9_.-]*', name) for name in args.services):
        parser.error('Nome de serviço inválido.')
    if bool(args.package) != bool(args.manifest_sha256):
        parser.error('--package e --manifest-sha256 devem ser usados juntos.')
    if args.bootstrap_overlay and (not args.package or len(args.services) != 1):
        parser.error('--bootstrap-overlay exige um pacote e exatamente um serviço.')
    if args.retag_image_id and (not args.package or args.bootstrap_overlay or len(args.services) != 1
                                 or not re.fullmatch(r'sha256:[a-f0-9]{64}', args.retag_image_id)):
        parser.error('--retag-image-id exige um pacote, um serviço e um ID SHA-256 completo.')
    if args.reapply and (not args.package or args.bootstrap_overlay or args.retag_image_id
                         or SEPARATE_PROJECTS.intersection(args.services)):
        parser.error('--reapply exige um pacote de serviços do projeto principal.')
    if args.manifest_sha256 and not re.fullmatch(r'[a-f0-9]{64}', args.manifest_sha256):
        parser.error('SHA-256 do manifesto inválido.')
    package = args.package.resolve() if args.package else None
    root = Path(__file__).resolve().parents[1]
    os.chdir(root)
    try:
        lock_path = (root / 'data' / '.aurora-deploy.lock' if package else
                     run('git', 'rev-parse', '--git-path', 'aurora-deploy.lock', capture=True))
        with open(lock_path, 'a', encoding='utf-8') as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError as error:
                raise RuntimeError('Outra implantação está em andamento.') from error
            signal.signal(signal.SIGTERM, signal.getsignal(signal.SIGINT))
            names = tuple(dict.fromkeys(args.services))
            if args.retag_image_id:
                deploy_retag(root, names[0], args.version, args.dry_run, package,
                             args.manifest_sha256, args.retag_image_id)
            elif args.bootstrap_overlay:
                bootstrap_overlay(root, names[0], args.version, args.dry_run, package, args.manifest_sha256)
            elif package and SEPARATE_PROJECTS.intersection(names):
                if len(names) != 1:
                    raise RuntimeError('Selecione um único projeto separado por pacote.')
                deploy_separate_project(root, names[0], args.version, args.dry_run, package, args.manifest_sha256)
            elif package:
                deploy_package(root, names, args.version, args.dry_run, package, args.manifest_sha256, reapply=args.reapply)
            else:
                deploy(root, names, args.version, args.dry_run)
    except (OSError, ValueError, KeyError, RuntimeError, subprocess.CalledProcessError) as error:
        parser.exit(1, f'Implantação interrompida: {error}\n')


if __name__ == '__main__':
    main()
