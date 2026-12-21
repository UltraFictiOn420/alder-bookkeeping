"""Optional Windows bridge. The native sign-in dialog owns the ODBC connection."""
import base64,sys,subprocess
from pathlib import Path
from .core import Problem,require
from .sage_files import NATIVE


def decode(output):
    direct=[]
    message=""
    for line in output.splitlines():
        label,sep,raw=line.partition(b" ")
        name=label.decode("ascii")
        require(sep and (name in NATIVE or name=="Status"),"Unexpected response from the Sage reader.")
        content=base64.b64decode(raw,validate=True).decode("utf8")
        if name=="Status":message=content
        else:direct.append({"name":"Windows "+name+".csv","text":content})
    require(direct,"No supported lists were returned. Choose CSV exports instead.")
    return dict(files=direct,message=message)


def collect():
    exe=Path(__file__).resolve().parents[1]/"Launcher"/"SageReader.exe"
    require(sys.platform=="win32" and exe.is_file(),"Use the Windows package for direct connections or select exported records here.")
    try:
        result=subprocess.run([str(exe)],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,stdin=subprocess.DEVNULL,
            timeout=150,creationflags=subprocess.CREATE_NO_WINDOW,check=False)
    except (OSError,subprocess.SubprocessError) as exc:
        raise Problem("The Windows reader could not finish. Try a text export.") from exc
    require(result.returncode!=2,"No compatible local 64-bit Sage MySQL ODBC connection was found. Use Export Records on the Sage computer and choose the files here.")
    require(result.returncode!=3,"No Sage connection selected. Nothing was imported.")
    require(result.returncode==0,"Cannot read this Sage connection. Confirm third-party read access or use CSV files.")
    return decode(result.stdout)

