// AST-driven PRIMORA v1 evaluator. It accepts AST data, never source text.
export class PrimoraRuntimeError extends Error {}

const isNumber = value => typeof value === "number" && Number.isFinite(value);
function fail(message, node) {
  const start = node?.span?.start;
  throw new PrimoraRuntimeError(start ? "Line " + start.line + ", column " + start.column + ": " + message : message);
}
function truth(value, node) {
  if (typeof value === "boolean") return value;
  if (isNumber(value)) return value !== 0;
  if (typeof value === "string") return value.length > 0;
  fail("This value has no PRIMORA truth value.", node);
}
function evaluate(expr, variables) {
  if (!expr || typeof expr !== "object") fail("Invalid expression node.");
  if (expr.kind === "Literal") {
    if (!(typeof expr.value === "string" || typeof expr.value === "boolean" || isNumber(expr.value)))
      fail("Unsupported literal value.", expr);
    return expr.value;
  }
  if (expr.kind === "Identifier") {
    if (!Object.hasOwn(variables, expr.name))
      fail("I don't know the value '" + expr.name + "'. Set it before using it.", expr);
    return variables[expr.name];
  }
  if (expr.kind === "UnaryExpression") {
    const value = evaluate(expr.operand, variables);
    if (expr.operator === "not") return !truth(value, expr);
    if (!isNumber(value)) fail("This operation needs a number.", expr);
    return expr.operator === "+" ? value : -value;
  }
  if (expr.kind !== "BinaryExpression") fail("Unknown expression node '" + expr.kind + "'.", expr);
  // Eager evaluation is intentional: v0.1 specifies eager and/or.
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
  if (["-", "*", "/", "//", "%"].includes(op)) {
    if (!isNumber(left) || !isNumber(right)) fail("Math operations need two numbers.", expr);
    if (["/", "//", "%"].includes(op) && right === 0) fail("You cannot divide by zero.", expr);
    const result = op === "-" ? left - right : op === "*" ? left * right :
      op === "/" ? left / right : op === "//" ? Math.floor(left / right) : left % right;
    if (!Number.isFinite(result)) fail("The calculation is outside the supported finite-number range.", expr);
    return result;
  }
  fail("Unsupported operator '" + op + "'.", expr);
}

export function execute(program, inputs = [], options = {}) {
  if (!program || program.kind !== "Program" || program.version !== "1" || !Array.isArray(program.body))
    fail("Expected a canonical PRIMORA AST v1 Program.");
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
        case "Set":
          variables[statement.target] = evaluate(statement.value, variables);
          break;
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
        default: fail("Unknown statement node '" + statement.kind + "'.", statement);
      }
    }
  }
  run(program.body);
  return { output, variables, steps };
}
