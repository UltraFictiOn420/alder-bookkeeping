"""Exercise a format-3 upgrade and a real downgrade refusal with disposable test data."""
import hashlib, secrets, shutil, sqlite3, subprocess, sys, tempfile
from contextlib import closing
from pathlib import Path
from zipfile import ZipFile
from portable_test import launch, terminate_server, http, child_env, python_exe


def check(previous, current):
    with tempfile.TemporaryDirectory() as folder:
        def extract(which, archive):
            where = Path(folder) / which
            with ZipFile(archive) as z:
                assert z.testzip() is None
                z.extractall(where)
            return where / "Alder Portable"

        old, new = extract("old", previous), extract("new", current)
        credentials = dict(name="format.test", password=secrets.token_hex(18))
        dates = dict(start="2020-01-01", end="2040-01-01")
        proc, url = launch(old)
        try:
            api, _ = http(url)
            api("setup", **credentials)
            company = api("practice", scenario="Studio")["book"]
            original = api("state", book=company, **dates)
        finally:
            terminate_server(proc)
        source = old / "Books/Alder.sqlite3"
        db = new / "Books/Alder.sqlite3"
        digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
        old_hash = digest(source)
        shutil.copyfile(source, db)
        for _ in range(2):
            proc, url = launch(new)
            try:
                api, _ = http(url)
                api("login", **credentials)
                now = api("state", book=company, **dates)
                assert now["lines"] == original["lines"]
                assert len(now["staff"]) == len(original["staff"])
                assert now["unfinished"] == original["unfinished"]
            finally:
                terminate_server(proc)
        checkpoint, = db.parent.glob("Before-Alder-050-*.sqlite3")
        for path, version in [(checkpoint, 3), (db, 4)]:
            with closing(sqlite3.connect(path)) as conn:
                assert conn.execute("PRAGMA user_version").fetchone()[0] == version
                assert conn.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
        disposable = Path(folder) / "downgrade.sqlite3"
        shutil.copyfile(db, disposable)
        before = digest(disposable)
        result = subprocess.run([str(python_exe(old)), "-I", "-B", "-S", "-X", "utf8",
            str(old / "App/run.py"), "--db", str(disposable), "--port", "0"],
            env=child_env(), capture_output=True, text=True, encoding="utf8", timeout=25)
        assert result.returncode and "Unknown database version" in result.stderr, result.stderr
        assert before == digest(disposable) and old_hash == digest(source)
        print("PASS", previous.name, "preserved records, checkpoint, reopen, older reader refused, both copies unchanged")


if __name__ == "__main__":
    *older, current = [Path(p).resolve() for p in sys.argv[1:]]
    assert older
    for path in older:
        check(path, current)
