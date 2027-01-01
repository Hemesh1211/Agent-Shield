import os, sqlite3, subprocess, sys, tempfile
from pathlib import Path
from vault import save, restore, decrypt
import pytest
from cryptography.exceptions import InvalidTag


def test_upgrade(tmp_path):
    # Run in an isolated process so the application never opens a developer's database.
    subprocess.run(
        [sys.executable, "upgrade_check.py"],
        env={**os.environ, "SHIELD_DIR": str(tmp_path)},
        check=True,
    )
    src = tmp_path / "shield.db"
    from migrate import migrate

    copy = tmp_path / "new/shield.db"
    migrate(src, copy)
    with pytest.raises(FileExistsError):
        migrate(src, copy)
    with sqlite3.connect(copy) as db:
        assert db.execute("select count(*) from sessions").fetchone()[0] == 0
    archive = tmp_path / "archive.asvault"
    password = "temporary-local-test-only"
    save(src, archive, password)
    with pytest.raises(InvalidTag):
        decrypt(archive.read_bytes(), password + "x")
    with pytest.raises(InvalidTag):
        decrypt(
            archive.read_bytes()[:-1] + bytes([archive.read_bytes()[-1] ^ 1]), password
        )
    restore(archive, tmp_path / "copy", password)
    with sqlite3.connect(tmp_path / "copy/shield.db") as db:
        assert db.execute("select count(*) from sessions").fetchone()[0] == 0
        assert db.execute("select count(*) from users").fetchone()[0] == 4


def test_data():
    import csv

    with open("stress.csv", encoding="utf8") as f:
        rows = list(csv.DictReader(f))
    assert len(set(r["text"] for r in rows)) == 540
