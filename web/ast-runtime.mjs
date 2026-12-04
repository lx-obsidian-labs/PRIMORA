// AST-driven PRIMORA v1 evaluator. It accepts AST data, never source text.
export class PrimoraRuntimeError extends Error {}

const isNumber = value => typeof value === "number" && Number.isFinite(value);
const IDENT = /^[A-Za-z_][A-Za-z0-9_]*$/;
const BINARY = new Set(["+", "-", "*", "/", "//", "%", "==", "!=", ">", ">=", "<", "<=", "and", "or"]);
const STATEMENT_FIELDS = {
  Show: ["kind", "span", "value"], Ask: ["kind", "span", "prompt", "target"],
  Set: ["kind", "span", "target", "value"], If: ["kind", "span", "condition", "then", "else"],
  Repeat: ["kind", "span", "count", "body"],
};
const EXPRESSION_FIELDS = {
  Literal: ["kind", "span", "value"], Identifier: ["kind", "span", "name"],
  UnaryExpression: ["kind", "span", "operator", "operand"],
  BinaryExpression: ["kind", "span", "operator", "left", "right"],
};
function fail(message, node) {
  const start = node?.span?.start;
  throw new PrimoraRuntimeError(start ? "Line " + start.line + ", column " + start.column + ": " + message : message);
}
function exactFields(node, fields) {
  return node && typeof node === "object" && !Array.isArray(node) &&
    Object.keys(node).length === fields.length && fields.every(key => Object.hasOwn(node, key));
}
function validPosition(pos) {
  return exactFields(pos, ["line", "column"]) && Number.isInteger(pos.line) && pos.line >= 1 &&
    Number.isInteger(pos.column) && pos.column >= 1;
}
function validateSpan(node) {
  if (!exactFields(node.span, ["start", "end"]) || !validPosition(node.span.start) || !validPosition(node.span.end))
    fail("AST node has an invalid source span.");
  const a = node.span.start, b = node.span.end;
  if (b.line < a.line || (b.line === a.line && b.column < a.column))
    fail("AST source span ends before it starts.");
}
function validateExpression(node, state, depth) {
  if (depth > 64) fail("AST nesting exceeds 64 levels.");
  if (++state.nodes > 10000) fail("AST contains more than 10,000 nodes.");
  if (!node || typeof node !== "object" || Array.isArray(node)) fail("Expression must be an AST object.");
  const kind = node.kind, fields = EXPRESSION_FIELDS[kind];
  if (!fields || !exactFields(node, fields)) fail("Expression node has an unknown kind or invalid fields.", node);
  validateSpan(node);
  if (kind === "Literal") {
    if (!(typeof node.value === "string" || typeof node.value === "boolean" || isNumber(node.value)))
      fail("AST literal must be text, a boolean or a finite number.", node);
    if (typeof node.value === "string" && node.value.length > 50000) fail("AST text literal exceeds 50,000 characters.", node);
  } else if (kind === "Identifier") {
    if (typeof node.name !== "string" || !IDENT.test(node.name)) fail("AST identifier is invalid.", node);
  } else if (kind === "UnaryExpression") {
    if (!["+", "-", "not"].includes(node.operator)) fail("AST unary operator is unsupported.", node);
    validateExpression(node.operand, state, depth + 1);
  } else {
    if (!BINARY.has(node.operator)) fail("AST binary operator is unsupported.", node);
    validateExpression(node.left, state, depth + 1);
    validateExpression(node.right, state, depth + 1);
  }
}
function validateStatements(nodes, state, depth) {
  if (depth > 64) fail("AST nesting exceeds 64 levels.");
  if (!Array.isArray(nodes)) fail("AST statement block must be an array.");
  for (const node of nodes) {
    if (++state.nodes > 10000) fail("AST contains more than 10,000 nodes.");
    if (!node || typeof node !== "object" || Array.isArray(node)) fail("Statement must be an AST object.");
    const kind = node.kind, fields = STATEMENT_FIELDS[kind];
    if (!fields || !exactFields(node, fields)) fail("Statement node has an unknown kind or invalid fields.", node);
    validateSpan(node);
    if (kind === "Show") validateExpression(node.value, state, depth + 1);
    else if (kind === "Ask") {
      if (typeof node.prompt !== "string" || node.prompt.length > 50000) fail("Ask prompt must be text of at most 50,000 characters.", node);
      if (typeof node.target !== "string" || !IDENT.test(node.target)) fail("Ask target identifier is invalid.", node);
    } else if (kind === "Set") {
      if (typeof node.target !== "string" || !IDENT.test(node.target)) fail("Set target identifier is invalid.", node);
      validateExpression(node.value, state, depth + 1);
    } else if (kind === "If") {
      validateExpression(node.condition, state, depth + 1);
      validateStatements(node.then, state, depth + 1);
      validateStatements(node.else, state, depth + 1);
    } else {
      validateExpression(node.count, state, depth + 1);
      validateStatements(node.body, state, depth + 1);
    }
  }
}
function validateProgram(program) {
  if (!exactFields(program, ["kind", "version", "span", "body"]) ||
      program.kind !== "Program" || program.version !== "1")
    fail("Expected a canonical PRIMORA AST v1 Program with exact fields.");
  validateSpan(program);
  validateStatements(program.body, { nodes: 0 }, 0);
}
function truth(value, node) {
  if (typeof value === "boolean") return value;
  if (isNumber(value)) return value !== 0;
  if (typeof value === "string") return value.length > 0;
  fail("This value has no PRIMORA truth value.", node);
}
function evaluate(expr, variables) {
  if (expr.kind === "Literal") return expr.value;
  if (expr.kind === "Identifier") {
    if (!Object.hasOwn(variables, expr.name)) fail("I don't know the value '" + expr.name + "'. Set it before using it.", expr);
    return variables[expr.name];
  }
  if (expr.kind === "UnaryExpression") {
    const value = evaluate(expr.operand, variables);
    if (expr.operator === "not") return !truth(value, expr);
    if (!isNumber(value)) fail("This operation needs a number.", expr);
    return expr.operator === "+" ? value : -value;
  }
  const left = evaluate(expr.left, variables);
  const right = evaluate(expr.right, variables);
  const op = expr.operator;
  if (op === "and") return truth(left, expr) && truth(right, expr);
  if (op === "or") return truth(left, expr) || truth(right, expr);
  if (op === "==" || op === "!=") {
    const equal = typeof left === typeof right && left === right;
    return op === "==" ? equal : !equal;
  }
  if (["<", ">", "<=", ">="].includes(op)) {
    if (!((isNumber(left) && isNumber(right)) || (typeof left === "string" && typeof right === "string")))
      fail("Compare two numbers or two pieces of text.", expr);
    return op === "<" ? left < right : op === ">" ? left > right : op === "<=" ? left <= right : left >= right;
  }
  if (op === "+") {
    if (typeof left === "string" && typeof right === "string") return left + right;
    if (isNumber(left) && isNumber(right)) {
      const result = left + right;
      if (!Number.isFinite(result)) fail("The calculation is outside the supported finite-number range.", expr);
      return result;
    }
    fail("Use + with two numbers or two pieces of text.", expr);
  }
  if (!isNumber(left) || !isNumber(right)) fail("Math operations need two numbers.", expr);
  if (["/", "//", "%"].includes(op) && right === 0) fail("You cannot divide by zero.", expr);
  const result = op === "-" ? left - right : op === "*" ? left * right :
    op === "/" ? left / right : op === "//" ? Math.floor(left / right) : left % right;
  if (!Number.isFinite(result)) fail("The calculation is outside the supported finite-number range.", expr);
  return result;
}


