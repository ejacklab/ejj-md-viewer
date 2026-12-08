---
format_version: 1
id: viewer.independent-review
kind: principle
category: testing-and-quality
severity: should
checks:
  - enforcement: human-review
    effect: advisory
    verifiability: human-judgment
---
# Independent review

## Scope

The reviewer inspected the input controls, renderer, diagram frame, security policies, and test assertions. The reviewer used a separate local HTTP server and Chromium 158.0.8127.0. This review covers the local application.

| Check | Result |
| --- | --- |
| File preservation | The source view retained the UTF-8 byte order mark, CRLF line endings, Chinese characters, trailing spaces, and final newline in the test file. |
| Document layout | The metadata view retained its comment and line endings. A later delimiter produced a rule in the body. The page fit a 320-pixel viewport. |
| Input replacement | Opening an empty file removed the previous source and displayed an empty-file message. |
| Local processing | The browser recorded five GET requests for application resources in the independent file test. All used the local server. The browser acceptance suite also checked document resource references and write requests. |
| Dependency identity | Two Markdown files and three Mermaid files matched the pinned archive contents. Both archives matched the recorded SHA-512 values. |
| Rendering isolation | The Markdown parser escapes raw HTML. Its resource rules show locations as text. Each diagram uses a separate frame with an opaque origin. The diagram page denies connections and image loads. The viewer does not bind diagram callbacks. |
| Automated checks | Nine unit checks passed in a separate run. All eight local browser cases passed in the W06 receipt. The diagram check inspected the SVG and its labels. |
| Guide correction | The reviewer found strong emphasis in two instructions. The team retained the original observation before editing. The corrected source passed a schema check and contained no strong-emphasis markers. |

## Evidence and limits

See [reviewer browser results](evidence/reviewer-browser.json), [browser acceptance results](evidence/browser-local.json), and [guide finding](issues/guide/record.json). The guide [closure record](issues/guide/closure.json) describes the correction check.

The local implementation passed this review. Browser evidence applies to the tested Chromium version and inputs. These checks do not certify all Mermaid inputs or browser engines. Public deployment needs its own browser check.
