"""Run against a new test workspace. Never requests a physical webcam."""

import os
from pathlib import Path
from tempfile import TemporaryDirectory

import cv2
import httpx
import numpy as np
from playwright.sync_api import expect, sync_playwright

BASE = "http://127.0.0.1:3100"
API = "http://127.0.0.1:8100"


def check():
    if os.environ.get("SITEGUARD_SMOKE") != "1":
        raise SystemExit("Use an isolated test database and set SITEGUARD_SMOKE=1.")
    assert httpx.get(API + "/health").json()["demo"] is True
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
        page.on(
            "requestfailed",
            lambda req: print("Request failed", req.resource_type, req.failure),
        )
        page.on(
            "console",
            lambda msg: (
                print("Browser error", msg.text[:250]) if msg.type == "error" else None
            ),
        )
        dashboard = "**/api/dashboard/stats*"
        page.route(dashboard, lambda route: route.abort())
        page.goto(BASE)
        # Opening the event socket triggers another refresh. Keep failures active
        # through that refresh so it cannot remove Retry during Playwright's click.
        expect(page.get_by_title("Live events · Connected")).to_be_visible()
        expect(page.get_by_text("Waiting for the API")).to_be_visible()
        retry = page.get_by_role("button", name="Retry")
        with page.expect_request(dashboard):
            retry.click()
        page.unroute(dashboard)
        # The retry request above also fails. The next click must recover.
        retry.click()
        expect(page.get_by_text("No incidents recorded")).to_be_visible()
        screenshots = Path(folder) / "screens"
        if os.getenv("SITEGUARD_SCREENSHOTS"):
            screenshots = Path(os.environ["SITEGUARD_SCREENSHOTS"])
        screenshots.mkdir(parents=True, exist_ok=True)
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
            page.screenshot(
                path=screenshots / f"overview-{width}.png",
                animations="disabled",
                full_page=True,
            )
        page.get_by_role("button", name="Toggle menu").click()
        expect(page.get_by_role("navigation")).to_be_visible()
        page.keyboard.press("Escape")
        expect(page.get_by_role("navigation")).to_be_hidden()
        page.get_by_role("link", name="Add camera").click()
        page.get_by_label("Camera name").fill("Test input")
        page.get_by_label("Site location").fill("Isolated test")
        page.get_by_role("button", name="Scan for cameras").click()
        page.get_by_role("dialog").get_by_label("Video input").select_option(index=1)
        page.get_by_role("button", name="Save camera").click()
        expect(page.get_by_text("Test input", exact=True)).to_be_visible()
        page.get_by_role("link", name="Monitor", exact=True).click()
        start = page.get_by_role("button", name="Start monitoring")
        for code, message in [
            ("NotAllowedError", "Camera access denied"),
            ("NotFoundError", "Camera unavailable"),
        ]:
            page.evaluate("""code => {
              navigator.mediaDevices.getUserMedia = async () => {
                throw new DOMException("test", code);
              };
            }""", code)
            start.click()
            expect(page.locator(".error[role=alert]")).to_contain_text(message)
            expect(page.get_by_role("link", name="Use synthetic reel")).to_be_visible()
            assert httpx.get(API + "/api/sessions").json()["active"] == []
        page.evaluate("delete navigator.mediaDevices.getUserMedia")
        start.click()
        expect(page.locator(".screen img")).to_be_visible(timeout=90000)
        page.evaluate("window.testTrack = document.querySelector('video').srcObject.getVideoTracks()[0]")
        page.get_by_role("button", name="Stop monitoring").click()
        assert page.evaluate("window.testTrack.readyState") == "ended"
        page.get_by_role("link", name="Video upload").click()
        page.get_by_label("Choose a video").set_input_files({
            "name": "mismatch.mp4", "mimeType": "video/mp4", "buffer": b"not a container"
        })
        page.get_by_role("button", name="Analyze video").click()
        expect(page.locator(".error[role=alert]")).to_contain_text("Video header")
        path = Path(folder) / "sample.avi"
        writer = cv2.VideoWriter(
            str(path), cv2.VideoWriter_fourcc(*"MJPG"), 10, (320, 240)
        )
        for _ in range(20):
            writer.write(np.zeros((240, 320, 3), dtype=np.uint8))
        writer.release()
        mode = page.get_by_role("combobox", name="PPE analysis")
        expect(mode).to_have_value("standard")
        mode.select_option("recheck")
        expect(page.get_by_text("Slower and may add false alerts.", exact=False)).to_be_visible()
        page.get_by_label("Choose a video").set_input_files(path)
        with page.expect_response("**/api/video/analyze?*") as accepted:
            page.get_by_role("button", name="Analyze video").click()
        assert accepted.value.status == 202
        job_id = accepted.value.json()["id"]
        expect(page.locator(".badge.complete")).to_be_visible(timeout=60000)
        job = httpx.get(API + "/api/video/" + job_id).json()
        assert job["recheck"] and job["summary"]["violation"] == 0
        mode.select_option("standard")
        # The entire view is a restricted region only in this disposable test.
        zone = httpx.post(
            API + "/api/zones",
            json={
                "name": "Isolation test",
                "camera_id": "upload",
                "points": [[0, 0], [1, 0], [1, 1], [0, 1]],
            },
        )
        zone.raise_for_status()
        reel = (
            Path(__file__).resolve().parents[1] / "data/samples/synthetic-ppe-test.avi"
        )
        page.get_by_label("Choose a video").set_input_files(reel)
        page.get_by_role("button", name="Analyze video").click()
        expect(page.locator(".badge.complete")).to_be_visible(timeout=90000)
        expect(page.get_by_text("Worker samples", exact=True)).to_be_visible()
        expect(page.locator(".observations")).to_contain_text("Vest detected")
        records = httpx.get(
            API + "/api/incidents", params={"zone_id": zone.json()["id"]}
        ).json()
        assert records["total"] > 0
        item = records["items"][0]
        assert item["worker_id"] and item["evidence"] and item["session_id"]
        assert httpx.get(API + item["evidence"]).content.startswith(
            bytes.fromhex("ffd8")
        )
        httpx.delete(API + "/api/zones/" + zone.json()["id"]).raise_for_status()
        page.goto(BASE + "/incidents")
        page.get_by_label("Search incidents").fill(item["id"])
        page.get_by_label("type", exact=True).select_option("Restricted zone entry")
        expect(page.get_by_text("1 record", exact=True)).to_be_visible()
        page.get_by_role("button", name="Restricted zone entry").first.click()
        expect(page.get_by_alt_text("Annotated incident evidence")).to_be_visible()
        assert page.get_by_alt_text("Annotated incident evidence").evaluate(
            "async img => { await img.decode(); return img.naturalWidth > 0 }"
        )
        page.get_by_role("button", name="Mark reviewed").click()
        expect(page.locator(".badge.reviewed").first).to_be_visible()
        page.goto(BASE + "/analytics")
        page.get_by_label("Analysis period").select_option("30")
        expect(page.get_by_text("Incident trends")).to_be_visible()
        page.goto(BASE + "/settings")
        expect(page.get_by_text("Online", exact=True)).to_be_visible()
        page.get_by_label("Dashboard refresh").select_option("10000")
        page.reload()
        expect(page.get_by_label("Dashboard refresh")).to_have_value("10000")
        page.goto(BASE + "/zones")
        page.get_by_label("Zone name").fill("QA perimeter")
        drawing = page.locator(".drawing")
        expect(drawing).to_be_visible()
        for x, y in [(0.1, 0.1), (0.85, 0.1), (0.8, 0.8), (0.1, 0.8)]:
            box = drawing.bounding_box()
            drawing.click(position={"x": x * box["width"], "y": y * box["height"]})
        page.get_by_role("button", name="Save zone").click()
        expect(page.get_by_text("QA perimeter", exact=True)).to_be_visible()
        page.get_by_role("button", name="Disable", exact=True).click()
        expect(page.get_by_text("Disabled", exact=True)).to_be_visible()
        page.reload()
        page.get_by_role("button", name="Edit", exact=True).click()
        page.get_by_label("Zone name").fill("QA gate")
        page.get_by_role("button", name="Update zone").click()
        expect(page.get_by_text("QA gate", exact=True)).to_be_visible()
        page.get_by_role("button", name="Delete QA gate").click()
        page.get_by_role("button", name="Confirm deletion").click()
        expect(page.get_by_text("No boundaries saved")).to_be_visible()
        page.goto(BASE + "/reports")
        for fmt in ("CSV", "PDF"):
            with page.expect_download() as saved:
                page.get_by_role("button", name="Export " + fmt).click()
            assert saved.value.suggested_filename.endswith("." + fmt.lower())
            assert saved.value.path().stat().st_size > 100
        page.goto(BASE + "/assistant")
        page.get_by_role("button", name="Summarize today’s incidents").click()
        expect(page.locator(".reply")).to_contain_text("synthetic-ppe-test.avi")
        page.locator(".reply a").filter(has_text="synthetic-ppe-test.avi").first.click()
        dialog = page.get_by_role("dialog")
        dialog.get_by_label("Review notes").fill("Checked the camera")
        dialog.get_by_label("Resolution").fill("Confirmed with supervisor")
        dialog.get_by_role("button", name="Resolve", exact=True).click()
        expect(page.locator(".badge.resolved").first).to_be_visible()
        page.goto(BASE + "/cameras")
        page.get_by_role("button", name="Remove Test input").click()
        page.get_by_role("button", name="Remove camera").click()
        expect(page.get_by_text("No cameras registered")).to_be_visible()
        page.goto(BASE)
        page.get_by_role("button", name="Reset demo").click()
        page.get_by_role("button", name="Start fresh").click()
        expect(page.get_by_text("No incidents recorded")).to_be_visible()
        assert httpx.get(API + "/api/incidents/" + item["id"]).status_code == 404
        page.get_by_role("link", name="Try synthetic reel").click()
        # Delay only dispatch, then let FastAPI create and cancel the real job.
        # No demo IDs or detector output are supplied by the browser test.
        page.evaluate("""() => {
          const original = window.fetch;
          const hold = new Promise(resolve => {window.releaseAnalysis = resolve;});
          window.fetch = async (input, init) => {
            if (String(input).endsWith('/api/demo/analyze')) await hold;
            return original(input, init);
          };
        }""")
        run_sample = page.get_by_role("button", name="Run sample analysis")
        run_sample.click()
        page.get_by_role("button", name="Cancel analysis").click()
        expect(page.get_by_role("button", name="Cancelling")).to_be_disabled()
        page.evaluate("window.releaseAnalysis()")
        expect(page.locator(".viewer .badge.stopped")).to_be_visible(timeout=30000)
        assert httpx.get(API + "/api/video/current").json() is None
        page.goto(BASE)
        page.get_by_role("button", name="Reset demo").click()
        with page.expect_response("**/api/demo/reset") as reset:
            page.get_by_role("button", name="Start fresh").click()
        assert reset.value.ok
        expect(page.get_by_text("No incidents recorded")).to_be_visible()
        page.get_by_role("link", name="Try synthetic reel").click()
        run_sample.click()
        expect(page.locator(".badge.complete")).to_be_visible(timeout=90000)
        shortcuts = page.get_by_role("group", name="Flagged video moments")
        expect(shortcuts).to_be_visible()
        expect(page.locator(".live-notice")).to_have_count(0)
        assert page.evaluate(fit), "Mobile monitor overflows"
        worker = page.get_by_role("button", name="Focus worker").first
        expect(worker).to_be_visible()
        worker.click()
        expect(page.locator(".screen svg rect")).to_be_visible()
        page.get_by_role("button", name="Clear worker focus").click()
        expect(page.locator(".screen svg rect")).to_have_count(0)
        page.set_viewport_size({"width": 1440, "height": 920})
        page.evaluate("window.scrollTo(0, 0)")
        page.screenshot(path=screenshots / "monitor.png", full_page=True,
                        mask=[page.locator(".screen")], mask_color="#15191E")
        page.set_viewport_size({"width": 390, "height": 920})
        shortcut = shortcuts.get_by_role("link").last
        target = shortcut.get_attribute("aria-label").split()[1]
        shortcut.click()
        expect(page.locator(".time-track strong")).to_have_text(target)
        page.go_back()
        expect(page.locator(".badge.complete")).to_be_visible()
        page.locator("a").filter(has_text="Open risk timeline").click()
        image = page.locator(".time-image img")
        expect(image).to_be_visible()
        assert image.evaluate(
            "async img => { await img.decode(); return img.naturalWidth > 0 }"
        )
        focus = page.locator(".worker-focus")
        outline = page.locator(".time-image svg rect")
        expect(outline).to_be_visible()
        focus.click()
        expect(outline).to_have_count(0)
        focus.click()
        expect(outline).to_be_visible()
        expect(page.locator(".live-notice")).to_have_count(0)
        expect(page.get_by_label("Timeline session")).to_be_visible()
        assert page.evaluate(fit), "Mobile timeline overflows"
        # A multi-worker moment must lead to distinct reviews on the same frame.
        moment = page.locator(".time-marks button").filter(has_text="×").first
        expect(moment).to_be_visible()
        moment.click()
        expect(moment).to_have_attribute("aria-pressed", "true")
        before = focus.inner_text()
        page.get_by_role("button", name="Next alert").click()
        expect(focus).not_to_have_text(before)
        expect(moment).to_have_attribute("aria-pressed", "true")
        page.get_by_role("button", name="Review alert").click()
        dialog.get_by_label("Review notes").fill(
            "Checked the training boundary on the synthetic reel."
        )
        dialog.get_by_role("button", name="Mark reviewed").click()
        expect(page.get_by_text("Review saved · Reviewed")).to_be_visible()
        page.get_by_role("button", name="Open", exact=True).click()
        expect(page.get_by_role("button", name="Open", exact=True)).to_have_attribute(
            "aria-pressed", "true"
        )
        page.set_viewport_size({"width": 1440, "height": 920})
        expect(image).to_be_visible()
        assert page.evaluate(fit), "Desktop timeline overflows"
        page.screenshot(
            path=screenshots / "timeline.png",
            mask=[page.locator(".time-image")],
            mask_color="#15191E",
        )
        browser.close()
        assert not errors, errors


if __name__ == "__main__":
    check()
