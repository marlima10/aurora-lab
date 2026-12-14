"""Central usernames and salted password hashes."""
import hashlib
import hmac
import re
import secrets
import sqlite3
import time
from contextlib import contextmanager
from pathlib import Path

APPS = ('portal', 'mealie', 'actual', 'opengym', 'homeassistant', 'cockpit')
ADMIN_EMAIL = 'aurora@server.local'
SESSION_SECONDS = 12 * 3600


class AccessError(ValueError):
    pass


def username(value):
    if not isinstance(value, str) or not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9._-]{1,63}', value):
        raise ValueError('Use de 2 a 64 caracteres no usuário.')
    return value.lower()


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def password_digest(password, salt):
    return hashlib.scrypt(password.encode(), salt=salt, n=32768, r=8, p=1, maxmem=64 * 1024 * 1024).hex()


def password_record(password):
    if not isinstance(password, str) or not 12 <= len(password) <= 256:
        raise ValueError('A senha deve ter de 12 a 256 caracteres.')
    salt = secrets.token_bytes(16)
    return salt.hex() + ':' + password_digest(password, salt)



class Store:
    def __init__(self, path, clock=time.time, administrators=()):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.clock = clock
        self.administrators = frozenset(username(account) for account in administrators)
        with self.db() as db:
            db.executescript('''
                CREATE TABLE IF NOT EXISTS users (
                    email TEXT PRIMARY KEY, key_hash TEXT NOT NULL, enabled INTEGER NOT NULL,
                    generation INTEGER NOT NULL DEFAULT 1, created INTEGER NOT NULL);
                CREATE TABLE IF NOT EXISTS grants (
                    email TEXT NOT NULL REFERENCES users(email), app TEXT NOT NULL,
                    identity TEXT NOT NULL, PRIMARY KEY(email, app));
                CREATE TABLE IF NOT EXISTS sessions (
                    hash TEXT PRIMARY KEY, email TEXT NOT NULL REFERENCES users(email),
                    csrf TEXT NOT NULL, expires INTEGER NOT NULL, generation INTEGER NOT NULL);
                CREATE TABLE IF NOT EXISTS audit (
                    id INTEGER PRIMARY KEY, stamp INTEGER NOT NULL, actor TEXT NOT NULL,
                    action TEXT NOT NULL, target TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS attempts (
                    hash TEXT PRIMARY KEY, count INTEGER NOT NULL, until INTEGER NOT NULL);
            ''')
            # Migration 1 preserves existing hashes, sessions and native mappings.
            db.execute('BEGIN IMMEDIATE')
            db.execute('CREATE TABLE IF NOT EXISTS schema_migrations (version INTEGER PRIMARY KEY, applied INTEGER NOT NULL)')
            if not db.execute('SELECT 1 FROM schema_migrations WHERE version=1').fetchone():
                columns = {row['name'] for row in db.execute('PRAGMA table_info(users)')}
                if 'deleted' not in columns:
                    db.execute('ALTER TABLE users ADD COLUMN deleted INTEGER NOT NULL DEFAULT 0')
                db.execute('INSERT INTO schema_migrations VALUES(1,?)', (int(self.clock()),))
            # Remove retired applications without rotating keys or changing other grants.
            if not db.execute('SELECT 1 FROM schema_migrations WHERE version=2').fetchone():
                db.execute("DELETE FROM grants WHERE app IN ('homeassistant','homeboard')")
                db.execute('INSERT INTO schema_migrations VALUES(2,?)', (int(self.clock()),))
            if not db.execute('SELECT 1 FROM schema_migrations WHERE version=3').fetchone():
                db.execute("DELETE FROM grants WHERE app='octoprint'")
                db.execute('INSERT INTO schema_migrations VALUES(3,?)', (int(self.clock()),))
            if not db.execute('SELECT 1 FROM schema_migrations WHERE version=4').fetchone():
                db.execute('ALTER TABLE users ADD COLUMN username TEXT')
                db.execute('ALTER TABLE users ADD COLUMN password_hash TEXT')
                db.execute('CREATE UNIQUE INDEX users_username ON users(username)')
                db.execute("UPDATE users SET username='aurora' WHERE email=?", (ADMIN_EMAIL,))
                for row in db.execute('SELECT email FROM users WHERE username IS NULL ORDER BY email').fetchall():
                    base = re.sub(r'[^a-z0-9._-]', '-', row['email'].split('@')[0].lower()).strip('.-_')[:50] or 'usuario'
                    base = base if len(base) >= 2 else base + '0'
                    alias, suffix = base, 2
                    while db.execute('SELECT 1 FROM users WHERE username=?', (alias,)).fetchone():
                        alias = f'{base}-{suffix}'
                        suffix += 1
                    db.execute('UPDATE users SET username=? WHERE email=?', (alias, row['email']))
                db.execute('INSERT INTO schema_migrations VALUES(4,?)', (int(self.clock()),))
            if not db.execute('SELECT 1 FROM schema_migrations WHERE version=5').fetchone():
                db.execute("DELETE FROM grants WHERE app='manyfold'")
                db.execute('INSERT INTO schema_migrations VALUES(5,?)', (int(self.clock()),))
        self.path.chmod(0o600)

    @contextmanager
    def db(self):
        db = sqlite3.connect(self.path, timeout=10)
        db.row_factory = sqlite3.Row
        db.execute('PRAGMA foreign_keys=ON')
        try:
            db.execute('BEGIN IMMEDIATE')
            yield db
            db.commit()
        except BaseException:
            db.rollback()
            raise
        finally:
            db.close()

    def audit(self, db, actor, action, target):
        db.execute('INSERT INTO audit(stamp,actor,action,target) VALUES(?,?,?,?)', (int(self.clock()), actor, action, target))

    def initialize(self, password):
        encoded = password_record(password)
        with self.db() as db:
            if db.execute('SELECT 1 FROM users LIMIT 1').fetchone():
                raise AccessError('Instalação já inicializada; não alterada.')
            db.execute('INSERT INTO users(email,key_hash,username,password_hash,enabled,generation,created) VALUES(?,?,?,?,1,1,?)',
                       (ADMIN_EMAIL, '', 'aurora', encoded, int(self.clock())))
            db.execute('INSERT INTO grants VALUES(?,?,?)', (ADMIN_EMAIL, 'portal', ADMIN_EMAIL))
            self.audit(db, 'local-bootstrap', 'initialize', ADMIN_EMAIL)

    def set_admin_password(self, password):
        encoded = password_record(password)
        with self.db() as db:
            self.require_admin(db, ADMIN_EMAIL)
            db.execute("UPDATE users SET password_hash=?,key_hash='',generation=generation+1 WHERE email=?",
                       (encoded, ADMIN_EMAIL))
            db.execute('DELETE FROM sessions WHERE email=?', (ADMIN_EMAIL,))
            self.audit(db, 'local-bootstrap', 'password-reset', ADMIN_EMAIL)

    def authenticate(self, account, password, client):
        account = username(account)
        valid = isinstance(password, str) and 12 <= len(password) <= 256
        now = int(self.clock())
        failure = False
        with self.db() as db:
            db.execute('DELETE FROM sessions WHERE expires<=?', (now,))
            db.execute('DELETE FROM attempts WHERE until<=?', (now,))
            buckets = [digest('ip:' + client), digest('username:' + account)]
            for bucket in buckets:
                attempt = db.execute('SELECT count FROM attempts WHERE hash=?', (bucket,)).fetchone()
                if attempt and attempt['count'] >= 8:
                    raise AccessError('Muitas tentativas. Aguarde 15 minutos.')
            user = db.execute('SELECT * FROM users WHERE username=?', (account,)).fetchone()
            stored = user['password_hash'] if user else None
            salt, expected = stored.split(':', 1) if stored else ('00' * 16, '00' * 64)
            accepted = hmac.compare_digest(expected, password_digest(password if valid else 'invalid', bytes.fromhex(salt)))
            if not (valid and user and stored and user['enabled'] and not user['deleted'] and accepted):
                for bucket in buckets:
                    db.execute('INSERT INTO attempts VALUES(?,1,?) ON CONFLICT(hash) DO UPDATE SET count=count+1', (bucket, now + 900))
                failure = True
            else:
                for bucket in buckets:
                    db.execute('DELETE FROM attempts WHERE hash=?', (bucket,))
                token, csrf = secrets.token_urlsafe(48), secrets.token_urlsafe(32)
                address = user['email']
                db.execute('INSERT INTO sessions VALUES(?,?,?,?,?)', (digest(token), address, csrf, now + SESSION_SECONDS, user['generation']))
                self.audit(db, address, 'login', address)
        if failure:
            raise AccessError('Usuário ou senha inválidos.')
        return token, csrf


    def session(self, token):
        if not isinstance(token, str) or not re.fullmatch(r'[A-Za-z0-9_-]{64}', token):
            raise AccessError('Autenticação necessária.')
        with self.db() as db:
            row = db.execute('''SELECT u.email,u.username,s.csrf,s.expires FROM sessions s JOIN users u ON s.email=u.email
                WHERE s.hash=? AND s.expires>? AND u.enabled=1 AND u.deleted=0 AND s.generation=u.generation''',
                (digest(token), int(self.clock()))).fetchone()
            if not row:
                raise AccessError('Sessão expirada ou revogada.')
            grants = {r['app']: r['identity'] for r in db.execute('SELECT app,identity FROM grants WHERE email=?', (row['email'],))}
            return dict(row) | {'admin': self.is_admin(row), 'grants': grants}

    def active_app_identity(self, account, app):
        with self.db() as db:
            row = db.execute(
                'SELECT g.identity FROM grants g JOIN users u ON u.email=g.email '
                'WHERE u.email=? AND u.enabled=1 AND u.deleted=0 AND g.app=?', (account, app)).fetchone()
            return row['identity'] if row else None

    def active_opengym_identities(self):
        with self.db() as db:
            rows = db.execute("""SELECT DISTINCT gym.identity FROM grants gym
                JOIN users u ON u.email=gym.email
                JOIN grants portal ON portal.email=u.email AND portal.app='portal'
                WHERE u.enabled=1 AND u.deleted=0 AND gym.app='opengym'""")
            return [row['identity'] for row in rows]

    def logout(self, token):
        with self.db() as db:
            db.execute('DELETE FROM sessions WHERE hash=?', (digest(token),))

    def is_admin(self, user):
        return user['email'] == ADMIN_EMAIL or user['username'] in self.administrators

    def require_admin(self, db, actor):
        row = db.execute('SELECT email,username,enabled,deleted FROM users WHERE email=?', (actor,)).fetchone()
        if not row or not row['enabled'] or row['deleted'] or not self.is_admin(row):
            raise AccessError('Somente o administrador pode gerenciar acessos.')

    def protect_admin(self, actor, target, account):
        if actor != ADMIN_EMAIL and (target == ADMIN_EMAIL or account in self.administrators):
            raise AccessError('Somente a conta aurora pode alterar contas administrativas.')


    def principal(self, account):
        with self.db() as db:
            row = db.execute('SELECT email FROM users WHERE username=? AND enabled=1 AND deleted=0', (account,)).fetchone()
            return row['email'] if row else None

    def issue(self, actor, account, password, grants=None):
        account = username(account)
        if grants is not None and (not isinstance(grants, dict) or set(grants) - set(APPS)):
            raise ValueError('Aplicativo inválido.')
        for identity in (grants or {}).values():
            if not isinstance(identity, str) or not re.fullmatch(r'[A-Za-z0-9@._+\-]{1,254}', identity):
                raise ValueError('Identidade interna inválida.')
        encoded = password_record(password) if password is not None else None
        with self.db() as db:
            self.require_admin(db, actor)
            row = db.execute('SELECT email,enabled,deleted FROM users WHERE username=?', (account,)).fetchone()
            target = row['email'] if row else account
            self.protect_admin(actor, target, account)
            if 'cockpit' in (grants or {}) and target != ADMIN_EMAIL:
                raise AccessError('Cockpit reservado ao administrador.')
            if not row and encoded is None or row and (not row['enabled'] or row['deleted']) and encoded is None:
                raise ValueError('Defina uma senha para habilitar o usuário.')
            if not row:
                db.execute('INSERT INTO users(email,key_hash,username,password_hash,enabled,generation,created) VALUES(?,?,?,?,1,1,?)',
                           (target, '', account, encoded, int(self.clock())))
            else:
                db.execute("UPDATE users SET password_hash=COALESCE(?,password_hash),key_hash='',enabled=1,deleted=0,generation=generation+1 WHERE email=?",
                           (encoded, target))
                db.execute('DELETE FROM sessions WHERE email=?', (target,))
            if grants is not None:
                db.execute('DELETE FROM grants WHERE email=?', (target,))
                db.executemany('INSERT INTO grants VALUES(?,?,?)', ((target, app, identity) for app, identity in grants.items()))
            db.execute('INSERT OR IGNORE INTO grants VALUES(?,?,?)', (target, 'portal', target))
            self.audit(db, actor, 'account-updated', target)

    def disable(self, actor, account, delete=False):
        account = username(account)
        with self.db() as db:
            self.require_admin(db, actor)
            row = db.execute('SELECT email FROM users WHERE username=? AND deleted=0', (account,)).fetchone()
            if not row:
                raise ValueError('Cadastro não encontrado.')
            target = row['email']
            self.protect_admin(actor, target, account)
            if target == ADMIN_EMAIL:
                raise AccessError('O administrador inicial deve permanecer ativo.')
            db.execute('UPDATE users SET deleted=?,enabled=0,generation=generation+1 WHERE email=?', (int(delete), target))
            db.execute('DELETE FROM sessions WHERE email=?', (target,))
            self.audit(db, actor, 'delete' if delete else 'revoke', target)


    def users(self, actor):
        with self.db() as db:
            self.require_admin(db, actor)
            return [dict(row) for row in db.execute('SELECT username,enabled,generation,created,password_hash IS NOT NULL AS password_set FROM users WHERE deleted=0 ORDER BY username')]
