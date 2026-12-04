"""AST-driven PRIMORA v1 evaluator.

The evaluator accepts validated canonical AST data and never reparses source.
Runtime capabilities (input/output) are injected by the caller.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Callable, Any


class PrimoraRuntimeError(Exception):
    """A bounded, deterministic PRIMORA execution error."""


@dataclass
class RuntimeContext:
    input_fn: Callable[[str], str] = lambda prompt: ""
    output_limit: int = 1000
    step_limit: int = 10000
    repeat_limit: int = 1000
    output: list[str] = field(default_factory=list)
    variables: dict[str, Any] = field(default_factory=dict)
    steps: int = 0


def _fail(message: str, node: dict[str, Any] | None = None) -> None:
    span = (node or {}).get("span", {}).get("start")
    if span:
        raise PrimoraRuntimeError(f"Line {span['line']}, column {span['column']}: {message}")
    raise PrimoraRuntimeError(message)


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _truth(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    if _is_number(value):
        return value != 0
    if isinstance(value, str):
        return len(value) > 0
    _fail("This value has no PRIMORA truth value.")


def _number(value: Any, node: dict[str, Any]) -> float | int:
    if not _is_number(value):
        _fail("This operation needs a number.", node)
    return value


def _finite(value: Any, node: dict[str, Any]) -> Any:
    if _is_number(value) and not math.isfinite(value):
        _fail("The calculation is outside the supported finite-number range.", node)
    return value


def _display(value: Any) -> str:
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def evaluate(expression: dict[str, Any], variables: dict[str, Any]) -> Any:
    if not isinstance(expression, dict):
        _fail("Invalid expression node.")
    kind = expression.get("kind")
    if kind == "Literal":
        value = expression.get("value")
        if isinstance(value, float) and not math.isfinite(value):
            _fail("Non-finite numeric literals are not supported.", expression)
        if not isinstance(value, (str, bool, int, float)):
            _fail("Unsupported literal value.", expression)
        return value
    if kind == "Identifier":
        name = expression.get("name")
        if name not in variables:
            _fail(f"I don't know the value '{name}'. Set it before using it.", expression)
        return variables[name]
    if kind == "UnaryExpression":
        value = evaluate(expression["operand"], variables)
        operator = expression["operator"]
        if operator == "not":
            return not _truth(value)
        number = _number(value, expression)
        return _finite(number if operator == "+" else -number, expression)
    if kind != "BinaryExpression":
        _fail(f"Unknown expression node '{kind}'.", expression)

    # Evaluate both sides first: v0.1 defines eager boolean operators.
    left = evaluate(expression["left"], variables)
    right = evaluate(expression["right"], variables)
    operator = expression.get("operator")

    if operator == "and":
        return _truth(left) and _truth(right)
    if operator == "or":
        return _truth(left) or _truth(right)
    if operator in ("==", "!="):
        equal = type(left) is type(right) and left == right
        return equal if operator == "==" else not equal
    if operator in ("<", ">", "<=", ">="):
        if _is_number(left) and _is_number(right):
            pass
        elif isinstance(left, str) and isinstance(right, str):
            pass
        else:
            _fail("Compare two numbers or two pieces of text.", expression)
        return {"<": left < right, ">": left > right,
                "<=": left <= right, ">=": left >= right}[operator]
    if operator == "+":
        if isinstance(left, str) and isinstance(right, str):
            return left + right
        if _is_number(left) and _is_number(right):
            return _finite(left + right, expression)
        _fail("Use + with two numbers or two pieces of text.", expression)
    if operator in ("-", "*", "/", "//", "%"):
        a, b = _number(left, expression), _number(right, expression)
        if operator in ("/", "//", "%") and b == 0:
            _fail("You cannot divide by zero.", expression)
        if operator == "-":
            result = a - b
        elif operator == "*":
            result = a * b
        elif operator == "/":
            result = a / b
        elif operator == "//":
            result = math.floor(a / b)
        else:
            # ECMAScript-style remainder: sign follows the dividend.
            result = math.fmod(a, b)
        return _finite(result, expression)
    _fail(f"Unsupported operator '{operator}'.", expression)


def _validate_program(program: dict[str, Any]) -> None:
    if not isinstance(program, dict) or program.get("kind") != "Program" or program.get("version") != "1":
        _fail("Expected a canonical PRIMORA AST v1 Program.")
    if not isinstance(program.get("body"), list):
        _fail("Program body must be a list.")


def execute(program: dict[str, Any], inputs: list[str] | Callable[[str], str] | None = None,
            context: RuntimeContext | None = None) -> RuntimeContext:
    """Execute a canonical AST. No source parsing or host eval is performed."""
    _validate_program(program)
    if context is None:
        values = iter(inputs or []) if not callable(inputs) else None
        def input_fn(prompt: str) -> str:
            if callable(inputs):
                return inputs(prompt)
            try:
                return next(values)  # type: ignore[arg-type]
            except StopIteration as exc:
                raise PrimoraRuntimeError("No input was provided.") from exc
        context = RuntimeContext(input_fn=input_fn)

    def tick(node: dict[str, Any]) -> None:
        context.steps += 1
        if context.steps > context.step_limit:
            _fail(f"Execution stopped: {context.step_limit} step limit.", node)

    def statements(nodes: list[dict[str, Any]], depth: int = 0) -> None:
        if depth > 64:
            _fail("Execution nesting exceeds 64 levels.")
        for statement in nodes:
            tick(statement)
            kind = statement.get("kind")
            if kind == "Show":
                if len(context.output) >= context.output_limit:
                    _fail(f"Output limit reached ({context.output_limit} lines).", statement)
                value = evaluate(statement["value"], context.variables)
                context.output.append(_display(value))
            elif kind == "Ask":
                try:
                    answer = context.input_fn(statement["prompt"])
                except Exception as exc:
                    raise PrimoraRuntimeError(f"Input failed: {exc}") from exc
                if answer is None:
                    _fail("Input was cancelled or not provided.", statement)
                context.variables[statement["target"]] = str(answer)
            elif kind == "Set":
                value = evaluate(statement["value"], context.variables)
                context.variables[statement["target"]] = value
            elif kind == "If":
                condition = evaluate(statement["condition"], context.variables)
                statements(statement["then"] if _truth(condition) else statement["else"], depth + 1)
            elif kind == "Repeat":
                count = evaluate(statement["count"], context.variables)
                if not isinstance(count, int) or isinstance(count, bool) or not 0 <= count <= context.repeat_limit:
                    _fail(f"repeat needs a whole number from 0 to {context.repeat_limit}.", statement)
                for _ in range(count):
                    statements(statement["body"], depth + 1)
            else:
                _fail(f"Unknown statement node '{kind}'.", statement)

    statements(program["body"])
    return context
