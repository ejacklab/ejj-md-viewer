"""Run viewer acceptance checks in Chromium against a supplied project URL."""
import argparse
import json
from contextlib import contextmanager
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import shutil
import subprocess
import sys
from threading import Thread
from time import monotonic
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright


FIXTURES = Path(__file__).resolve().parent / "fixtures"


def upload(page, name, text=None):
    file = FIXTURES / name if text is None else {
        "name": name, "mimeType": "text/markdown", "buffer": text.encode()
    }
    page.locator("#file-input").set_input_files(file)


def original(page, expected):
    page.locator("#source-tab").click()
    source = page.locator("#source-view pre code")
    expect(source).to_be_visible()
    actual = source.text_content()
    assert actual == expected, f"Source differs (expected {len(expected)} characters, found {len(actual)})."
    page.locator("#rendered-tab").click()


def complete(page, state):
    upload(page, "complete.md")
    body = page.locator("#rendered-view")
    expect(body.get_by_role("heading", name="Pump control", exact=True)).to_be_visible()
    expect(body.get_by_text("Keep the measured value and its unit.")).to_be_visible()
    expect(body.locator("li").filter(has_text="Stop the pump.")).to_be_visible()
    expect(body.locator("li").filter(has_text="Record the result.")).to_be_visible()
    expect(body.get_by_role("cell", name="42 kPa")).to_be_visible()
    expect(body.locator("pre code").filter(has_text='print("42 kPa")')).to_be_visible()


def diagram(page, state):
    upload(page, "complete.md")
    expect(page.locator(".frontmatter pre")).to_contain_text("pump.control")
    expect(page.locator(".markdown-body")).not_to_contain_text("pump.control")
    frame = page.locator("figure.mermaid-diagram iframe")
    frame.scroll_into_view_if_needed()
    svg = frame.content_frame.locator("#diagram svg")
    expect(svg).to_be_visible(timeout=18000)
    expect(svg).to_contain_text("Read pressure")
    expect(svg).to_contain_text("Record result")
    original(page, (FIXTURES / "complete.md").read_text())


def pasted(page, state):
    text = "# 新文件\n\nPreserve  two spaces.  \n\n\tcode\n"
    page.locator("#paste-open").click()
    page.locator("#paste-input").fill(text)
    page.locator("#paste-submit").click()
    expect(page.locator("#rendered-view").get_by_role("heading", name="新文件")).to_be_visible()
    original(page, text)
    expect(page.locator("#rendered-view")).to_be_visible()


def incomplete(page, state):
    upload(page, "incomplete.md")
    expect(page.locator("#rendered-view")).to_contain_text("Keep every line in the source.")
    original(page, (FIXTURES / "incomplete.md").read_text())


def malformed(page, state):
    upload(page, "malformed.md")
    body = page.locator("#rendered-view")
    expect(body).to_contain_text("Keep this paragraph.")
    expect(body).to_contain_text("Keep the last paragraph.")
    expect(body.locator(".frontmatter pre")).to_contain_text("attributes: [open")
    expect(body.locator("figure pre")).to_be_visible(timeout=18000)
    expect(body.locator("figure pre")).to_contain_text("this is not a diagram")
    original(page, (FIXTURES / "malformed.md").read_text())


def large(page, state):
    content = subprocess.check_output([sys.executable, FIXTURES / "large.py"], text=True)
    upload(page, "large.md", content)
    body = page.locator("#rendered-view")
    expect(body.get_by_text("Paragraph 0001 records a separate reading.", exact=True)).to_be_visible()
    expect(body.get_by_text("Paragraph 2000 records a separate reading.", exact=True)).to_be_attached()
    assert body.locator("p").filter(has_text="records a separate reading.").count() == 2000
    original(page, content)


def inert(page, state):
    expect(page.locator("#rendered-view article")).to_be_visible()
    request_count = len(state["requests"])
    upload(page, "inert.md")
    body = page.locator("#rendered-view")
    expect(body).to_contain_text("Keep this sentence.")
    assert body.locator("script, iframe, form, img[src*=example]").count() == 0
    assert not [url for url in state["requests"] if urlsplit(url).hostname == "example.invalid"]
    assert not [url for url in state["requests"] if "private-document-marker" in url]
    assert not state["writes"], f"Unexpected write requests: {state['writes']}"
    # Switching views and opening the document must not contact any endpoint.
    original(page, (FIXTURES / "inert.md").read_text())
    requests_after_open = state["requests"][request_count:]
    assert not requests_after_open, f"Unexpected requests after file selection: {requests_after_open}"
    state["measurements"] = {"requests_after_file_selection": len(requests_after_open),
                             "non_read_requests": len(state["writes"])}


