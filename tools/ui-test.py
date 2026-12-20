"""Verify a disposable launcher copy without actually opening the PC's default browser."""
from pathlib import Path
import tempfile,subprocess,os,shutil,sys
from zipfile import ZipFile

here=Path(__file__).absolute().parent
if len(sys.argv)!=2: raise SystemExit('Provide a trusted portable ZIP to test.')
root=here/'Alder Portable'
with tempfile.TemporaryDirectory(dir=here) as scratch:
    copy=Path(scratch)/root.name
    if len(sys.argv)>1:
        with ZipFile(sys.argv[1]) as z: z.extractall(scratch)
    else:
        shutil.copytree(root,copy)
    app=copy/'App'
    launcher=app/'Launcher'
    src=launcher/'Launcher.cs'
    contents=src.read_text(encoding='utf-8')
    needle='Process.Start(new ProcessStartInfo(url){UseShellExecute=true});'
    assert needle in contents
    src.write_text(contents.replace(needle,'Console.WriteLine(url); Console.Out.Flush();'),encoding='utf-8')
    csc=Path(os.environ['SYSTEMROOT'])/'Microsoft.NET/Framework64/v4.0.30319/csc.exe'
    subprocess.run([str(csc),'/nologo','/codepage:65001','/target:exe','/platform:x64','/optimize+','/debug-',
                    '/win32icon:'+str(launcher/'Alder.ico'),'/reference:System.Windows.Forms.dll','/reference:System.Drawing.dll',
                    '/out:'+str(copy/'WindowQA.exe'),'/main:TestApplication',str(src),str(here/'window-test.cs')],check=True)
    e2e=(app/'tests/browser.cjs').read_text(encoding='utf8')
    e2e=e2e[:e2e.index('const server=spawn')]+"""const server=spawn(path.resolve('../WindowQA.exe'),[],{windowsHide:true,env:{...process.env,
      PATH:process.env.SystemRoot+'\\\\\\\\System32;'+process.env.SystemRoot,PYTHONPATH:'Z:\\\\\\\\missing',PYTHONHOME:'Z:\\\\\\\\missing'}})
"""+e2e[e2e.index('server.stderr.pipe'):]
    e2e=e2e[:e2e.index('.finally(async()=>')]+""".finally(async()=>{
       await browser?.close()
       fs.writeFileSync('finish-test','done')
       const status=await new Promise(resolve=>server.once('exit',resolve))
       assert.equal(status,0)
       assert.ok(fs.readdirSync('../Backups').some(f=>f.endsWith('.sqlite3')))
       fs.rmdirSync(tmp)
       console.log('PASS desktop controller launch, app in Chrome, Back up & exit button')
     })
"""
    (app/'qa.cjs').write_text(e2e,encoding='utf8')
    subprocess.run(['node','qa.cjs'],cwd=app,env=dict(os.environ,QA_SHOT=str(Path(scratch)/'window.png')),check=True,timeout=175)
