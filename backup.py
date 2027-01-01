"""Offline SQLite backup and recovery. Stop the service first."""

import sqlite3, sys, os, time
from pathlib import Path

db = Path(os.getenv("SHIELD_DIR", "data")) / "shield.db"
mode, file = sys.argv[1:]
src, dst = {"save": (db, Path(file)), "restore": (Path(file), db)}[mode]
if not src.is_file() or src.resolve() == dst.resolve():
    raise ValueError("Invalid source")
dst.parent.mkdir(exist_ok=True, parents=True)
with sqlite3.connect(src) as con:
    if con.execute("pragma integrity_check").fetchone() != ("ok",):
        raise ValueError("Corrupt backup")
    con.execute("select hash from events limit 1")
    if dst.exists():
        if mode == "save":
            raise FileExistsError(dst)
        dst.rename(dst.with_suffix(".previous-" + str(time.time_ns())))
    with sqlite3.connect(dst) as target:
        con.backup(target)
        target.execute("delete from sessions")
print("Saved", dst)
