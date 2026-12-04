"""Experimental reference interpreter for the PRIMORA beginner syntax draft."""
from __future__ import annotations
import ast
import re
from dataclasses import dataclass
from typing import Callable


class PrimoraError(Exception):
    pass


@dataclass
class Runtime:
    output: list[str]
    variables: dict[str, object]
    input_fn: Callable[[str], str]


def _rewrite_expression(source: str) -> str:
    """Translate PRIMORA words only outside quoted string literals."""
    phrases = (
        ("is at least", ">="),
        ("is at most", "<="),
        ("is greater than", ">"),
        ("is less than", "<"),
        ("is not", "!="),
        ("is", "=="),
    )

    def rewrite_code(segment: str) -> str:
        for phrase, symbol in phrases:
            segment = re.sub(rf"\b{phrase}\b", symbol, segment)
        segment = re.sub(r"\btrue\b", "True", segment, flags=re.IGNORECASE)
        segment = re.sub(r"\bfalse\b", "False", segment, flags=re.IGNORECASE)
        return segment

    parts: list[str] = []
    code_start = 0
    quote: str | None = None
    escaped = False

    for position, character in enumerate(source):
        if quote is None:
            if character in ('"', "'"):
                parts.append(rewrite_code(source[code_start:position]))
                code_start = position
                quote = character
                escaped = False
        elif escaped:
            escaped = False
        elif character == "\\":
            escaped = True
        elif character == quote:
            parts.append(source[code_start:position + 1])
            code_start = position + 1
            quote = None

    if quote is None:
        parts.append(rewrite_code(source[code_start:]))
    else:
        # Leave malformed strings untouched so the parser can report them.
        parts.append(source[code_start:])
    return "".join(parts)


def _expr(source: str, variables: dict[str, object]) -> object:
    source = _rewrite_expression(source.strip())
    try:
        tree = ast.parse(source, mode="eval")
    except SyntaxError as exc:
        raise PrimoraError(f"I couldn't understand this expression: {source}") from exc
    allowed = (ast.Expression, ast.Constant, ast.Name, ast.Load, ast.BinOp,
               ast.Add, ast.Sub, ast.Mult, ast.Div, ast.FloorDiv, ast.Mod,
               ast.Compare, ast.Eq, ast.NotEq, ast.Gt, ast.GtE, ast.Lt, ast.LtE,
               ast.BoolOp, ast.And, ast.Or, ast.UnaryOp, ast.Not, ast.USub, ast.UAdd)
    for node in ast.walk(tree):
        if not isinstance(node, allowed):
            raise PrimoraError("That expression uses an operation not available in this beginner version.")
        if isinstance(node, ast.Name) and node.id not in variables:
            raise PrimoraError(f"I don't know the value '{node.id}'. Set it before using it.")
    try:
        return eval(compile(tree, "<primora>", "eval"), {"__builtins__": {}}, variables)
    except (TypeError, ValueError, ZeroDivisionError) as exc:
        raise PrimoraError(f"I couldn't calculate that expression: {exc}") from exc


def run(source: str, inputs: list[str] | None = None) -> Runtime:
    lines = [(i, s.strip()) for i, s in enumerate(source.splitlines(), 1)
             if s.strip() and not s.strip().startswith("#")]
    input_iter = iter(inputs or [])
    runtime = Runtime([], {}, lambda prompt: next(input_iter))
    index = 0

    def parse_block(stop: set[str] | None = None):
        nonlocal index
        stop = stop or set()
        nodes = []
        while index < len(lines):
            line_no, line = lines[index]
            word = line.split()[0].lower()
            if word in stop:
                break
            index += 1
            if line.startswith("if "):
                yes = parse_block({"else", "end"})
                no = []
                if index < len(lines) and lines[index][1].split()[0].lower() == "else":
                    index += 1
                    no = parse_block({"end"})
                if index >= len(lines) or lines[index][1].split()[0].lower() != "end":
                    raise PrimoraError(f"Line {line_no}: this 'if' block needs 'end'.")
                index += 1
                nodes.append(("if", line_no, line[3:], yes, no))
            elif line.startswith("repeat "):
                match = re.fullmatch(r"repeat\s+(.+)\s+times", line)
                if not match:
                    raise PrimoraError(f"Line {line_no}: write this as 'repeat number times'.")
                body = parse_block({"end"})
                if index >= len(lines) or lines[index][1].split()[0].lower() != "end":
                    raise PrimoraError(f"Line {line_no}: this 'repeat' block needs 'end'.")
                index += 1
                nodes.append(("repeat", line_no, match.group(1), body))
            elif word in {"else", "end"}:
                raise PrimoraError(f"Line {line_no}: unexpected '{word}'.")
            else:
                nodes.append(("line", line_no, line))
        return nodes

    tree = parse_block()

    def execute(nodes):
        for node in nodes:
            kind, line_no, *args = node
            if kind == "if":
                condition, yes, no = args
                execute(yes if _expr(condition, runtime.variables) else no)
                continue
            if kind == "repeat":
                count_source, body = args
                count = _expr(count_source, runtime.variables)
                if not isinstance(count, int) or isinstance(count, bool) or not 0 <= count <= 10000:
                    raise PrimoraError(f"Line {line_no}: repeat needs a whole number from 0 to 10000.")
                for _ in range(count):
                    execute(body)
                continue
            (line,) = args
            if line.startswith("show "):
                runtime.output.append(str(_expr(line[5:], runtime.variables)))
            elif line.startswith("set "):
                match = re.fullmatch(r"set\s+([A-Za-z_][A-Za-z0-9_]*)\s+to\s+(.+)", line)
                if not match:
                    raise PrimoraError(f"Line {line_no}: write this as 'set name to value'.")
                runtime.variables[match.group(1)] = _expr(match.group(2), runtime.variables)
            elif line.startswith("ask "):
                match = re.fullmatch(r'ask\s+("(?:[^"\\]|\\.)*")\s+and\s+save\s+as\s+([A-Za-z_][A-Za-z0-9_]*)', line)
                if not match:
                    raise PrimoraError(f"Line {line_no}: write this as ask " + '"question" and save as name.')
                prompt = ast.literal_eval(match.group(1))
                try:
                    runtime.variables[match.group(2)] = runtime.input_fn(prompt)
                except StopIteration as exc:
                    raise PrimoraError(f"Line {line_no}: no input was provided.") from exc
            else:
                raise PrimoraError(f"Line {line_no}: I don't recognise '{line}'. Try show, ask, set, if or repeat.")
    execute(tree)
    return runtime
