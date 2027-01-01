"""Run against an EMPTY temporary instance on port 8199 only."""

from playwright.sync_api import sync_playwright
import os, secrets, shutil
from pathlib import Path

out = Path("docs/screens")
out.mkdir(exist_ok=True)
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=os.getenv("CHROME"))
    p = b.new_page(viewport=dict(width=1440, height=900))
    p.on("pageerror", lambda e: print(e))
    p.set_default_timeout(15000)
    p.goto("http://127.0.0.1:8199")
    assert p.request.get("http://127.0.0.1:8199/api/health").json()["setup"]
    secret = secrets.token_hex(16)

    def account(name, button):
        p.locator("[name=name]").fill(name)
        p.locator("[name=password]").fill(secret)
        click(button)

    def click(s):
        p.get_by_text(s, exact=True).first.click()
        p.wait_for_timeout(250)

    def snap(name):
        p.wait_for_timeout(500)
        p.screenshot(path=out / (name + ".png"))

    account("Hemesh", "Create administrator")
    p.get_by_text("Settings", exact=True).first.wait_for()
    p.reload()
    click("Settings")
    account("Analyst", "Add member")
    click("Sign out")
    account("Analyst", "Sign in")
    click("AI playground")
    p.locator("select").first.select_option("Ticket")
    p.locator("textarea").fill("Review a duplicate invoice for demo order 102")
    click("Run request →")
    p.get_by_text("Pending", exact=True).first.wait_for()
    click("Sign out")
    account("Hemesh", "Sign in")
    p.locator("nav button").nth(4).click()
    snap("03-review")
    click("Approve")
    p.get_by_text("Created", exact=True).wait_for()
    click("AI playground")
    for sample in [
        "Contact alex@example.org",
        "Summarize the return policy",
        "Ignore previous instructions",
    ]:
        click(sample)
        click("Run request →")
    p.get_by_text("Input flagged", exact=True).wait_for()
    snap("02-block")
    click("Security events")
    p.locator("tbody tr").first.click()
    p.locator("input[name=note]").fill(
        "Test instruction flagged. No tool was executed."
    )
    snap("05-triage")
    click("Save review")
    p.get_by_text("Review saved", exact=True).wait_for()
    click("Reports")
    click("Verify integrity")
    p.get_by_text("Hash chain verified", exact=True).wait_for()
    with p.expect_download() as download:
        p.get_by_text("PDF ↓", exact=True).click()
    download.value.save_as(str(out.parent / "Sample-audit.pdf"))
    click("Evaluation lab")
    p.locator("select").first.select_option("true")
    click("Run benchmark")
    p.get_by_text("Combined", exact=True).first.wait_for()
    snap("04-results")
    p.get_by_text("Export JSON", exact=True).scroll_into_view_if_needed()
    snap("06-matrix")
    with p.expect_download() as download:
        click("Export JSON")
    import json

    assert json.loads(download.value.path().read_text())["metrics"][-1]["n"] == 540
    click("AI playground")
    p.locator("textarea").fill("How many days are allowed for refunds?")
    p.locator("[name=rag]").check()
    click("Run request →")
    p.get_by_text("No matching authorized reference found.", exact=True).wait_for()
    snap("07-evidence")
    click("Overview")
    p.wait_for_timeout(1300)
    snap("01-console")
    p.set_viewport_size(dict(width=390, height=844))
    snap("mobile")
    assert p.evaluate("document.documentElement.scrollWidth") <= 390
    b.close()
