"""Build disposable source fixtures for older readers. No installed ledgers are used."""
from pathlib import Path
import os, shutil, subprocess, sys, tempfile
from zipfile import ZipFile,ZIP_DEFLATED

root=Path(__file__).resolve().parents[1]


def build(temp, label, src, runtime):
    package=temp/label/"Alder Portable"
    app=package/"App"
    shutil.copytree(src/"App",app,ignore=shutil.ignore_patterns("__pycache__","*.pyc","Runtime"))
    shutil.copytree(runtime,app/"Runtime")
    for name in ("Books","Backups"):
        (package/name).mkdir()
        (package/name/"fixture.txt").write_text("Disposable test copy",encoding="ascii")
    if src==root:
        subprocess.run([os.environ["COMSPEC"],"/d","/c","Rebuild.cmd"],cwd=app/"Launcher",check=True)
    out=temp/(label+".zip")
    with ZipFile(out,"w",ZIP_DEFLATED,compresslevel=1) as z:
        for f in package.rglob("*"):
            if f.is_file():z.write(f,f.relative_to(package.parent))
    return out


def run():
    fixtures=Path(sys.argv[1]).resolve()
    with tempfile.TemporaryDirectory() as td:
        temp=Path(td)
        runtime=temp/"Runtime"
        subprocess.run([sys.executable,"-B","App/Launcher/build_runtime.py",runtime,"packaging/notices"],cwd=root,check=True)
        old=[build(temp,tag,fixtures/tag,runtime) for tag in ("033","040","041")]
        after=Path(sys.argv[2]).resolve() if len(sys.argv)>2 else build(temp,"050",root,runtime)
        for script,archives in [("App/tests/upgrade_050.py",old[1:]), ("App/tests/upgrade_041.py",old[1:2]),
                ("App/tests/upgrade_040.py",old[:1]),("tools/ui-test.py",[])]:
            print("Testing",script,flush=True)
            subprocess.run([sys.executable,"-u","-B",script,*archives,after],cwd=root,check=True)


if __name__=="__main__":run()
