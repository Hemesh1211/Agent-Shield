"""Offline encrypted snapshot and isolated recovery. Passwords never appear in command arguments."""

import argparse, os, sqlite3, getpass, tempfile
from pathlib import Path
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt


def key(secret, salt):
    if len(secret) < 14:
        raise ValueError("Use 14 or more characters")
    return Scrypt(salt=salt, length=32, n=2**16, r=8, p=1).derive(secret.encode())


def encrypt(raw, secret):
    salt = os.urandom(16)
    nonce = os.urandom(12)
    return (
        b"AS02" + salt + nonce + AESGCM(key(secret, salt)).encrypt(nonce, raw, b"AS02")
    )


def decrypt(raw, secret):
    if raw[:4] != b"AS02":
        raise ValueError("Invalid header")
    return AESGCM(key(secret, raw[4:20])).decrypt(raw[20:32], raw[32:], b"AS02")


def snapshot(path):
    if not path.is_file():
        raise FileNotFoundError(path)
    with sqlite3.connect(path.as_uri() + "?mode=ro", uri=True) as src, sqlite3.connect(
        ":memory:"
    ) as tmp:
        src.backup(tmp)
        tmp.execute("delete from sessions")
        if tmp.execute(
            "select 1 from sqlite_master where type='table' and name='devices'"
        ).fetchone():
            tmp.execute("delete from devices")
        tmp.commit()
        tmp.execute("vacuum")
        return tmp.serialize()


def save(src, out, secret):
    raw = encrypt(snapshot(src.resolve()), secret)
    with out.open("xb") as f:
        f.write(raw)


def restore(src, dest, secret):
    raw = decrypt(src.read_bytes(), secret)
    with sqlite3.connect(":memory:") as tmp:
        tmp.deserialize(raw)
        if tmp.execute("pragma integrity_check").fetchone() != ("ok",):
            raise ValueError("Integrity failure")
        for t in ["users", "jobs", "docs", "events", "sessions"]:
            print(t, tmp.execute("select count(*) from " + t).fetchone()[0])
    dest.mkdir(parents=True, exist_ok=False)
    with (dest / "shield.db").open("xb") as f:
        f.write(raw)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=["save", "restore"])
    p.add_argument("archive", type=Path)
    p.add_argument("--dest", type=Path, default=Path("restored-private"))
    a = p.parse_args()
    secret = getpass.getpass("Backup passphrase: ")
    if a.mode == "save":
        if secret != getpass.getpass("Confirm: "):
            raise ValueError("Mismatch")
        save(Path(os.getenv("SHIELD_DIR", "data")) / "shield.db", a.archive, secret)
    else:
        restore(a.archive, a.dest, secret)
    print("Done")
