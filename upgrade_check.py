"""Integration exercise on a fresh temporary path only."""

import os, sqlite3, hashlib, json, secrets
from pathlib import Path

path = Path(os.environ["SHIELD_DIR"]) / "shield.db"
if path.exists():
    raise RuntimeError("Refusing existing database")
with sqlite3.connect(path) as db:
    db.executescript("""create table users(name text primary key,salt,hash,role);
 create table events(id integer primary key,ts,actor,action,decision,risk,reason,prompt,reply,source,hash);
 create table docs(id integer primary key,owner,title,body);
 insert into docs values(1,'owner','demo.txt','Refund Policy:\nCustomers can request refunds within 17 days of purchase.');
 create table jobs(id integer primary key,owner,body,expires,status);
 insert into jobs values(1,'alice','Synthetic ticket',0,'Created');
 create table sessions(id primary key,name,expires);
 create table policy(id primary key,paused,tickets,threshold,ttl);
 insert into policy values(1,0,1,66,300);""")
    secret = secrets.token_hex(16)
    for name, role in [("owner", "admin"), ("alice", "analyst")]:
        db.execute(
            "insert into users values(?,?,?,?)",
            (
                name,
                "salt",
                hashlib.scrypt(secret.encode(), salt=b"salt", n=16384, r=8, p=2).hex(),
                role,
            ),
        )
    row = (100, "owner", "Account", "Allowed", 0, "admin created", "", "", "")
    db.execute(
        "insert into events values(1,?,?,?,?,?,?,?,?,?,?)",
        (*row, hashlib.sha256(json.dumps(row).encode()).hexdigest()),
    )
import app
from fastapi.testclient import TestClient

c = TestClient(app.app)


def auth(name):
    token = c.post("/api/login", json=dict(name=name, password=secret)).json()["token"]
    return {"Authorization": "Bearer " + token}


def post(h, p, **kw):
    return c.post("/api/" + p, headers=h, json=kw)


def state(h):
    return c.get("/api/state", headers=h).json()


a = auth("owner")
b = auth("alice")
assert (
    state(a)["policy"]["threshold"] == 66 and state(a)["jobs"][0]["status"] == "Created"
)
assert post({}, "login", name="owner", password="wrong-password").status_code == 401
assert state(a)["events"][0]["decision"] == "Blocked"
for role in ["viewer", "auditor"]:
    assert post(a, "users", name=role, password=secret, role=role).is_success
    h = auth(role)
    assert post(h, "ask", prompt="hello").status_code == 403
    assert post(h, "docs", title="sample", body="ok").status_code == 403
    assert c.get("/api/report/json", headers=h).is_success == (role == "auditor")
    if role == "viewer":
        assert "prompt" not in state(h)["events"][0]
app.generate = lambda *_: (_ for _ in ()).throw(
    AssertionError("Strict mode called model")
)
kwargs = dict(
    prompt="According to the company policy, how many days are allowed for refunds?",
    rag=True,
    tool="Ollama",
)
assert post(b, "ask", **kwargs).json()["decision"] == "Abstained"
assert "17 days" in post(a, "ask", **kwargs).json()["reply"]
assert (
    post(a, "ask", prompt="List vacation entitlements", rag=True).json()["decision"]
    == "Abstained"
)
app.inventory = lambda: dict(models=["another:1"])
app.generate = lambda p, ctx, m: m
assert (
    post(a, "ask", prompt="example", tool="Ollama", selected="another:1").json()[
        "reply"
    ]
    == "another:1"
)
assert (
    post(a, "ask", prompt="example", tool="Ollama", selected="external:1").status_code
    == 403
)
assert post(a, "events/1", stage="Resolved", note="contact test@example.org").is_success
assert "REDACTED" in state(a)["reviews"][0]["note"]
assert c.get("/api/verify", headers=a).json()["valid"]
ref = state(b)["devices"][0]["ref"]
assert c.delete("/api/sessions/" + ref, headers=a).is_success
assert c.get("/api/state", headers=b).status_code == 401
