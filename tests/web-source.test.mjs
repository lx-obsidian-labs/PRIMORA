import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { parseWebSource, websiteAstToIR } from "../web/web-source.mjs";
import { validateWebIR } from "../web/web-ir.mjs";

const source = await readFile(new URL("./fixtures/sole-district.pri", import.meta.url), "utf8");
test("JavaScript website parser emits AST v2 and lowers to valid Web IR", () => {
  const ast = parseWebSource(source);
  assert.equal(ast.kind, "WebsiteProgram");
  assert.equal(ast.version, "2");
  const ir = websiteAstToIR(ast);
  assert.equal(validateWebIR(ir).site.name, "SOLE DISTRICT");
  assert.deepEqual(ir.site.pages.map(page => page.route), ["/", "/shop", "/contact"]);
});
test("JavaScript website parser rejects unclosed blocks", () => {
  assert.throws(() => parseWebSource('site "Broken"\n page "Home" at "/"\n heading 1 "Hello"\nend'), /needs 'end'/);
});

test("JavaScript parser rejects duplicate routes and unsafe paths", () => {
  assert.throws(() => parseWebSource('site "X"\n page "A" at "/"\n end\n page "B" at "/"\n end\nend'), /routes must be unique/);
  assert.throws(() => parseWebSource('site "X"\n page "A" at "/../admin"\n end\nend'), /URL-safe/);
});
test("JavaScript parser rejects dangling links and invalid theme tokens", () => {
  assert.throws(() => parseWebSource('site "X"\n page "A" at "/"\n button "Go" to "/missing"\n end\nend'), /does not match a page route/);
  assert.throws(() => parseWebSource('site "X"\n theme "minimal"\n color neon "#FFFFFF"\n end\n page "A" at "/"\n end\nend'), /unknown color token/);
  assert.throws(() => parseWebSource('site "X"\n theme "minimal"\n color primary "red"\n end\n page "A" at "/"\n end\nend'), /#RRGGBB/);
});
