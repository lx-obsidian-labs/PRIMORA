import test from "node:test";
import assert from "node:assert/strict";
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
