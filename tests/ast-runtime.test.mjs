import test from "node:test";
import assert from "node:assert/strict";
import { parse, PrimoraParseError } from "../web/parser.mjs";
import { execute, PrimoraRuntimeError } from "../web/ast-runtime.mjs";
import fs from "node:fs";

const cases = JSON.parse(fs.readFileSync(new URL("./conformance/cases.json", import.meta.url), "utf8"));
const numericCases = JSON.parse(fs.readFileSync(new URL("./conformance/numeric_cases.json", import.meta.url), "utf8"));
test("shared conformance corpus executes through canonical AST", () => {
  for (const item of cases) {
    if (item.error) assert.throws(() => execute(parse(item.source), item.inputs ?? []), error => error instanceof PrimoraRuntimeError || error instanceof PrimoraParseError, item.name);
    else {
      const result = execute(parse(item.source), item.inputs ?? []);
      assert.deepEqual(result.output, item.output, item.name);
      for (const [name, value] of Object.entries(item.variables ?? {})) assert.equal(result.variables[name], value, item.name);
    }
  }
});
test("boolean operators are eager", () => {
  assert.throws(() => execute(parse('if false and (1 / 0 == 0)\n show "no"\nend')), PrimoraRuntimeError);
});
test("AST evaluator uses JavaScript remainder semantics", () => {
  assert.deepEqual(execute(parse("show -5 % 3")).output, ["-2"]);
});
test("rejects unknown AST node kinds", () => {
  const ast = parse("show 1"); ast.body[0].kind = "ExecuteSource";
  assert.throws(() => execute(ast), PrimoraRuntimeError);
});

test("portable numeric conformance corpus", () => {
  for (const item of numericCases) {
    if (item.error) assert.throws(() => execute(parse(item.source)), PrimoraRuntimeError, item.name);
    else assert.deepEqual(execute(parse(item.source)).output, item.output, item.name);
  }
});
