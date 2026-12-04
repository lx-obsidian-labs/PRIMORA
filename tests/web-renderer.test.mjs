// The authoritative static renderer currently runs in the Python package.
// This test asserts the shared IR fixture remains importable in the browser toolchain.
import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { validateWebIR } from "../web/web-ir.mjs";

test("static renderer input fixture remains valid in JavaScript runtime", async () => {
  const document = JSON.parse(await readFile(new URL("./fixtures/web-site-v1.json", import.meta.url), "utf8"));
  assert.equal(validateWebIR(document).site.pages.length, 2);
});
