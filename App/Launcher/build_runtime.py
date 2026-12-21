"""Assemble the offline, app-specific Windows runtime. Use stock Windows CPython 3.12 x64.
Arguments: destination runtime directory and a folder of dependency notices.
No site packages, package manager, TLS modules or native extension search outside this tree.
"""
from pathlib import Path
import sys, sysconfig, shutil, zipfile, re
assert sys.version_info[:2]==(3,12) and sysconfig.get_platform()=="win-amd64"
out=Path(sys.argv[1]).absolute()
out.mkdir(exist_ok=True,parents=True)
notices=Path(sys.argv[2]).absolute()
base=Path(sys.base_prefix)
for name in ('python.exe','python312.dll','python3.dll','vcruntime140.dll','vcruntime140_1.dll','LICENSE.txt'):
    shutil.copyfile(base/name,out/name)
libraries=[name for name in ('libcrypto-3-x64.dll','libcrypto-3.dll') if (base/'DLLs'/name).is_file()]
if len(libraries)!=1:
    raise RuntimeError("Use a clean x64 CPython 3.12 distribution with the matching runtime library.")
for name in ('_hashlib.pyd',libraries[0],'_sqlite3.pyd','sqlite3.dll','_socket.pyd','_decimal.pyd',
             'unicodedata.pyd','select.pyd','_queue.pyd','_bz2.pyd','_lzma.pyd'):
    shutil.copyfile(base/'DLLs'/name,out/name)
for name in ('OpenSSL-Apache-2.0.txt','zlib.txt'):
    if (notices/name).resolve()!=(out/name).resolve():
        shutil.copyfile(notices/name,out/name)
(out/'python312._pth').write_text('python312.zip\n.\n..\n',encoding='ascii')
# A source-only standard library zip keeps the USB directory compact. No .pth hooks.
skip={'ssl','smtplib','ftplib','imaplib','nntplib','poplib','turtle','cgi','cgitb','site','pydoc','antigravity',
      'this','ensurepip','sysconfig','pdb','idlelib','codeop','code','__hello__','webbrowser-disabled'}
packages=['collections','email','encodings','html','http','importlib','json','logging','re','sqlite3','tomllib',
          'unittest','urllib','wsgiref','zipfile','concurrent']
root=base/'Lib'
sources=[p for p in root.glob('*.py') if p.stem not in skip]
for package in packages:
    sources.extend((root/package).rglob('*.py'))
with zipfile.ZipFile(out/'python312.zip','w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as archive:
    for p in sorted(sources):
        name=p.relative_to(root).as_posix()
        assert not re.search(r'(?:^|/)(sitecustomize|usercustomize|__pycache__|site-packages|test)(?:/|\.py)',name)
        assert all(v not in p.read_bytes().lower() for v in [b'openai',b'codex'])
        archive.write(p,name)
print('Python standard library files:',len(sources))

