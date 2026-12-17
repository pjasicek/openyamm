"""Exercise the published tools or a local build in installed Chrome."""
import argparse
import contextlib
import functools
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import io
from pathlib import Path
import signal
import threading
from zipfile import ZipFile

from playwright.sync_api import expect, sync_playwright


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


@contextlib.contextmanager
def serve(site):
    if site.startswith("https://"):
        yield site
        return
    handler = functools.partial(Quiet, directory=site)
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            yield f"http://127.0.0.1:{server.server_port}/"
        finally:
            server.shutdown()


def test(page, url, captures):
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("response", lambda r: errors.append(r.url) if r.status >= 400 else None)
    page.set_default_timeout(12000)
    page.set_viewport_size({"width": 1440, "height": 1000})
    page.goto(url)
    page.wait_for_selector("#seg-doll button")
    page.fill("#itemname", "Kept on switch")

    def ready():
        page.wait_for_selector(f'.toolnav [aria-current][href="#{page.url.split("#")[-1]}"]')
        page.wait_for_selector("#workshop:not([inert])")
        assert "Could not" not in page.inner_text("#notice"), page.inner_text("#notice")
        assert not errors, errors

    def capture(name):
        if captures:
            page.screenshot(path=captures / (name + ".png"))

    def archive(button):
        with page.expect_download() as download:
            page.click(button)
        with ZipFile(io.BytesIO(download.value.path().read_bytes())) as z:
            assert z.testzip() is None
            return {k: z.read(k) for k in z.namelist()}

    def upload(files):
        page.set_input_files("#files", [dict(name=k, mimeType="image/png", buffer=v) for k, v in files.items()])
        ready()

    page.click('a[href="#portraits"]')
    ready()
    capture("portraits")
    assert page.locator("#groups button").count() == 56
    page.click("#tile-09")
    assert "diseased" in page.inner_text("#expression").lower()
    page.select_option("#clips", "Dodge")
    page.click("#play")
    expect(page.locator("#number")).to_contain_text("Frame 3")
    page.click("#play")
    kit = archive("#kit")
    assert len(kit) == 59
    upload({"sheet.png": kit["guides/example-sheet.png"]})
    assert "56 / 56" in page.inner_text("#progress")
    assert len(archive("#save")) == 57
    page.get_by_role("button", name="Remove", exact=True).click()
    assert "55 / 56" in page.inner_text("#progress")
    upload({"broken.png": b"not an image", "test-99.png": kit["xeen01-01.png"]})
    assert "55 / 56" in page.inner_text("#progress")
    assert "No matching slot" in page.inner_text("#notice")
    page.click('a[href="#paperdolls"]')
    ready()
    capture("dolls")
    for t in range(5):
        page.select_option("#example", str(t))
        ready()
        for pose in ("weapon","empty_hand"):
            page.select_option("#right", pose)
            for left in ("shield","grip","left"):
                page.select_option("#left", left)
                assert "· 0 missing pixels · 0 outside" in page.inner_text("#metrics")
    page.select_option("#example","0")
    ready()
    kit = archive("#kit")
    layers = {k:v for k,v in kit.items() if k.endswith(".png") and "/" not in k}
    assert len(layers) == 6
    upload(layers)
    assert "6 / 6" in page.inner_text("#progress")
    assert "100.00%" in page.inner_text("#metrics")
    page.click("#tile-open")
    page.locator("#editPart input").first.fill("10")
    page.select_option("#inspect", "Differences")
    assert "100.00%" not in page.inner_text("#metrics")
    capture("differences")
    exported = archive("#save")
    assert len(exported) == 8
    shifted = page.inner_text("#metrics")
    page.get_by_role("button", name="Remove", exact=True).click()
    assert "100.00%" in page.inner_text("#metrics")
    upload({"xeen01rhd.png": exported["xeen01rhd.png"]})
    assert page.inner_text("#metrics") == shifted
    page.select_option("#inspect", "Assembly")
    page.select_option('#outfit select[data-slot="Armor"]', "10110")
    page.select_option('#outfit select[data-slot="Helm"]', "109")
    capture("armor")
    page.click("#compare")
    expect(page.locator("#galleryTitle")).to_contain_text("Every armor")
    page.locator("#galleryGrid button").nth(50).wait_for()
    capture("gallery")
    page.locator("#galleryGrid button").nth(3).click()
    assert page.input_value('#outfit select[data-slot="Armor"]') != "10110"
    for t in range(5):
        page.select_option("#example", str(t))
        ready()
        for slot in ("Armor", "Helm", "Belt", "Boots", "Cloak"):
            if page.is_disabled(f'#outfit select[data-slot="{slot}"]'):
                continue
            page.select_option("#compareSlot", slot)
            for pose in ("weapon", "empty_hand"):
                page.select_option("#right", pose)
                count = page.locator(f'#outfit select[data-slot="{slot}"] option').count() - 1
                expect(page.locator("#galleryGrid button")).to_have_count(count)
                expect(page.locator("#galleryTitle")).to_contain_text(f"· {count}")
                page.wait_for_load_state("networkidle")
    assert not errors, errors
    page.click("#closeGallery")
    page.select_option("#example", "0")
    ready()
    page.click('a[href="#portraits"]')
    ready()
    assert "55 / 56" in page.inner_text("#progress")
    page.set_viewport_size({"width": 375, "height": 812})
    for tab in ("portraits","paperdolls"):
        page.click(f'a[href="#{tab}"]')
        ready()
        capture("mobile-" + tab)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.click('a[href="#equipment"]')
    assert page.input_value("#itemname") == "Kept on switch"
    page.click('#seg-doll button[data-v="2"]')
    for tab in ("portraits", "paperdolls"):
        page.goto(url + "#" + tab)
        page.reload()
        ready()
        assert page.evaluate("window.scrollY === 0")
        assert "0 /" in page.inner_text("#progress")
    assert not errors, errors
    print("Equipment, portraits, dolls, archives and mobile layout passed", url)


def interrupt(*_):
    raise SystemExit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site")
    parser.add_argument("--captures", type=Path)
    args = parser.parse_args()
    for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP, signal.SIGALRM):
        signal.signal(sig, interrupt)
    signal.alarm(300)
    with serve(args.site) as site, sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome")
        try:
            test(browser.new_page(), site, args.captures)
        finally:
            browser.close()
