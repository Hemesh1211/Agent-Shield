"""Compare audit history against a previously exported, separately stored JSON report."""

import json, sqlite3, sys, os
from pathlib import Path
from migrate import validate

events = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig"))["events"]
if not events:
    raise ValueError("Empty checkpoint")
path = Path(os.getenv("SHIELD_DIR", "data")) / "shield.db"
with sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True) as db:
    validate(db)
    last = max(events, key=lambda e: e["id"])
    if db.execute("select hash from events where id=?", (last["id"],)).fetchone() != (
        last["hash"],
    ):
        raise ValueError("Checkpoint mismatch")
    print("Chain matches trusted checkpoint through event", last["id"])
