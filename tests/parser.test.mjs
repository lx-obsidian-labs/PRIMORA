import test from "node:test";
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { parse, PrimoraParseError } from "../web/parser.mjs";

test("canonical AST v1 parser handles core statements and nested blocks", () => {
  const ast = parse('ask "Name?" and save as name\nset total to 2 + 3\nif total is at least 5\n repeat 2 times\n  show "ok"\n end\nelse\n show "no"\nend');
  assert.equal(ast.kind, "Program");
  assert.equal(ast.version, "1");
  assert.equal(ast.body[0].kind, "Ask");
  assert.equal(ast.body[1].value.operator, "+");
  assert.equal(ast.body[2].then[0].kind, "Repeat");
  assert.equal(ast.body[2].then[0].body[0].kind, "Show");
  assert.equal(ast.body[2].else[0].kind, "Show");
});
test("expression precedence and source spans are preserved", () => {
  const ast = parse("show (2 + 3) * 4");
  const expr = ast.body[0].value;
  assert.equal(expr.operator, "*");
  assert.equal(expr.left.operator, "+");
  assert.deepEqual(expr.left.span.start, { line: 1, column: 6 });
});
test("malformed syntax and chained comparisons fail closed", () => {
  for (const source of ["else", "end", "if true\nshow 1", "repeat 2 times\nshow 1", "show f(1)", "show a.b", "show 1 < 2 < 3"]) {
    assert.throws(() => parse(source), PrimoraParseError, source);
  }
});

test("Python and JavaScript emit identical canonical AST v1 JSON", () => {
  const programs = [
    'show "Hello, world!"',
    'set total to 2 + 3 * 4\nshow total',
    'ask "Name?" and save as name\nshow "Hi, " + name',
    'if 10 is at least 10\n show "yes"\nelse\n show "no"\nend',
    'repeat 3 times\n if true and not false\n  show "λ"\n end\nend',
    'show (2 + 3) * 4',
    '# heading\n\nset result to 5.5 + 1.25\nshow result',
  ];
  const python = 'import json,sys; from language.parser import parse; print(json.dumps(parse(sys.argv[1]), ensure_ascii=False, separators=(",", ":")))';
  for (const source of programs) {
    const result = spawnSync("python", ["-c", python, source], { encoding: "utf8" });
    assert.equal(result.status, 0, result.stderr);
    assert.deepEqual(parse(source), JSON.parse(result.stdout), source);
  }
});