const IDENT = /^[A-Za-z_][A-Za-z0-9_]*$/;
const BINARY = new Set(["+", "-", "*", "/", "//", "%", "==", "!=", ">", ">=", "<", "<=", "and", "or"]);
const STATEMENT_FIELDS = {
  Show: ["kind", "span", "value"], Ask: ["kind", "span", "prompt", "target"],
  Set: ["kind", "span", "target", "value"], If: ["kind", "span", "condition", "then", "else"],
  Repeat: ["kind", "span", "count", "body"],
};
const EXPRESSION_FIELDS = {
  Literal: ["kind", "span", "value"], Identifier: ["kind", "span", "name"],
  UnaryExpression: ["kind", "span", "operator", "operand"],
  BinaryExpression: ["kind", "span", "operator", "left", "right"],
};
function exactFields(node, fields) {
  return node && typeof node === "object" && !Array.isArray(node) &&
    Object.keys(node).length === fields.length && fields.every(key => Object.hasOwn(node, key));
}
function validPosition(pos) {
  return exactFields(pos, ["line", "column"]) && Number.isInteger(pos.line) && pos.line >= 1 &&
    Number.isInteger(pos.column) && pos.column >= 1;
}
function validateSpan(node) {
  if (!exactFields(node.span, ["start", "end"]) || !validPosition(node.span.start) || !validPosition(node.span.end))
    fail("AST node has an invalid source span.");
  const a = node.span.start, b = node.span.end;
  if (b.line < a.line || (b.line === a.line && b.column < a.column))
    fail("AST source span ends before it starts.");
}
function validateExpression(node, state, depth) {
  if (depth > 64) fail("AST nesting exceeds 64 levels.");
  if (++state.nodes > 10000) fail("AST contains more than 10,000 nodes.");
  if (!node || typeof node !== "object" || Array.isArray(node)) fail("Expression must be an AST object.");
  const fields = EXPRESSION_FIELDS[node.kind];
  if (!fields || !exactFields(node, fields)) fail("Expression node has an unknown kind or invalid fields.", node);
  validateSpan(node);
  if (node.kind === "Literal") {
    if (!(typeof node.value === "string" || typeof node.value === "boolean" || isNumber(node.value)))
      fail("AST literal must be text, a boolean or a finite number.", node);
    if (typeof node.value === "string" && node.value.length > 50000) fail("AST text literal exceeds 50,000 characters.", node);
  } else if (node.kind === "Identifier") {
    if (typeof node.name !== "string" || !IDENT.test(node.name)) fail("AST identifier is invalid.", node);
  } else if (node.kind === "UnaryExpression") {
    if (!["+", "-", "not"].includes(node.operator)) fail("AST unary operator is unsupported.", node);
    validateExpression(node.operand, state, depth + 1);
  } else {
    if (!BINARY.has(node.operator)) fail("AST binary operator is unsupported.", node);
    validateExpression(node.left, state, depth + 1);
    validateExpression(node.right, state, depth + 1);
  }
}
function validateStatements(nodes, state, depth) {
  if (depth > 64) fail("AST nesting exceeds 64 levels.");
  if (!Array.isArray(nodes)) fail("AST statement block must be an array.");
  for (const node of nodes) {
    if (++state.nodes > 10000) fail("AST contains more than 10,000 nodes.");
    if (!node || typeof node !== "object" || Array.isArray(node)) fail("Statement must be an AST object.");
    const fields = STATEMENT_FIELDS[node.kind];
    if (!fields || !exactFields(node, fields)) fail("Statement node has an unknown kind or invalid fields.", node);
    validateSpan(node);
    if (node.kind === "Show") validateExpression(node.value, state, depth + 1);
    else if (node.kind === "Ask") {
      if (typeof node.prompt !== "string" || node.prompt.length > 50000) fail("Ask prompt must be text of at most 50,000 characters.", node);
      if (typeof node.target !== "string" || !IDENT.test(node.target)) fail("Ask target identifier is invalid.", node);
    } else if (node.kind === "Set") {
      if (typeof node.target !== "string" || !IDENT.test(node.target)) fail("Set target identifier is invalid.", node);
      validateExpression(node.value, state, depth + 1);
    } else if (node.kind === "If") {
      validateExpression(node.condition, state, depth + 1);
      validateStatements(node.then, state, depth + 1);
      validateStatements(node.else, state, depth + 1);
    } else {
      validateExpression(node.count, state, depth + 1);
      validateStatements(node.body, state, depth + 1);
    }
  }
}
function validateProgram(program) {
  if (!exactFields(program, ["kind", "version", "span", "body"]) ||
      program.kind !== "Program" || program.version !== "1")
    fail("Expected a canonical PRIMORA AST v1 Program with exact fields.");
  validateSpan(program);
  validateStatements(program.body, { nodes: 0 }, 0);
}
export function execute(program, inputs = [], options = {}) {
  validateProgram(program);
  const output = [], variables = Object.create(null);
  const outputLimit = options.outputLimit ?? 1000;
  const stepLimit = options.stepLimit ?? 10000;
  const repeatLimit = options.repeatLimit ?? 1000;
  let steps = 0, inputIndex = 0;
  const inputFn = typeof inputs === "function" ? inputs : () => {
    if (inputIndex >= inputs.length) throw new PrimoraRuntimeError("No input was provided.");
    return inputs[inputIndex++];
  };
  function tick(node) {
    if (++steps > stepLimit) fail("Execution stopped: " + stepLimit + " step limit.", node);
  }
  function run(nodes, depth = 0) {
    if (depth > 64) fail("Execution nesting exceeds 64 levels.");
    for (const statement of nodes) {
      tick(statement);
      switch (statement.kind) {
        case "Show": {
          if (output.length >= outputLimit) fail("Output limit reached (" + outputLimit + " lines).", statement);
          output.push(String(evaluate(statement.value, variables)));
          break;
        }
        case "Ask": {
          let answer;
          try { answer = inputFn(statement.prompt); }
          catch (error) { throw new PrimoraRuntimeError("Input failed: " + error.message); }
          if (answer === null || answer === undefined) fail("Input was cancelled or not provided.", statement);
          variables[statement.target] = String(answer);
          break;
        }
        case "Set": variables[statement.target] = evaluate(statement.value, variables); break;
        case "If":
          run(truth(evaluate(statement.condition, variables), statement) ? statement.then : statement.else, depth + 1);
          break;
        case "Repeat": {
          const count = evaluate(statement.count, variables);
          if (!Number.isInteger(count) || count < 0 || count > repeatLimit)
            fail("repeat needs a whole number from 0 to " + repeatLimit + ".", statement);
          for (let i = 0; i < count; i++) run(statement.body, depth + 1);
          break;
        }
      }
    }
  }
  run(program.body);
  return { output, variables, steps };
}
