---
format_version: 1
id: viewer.table-layout
kind: rule
category: testing-and-quality
severity: must
checks: []
---
# Work package verification

Read each operating condition and compare the observed result with the acceptance criterion.

| ID | Work package | Operating condition | Expected result | Evidence | Owner |
| --- | --- | --- | --- | --- | --- |
| WP-01 | Document reader | Open a second engineering document after the first document has finished loading. | Display the complete document and preserve the original source text. | Browser check | Reader team |
| WP-02 | Diagram renderer | Load a document with an incomplete diagram and two complete paragraphs. | Keep both paragraphs visible and show the original diagram source. | Rendering log | Graphics team |
| WP-03 | File input | Select a local file with a Unicode name and Windows line endings. | Show the file name and preserve all original lines. | File check | Input team |
| WP-04 | Table layout | Open the work package table on a wide desktop display. | Give the table the available reading width and keep reference IDs together. | Layout measurement | Interface team |
| WP-05 | Source view | Select the source view after the document loads. | Show the complete source with the same characters and line endings. | Source comparison | Reader team |
| WP-06 | Local processing | Read a document that contains a remote image reference. | Keep the reference visible and prevent a network request. | Network receipt | Security team |
