---
format_version: 1
id: viewer.guide
kind: principle
category: architecture-and-design
severity: should
checks: []
---
# EJJ-MD Viewer

[Open the viewer](https://ejacklab.github.io/ejj-md-viewer/).

Open a UTF-8 Markdown file or paste its text. Select Rendered to read the document. Select Source to inspect the original text. The viewer keeps the input in browser memory.

## Start the viewer

Run this command in the repository directory. Open http://127.0.0.1:8000/ in your browser.

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

## Read a document

1. Select Open file and choose a Markdown file. To use text from the clipboard, select Paste Markdown and then View document.
2. Use Contents to move to a heading. On a small screen, scroll to the document.
3. Read the YAML header above the document body. The viewer displays the header as text. Comments and field order stay visible.
4. Expand Diagram source to inspect a Mermaid block. If a diagram cannot render, inspect its source.
5. Select Source to read the full input. Open another document to replace the current one. Reload the page to return to the guide.

## Deployment

The site uses static files. The browser loads both JavaScript libraries from the site. Each Mermaid frame loads the local diagram library when needed. The application has no upload endpoint, analytics, or persistent document store.

Select GitHub Actions as the Pages source. A push to main starts the workflow. For a local deployment check, run the following commands. Use a new output directory.

```sh
python3 scripts/site.py _site
python3 -m http.server 8000 --bind 127.0.0.1 --directory _site
```

## Scope and limits

Version 0.1 is a read-only viewer. It preserves UTF-8 source text. Input with invalid UTF-8 cannot open. A missing closing header delimiter leaves the text in the body. Embedded HTML, image references, and link destinations appear as text. The viewer does not fetch document resources.

The diagram component uses a sandbox and Mermaid strict mode. It displays the source if the diagram uses a configuration directive or exceeds the configured limit. Each diagram has a 50,000-character input limit and a 500-edge configuration limit. Large documents and diagrams use browser memory. See the test results for measured cases.

## Verification

See [acceptance criteria](docs/acceptance.md), [component decisions](docs/research.md), and the [execution record](docs/execution.md). The distribution includes its dependency licenses. To reproduce the vendor files from the pinned archives, run `python3 scripts/vendor.py`.

Run the unit checks with Node.js 24. To run the browser checks, install Python Playwright and Chromium, then set CHROMIUM to the browser executable. The browser harness starts its own local server.

```sh
node --test tests/renderer-unit.mjs
python3 tests/browser.py
```
