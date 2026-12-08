import assert from "node:assert/strict";
import test from "node:test";
import { splitDocument } from "../renderer.js";

const cases = [
  ["empty document", "", null, ""],
  ["normal block", "---\nid: ABC\n---\n# Start\n", "id: ABC\n", "# Start\n"],
  ["empty block", "---\n---\n", "", ""],
  ["closing delimiter at end", "---\nid: A\n---", "id: A\n", ""],
  ["initial BOM and CRLF", "\uFEFF---\r\nid: A\r\n---\r\nB\r\n", "id: A\r\n", "B\r\n"],
  ["unclosed block", "---\nx: 1\n", null, "---\nx: 1\n"],
  ["later horizontal rule", "# Title\n---\n", null, "# Title\n---\n"],
  ["indented delimiter", "---\nx: |\n  ---\n---\nB", "x: |\n  ---\n", "B"],
  ["metadata remains verbatim", "---\nx: [open\n# note\nx: 2\n---\nC", "x: [open\n# note\nx: 2\n", "C"]
];
for (const [name, input, metadata, body] of cases) {
  test(name, () => assert.deepEqual(splitDocument(input), { metadata, body }));
}
