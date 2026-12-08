---
format_version: 1
id: viewer.acceptance
kind: rule
category: testing-and-quality
severity: must
checks: []
---
# Viewer acceptance checks

## W03 — Behavior and boundaries

The input control reads one file or accepts pasted text. The source view shows the original text. The reader separates a complete front matter block and renders the body. The diagram renderer processes Mermaid blocks. The page must keep the document available if a block cannot render. The user can switch views without loading the document again.

## W04 — Fixtures and expected results

| ID | Input and action | Observable result |
| --- | --- | --- |
| AC01 | Open complete.md through the file control. | Show Pump control, the paragraph, a two-item list, a table cell with 42 kPa and a code block with its literal string. |
| AC02 | Inspect the header and diagram in complete.md. | Show pump.control separately from the body. Draw an SVG diagram with Read pressure and Record result. |
| AC03 | Paste a second document, then select Source. | Show the complete new text, including Unicode, spaces and blank lines. Returning to the reader shows the second document. |
| AC04 | Open incomplete.md. | Keep the draft title and final line available. Preserve the unclosed delimiter in Source. |
| AC05 | Open malformed.md. | Show both paragraphs. Keep the YAML text and failed diagram source accessible. |
| AC06 | Generate the input with tests/fixtures/large.py. Open it. | Show the first and last of 2,000 paragraphs. Source contains the full input. |
| AC07 | Open inert.md. Observe the rendered elements and network traffic. | Show the final sentence. Document input cannot create an active script, frame or form, or request the external image. |
| AC08 | Use a narrow viewport and keyboard. | The reader fits the viewport. Each primary control can receive keyboard focus. The reader and source can be selected with the keyboard. |
| AC09 | Deploy the verified revision. Open the public site in a browser. | The site loads under its project path. A user can load a document and inspect both views. |
