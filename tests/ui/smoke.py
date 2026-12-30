"""Render the real ASGI responses in Chromium without needing a listening port."""

import os
from pathlib import Path
import sys
import tempfile
from fastapi.testclient import TestClient
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from backend.main import app  # noqa: E402


def run(client, browser):
    def bridge(route):
        request = route.request
        resp = client.request(
            request.method,
            request.url,
            content=request.post_data_buffer,
            headers={"accept-encoding": "identity", "content-type": "application/json"},
        )
        route.fulfill(
            status=resp.status_code,
            body=resp.content,
            content_type=resp.headers.get("content-type", "text/plain"),
        )

    page = browser.new_page()
    page.set_default_timeout(12000)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    if not os.getenv("TG_LIVE"):
        page.route("**/*", bridge)
    base = os.getenv("TG_LIVE", "http://127.0.0.1:8000")
    page.goto(base)
    page.wait_for_selector("#EV-03")
    assert page.locator("html").get_attribute("lang") == "en"

    def shot(name):
        if os.environ.get("TG_CAPTURE"):
            page.screenshot(
                path=str(ROOT / "submission" / "screenshots" / (name + ".png")), full_page=True
            )

    def sizes(name):
        for w, h in [(1920, 1080), (1440, 900), (1366, 768), (1280, 800), (768, 1024), (390, 844)]:
            page.set_viewport_size({"width": w, "height": h})
            page.wait_for_timeout(250)
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"), (name, w)
            if w in (1440, 390):
                shot(name + str(w))

    sizes("campus-en")
    page.click("#EV-04")
    assert page.inner_text("#name") == "EV-04"
    page.click("#contact")
    page.click("#close")
    page.click("#demo")
    page.wait_for_selector("#story:not([hidden])")
    page.click("#locale")
    page.request.post(base + "/api/speed", data={"speed": 30}) if os.getenv(
        "TG_LIVE"
    ) else client.post("/api/speed", json={"speed": 30})
    page.wait_for_selector("#story button")
    page.click("#story button")
    page.wait_for_selector("#repair:not([hidden])")
    page.click("#toggle")
    sizes("campus-vi")
    page.click("#repair")
    page.click("#confirm")
    page.wait_for_function("document.querySelector('#repair').hidden")
    page.click("#engineering")
    page.wait_for_selector("#thermal")
    assert page.locator("html").get_attribute("lang") == "vi"
    sizes("engineering-vi")
    page.click("[data-lang=en]")
    sizes("engineering-en")
    page.set_viewport_size({"width": 1440, "height": 900})
    page.click("[data-action=demo]")
    page.wait_for_function("document.querySelector('#speed').value==='10'")
    page.select_option("#speed", "120")
    page.check("#truth")
    page.wait_for_selector(".station .ISOLATED,.station .RECOVERY")
    page.click("[data-action=pause]")
    page.wait_for_timeout(900)
    shot("engineering-demo")
    for route in (
        "points",
        "compare",
        "events",
        "analytics",
        "integrity",
        "inspector",
        "lab",
        "results",
        "sensitivity",
        "architecture",
        "settings",
        "docs",
        "failures",
    ):
        page.click('nav a[href="#' + route + '"]')
        page.wait_for_timeout(250)
        if route == "compare":
            assert page.locator("canvas").count() == 3
            shot("comparison")
        if route == "results":
            page.wait_for_selector("#research table")
    page.locator("[data-seed]").first.click()
    page.wait_for_selector("#rC")
    page.check("#actual")
    assert not errors, errors
    print(
        "Browser walkthrough passed. Both views, six sizes, two locales, demo, recovery, navigation and replay."
    )
    page.close()


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as p:
        os.environ["TG_DB"] = str(Path(tmp) / "test.db")
        with TestClient(app) as client:
            browser = p.chromium.launch(channel=os.getenv("TG_BROWSER"))
            try:
                run(client, browser)
            finally:
                browser.close()
