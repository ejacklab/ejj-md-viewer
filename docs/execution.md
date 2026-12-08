---
format_version: 1
id: viewer.execution
kind: principle
category: testing-and-quality
severity: should
checks:
  - enforcement: human-review
    effect: advisory
    verifiability: human-judgment
---
# Execution record

| Stage | Result | Evidence |
| --- | --- | --- |
| W01 | The connected account was 661818yijack. Two source revisions were read. The target repository returned HTTP 404. | research.md and issues/access |
| W02 | Compared Markdown, YAML, and diagram options. Selected two local JavaScript distributions. | research.md and scripts/vendor.py |
| W03 | Defined input, source, render, and diagram behavior. | acceptance.md |
| W04 | Prepared fixtures and expected results before the viewer implementation. | tests/fixtures and acceptance.md |
| W05 | Created the local file and paste controls, source and rendered views, and diagram component. | app.js, renderer.js, diagram.js |
| W06 | Nine unit checks passed. Eight browser cases passed against the working directory. The same eight cases passed against the packaged site at /ejj-md-viewer/. | evidence/unit.txt, evidence/browser-local.json, evidence/browser-package.json |
| W07 | The independent reviewer checked the source and ran a separate browser session. The built-in guide failed a format rule. The correction passed a separate check. | review.md, issues/guide, evidence/reviewer-browser.json |
| W08 | Published the verified implementation to the public repository after the owner approved public visibility. The remote Git tree matched the local tree. The build and deploy jobs passed. | evidence/deployment.json, evidence/site-sha256.json, issues/access/closure.json |
| W09 | Opened the public site in a browser. The pasted document rendered. The diagram showed both labels. Source showed the full input, including its final newline. | evidence/deployment.json and README.md |

## Limits of verification

The interactive checks used Chromium 158.0.8127.0. They cover the fixtures and the observed requests. They do not establish security for every possible document or compatibility with every browser. The documentation uses short instructions and a technical language review. Formal dictionary compliance with ASD-STE100 was not certified.
