import MarkdownIt from "./vendor/markdown-it.mjs";

const markdown = new MarkdownIt({ html: false, linkify: false, typographer: false });
const escape = markdown.utils.escapeHtml;

// Keep resource locations visible without giving the document network controls.
markdown.renderer.rules.image = (tokens, index, options, env, renderer) => {
  const token = tokens[index];
  const label = renderer.renderInlineAsText(token.children || [], options, env);
  return `<span class="image-ref">[${escape(label)}] (${escape(token.attrGet("src") || "")})</span>`;
};
markdown.renderer.rules.link_open = (tokens, index, options, env) => {
  env.linkDestinations.push(tokens[index].attrGet("href") || "");
  return '<span class="link-ref">';
};
markdown.renderer.rules.link_close = (tokens, index, options, env) =>
  `</span> (${escape(env.linkDestinations.pop() || "")})`;

export function splitDocument(source) {
  const opening = /^\uFEFF?---\r?\n/.exec(source);
  if (!opening) return { metadata: null, body: source };
  const closing = /^---(?:\r?\n|$)/gm;
  closing.lastIndex = opening[0].length;
  const match = closing.exec(source);
  if (!match) return { metadata: null, body: source };
  return {
    metadata: source.slice(opening[0].length, match.index),
    body: source.slice(closing.lastIndex)
  };
}

function displayDiagram(block) {
  const code = block.firstElementChild;
  const source = code.textContent;
  const section = document.createElement("figure");
  section.className = "mermaid-diagram";
  const details = document.createElement("details");
  const summary = document.createElement("summary");
  summary.textContent = "Diagram source";
  details.append(summary);
  block.replaceWith(section);
  details.append(block);
  section.append(details);

  // The frame loads only on demand. Its opaque origin cannot read the viewer.
  const frame = document.createElement("iframe");
  frame.setAttribute("sandbox", "allow-scripts");
  frame.setAttribute("referrerpolicy", "no-referrer");
  frame.setAttribute("loading", "lazy");
  frame.setAttribute("tabindex", "-1");
  frame.setAttribute("title", "Mermaid diagram");
  frame.setAttribute("width", "100%");
  frame.setAttribute("height", "180");
  frame.src = new URL("./diagram.html", import.meta.url).href;
  frame.addEventListener("load", () => {
    const channel = new MessageChannel();
    channel.port1.onmessage = ({ data }) => {
      if (data?.ok && Number.isFinite(data.height)) {
        frame.height = String(Math.max(40, Math.min(Math.ceil(data.height), 100000)));
      } else {
        frame.remove();
        summary.textContent = "Diagram unavailable. Show source";
        details.open = true;
      }
      channel.port1.close();
    };
    frame.contentWindow.postMessage({ source }, "*", [channel.port2]);
  }, { once: true });
  section.prepend(frame);
}

export function renderDocument(source, container) {
  const { metadata, body } = splitDocument(source);
  const elements = [];
  if (metadata !== null) {
    const section = document.createElement("section");
    section.className = "frontmatter";
    const heading = document.createElement("h2");
    heading.textContent = "YAML front matter";
    const value = document.createElement("pre");
    value.textContent = metadata;
    section.append(heading, value);
    elements.push(section);
  }
  const article = document.createElement("article");
  article.className = "markdown-body";
  article.innerHTML = markdown.render(body, { linkDestinations: [] });
  for (const code of article.querySelectorAll("pre > code.language-mermaid")) {
    displayDiagram(code.parentElement);
  }
  elements.push(article);
  container.replaceChildren(...elements);
}
