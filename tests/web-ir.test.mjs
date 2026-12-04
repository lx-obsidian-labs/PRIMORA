import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { validateWebIR, WebIRValidationError } from "../web/web-ir.mjs";

const fixture = JSON.parse(await readFile(new URL("./fixtures/web-site-v1.json", import.meta.url), "utf8"));
const clone = value => structuredClone(value);

test("shared Web Document IR fixture validates", () => {
  assert.equal(validateWebIR(clone(fixture)).kind, "WebSite");
});
test("unknown block kinds fail closed", () => {
  const doc = clone(fixture); doc.site.pages[0].blocks.push({ kind: "RawHTML", html: "<script>" });
  assert.throws(() => validateWebIR(doc), WebIRValidationError);
});
test("executable URL schemes are rejected", () => {
  const doc = clone(fixture); doc.site.pages[0].blocks.push({ kind: "Link", label: "Bad", to: "javascript:alert(1)" });
  assert.throws(() => validateWebIR(doc), /URL scheme/);
});
test("duplicate routes are rejected", () => {
  const doc = clone(fixture); doc.site.pages.push(clone(doc.site.pages[0]));
  assert.throws(() => validateWebIR(doc), /duplicate page route/);
});
test("non-decorative images require alternative text", () => {
  const doc = clone(fixture); doc.site.pages[0].blocks.push({ kind: "Image", asset: "hero", decorative: false });
  assert.throws(() => validateWebIR(doc), /alt/);
});
test("path traversal links are rejected", () => {
  const doc = clone(fixture); doc.site.pages[0].blocks.push({ kind: "Link", label: "Bad", to: "/../../secret" });
  assert.throws(() => validateWebIR(doc), /path traversal/);
});
test("CSS declaration injection is rejected", () => {
  const doc = clone(fixture); doc.site.pages[0].blocks.push({ kind: "Stack", direction: "vertical", gap: "1rem;color:red", children: [] });
  assert.throws(() => validateWebIR(doc), /numeric CSS length/);
});
test("unsafe theme CSS values are rejected", () => {
  const doc = clone(fixture); doc.site.theme.colors.primary = "red;background:url(https://evil.example)";
  assert.throws(() => validateWebIR(doc), /hex colour or CSS colour name/);
});

test("rich content nodes validate in the shared IR", () => {
  const doc = clone(fixture);
  doc.site.pages[0].blocks.push({ kind: "Quote", text: "Comfort first.", citation: "SOLE DISTRICT" }, { kind: "List", ordered: true, items: ["Cushioned sole", "Breathable upper"] }, { kind: "Divider" }, { kind: "Badge", label: "New arrival", variant: "success" });
  assert.equal(validateWebIR(doc).kind, "WebSite");
});
test("empty rich content lists are rejected", () => {
  const doc = clone(fixture); doc.site.pages[0].blocks.push({ kind: "List", items: [] });
  assert.throws(() => validateWebIR(doc), /1..100 list items/);
});
