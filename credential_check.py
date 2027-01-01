import os, secrets
from pathlib import Path

assert not (Path(os.environ["SHIELD_DIR"]) / "shield.db").exists()
import app
from fastapi.testclient import TestClient

c = TestClient(app.app)
pw, temp, new, changed = [secrets.token_hex(16) for _ in range(4)]


def login(name, p, **opts):
    return c.post("/api/login", json=dict(name=name, password=p, **opts))


def token(r):
    return dict(Authorization="Bearer " + r.json()["token"])


a = token(c.post("/api/login?setup=true", json=dict(name="owner", password=pw)))
assert c.post(
    "/api/users", headers=a, json=dict(name="reader", password=pw, role="viewer")
).is_success
v = token(login("reader", pw))


def rotate(h, current, replacement, target=""):
    return c.post(
        "/api/password", headers=h, json=locals_payload(current, replacement, target)
    )


def locals_payload(current, replacement, target):
    return dict(current=current, replacement=replacement, target=target)


assert rotate(v, pw, temp, "owner").status_code == 403
assert rotate(a, changed, temp, "reader").status_code == 403
assert rotate(a, pw, temp, "reader").is_success
assert c.get("/api/state", headers=v).status_code == 401
assert login("reader", pw).status_code == 401
assert login("reader", temp).json() == {"change": True}
assert login("reader", temp, replacement=temp).status_code == 400
v = token(login("reader", temp, replacement=new))
assert rotate(v, new, changed).is_success
assert c.get("/api/state", headers=v).status_code == 401
assert login("reader", new).status_code == 401
assert login("reader", changed).is_success
assert rotate(a, pw, temp, "reader").is_success
with app.db() as q:
    q("update resets set deadline=0")
assert login("reader", temp, replacement=new).status_code == 403
r = c.get("/api/report/json", headers=a)
assert r.json()["valid"] and all(x not in r.text for x in [pw, temp, new, changed])
