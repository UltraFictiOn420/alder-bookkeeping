"""Portable acceptance test. Operates only on a new, disposable copy."""
from pathlib import Path
from contextlib import closing
from http.cookiejar import CookieJar
import hashlib,json,os,secrets,shutil,sqlite3,subprocess,sys,tempfile,urllib.request,urllib.error
from zipfile import ZipFile

def child_env():
    env=os.environ.copy()
    env['PATH']=env['SYSTEMROOT']+r'\System32;'+env['SYSTEMROOT']
    env['PYTHONHOME']=r'Z:\not-an-interpreter'
    env['PYTHONPATH']=r'Z:\no-python'
    env['PYTHONDONTWRITEBYTECODE']='1'
    return env

def python_exe(root):
    return root/'App'/'Runtime'/'python.exe'

def launch(root):
    proc=subprocess.Popen([str(python_exe(root)),'-I','-B','-S','-X','utf8',str(root/'App'/'portable.py')],
          cwd=str(root.parent),stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,encoding='utf8',
          env=child_env(),creationflags=subprocess.CREATE_NO_WINDOW)
    line=proc.stdout.readline().strip()
    if not line.startswith('READY '):
        print('Launch error:',line,proc.stderr.read())
        raise RuntimeError(line)
    return proc,line.split(' ')[1].rstrip('/')

def terminate_server(proc):
    stdout,stderr=proc.communicate("STOP\n",timeout=32)
    assert proc.returncode==0 and "SAVED " in stdout,(proc.returncode,stdout,stderr)
    print("Closed with verified snapshot",flush=True)

def http(url,session=None):
    if session is None:
        session=urllib.request.build_opener(urllib.request.ProxyHandler({}),urllib.request.HTTPCookieProcessor(CookieJar()))
    def api(action,**args):
        req=urllib.request.Request(url+'/api',json.dumps(dict(action=action,request=secrets.token_hex(12),**args)).encode(),
                 headers={'Origin':url,'X-Alder':'1','Content-Type':'application/json'})
        with session.open(req,timeout=10) as res:
            return json.loads(res.read())
    return api,session

def check_launcher(root):
    opts=dict(cwd=str(root.parent),timeout=36,env=child_env(),creationflags=subprocess.CREATE_NO_WINDOW)
    output=subprocess.run([str(root/'Alder Books.exe'),'--check'],**opts)
    assert output.returncode==0,output.returncode
    print("PASS Windows executable, isolated runtime, loopback HTTP, manual backup and shutdown",flush=True)

def smoke(root,target):
    check_launcher(root)
    proc,url=launch(root)
    try:
        api,session=http(url)
        assert api('session')['setup']
        credentials=dict(name="demo.owner",password=secrets.token_hex(18))
        api('setup',**credentials)
        book=api("create",name="Mobility Test",country="CA",currency="CAD",framework="ASPE",region="AB",
                 structure="Corporation",fiscal="1")["book"]
        j=api('journal',book=book,kind="Opening",day="2025-01-01",memo="Verified deposit",lines=[
            dict(code="1000",debit="813.27"),dict(code="3000",credit="813.27")])['journal']
        blob='JVBERi0xLjQgdGVzdA=='
        upload=api('upload',book=book,name="sample.pdf",category="Receipt",journal=j,bytes=blob)['event']
        practice=api('practice',scenario='Studio')['book']
        draft=api('saveWork',book=book,kind='Invoice',fields={'ref':'SAVE-ME'},items=[])
        assert api('answer',book=practice,id=1,answer=2)['correct']
        proc.stdin.write("BACKUP\n");proc.stdin.flush()
        notice=proc.stdout.readline()
        assert notice.startswith('BACKUP '),notice
        with closing(sqlite3.connect(root/'Backups'/notice.split()[1])) as check:
            assert check.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
            assert check.execute('SELECT count(*) FROM sessions').fetchone()[0]==0
            assert check.execute('SELECT count(*) FROM files f JOIN events e ON e.id=f.event WHERE e.book=?',(book,)).fetchone()[0]==1
            assert check.execute('SELECT count(*) FROM files f JOIN events e ON e.id=f.event WHERE e.book=?',(practice,)).fetchone()[0]>=20
            assert check.execute('SELECT id FROM unfinished WHERE book=?',(book,)).fetchone()[0]==draft['workId']
        second=subprocess.run([str(python_exe(root)),'-I','-B','-S',str(root/'App'/'portable.py')],
             input=b'STOP\n',capture_output=True,timeout=10,env=child_env(),creationflags=subprocess.CREATE_NO_WINDOW)
        assert second.returncode!=0 and b'already running' in second.stdout,(second.stdout,second.stderr)
        print('PASS account, ledger, evidence, learning progress, backup, duplicate-instance guard',flush=True)
    finally:
        terminate_server(proc)
    db=root/'Books'/'Alder.sqlite3'
    assert not (root/'Books'/'Alder.sqlite3-journal').exists()
    with closing(sqlite3.connect(db)) as check:
        assert check.execute('SELECT count(*) FROM sessions').fetchone()[0]==0
    shutil.copytree(root,target)
    proc,url=launch(target)
    try:
        api,_=http(url,session)
        assert api('session')=={'setup':False,'user':None}
        api('login',**credentials)
        status=api('state',book=book,start='2025-01-01',end='2025-12-31')
        assert status['stats']['cash']==81327
        assert status['unfinished'][0]['fields']['ref']=='SAVE-ME'
        training=api('state',book=practice,start='2025-01-01',end='2025-12-31')
        assert {x['fields']['ref'] for x in training['unfinished']}=={'JD-DRAFT1','JD-DRAFT2'}
        assert len(training['payday']['staff'])==5
        api('discardWork',book=book,**draft)
        print('PASS draft backup, portability and company separation')
        assert api('download',id=upload,book=book)['bytes']==blob
        assert api('state',book=practice,start='2020-01-01',end='2040-01-01')['lessons'][0]['passed']
        print("PASS second location, fresh sign-in, balance, evidence bytes and lesson progress preserved",flush=True)
    finally:
        terminate_server(proc)
    check_launcher(target)
    (target/'Books'/'Alder.sqlite3').rename(target/'Books'/'original.sqlite3')
    missing=subprocess.run([str(python_exe(target)),'-I','-B','-S',str(target/'App'/'portable.py')],
            input=b'STOP\n',capture_output=True,timeout=12,env=child_env(),creationflags=subprocess.CREATE_NO_WINDOW)
    assert b'ledger is missing' in missing.stdout,missing.stdout
    assert not (target/'Books'/'Alder.sqlite3').exists()
    print("PASS refuses to silently create a blank replacement for missing books",flush=True)

def run(source):
    with tempfile.TemporaryDirectory(dir=Path.cwd(),prefix='drive-') as container:
        folder=Path(container)
        first=folder/'Alder Portable'
        if source.is_dir():
            shutil.copytree(source,first)
        else:
            with ZipFile(source) as archive:
                assert archive.testzip() is None
                assert all(not n.endswith(('.sqlite3','.lock','.pyc')) for n in archive.namelist())
                archive.extractall(folder)
        assert (first/'Books').is_dir() and (first/'Backups').is_dir()
        smoke(first,folder/'Québec & Co 2026'/'USB Copy')
if __name__=='__main__':
    run(Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path('Alder Portable').resolve())

