"""Generate the Aurora LAB dependency report from upstream sources."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]
API = 'https://api.github.com'
TRIVY = 'https://github.com/aquasecurity/trivy'


def fetch(url):
    headers = {'User-Agent': 'Aurora-LAB-dependency-report'}
    if url.startswith(API + '/') and os.getenv('GH_TOKEN'):
        headers['Authorization'] = 'Bearer ' + os.environ['GH_TOKEN']
    with urlopen(Request(url, headers=headers), timeout=20) as response:
        return response.read()


def upstream(project):
    name, repo, version = project
    url = f'{API}/repos/{repo}'
    try:
        release = json.loads(fetch(url + '/releases/latest'))
        latest = f'[{release["tag_name"]}]({release["html_url"]})'
    except (OSError, ValueError, KeyError):
        latest = f'[Consulta indisponível](https://github.com/{repo}/releases)'
    return f'| {name} | `{version}` | {latest} | [Avisos do projeto](https://github.com/{repo}/security/advisories) |'


def files():
    names = subprocess.check_output(['git', 'ls-files', '-z'], cwd=ROOT).decode().split('\0')
    return [ROOT / name for name in names if name]


def docker_refs(paths):
    refs = set()
    for path in paths:
        if path.name.startswith('Dockerfile') or (path.name.startswith('compose') and path.suffix == '.yaml'):
            content = path.read_text(encoding='utf-8')
            for ref in re.findall(r'^\s*(?:FROM|image:)\s+(\S+)', content, flags=re.M):
                if ref.startswith(('python:', 'node:', 'nginx:', 'ghcr.io/actualbudget/',
                                   'ghcr.io/mealie-recipes/', 'ghcr.io/duartesantos8/')):
                    refs.add(ref)
    return sorted(refs)


def registry(ref):
    tag, _, pinned = ref.partition('@')
    if tag.startswith('ghcr.io/'):
        return f'`{ref}` · [Registro de imagens](https://github.com/orgs/{tag.split("/")[1]}/packages)'
    image, channel = tag.split(':', 1)
    url = f'https://hub.docker.com/v2/repositories/library/{image}/tags/{channel}'
    try:
        data = json.loads(fetch(url))
        digest = data.get('digest')
        if not digest:
            status = 'digest atual indisponível'
        elif not pinned:
            status = f'tag móvel com digest atual `{digest}`'
        elif digest == pinned:
            status = 'digest fixado coincide com o canal'
        else:
            status = f'canal com digest diferente `{digest}`'
    except (OSError, ValueError):
        status = 'registro indisponível'
    return f'`{ref}` · {status}. [Docker Hub]({url})'


def scan(trivy, output, mode, target, label):
    if not trivy:
        return f'- {label}. Varredura Trivy indisponível.'
    report = output / f'{mode}-{target.name if isinstance(target, Path) else re.sub(r"[^a-zA-Z0-9.-]", "-", target)}.json'
    flags = ['--image-src', 'remote', '--platform', 'linux/amd64'] if mode == 'image' else ['--include-dev-deps']
    command = [trivy, mode, '--quiet', '--timeout', '120s', '--scanners', 'vuln', '--format', 'json',
               '--output', str(report), *flags, str(target)]
    try:
        subprocess.run(command, check=True, capture_output=True, timeout=140)
        records = json.loads(report.read_text(encoding='utf-8')).get('Results') or []
    except (OSError, subprocess.SubprocessError, ValueError):
        return f'- {label}. Varredura Trivy indisponível para esta referência.'
    alerts = {(v['VulnerabilityID'], v.get('Severity', 'UNKNOWN'))
              for result in records for v in result.get('Vulnerabilities') or []}
    high = sorted(identifier for identifier, level in alerts if level in ('HIGH', 'CRITICAL'))
    links = ', '.join(f'[{identifier}](https://avd.aquasec.com/nvd/{identifier.lower()}/)'
                      if identifier.startswith('CVE-') else f'`{identifier}`' for identifier in high[:8])
    extra = f' Exemplos: {links}.' if links else ''
    return f'- {label}. {len(alerts)} avisos distintos, {len(high)} altos ou críticos.{extra} [Trivy]({TRIVY})'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--date', required=True)
    parser.add_argument('--trivy')
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)

    gym = (ROOT / 'docker/server/opengym/Dockerfile').read_text(encoding='utf-8')
    mirror = (ROOT / 'docker/server/mirror/Dockerfile').read_text(encoding='utf-8')
    gym_commit = re.search(r'fetch .* origin ([a-f0-9]{40})', gym)[1]
    mirror_commit = re.search(r'MM_COMMIT=([a-f0-9]{40})', mirror)[1]
    mealie = (ROOT / 'compose.mealie.yaml').read_text(encoding='utf-8')
    actual = (ROOT / 'compose.actual.yaml').read_text(encoding='utf-8')
    projects = [('openGym', 'DuarteSantos8/openGym', gym_commit),
                ('MagicMirror', 'MagicMirrorOrg/MagicMirror', mirror_commit),
                ('Mealie', 'mealie-recipes/mealie', re.search(r'mealie:([^@\s]+)', mealie)[1]),
                ('Actual', 'actualbudget/actual', re.search(r'actual:([^@\s]+)', actual)[1])]
    paths = files()
    refs = docker_refs(paths)
    with ThreadPoolExecutor(max_workers=8) as pool:
        versions = list(pool.map(upstream, projects))
        images = list(pool.map(registry, refs))
    lines = [f'# Dependências do Aurora LAB em {args.date}', '',
             '| Projeto | Referência fixada | Última release estável | Segurança upstream |',
             '| --- | --- | --- | --- |', *versions, '',
             'Os avisos do upstream podem abranger outras versões. Confirme a faixa afetada antes de propor uma atualização.',
             '', '## Imagens e avisos', '']
    for ref, label in zip(refs, images):
        lines.append(scan(args.trivy, output, 'image', ref, label))
    lines.extend(['', '## Dependências npm', ''])
    locks = [path for path in paths if path.name == 'package-lock.json']
    if not locks:
        lines.append('O Git do Aurora LAB não contém `package-lock.json` próprio. A verificação usa os locks dos builds upstream.')
    with tempfile.TemporaryDirectory() as work:
        for label, repo, commit, relative in [('openGym', projects[0][1], gym_commit, 'frontend/package-lock.json'),
                                               ('MagicMirror', projects[1][1], mirror_commit, 'package-lock.json')]:
            url = f'https://raw.githubusercontent.com/{repo}/{commit}/{relative}'
            directory = Path(work) / label
            directory.mkdir()
            try:
                (directory / 'package-lock.json').write_bytes(fetch(url))
            except OSError:
                lines.append(f'- {label}. [Lock indisponível]({url}).')
                continue
            lines.append(scan(args.trivy, output, 'fs', directory, f'{label} · [Lock fixado]({url})'))
        for path in locks:
            lines.append(scan(args.trivy, output, 'fs', path.parent, f'`{path.relative_to(ROOT).as_posix()}`'))
    lines.extend(['', 'Os relatórios JSON de varredura ficam junto deste resumo no artefato do workflow.'])
    (output / 'dependencias.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
