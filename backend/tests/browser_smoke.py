"""Run against a new test workspace. Never requests a physical webcam."""

import os
from pathlib import Path
from tempfile import TemporaryDirectory

import cv2
import httpx
import numpy as np
from playwright.sync_api import expect, sync_playwright

BASE = "http://127.0.0.1:3000"
API = "http://127.0.0.1:8000"


def check():
    if os.environ.get("SITEGUARD_SMOKE") != "1":
        raise SystemExit("Use an isolated test database and set SITEGUARD_SMOKE=1.")
    assert httpx.get(API + "/api/dashboard/stats").json()["total"] == 0
    with sync_playwright() as p, TemporaryDirectory() as folder:
        browser = p.chromium.launch(
            args=[
                "--use-fake-device-for-media-stream",
                "--use-fake-ui-for-media-stream",
            ]
        )
        page = browser.new_page(viewport={"width": 1440, "height": 960})
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(BASE)
        expect(page.get_by_text("No incidents recorded")).to_be_visible()
        for width in [1440, 1024, 390]:
            page.set_viewport_size({"width": width, "height": 920})
            # Wait for loaded fonts and ResizeObserver-driven chart sizing.
            page.evaluate(
                "document.fonts.ready.then(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))))"
            )
            fit = "document.documentElement.scrollWidth <= window.innerWidth"
            if not page.evaluate(fit):
                print(
                    page.evaluate("""Array.from(document.querySelectorAll('body *'))
                .filter(n=>n.getBoundingClientRect().right>window.innerWidth)
                .map(n=>[n.tagName,n.getAttribute('class'),n.getBoundingClientRect().right]).slice(0,20)""")
                )
            assert page.evaluate(fit), width
        page.get_by_role("link", name="Add camera").click()
        page.get_by_label("Camera name").fill("Test input")
        page.get_by_label("Site location").fill("Isolated test")
        page.get_by_role("button", name="Scan for cameras").click()
        page.get_by_role("dialog").get_by_label("Video input").select_option(index=1)
        page.get_by_role("button", name="Save camera").click()
        expect(page.get_by_text("Test input", exact=True)).to_be_visible()
        page.get_by_role("link", name="Monitor", exact=True).click()
        page.get_by_role("button", name="Start monitoring").click()
        expect(page.locator(".screen img")).to_be_visible(timeout=90000)
        page.get_by_role("button", name="Stop monitoring").click()
        page.get_by_role("link", name="Video upload").click()
        path = Path(folder) / "sample.avi"
        writer = cv2.VideoWriter(
            str(path), cv2.VideoWriter_fourcc(*"MJPG"), 10, (320, 240)
        )
        for _ in range(20):
            writer.write(np.zeros((240, 320, 3), dtype=np.uint8))
        writer.release()
        page.get_by_label("Choose a video").set_input_files(path)
        page.get_by_role("button", name="Analyze video").click()
        expect(page.locator(".badge.complete")).to_be_visible(timeout=60000)
        response = httpx.post(
            API + "/api/incidents",
            json={
                "type": "Vest not detected",
                "confidence": 0.82,
                "severity": "Medium",
                "source": "QA input",
                "description": "Test record",
            },
        )
        response.raise_for_status()
        page.goto(BASE + "/incidents")
        page.get_by_label("Search incidents").fill("QA input")
        page.get_by_role("button", name="Vest not detected").first.click()
        page.get_by_role("button", name="Mark reviewed").click()
        expect(page.locator(".badge.reviewed").first).to_be_visible()
        page.goto(BASE + "/analytics")
        page.get_by_label("Analysis period").select_option("30")
        expect(page.get_by_text("Incident trends")).to_be_visible()
        page.goto(BASE + "/settings")
        expect(page.get_by_text("Online", exact=True)).to_be_visible()
        browser.close()
        assert not errors, errors


if __name__ == "__main__":
    check()
