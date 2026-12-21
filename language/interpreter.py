"""PRIMORA reference interpreter with a PRIMORA-owned expression parser.

Draft runtime: no Python eval/exec or Python AST compilation is used.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Callable


MAX_SOURCE_CHARS = 50_000
MAX_SOURCE_LINES = 5_000
MAX_BLOCK_DEPTH = 64
MAX_EXECUTION_STEPS = 50_000
MAX_OUTPUT_CHARS = 100_000
MAX_INPUT_CHARS = 10_000


class PrimoraError(Exception):
    """A readable error produced by a PRIMORA program."""


@dataclass
class Runtime:
    output: list[str]
    variables: dict[str, object]
    input_fn: Callable[[str], str]


_TOKEN = re.compile(
    r'(?P<SPACE>\s+)'
    r'|(?P<STRING>"(?:[^"\\\\]|\\\\.)*"|\'(?:[^\'\\\\]|\\\\.)*\')'
    r'|(?P<NUMBER>\d+(?:\.\d+)?)'
    r'|(?P<PHRASE>is\s+at\s+least|is\s+at\s+most|is\s+greater\s+than|is\s+less\s+than|is\s+not)'
    r'|(?P<OP>>=|<=|==|!=|//|[+*/%()<>-])'
    r'|(?P<IDENT>[A-Za-z_][A-Za-z0-9_]*)'
)


def _tokens(source: str) -> list[tuple[str, object]]:
    if len(source) > 10_000:
        raise PrimoraError("Expression too long (10,000 character limit).")
    result: list[tuple[str, object]] = []
    pos = 0
    while pos < len(source):
        match = _TOKEN.match(source, pos)
        if not match:
            raise PrimoraError(f"Unexpected character at position {pos + 1}.")
        pos = match.end()
        kind = match.lastgroup
        value = match.group()
        if kind == "SPACE":
            continue
        if kind == "STRING":
            try:
                result.append(("VALUE", json.loads(value) if value.startswith('"') else _single_string(value)))
            except (ValueError, json.JSONDecodeError) as exc:
                raise PrimoraError("I couldn't read that text string.") from exc
        elif kind == "NUMBER":
            if len(value) > 128:
                raise PrimoraError("Number literal too long (128 digit limit).")
            result.append(("VALUE", float(value) if "." in value else int(value)))
        elif kind == "PHRASE":
            phrase = " ".join(value.lower().split())
            result.append(("OP", {"is at least": ">=", "is at most": "<=", "is greater than": ">", "is less than": "<", "is not": "!="}[phrase]))
        elif kind == "IDENT":
            lowered = value.lower()
            if lowered in {"true", "false"}:
                result.append(("VALUE", lowered == "true"))
            elif lowered in {"and", "or", "not", "is"}:
                result.append(("OP", {"is": "=="} .get(lowered, lowered)))
            else:
                result.append(("NAME", value))
        elif kind == "OP":
            result.append(("OP", value))
        if len(result) > 10_000:
            raise PrimoraError("Expression contains too many tokens (10,000 limit).")
    result.append(("END", None))
    return result


def _single_string(value: str) -> str:
    # Decode common escaped characters without evaluating Python source.
    body = value[1:-1]
    return re.sub(r"\\([\\'\"nrt])", lambda m: {"n": "\n", "r": "\r", "t": "\t"}.get(m.group(1), m.group(1)), body)


class _ExpressionParser:
    _PRECEDENCE = {"or": 1, "and": 2, "==": 3, "!=": 3, ">": 3, ">=": 3, "<": 3, "<=": 3,
                   "+": 4, "-": 4, "*": 5, "/": 5, "//": 5, "%": 5}

    def __init__(self, source: str, variables: dict[str, object]):
        self.tokens = _tokens(source)
        self.position = 0
        self.variables = variables

    def current(self):
        return self.tokens[self.position]

    def take(self):
        token = self.current()
        self.position += 1
        return token

    def parse(self):
        value = self.expression(0)
        if self.current()[0] != "END":
            raise PrimoraError("There is extra text after this expression.")
        return value

    def expression(self, minimum: int):
        kind, value = self.take()
        if kind == "VALUE":
            left = value
        elif kind == "NAME":
            if value not in self.variables:
                raise PrimoraError(f"I don't know the value '{value}'. Set it before using it.")
            left = self.variables[value]
        elif kind == "OP" and value in {"-", "+", "not"}:
            operand = self.expression(6)
            if value == "-":
                left = -operand
            elif value == "+":
                left = +operand
            else:
                left = not operand
        elif kind == "OP" and value == "(":
            left = self.expression(0)
            if self.current() != ("OP", ")"):
                raise PrimoraError("I expected a closing ')'.")
            self.take()
        else:
            raise PrimoraError("I expected a number, text, true/false, or a variable.")

        while True:
            kind, operator = self.current()
            precedence = self._PRECEDENCE.get(operator) if kind == "OP" else None
            if precedence is None or precedence < minimum:
                break
            self.take()
            right = self.expression(precedence + 1)
            try:
                if operator == "+": left = left + right
                elif operator == "-": left = left - right
                elif operator == "*": left = left * right
                elif operator == "/": left = left / right
                elif operator == "//": left = left // right
                elif operator == "%": left = left % right
                elif operator == "==": left = left == right
                elif operator == "!=": left = left != right
                elif operator == ">": left = left > right
                elif operator == ">=": left = left >= right
                elif operator == "<": left = left < right
                elif operator == "<=": left = left <= right
                elif operator == "and": left = bool(left) and bool(right)
                elif operator == "or": left = bool(left) or bool(right)
            except (TypeError, ValueError, ZeroDivisionError, OverflowError) as exc:
                raise PrimoraError(f"I couldn't calculate that expression: {exc}") from exc
        return left


def _expr(source: str, variables: dict[str, object]) -> object:
    return _ExpressionParser(source.strip(), variables).parse()


def run(source: str, inputs: list[str] | None = None) -> Runtime:
    if not isinstance(source, str):
        raise PrimoraError("PRIMORA source must be text.")
    if len(source) > MAX_SOURCE_CHARS:
        raise PrimoraError("Program too long (50,000 character limit).")
    lines = [(i, s.strip()) for i, s in enumerate(source.splitlines(), 1)
             if s.strip() and not s.strip().startswith("#")]
    if len(lines) > MAX_SOURCE_LINES:
        raise PrimoraError("Program has too many lines (5,000 limit).")
    input_iter = iter(inputs or [])
    runtime = Runtime([], {}, lambda prompt: next(input_iter))
    index = 0

    def parse_block(stop: set[str] | None = None, depth: int = 0):
        nonlocal index
        if depth > MAX_BLOCK_DEPTH:
            raise PrimoraError("Blocks are nested too deeply (64 limit).")
        stop = stop or set()
        nodes = []
        while index < len(lines):
            line_no, line = lines[index]
            word = line.split()[0].lower()
            if word in stop:
                break
            index += 1
            if line.startswith("if "):
                yes = parse_block({"else", "end"}, depth + 1)
                no = []
                if index < len(lines) and lines[index][1].split()[0].lower() == "else":
                    index += 1
                    no = parse_block({"end"}, depth + 1)
                if index >= len(lines) or lines[index][1].split()[0].lower() != "end":
                    raise PrimoraError(f"Line {line_no}: this 'if' block needs 'end'.")
                index += 1
                nodes.append(("if", line_no, line[3:], yes, no))
            elif line.startswith("repeat "):
                match = re.fullmatch(r"repeat\s+(.+)\s+times", line)
                if not match:
                    raise PrimoraError(f"Line {line_no}: write this as 'repeat number times'.")
                body = parse_block({"end"}, depth + 1)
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

    execution_steps = 0
    output_chars = 0

    def execute(nodes):
        nonlocal execution_steps, output_chars
        for node in nodes:
            execution_steps += 1
            if execution_steps > MAX_EXECUTION_STEPS:
                raise PrimoraError("Program exceeded the execution limit (50,000 steps).")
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
                rendered = str(_expr(line[5:], runtime.variables))
                output_chars += len(rendered)
                if output_chars > MAX_OUTPUT_CHARS:
                    raise PrimoraError("Program output exceeded the limit (100,000 characters).")
                runtime.output.append(rendered)
            elif line.startswith("set "):
                match = re.fullmatch(r"set\s+([A-Za-z_][A-Za-z0-9_]*)\s+to\s+(.+)", line)
                if not match:
                    raise PrimoraError(f"Line {line_no}: write this as 'set name to value'.")
                runtime.variables[match.group(1)] = _expr(match.group(2), runtime.variables)
            elif line.startswith("ask "):
                match = re.fullmatch(r'ask\s+("(?:[^"\\\\]|\\\\.)*")\s+and\s+save\s+as\s+([A-Za-z_][A-Za-z0-9_]*)', line)
                if not match:
                    raise PrimoraError(f"Line {line_no}: write this as ask " + '"question" and save as name.')
                prompt = json.loads(match.group(1))
                try:
                    answer = runtime.input_fn(prompt)
                    if not isinstance(answer, str) or len(answer) > MAX_INPUT_CHARS:
                        raise PrimoraError("Input exceeded the limit (10,000 characters).")
                    runtime.variables[match.group(2)] = answer
                except StopIteration as exc:
                    raise PrimoraError(f"Line {line_no}: no input was provided.") from exc
            else:
                raise PrimoraError(f"Line {line_no}: I don't recognise '{line}'. Try show, ask, set, if or repeat.")
    execute(tree)
    return runtime