def mobile(page, state):
    page.set_viewport_size({"width": 375, "height": 760})
    upload(page, "complete.md")
    expect(page.get_by_role("heading", name="Pump control", exact=True)).to_be_visible()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "Page overflows at 375 CSS pixels."
    for control in ("#file-open", "#paste-open", "#rendered-tab"):
        page.locator(control).focus()
        expect(page.locator(control)).to_be_focused()
    page.locator("#rendered-tab").focus()
    page.keyboard.press("ArrowRight")
    # Manual tab activation is also a standard tabs interaction.
    if page.locator("#source-tab").evaluate("e => e === document.activeElement"):
        page.keyboard.press("Enter")
    else:
        page.keyboard.press("Tab")
        page.keyboard.press("Enter")
    expect(page.locator("#source-view pre code")).to_be_visible()
    page.locator("#paste-open").focus()
    page.keyboard.press("Enter")
    expect(page.locator("#paste-input")).to_be_visible()
    page.keyboard.press("Escape")
    expect(page.locator("#paste-input")).to_be_hidden()


CASES = [
    ("AC01", complete), ("AC02", diagram), ("AC03", pasted), ("AC04", incomplete),
    ("AC05", malformed), ("AC06", large), ("AC07", inert), ("AC08", mobile)
]


@contextmanager
def site(url):
    if url:
        yield url
        return
    root = Path(__file__).resolve().parents[1]
    handler = partial(SimpleHTTPRequestHandler, directory=root.parent)
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}/{root.name}/"
        finally:
            server.shutdown()
            thread.join()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url", nargs="?", help="Use a deployed URL, or omit it to start a local server.")
    parser.add_argument("--receipt", type=Path)
    parser.add_argument("--case", action="append", choices=[name for name, _ in CASES])
    args = parser.parse_args()
    results = []
    with site(args.url) as url, sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.getenv("CHROMIUM") or shutil.which("chromium"))
        version = browser.version
        for name, check in CASES:
            if args.case and name not in args.case:
                continue
            page = browser.new_page()
            state = {"requests": [], "writes": [], "page_errors": []}
            def request(req):
                state["requests"].append(req.url)
                if req.method not in ("GET", "HEAD", "OPTIONS"):
                    state["writes"].append(req.url)
            page.on("request", request)
            page.on("pageerror", lambda error: state["page_errors"].append(str(error)))
            # Route the inert off-origin reference to an empty local response if requested.
            page.route("https://example.invalid/**", lambda route: route.fulfill(status=204))
            start = monotonic()
            row = {"name": name, "case": check.__name__}
            try:
                response = page.goto(url, wait_until="load")
                assert response and response.ok, f"Site returned {response.status if response else 'no response'}."
                check(page, state)
                if state["page_errors"]:
                    raise AssertionError(f"Uncaught page errors: {state['page_errors']}")
                row["outcome"] = "PASS"
            except Exception as exc:
                row.update(outcome="FAIL", actual=str(exc))
                if args.receipt:
                    args.receipt.parent.mkdir(parents=True, exist_ok=True)
                    page.screenshot(path=args.receipt.with_name(args.receipt.stem + "-" + name + ".png"))
            if "measurements" in state:
                row["measurements"] = state["measurements"]
            row.update(seconds=round(monotonic() - start, 2), page_errors=state["page_errors"])
            results.append(row)
            print(json.dumps(row, ensure_ascii=False), flush=True)
            page.close()
        browser.close()
    if args.receipt:
        args.receipt.parent.mkdir(parents=True, exist_ok=True)
        args.receipt.write_text(json.dumps({"browser": version, "url": url, "cases": results},
                                           ensure_ascii=False, indent=2) + "\n")
    return int(any(row["outcome"] != "PASS" for row in results))


if __name__ == "__main__":
    sys.exit(main())
