import { renderDocument } from './renderer.js';

const byId = (id) => document.getElementById(id);
const rendered = byId('rendered-view');
const source = byId('source-view');
const tabs = [byId('rendered-tab'), byId('source-tab')];
const input = byId('file-input');
const dialog = byId('paste-dialog');
const paste = byId('paste-input');
const status = byId('status');
let generation = 0;
let originalPaste = null;

const sample = [
  '---',
  'format_version: 1',
  'id: viewer.reader-guide',
  'kind: principle',
  'category: architecture-and-design',
  'severity: should',
  'checks:',
  '  - enforcement: human-review',
  '    effect: advisory',
  '    verifiability: human-judgment',
  '---',
  '# Reading an engineering document',
  '',
  'Use this sample to explore the reader. Open a local Markdown file or paste its text to read your own document.',
  '',
  '## Read the document',
  '',
  'The front matter gives the document ID and identifies the review method. The headings below it divide the engineering content into sections.',
  '',
  '| View | Use |',
  '| --- | --- |',
  '| Rendered | Read sections, tables, code and diagrams. |',
  '| Source | Inspect the original Markdown and YAML. |',
  '',
  '## Inspect the source',
  '',
  '1. Select Source to see the complete document.',
  '2. Select Rendered to return to the reader.',
  '',
].join('\n');

function selectView(index) {
  tabs.forEach((tab, i) => {
    tab.tabIndex = i === index ? 0 : -1;
    tab.setAttribute('aria-selected', String(i === index));
  });
  rendered.hidden = index !== 0;
  source.hidden = index !== 1;
}

tabs.forEach((tab, i) => {
  tab.addEventListener('click', () => selectView(i));
  tab.addEventListener('keydown', (event) => {
    const next = { ArrowLeft: 1 - i, ArrowRight: 1 - i, Home: 0, End: 1 }[event.key];
    if (next === undefined) return;
    event.preventDefault();
    selectView(next);
    tabs[next].focus();
  });
});

function setOutline(container) {
  const outline = byId('outline');
  outline.replaceChildren();
  const headings = container.querySelectorAll('.markdown-body :is(h1,h2,h3,h4,h5,h6)');
  byId('no-headings').hidden = headings.length > 0;
  for (const heading of headings) {
    const item = document.createElement('li');
    if (!['H1','H2'].includes(heading.tagName)) item.className = 'nested';
    const jump = document.createElement('button');
    jump.type = 'button';
    jump.textContent = heading.textContent;
    jump.addEventListener('click', () => {
      selectView(0);
      heading.tabIndex = -1;
      heading.focus();
    });
    item.append(jump);
    outline.append(item);
  }
}

async function displayDocument(text, name, request) {
  if (request !== generation) return;
  byId('filename').textContent = name;
  source.querySelector('code').textContent = text;
  rendered.replaceChildren();
  setOutline(rendered);
  selectView(0);
  status.textContent = 'Opening document…';
  const content = document.createElement('div');
  try {
    await renderDocument(text, content);
    if (request !== generation) return;
    rendered.replaceChildren(content);
    setOutline(content);
    status.textContent = text.length ? '' : 'This document is empty.';
  } catch {
    if (request !== generation) return;
    selectView(1);
    status.textContent = 'The reader could not render this document. Its source is available.';
  }
}

byId('file-open').addEventListener('click', () => input.click());
input.addEventListener('change', async () => {
  const file = input.files[0];
  if (!file) return;
  input.value = '';
  const request = ++generation;
  try {
    const bytes = await file.arrayBuffer();
    const text = new TextDecoder('utf-8', { fatal: true, ignoreBOM: true }).decode(bytes);
    await displayDocument(text, file.name, request);
  } catch {
    if (request === generation) status.textContent = 'The file could not be opened as UTF-8 text.';
  }
});

byId('paste-open').addEventListener('click', () => {
  paste.value = '';
  originalPaste = null;
  dialog.showModal();
  paste.focus();
});
byId('paste-cancel').addEventListener('click', () => dialog.close());
paste.addEventListener('input', () => { originalPaste = null; });
paste.addEventListener('paste', (event) => {
  // A textarea normalizes line endings. Keep a complete clipboard paste as supplied.
  if (!event.clipboardData || paste.selectionStart !== 0 || paste.selectionEnd !== paste.value.length) return;
  const text = event.clipboardData.getData('text/plain');
  event.preventDefault();
  paste.value = text;
  originalPaste = text;
});
byId('paste-form').addEventListener('submit', (event) => {
  event.preventDefault();
  const text = originalPaste ?? paste.value;
  dialog.close();
  void displayDocument(text, 'Pasted document', ++generation);
});

void displayDocument(sample, 'reader-guide.md', ++generation);
