import test from "node:test";
import assert from "node:assert/strict";
import { parse } from "../web/parser.mjs";
import { execute, PrimoraRuntimeError } from "../web/ast-runtime.mjs";

test("AST validator rejects extra fields", () => {
  const ast = parse('show "safe"'); ast.body[0].source = "import os";
  assert.throws(() => execute(ast), PrimoraRuntimeError);
});
test("AST validator rejects invalid spans", () => {
  const ast = parse('show "safe"'); ast.body[0].span.start.column = 0;
  assert.throws(() => execute(ast), PrimoraRuntimeError);
});
test("AST validator rejects unsupported operators", () => {
  const ast = parse("show 1 + 2"); ast.body[0].value.operator = "eval";
  assert.throws(() => execute(ast), PrimoraRuntimeError);
});
test("AST validator rejects excessive expression nesting", () => {
  const ast = parse("show 1");
  let expr = ast.body[0].value;
  for (let i = 0; i < 70; i++) expr = { kind: "UnaryExpression", span: ast.body[0].span, operator: "+", operand: expr };
  ast.body[0].value = expr;
  assert.throws(() => execute(ast), PrimoraRuntimeError);
});
