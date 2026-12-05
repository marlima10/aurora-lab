"""Restore a backup into a disposable directory; never starts production services."""
from contextlib import closing
import datetime as dt
import hashlib
import json
import os
import re
from pathlib import Path, PurePosixPath
import shutil
import sqlite3
import tarfile
import tempfile

MAX_BYTES = 20 * 2**30
BACKUP_MANIFEST = 'aurora-backup-manifest.json'

def check_json(data, path):
    try:
        json.loads(data)
        return False
    except json.JSONDecodeError:
        # Claude writes JSONL under .json names. This exception never applies to app/config JSON.
        if (path.parts[:2] != ('javis-claude-auth', 'telemetry')
                or not re.fullmatch(r'1p_failed_events\.[0-9a-f-]+\.[0-9a-f-]+\.json', path.name)):
            raise
        lines = [line for line in data.splitlines() if line.strip()]
        if not lines or any(not isinstance(json.loads(line), dict) for line in lines):
            raise ValueError('Telemetria JSONL invalida')
        return True

def check_archive(source, expected_sha256, probe=None):
    source=Path(source)
    with source.open('rb') as handle: digest=hashlib.file_digest(handle,'sha256').hexdigest()
    if digest != expected_sha256: raise ValueError('SHA-256 divergente')
    count=databases=jsons=jsonlines=profiles=total=0
    # Private temporary data is removed even on a failed validation/probe.
    with tempfile.TemporaryDirectory(prefix='aurora-restore-') as directory:
        root=Path(directory);root.chmod(0o700)
        with tarfile.open(source,'r:gz') as archive:
            members=archive.getmembers();seen=set()
            for member in members:
                name=member.name
                path=PurePosixPath(name)
                if path.is_absolute() or '..' in path.parts or '\\' in name or ':' in name or not (member.isfile() or member.isdir()): raise ValueError('Caminho ou tipo inseguro no backup')
                normalized=PurePosixPath(*path.parts[1:]) if path.parts and path.parts[0]=='sqlite-snapshots' else path
                key=str(normalized)
                if key in seen: raise ValueError('Caminho duplicado no backup')
                seen.add(key);total+=member.size
                if total > MAX_BYTES or member.size < 0: raise ValueError('Backup excede o limite de restauracao')
            if shutil.disk_usage(root).free < total + 128*2**20: raise ValueError('Espaco insuficiente para restaurar')
            for member in members:
                if not member.isfile(): continue
                path=PurePosixPath(member.name)
                normalized=PurePosixPath(*path.parts[1:]) if path.parts[0]=='sqlite-snapshots' else path
                dest=root.joinpath(*normalized.parts);dest.parent.mkdir(parents=True,exist_ok=True)
                with archive.extractfile(member) as src, dest.open('wb') as out:
                    os.chmod(dest,0o600);h=hashlib.sha256()
                    while chunk:=src.read(1024*1024): out.write(chunk);h.update(chunk)
                with dest.open('rb') as handle:
                    if hashlib.file_digest(handle,'sha256').hexdigest()!=h.hexdigest(): raise ValueError('Arquivo restaurado divergente')
                count+=1
                with dest.open('rb') as handle: signature=handle.read(16)
                if signature==b'SQLite format 3\x00':
                    with closing(sqlite3.connect(dest.as_uri()+'?mode=ro',uri=True)) as db:
                        if db.execute('pragma integrity_check').fetchall()!=[('ok',)]: raise ValueError('SQLite restaurado invalido')
                    databases+=1
                if dest.suffix=='.json':
                    jsonlines+=int(check_json(dest.read_bytes(),normalized));jsons+=1
                    if normalized.parts[0]=='opengym': profiles+=1
            fitness_enabled = True
            manifest = root / BACKUP_MANIFEST
            if manifest.is_file():
                metadata = json.loads(manifest.read_text(encoding='utf-8'))
                if not isinstance(metadata, dict) or type(metadata.get('fitness_enabled')) is not bool:
                    raise ValueError('Manifesto do backup invalido')
                fitness_enabled = metadata['fitness_enabled']
            if databases < 1 or profiles < 1:
                raise ValueError('Dados essenciais ausentes no backup')
            if fitness_enabled and not (root / 'fitness/fitness.sqlite3').is_file():
                raise ValueError('Banco do Fitness ausente no backup')
            apps = {}
            for app in ('manyfold','mealie','actual','auth','homeassistant'):
                if (root/'config'/('compose.'+app+'.yaml')).exists():
                    candidates=list((root/app).rglob('*'))
                    db_count=0
                    for file in candidates:
                        if file.is_file():
                            with file.open('rb') as handle:
                                if handle.read(16)==b'SQLite format 3\x00': db_count+=1
                    if db_count==0: raise ValueError('Banco adicional ausente na restauracao')
                    if app == 'homeassistant' and not (root/'homeassistant/configuration.yaml').is_file():
                        raise ValueError('Configuração do Home Assistant ausente na restauração')
                    apps[app]={'sqlite_verified':db_count}
            if (root/'config/compose.javis.yaml').exists():
                for item in ('javis-app/state/settings.json','javis-app/state/mcp_servers.json','javis-brains/auroralab/README.md'):
                    if not (root/item).is_file(): raise ValueError('Estado Javis ausente na restauracao')
                apps['javis']={'state_verified':True,'notes_verified':True}
            snapshot = root / 'opencloud-snapshot/opencloud.tar.gz'
            if snapshot.parent.is_dir():
                if not snapshot.is_file():
                    raise ValueError('Snapshot do OpenCloud ausente')
                with tarfile.open(snapshot, 'r:gz') as cloud:
                    files = set()
                    for member in cloud:
                        path = PurePosixPath(member.name)
                        if not path.parts or path.is_absolute() or '..' in path.parts or path.parts[0] not in ('config', 'data'):
                            raise ValueError('Caminho inseguro no snapshot do OpenCloud')
                        if member.isfile():
                            files.add(path)
                    if PurePosixPath('config/opencloud.yaml') not in files or not any(p.parts[0] == 'data' for p in files):
                        raise ValueError('Configuração ou dados ausentes no snapshot do OpenCloud')
                apps['opencloud'] = {'snapshot_verified': True}
            probe_result=probe(root) if probe else None
        return {'time':dt.datetime.now(dt.timezone.utc).isoformat(),'status':'ok','archive':source.name,'sha256':digest,'files_verified':count,'bytes_restored':total,'sqlite_verified':databases,'json_verified':jsons,'jsonl_verified':jsonlines,'opengym_json_verified':profiles,'isolated':True,'production_modified':False,'apps_verified':apps,'application_probe':probe_result,'scope':'Restauracao descartavel dos arquivos, SQLite e JSON; nao testa hardware, VPN ou todos os servicos.'}

def save_report(path, report):
    path=Path(path);tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps(report,ensure_ascii=False),encoding='utf-8');tmp.chmod(0o644);tmp.replace(path)

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('archive');parser.add_argument('sha256');parser.add_argument('--report',required=True);args=parser.parse_args()
    os.umask(0o077)
    try: report=check_archive(args.archive,args.sha256)
    except Exception as exc: report={'time':dt.datetime.now(dt.timezone.utc).isoformat(),'status':'error','message':type(exc).__name__,'isolated':True,'production_modified':False}
    save_report(args.report,report)
    print(json.dumps(report,ensure_ascii=False))
    raise SystemExit(0 if report['status']=='ok' else 1)
