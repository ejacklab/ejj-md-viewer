"""Measure the reader layout and test the browser's native copy operation."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil

from playwright.sync_api import expect, sync_playwright

from browser import FIXTURES, original, site, upload


FIXTURE = FIXTURES / "engineering-table.md"
VIEWPORTS = {"desktop": (1440, 900), "mobile": (375, 812)}
MEASURE = """table => {
    const rect = el => el.getBoundingClientRect();
    const round = n => Math.round(n * 10) / 10;
    const lines = cell => {
        const range = new Range();
        range.selectNodeContents(cell);
        return new Set(Array.from(range.getClientRects(), r => Math.round(r.y))).size;
    };
    const host = document.querySelector('#rendered-view');
    const rows = Array.from(table.tBodies[0].rows);
    const ancestors = [];
    for (let e = table; e && e !== document.body; e = e.parentElement) {
        if (e.scrollWidth > e.clientWidth && ['auto','scroll'].includes(getComputedStyle(e).overflowX)) {
            ancestors.push(e);
        }
    }
    let maxScroll = 0;
    if (ancestors.length) {
        const scroller = ancestors[0];
        scroller.scrollLeft = scroller.scrollWidth;
        maxScroll = scroller.scrollLeft;
        scroller.scrollLeft = 0;
    }
    return {
        pageWidth: document.documentElement.scrollWidth, availableWidth: round(rect(host).width),
        tableWidth: round(rect(table).width), firstRowCellWidths: Array.from(rows[0].cells, c => round(rect(c).width)),
        rows: rows.map(r => ({id: r.cells[0].textContent, lines: Array.from(r.cells, lines), height: round(rect(r).height)})),
        localScrollDistance: maxScroll
    };
}"""


def expected_cells():
    rows = [line for line in FIXTURE.read_text().splitlines() if line.startswith("|")]
    return [[value.strip() for value in row.strip("|").split("|")] for row in rows if "---" not in row]


def copy_selection(page, target):
    # A DOM Range controls the selection. Chromium writes its native clipboard on Ctrl+C.
    target.evaluate("""element => { const r = new Range(); r.selectNodeContents(element);
      const s = getSelection(); s.removeAllRanges(); s.addRange(r); }""")
    page.keyboard.press("Control+c")
    return page.evaluate("navigator.clipboard.readText()")


def check(browser, url, target, phase, name, dimensions):
    width, height = dimensions
    ctx = browser.new_context(viewport={"width": width, "height": height},
                              permissions=["clipboard-read", "clipboard-write"], device_scale_factor=1)
    page = ctx.new_page()
    page.goto(url)
    upload(page, FIXTURE.name)
    table = page.locator(".markdown-body table")
    expect(table).to_be_visible()
    metrics = table.evaluate(MEASURE)
    table.scroll_into_view_if_needed()
    page.screenshot(path=target / f"{phase}-{name}.png")
    clipboard = copy_selection(page, table)
    copied = [row.split("\t") for row in clipboard.strip("\r\n").splitlines()]
    row_clipboard = copy_selection(page, table.locator("tbody tr").nth(2))
    metrics.update(singleRowClipboard=row_clipboard,
                   singleRowMatchesFixture=row_clipboard.strip("\r\n").split("\t") == expected_cells()[3])
    original(page, FIXTURE.read_text())
    metrics.update(viewport=[width, height], clipboard=clipboard, clipboardMatchesFixture=copied == expected_cells(),
                   sourceMatchesFixture=True)
    ctx.close()
    return metrics


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=["before", "after"])
    parser.add_argument("output", type=Path)
    parser.add_argument("--url")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    with site(args.url) as url, sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.getenv("CHROMIUM") or shutil.which("chromium"))
        record = {"browser": browser.version, "fixture_sha256": hashlib.sha256(FIXTURE.read_bytes()).hexdigest()}
        for name, size in VIEWPORTS.items():
            record[name] = check(browser, url, args.output, args.phase, name, size)
        browser.close()
    (args.output / f"{args.phase}.json").write_text(json.dumps(record, indent=2) + "\n")
    if args.phase == "after":
        before = json.loads((args.output / "before.json").read_text())
        assert record["fixture_sha256"] == before["fixture_sha256"]
        for name in VIEWPORTS:
            metrics = record[name]
            assert metrics["viewport"] == before[name]["viewport"]
            assert metrics["clipboardMatchesFixture"] and metrics["singleRowMatchesFixture"] and metrics["sourceMatchesFixture"]
            assert metrics["pageWidth"] == VIEWPORTS[name][0]
            assert all(r["lines"][0] == 1 for r in metrics["rows"])
        desk, base = record["desktop"], before["desktop"]
        assert desk["tableWidth"] > base["tableWidth"]
        assert sum(r["height"] for r in desk["rows"]) < sum(r["height"] for r in base["rows"])


if __name__ == "__main__":
    main()
