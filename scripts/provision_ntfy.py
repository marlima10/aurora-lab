"""Provision the private ntfy publisher and reader without printing credentials."""
import ctypes
import getpass
import json
import os
from pathlib import Path
import re
import secrets
import string
import sys


def password_hash(password):
    library = ctypes.CDLL('libcrypt.so.1')
    library.crypt_gensalt.argtypes = [ctypes.c_char_p, ctypes.c_ulong, ctypes.c_char_p, ctypes.c_int]
    library.crypt_gensalt.restype = ctypes.c_char_p
    library.crypt.argtypes = [ctypes.c_char_p, ctypes.c_char_p]
    library.crypt.restype = ctypes.c_char_p
    entropy = secrets.token_bytes(16)
    salt = library.crypt_gensalt(b'$2b$', 12, entropy, len(entropy))
    result = library.crypt(password.encode(), salt).decode() if salt else ''
    if not re.fullmatch(r'\$2b\$12\$[./A-Za-z0-9]{53}', result):
        raise RuntimeError('O sistema não conseguiu gerar bcrypt.')
    return result


def main():
    root, origin = Path(sys.argv[1]), sys.argv[2]
    if not re.fullmatch(r'https://[a-zA-Z0-9.-]+:8446', origin):
        raise SystemExit('Endereço privado do ntfy inválido.')
    if not sys.stdin.isatty():
        raise SystemExit('Execute a instalação em um terminal SSH interativo.')
    password = getpass.getpass('Crie a senha do usuário aurora-reader no aplicativo ntfy: ')
    if not 12 <= len(password.encode()) <= 72 or '\x00' in password:
        raise SystemExit('Use uma senha entre 12 e 72 bytes.')
    if password != getpass.getpass('Confirme a senha do ntfy: '):
        raise SystemExit('As senhas não coincidem.')
    os.umask(0o077)
    alphabet = string.ascii_lowercase + string.digits
    token = 'tk_' + ''.join(secrets.choice(alphabet) for _ in range(29))
    topic = 'aurora-alertas-' + secrets.token_hex(12)
    users = [f'aurora-publisher:{password_hash(secrets.token_urlsafe(32))}:user',
             f'aurora-reader:{password_hash(password)}:user']
    configuration = {'base-url': origin, 'auth-users': users,
                     'auth-access': [f'aurora-publisher:{topic}:wo', f'aurora-reader:{topic}:ro'],
                     'auth-tokens': [f'aurora-publisher:{token}']}
    root.mkdir(mode=0o750)
    (root / 'server.yml').write_text(json.dumps(configuration), encoding='utf-8')
    (root / 'publisher.json').write_text(json.dumps({'address': 'http://127.0.0.1:9086', 'topic': topic, 'token': token}), encoding='utf-8')
    os.chown(root / 'publisher.json', 0, 65534)
    (root / 'publisher.json').chmod(0o640)


if __name__ == '__main__':
    main()
