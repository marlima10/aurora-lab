"""Copy a verified file inventory into an OpenCloud personal space."""
import argparse
import base64
from contextlib import contextmanager
import hashlib
import http.client
import json
from pathlib import Path, PurePosixPath
import socket
import sys
from urllib.parse import quote


@contextmanager
def request(host, address, username, token, method, path, body=None, **headers):
    connection = http.client.HTTPSConnection(host, 9200, timeout=90)
    # Connect to the tailnet address while validating the canonical host in TLS.
    connection._create_connection = lambda _, timeout, source: socket.create_connection(
        (address, 9200), timeout, source)
    authentication = base64.b64encode(f'{username}:{token}'.encode()).decode()
    try:
        connection.request(method, path, body, headers | {'Authorization': 'Basic ' + authentication})
        yield connection.getresponse()
    finally:
        connection.close()


def migrate(host, address, username, token, source, manifest, destination):
    source = source.resolve(strict=True)
    base = '/remote.php/webdav'

    def url(path):
        return base + '/' + '/'.join(quote(part, safe='') for part in path.parts)

    def send(method, path, body=None, **headers):
        return request(host, address, username, token, method, url(path), body, **headers)

    created = set()
    def directory(path):
        for folder in reversed((path, *path.parents)):
            if not folder.parts or folder in created:
                continue
            with send('MKCOL', folder) as reply:
                if reply.status not in (201, 405):
                    raise RuntimeError(f'Não foi possível criar a pasta (HTTP {reply.status}).')
            created.add(folder)

    def digest(handle):
        hash_value = hashlib.sha256()
        size = 0
        while chunk := handle.read(1024 * 1024):
            hash_value.update(chunk)
            size += len(chunk)
        return size, hash_value.hexdigest()

    seen = set()
    directory(destination)
    for entry in manifest:
        path = PurePosixPath(entry['path'])
        if (not path.parts or path.is_absolute() or '..' in path.parts or path in seen
                or str(path) != entry['path'] or '\\' in str(path)):
            raise ValueError('Caminho inválido ou duplicado no inventário.')
        seen.add(path)
        local = source.joinpath(*path.parts)
        if local.resolve() != local or not local.is_file():
            raise ValueError('O inventário só pode incluir arquivos regulares da pasta de origem.')
        target = destination / path
        directory(target.parent)
        with local.open('rb') as content:
            expected = (entry['bytes'], entry['sha256'])
            if digest(content) != expected:
                raise ValueError('A origem mudou depois do inventário.')
            content.seek(0)
            with send('PUT', target, content, **{
                'Content-Length': str(entry['bytes']),
                'If-None-Match': '*',
                'X-OC-Mtime': str(entry['mtime_ns'] // 1_000_000_000),
            }) as reply:
                if reply.status not in (200, 201, 204, 412):
                    raise RuntimeError(f'Envio rejeitado pelo OpenCloud (HTTP {reply.status}).')
        with send('GET', target) as reply:
            if reply.status != 200 or digest(reply) != expected:
                raise RuntimeError('A cópia no OpenCloud diverge do inventário.')
    return len(seen)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('host')
    parser.add_argument('address')
    parser.add_argument('username')
    parser.add_argument('source', type=Path)
    parser.add_argument('inventory', type=Path)
    parser.add_argument('destination', type=PurePosixPath)
    args = parser.parse_args()
    if (not args.host.endswith('.ts.net') or args.destination.is_absolute()
            or not args.destination.parts or '..' in args.destination.parts):
        parser.error('Informe o host privado e uma pasta relativa no OpenCloud.')
    token = sys.stdin.readline().strip()
    if not token:
        parser.error('O token temporário do usuário deve chegar pela entrada padrão.')
    count = migrate(args.host, args.address, args.username, token, args.source,
                    json.loads(args.inventory.read_text(encoding='utf-8')), args.destination)
    print(f'{count} arquivos conferidos por SHA-256 no OpenCloud.')


if __name__ == '__main__':
    main()
