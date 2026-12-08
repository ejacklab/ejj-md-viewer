---
format_version: 1
id: viewer.research
kind: principle
category: architecture-and-design
severity: should
checks:
- enforcement: human-review
  effect: advisory
  verifiability: human-judgment
---
# Viewer scope and component selection

## W01 Source records

The GitHub connection reported account `661818yijack`. The two source files had the following Git blob IDs.

| Source | Main revision | File blob |
| --- | --- | --- |
| [Format specification](https://github.com/661818yijack/ejj-md-file-format/blob/b243bea8ebf3da98cb01fb5d4fe59a7dbb1bde29/SPEC.md) | b243bea8ebf3da98cb01fb5d4fe59a7dbb1bde29 | 0de55c1c5baace174736e21fe436374db202b44c |
| [Engineering Foundations](https://github.com/661818yijack/ej-engineering-foundations/blob/8d0f66bd3c493ef916273c1f582161b2a8eb9e55/00-engineering-foundations.md) | 8d0f66bd3c493ef916273c1f582161b2a8eb9e55 | 6adc9b265f55a660cec9cec14510df7defab53bc |

The format uses UTF-8. Readers accept LF and CRLF. A line that contains exactly three hyphens opens the header at the start of a file. The next such line closes it. Later delimiter lines belong to the body. The header contains a YAML 1.2 mapping. The body contains CommonMark text. A Mermaid fence contains diagram source.

The [format repository README](https://github.com/661818yijack/ejj-md-file-format/blob/b243bea8ebf3da98cb01fb5d4fe59a7dbb1bde29/README.md) describes a planned viewer at ejai.ai. The project authorization specifies GitHub Pages for this release. It also requires Markdown tables. The viewer displays source text and metadata. It does not determine format or language compliance.

The Foundations require evidence for material assumptions, comparison of total cost, preservation of source data, and independent verification of user-visible behavior. Use the agreed requirements to determine which checks must pass. Record observed results and limits.

The initial GitHub search for the main branch returned `InvalidInputException: Repository not found: ejacklab/ejj-md-viewer`. This result applies to the connected account at the time of inspection.

## W02 Component decisions

| Need | Options | Decision and basis |
| --- | --- | --- |
| Markdown and tables | markdown-it or react-markdown with remark-gfm | Use markdown-it in the browser. Its default parser supports tables. It can disable raw HTML. The React option adds a UI runtime and a separate extension for tables. |
| Header display | Display the original header or parse it with yaml | Display the original header as text. A delimiter scan suffices. This retains comments, spacing, and malformed text. The yaml package supports YAML 1.2 and document nodes. Parsing and conversion add work without a required user result. |
| Mermaid | Local Mermaid library or a remote rendering service | Run the library on the device. A remote service requires transmission of diagram source. Use strict settings. Keep site settings under application control. Display source if the diagram cannot render. |
| Application | Browser APIs or an application framework | Use native file input, text input, and DOM APIs. GitHub Pages can serve the application as static files. |

Security tests must check the document display path. The Markdown library can suppress raw HTML. Document image references still need a separate policy to prevent automatic requests. Mermaid supplies strict rendering and permits some document configuration by default. Verify the configured isolation and request restrictions in an actual browser. Published library features alone do not verify application behavior.

### Component sources

- [markdown-it parser](https://github.com/markdown-it/markdown-it) and [security guidance](https://github.com/markdown-it/markdown-it/blob/master/docs/safety.md).
- [react-markdown](https://github.com/remarkjs/react-markdown) and [remark-gfm](https://github.com/remarkjs/remark-gfm).
- [YAML document API](https://eemeli.org/yaml/).
- [Mermaid user guide](https://mermaid.js.org/intro/getting-started.html), [settings](https://mermaid.js.org/config/configuration.html), and [security level](https://mermaid.js.org/config/schema-docs/config.html#securitylevel).
