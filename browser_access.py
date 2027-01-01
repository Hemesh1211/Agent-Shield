"""Disposable browser test. Start an empty server on port 8199."""

import os, secrets
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=os.getenv("CHROME"))
    p = b.new_page()
    p.set_default_timeout(12000)
    p.goto("http://127.0.0.1:8199")
    assert p.request.get("http://127.0.0.1:8199/api/health").json()["setup"]
    a, v, t, n = [secrets.token_hex(16) for _ in range(4)]

    def click(text):
        p.get_by_text(text, exact=True).first.click()

    def fill(key, val):
        p.locator("[name=" + key + "]").fill(val)

    fill("name", "owner")
    fill("password", a)
    click("Create administrator")
    click("Settings")
    fill("name", "reader")
    fill("password", v)
    p.locator("[name=role]").select_option("viewer")
    click("Add member")
    p.get_by_text("Member added", exact=True).wait_for()
    f = p.locator("form").filter(has=p.locator("[name=target]"))
    f.locator("[name=target]").select_option("reader")
    for k, val in [("current", a), ("replacement", t), ("confirm", t)]:
        f.locator("[name=" + k + "]").fill(val)
    click("Reset and revoke sessions")
    p.get_by_text("Temporary password set.", exact=False).wait_for()
    click("Sign out")
    fill("name", "reader")
    fill("password", t)
    click("Sign in")
    fill("replacement", n)
    click("Sign in")
    click("Settings")
    assert not p.locator("nav").get_by_text("Reports").count()
    assert not p.locator("nav").get_by_text("AI playground").count()
    fill("current", n)
    fill("replacement", v)
    fill("confirm", v)
    click("Change password")
    p.get_by_text("Sign in", exact=True).wait_for()
    print("Browser password, reset and restricted navigation passed")
    b.close()
