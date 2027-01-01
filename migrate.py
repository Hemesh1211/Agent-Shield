"""Copy a validated local database into a fresh installation. Old database is read-only."""

import sqlite3, sys, os, json, hashlib
from pathlib import Path


def validate(db):
    if db.execute("pragma integrity_check").fetchone() != ("ok",):
        raise ValueError("Integrity failure")
    prev = ""
    for row in db.execute("select * from events order by id"):
        prev = hashlib.sha256((prev + json.dumps(row[1:-1])).encode()).hexdigest()
        if row[-1] != prev:
            raise ValueError("Audit mismatch at " + str(row[0]))
    counts = {
        table: db.execute("select count(*) from " + table).fetchone()[0]
        for table in ("users", "jobs", "docs", "events", "policy")
    }
    if not db.execute("select count(*) from users where role='admin'").fetchone()[0]:
        raise ValueError("Missing admin")
    return counts, prev


def migrate(src, dest):
    if not src.is_file():
        raise FileNotFoundError(src)
    dest.parent.mkdir(exist_ok=True, parents=True)
    if dest.exists():
        raise FileExistsError("Destination already exists. No changes made.")
    with sqlite3.connect(src.resolve().as_uri() + "?mode=ro", uri=True) as old:
        before = validate(old)
        with dest.open("xb"):
            pass
        try:
            with sqlite3.connect(dest) as new:
                old.backup(new)
                new.execute("delete from sessions")
                if new.execute(
                    "select 1 from sqlite_master where type='table' and name='devices'"
                ).fetchone():
                    new.execute("delete from devices")
                if before != validate(new):
                    raise ValueError("Copy verification failed")
            new.close()
        except Exception:
            if "new" in locals():
                new.close()
            dest.unlink()
            raise
    print("Verified", before[0], "Active sessions cleared on copy")


if __name__ == "__main__":
    migrate(Path(sys.argv[1]), Path("data/shield.db"))
