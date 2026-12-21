"""Check a preserved release or build a disposable Windows x64 package from source."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import sys
import sysconfig
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
NAME = "Alder-Bookkeeping-0.4.1-Portable-Windows-x64.zip"
PREFIX = "Alder Portable/"
FILES = json.loads((ROOT / "packaging/release-files.json").read_text(encoding="utf-8"))
def original_digest():
    return next(line.split()[0] for line in (ROOT / "SHA256SUMS.txt").read_text().splitlines()
                if line.split()[-1] == NAME)

LAYOUT = {
    "App/LICENSE": "LICENSE", "App/COPYING": "COPYING",
    "Books/About your books.txt": "packaging/About-your-books.txt",
    "Backups/Recovery.txt": "packaging/Recovery.txt",
    "Start Here.txt": "packaging/Start-Here.txt",
    "Alder-Bookkeeping-Guide-0.4.1.html": "docs/Alder-Bookkeeping-Guide-0.4.1.html",
    "App/Runtime/LICENSE.txt": "packaging/notices/LICENSE.txt",
    "App/Runtime/OpenSSL-Apache-2.0.txt": "packaging/notices/OpenSSL-Apache-2.0.txt",
    "App/Runtime/zlib.txt": "packaging/notices/zlib.txt",
}


def source(name):
    if name in LAYOUT:
        return ROOT / LAYOUT[name]
    if name.startswith("App/Runtime/") or name in ("Alder Books.exe", "App/Launcher/RateReader.exe"):
        return None
    if not name.startswith("App/") or ".." in PurePosixPath(name).parts or "\\" in name or ":" in name:
        raise ValueError(f"Unexpected file in release list: {name}")
    return ROOT / name


def digest(content):
    return hashlib.sha256(content).hexdigest()


def check_sources():
    count = 0
    for name, expected in FILES.items():
        path = source(name)
        if path is not None:
            if digest(path.read_bytes()) != expected:
                raise ValueError(f"Source differs from 0.4.1: {path}")
            count += 1
    print(f"Verified {count} source files, templates, guide and notices.")


def inspect_zip(path, original):
    if original and digest(path.read_bytes()) != original_digest():
        raise ValueError("Archive SHA-256 differs from the original release.")
    with zipfile.ZipFile(path) as z:
        if sorted(z.namelist()) != sorted(PREFIX + name for name in FILES):
            raise ValueError("Unexpected, duplicate or missing files.")
        for name, expected in FILES.items():
            raw = z.read(PREFIX + name)
            if original and digest(raw) != expected:
                raise ValueError(f"Unexpected file digest: {name}")
            src = source(name)
            if src and src.read_bytes() != raw:
                raise ValueError(f"Package differs from source: {name}")
    print(f"Verified {len(FILES)} archive entries. SHA-256 {digest(path.read_bytes())}")


def build():
    if sys.platform != "win32" or sys.version_info[:2] != (3, 12) or sysconfig.get_platform() != "win-amd64":
        raise SystemExit("Use 64-bit Windows CPython 3.12 with the standard library.")
    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    out = dist / NAME.replace(".zip", "-local.zip")
    if out.exists():
        raise SystemExit(f"Move the previous build first. It remains at {out}")
    with tempfile.TemporaryDirectory() as work:
        bundle = Path(work) / "Alder Portable"
        for name in FILES:
            src = source(name)
            if src and not name.startswith("App/Runtime/"):
                dst = bundle / name
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(src, dst)
        app = bundle / "App"
        launcher = app / "Launcher"
        runtime = app / "Runtime"
        subprocess.run([sys.executable, "-I", "-B", "build_runtime.py", str(runtime),
                        str(ROOT / "packaging/notices")], cwd=launcher, check=True)
        subprocess.run([os.environ["COMSPEC"], "/d", "/c", "Rebuild.cmd"], cwd=launcher, check=True)
        current = {f.relative_to(bundle).as_posix() for f in bundle.rglob("*") if f.is_file()}
        if current != set(FILES):
            raise ValueError(f"Review the file list before packaging: {sorted(current ^ set(FILES))}")
        archive = Path(work) / NAME
        with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
            for name in sorted(FILES):
                z.write(bundle / name, PREFIX + name)
        inspect_zip(archive, original=False)
        subprocess.run([str(runtime / "python.exe"), "-I", "-B", "-S", "-X", "utf8",
                        "-m", "unittest", "discover", "-q"], cwd=app, check=True)
        subprocess.run([sys.executable, "-B", "tests/portable_test.py", str(archive)], cwd=app, check=True)
        with archive.open("rb") as src, out.open("xb") as dst:
            shutil.copyfileobj(src, dst)
        print(f"Local evaluation build: {out}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    options = parser.add_mutually_exclusive_group()
    options.add_argument("--verify", type=Path, metavar="ZIP", help="Check the original release and local source.")
    options.add_argument("--build", action="store_true", help="Build and test a fresh local portable ZIP.")
    args = parser.parse_args()
    if args.build:
        build()
    else:
        check_sources()
        if args.verify:
            inspect_zip(args.verify, original=True)

