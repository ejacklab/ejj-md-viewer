window.addEventListener("message", async function receive(event) {
  if (event.source !== parent || event.ports.length !== 1) return;
  window.removeEventListener("message", receive);
  const port = event.ports[0];
  const container = document.getElementById("diagram");
  try {
    const source = event.data?.source;
    // Document-level configuration can change Mermaid's rendering policy.
    if (typeof source !== "string" || source.length > 50000 ||
        /%%\s*\{/.test(source) || /^\s*---(?:\r?\n|$)/.test(source)) {
      throw new Error("Diagram configuration or size is outside viewer limits.");
    }
    mermaid.initialize({
      startOnLoad: false, securityLevel: "strict", htmlLabels: false,
      suppressErrorRendering: true, maxTextSize: 50000, maxEdges: 500,
      theme: "neutral", flowchart: { htmlLabels: false }
    });
    const { svg } = await mermaid.render("view-diagram", source);
    container.innerHTML = svg;
    // Keep references inside the generated diagram. Never bind interactive callbacks.
    for (const element of container.querySelectorAll("a, image, script, iframe, object, embed")) {
      if (element.localName === "a") element.replaceWith(...element.childNodes);
      else element.remove();
    }
    port.postMessage({ ok: true, height: container.getBoundingClientRect().height + 2 });
  } catch {
    container.replaceChildren();
    port.postMessage({ ok: false });
  } finally {
    port.close();
  }
});
