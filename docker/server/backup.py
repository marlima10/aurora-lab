import datetime as dt
import hashlib
import json
import os
import pathlib
import sqlite3
import tarfile
import tempfile
import time
from restore_check import BACKUP_MANIFEST, check_archive, save_report

os.umask(0o077)

def status(value):
    path=pathlib.Path('/status/fitness-backup.json')
    temp=path.with_suffix('.tmp')
    temp.write_text(json.dumps(value)); temp.chmod(0o644); temp.replace(path)

def backup():
    # A read-only WAL database may need its shared-memory files initialized by
    # the writer after reboot. Wake the native app; never ignore an active WAL.
    if os.environ.get('MANYFOLD_BACKUP_WARMUP')=='1':
        import urllib.request
        cfg=json.loads(pathlib.Path('/source/secrets/sso/apps.json').read_text())['manyfold']
        identity=next(iter(cfg['identities']))
        req=urllib.request.Request('http://manyfold:3214/models',headers={'X-Aurora-Identity':identity,'X-Aurora-Proxy-Secret':cfg['secret'],'Accept':'application/vnd.manyfold.v0+json'})
        with urllib.request.urlopen(req,timeout=30) as response: response.read(1)
    stamp=dt.datetime.now(dt.timezone.utc)
    name='auroralab-data-'+stamp.strftime('%Y%m%d-%H%M%S')+'.tar.gz'
    target=pathlib.Path('/backups')/name
    fitness_enabled = os.environ.get('BACKUP_FITNESS_ENABLED', '1') != '0'
    databases=[]
    json_files=[]
    with tempfile.TemporaryDirectory() as tmp:
        stage=pathlib.Path(tmp)
        for source in pathlib.Path('/source').rglob('*'):
            if not source.is_file() or source.suffix not in ('.db','.sqlite','.sqlite3'): continue
            with source.open('rb') as handle:
                if handle.read(16)!=b'SQLite format 3\x00': continue
            relative=source.relative_to('/source')
            dest=stage/relative
            dest.parent.mkdir(parents=True,exist_ok=True)
            src=sqlite3.connect(source.as_uri()+'?mode=ro',uri=True,timeout=30)
            dst=sqlite3.connect(str(dest)); src.backup(dst)
            if dst.execute('pragma integrity_check').fetchall()!=[('ok',)]: raise RuntimeError('Banco invalido')
            src.close(); dst.close(); databases.append(str(relative))
        for source in [*pathlib.Path('/source/opengym').rglob('*.json'), *pathlib.Path('/source/javis-app/state').rglob('*.json')]:
            if not source.is_file() or source.is_symlink(): continue
            value=source.read_bytes();json.loads(value)
            relative=source.relative_to('/source');dest=stage/relative
            dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(value);json_files.append(str(relative))
        required = {'fitness/fitness.sqlite3'} if fitness_enabled else set()
        for app in ('manyfold','mealie','actual','auth'):
            if (pathlib.Path('/source')/app).exists() and not any(db.startswith(app+'/') for db in databases): raise RuntimeError('Banco de aplicativo adicional ausente')
        if not required.issubset(databases): raise RuntimeError('Banco esperado ausente')
        partial=target.with_suffix(target.suffix+'.partial')
        with tarfile.open(partial,'w:gz') as archive:
            manifest = stage / BACKUP_MANIFEST
            manifest.write_text(json.dumps({'fitness_enabled': fitness_enabled}), encoding='utf-8')
            archive.add(manifest, arcname=BACKUP_MANIFEST, recursive=False)
            for db in databases:archive.add(stage/db,arcname='sqlite-snapshots/'+db,recursive=False)
            for item in json_files:archive.add(stage/item,arcname=item,recursive=False)
            for source in pathlib.Path('/source').rglob('*'):
                if not source.is_file() or source.is_symlink(): continue
                relative=str(source.relative_to('/source'))
                if relative == BACKUP_MANIFEST or relative in json_files: continue
                if any(relative==db or relative in (db+'-wal',db+'-shm',db+'-journal') for db in databases): continue
                archive.add(source,arcname=relative,recursive=False)
        with tarfile.open(partial,'r:gz') as archive:
            for item in json_files:json.loads(archive.extractfile(item).read())
            for db in databases:
                member=archive.extractfile('sqlite-snapshots/'+db)
                restored=stage/('verify-'+pathlib.Path(db).name)
                with restored.open('wb') as out: out.write(member.read())
                check=sqlite3.connect(restored.as_uri()+'?mode=ro',uri=True)
                if check.execute('pragma integrity_check').fetchall()!=[('ok',)]: raise RuntimeError('Banco arquivado invalido')
                check.close()
        partial.replace(target)
        digest=hashlib.file_digest(target.open('rb'),'sha256').hexdigest()
        target.with_suffix(target.suffix+'.sha256').write_text(digest+'  '+name+'\n')
        scope = ('Fitness, ' if fitness_enabled else '') + 'Prints, Samba, Tailscale, openGym, Garmin, Manyfold, Mealie, Actual Budget, autenticacao central, Javis OS/notas e codigo/configuracoes; copia local no mesmo SSD'
        status({'time':stamp.isoformat(),'status':'ok','verified':True,'file':name,'sha256':digest,'scope':scope})
    print('Backup verificado:',name,flush=True)
    # A restore failure has its own status: do not overwrite a valid backup result.
    try: result=check_archive(target,digest)
    except Exception as exc: result={'time':dt.datetime.now(dt.timezone.utc).isoformat(),'status':'error','message':type(exc).__name__,'isolated':True,'production_modified':False}
    save_report('/status/restore-check.json',result)
    print('Restauracao isolada:',result['status'],flush=True)

if __name__ == '__main__':
    while True:
        try: backup()
        except Exception as exc:
            status({'time':dt.datetime.now(dt.timezone.utc).isoformat(),'status':'error','verified':False,'message':type(exc).__name__})
            print('Falha no backup:',type(exc).__name__,flush=True)
        time.sleep(int(os.environ.get('BACKUP_INTERVAL','86400')))
