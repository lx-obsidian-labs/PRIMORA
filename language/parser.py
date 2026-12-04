"""PRIMORA v1 source parser.

This module converts .pri source into the canonical JSON-compatible AST.
It performs syntax parsing only; evaluation belongs to the runtime.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any


class ParseError(Exception):
    """A source-located PRIMORA syntax error."""


@dataclass(frozen=True)
class Token:
    kind: str
    value: Any
    start: int
    end: int


@dataclass(frozen=True)
class SourceLine:
    number: int
    text: str
    raw: str


_PHRASES = {
    "is at least": ">=",
    "is at most": "<=",
    "is greater than": ">",
    "is less than": "<",
    "is not": "!=",
}
_PRECEDENCE = {
    "or": 1, "and": 2,
    "==": 3, "!=": 3, ">": 3, ">=": 3, "<": 3, "<=": 3,
    "+": 4, "-": 4,
    "*": 5, "/": 5, "//": 5, "%": 5,
}
_IDENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


def _span(line: int, start: int, end: int) -> dict[str, dict[str, int]]:
    return {
        "start": {"line": line, "column": start + 1},
        "end": {"line": line, "column": end + 1},
    }


def _node(kind: str, line: int, start: int, end: int, **fields: Any) -> dict[str, Any]:
    return {"kind": kind, "span": _span(line, start, end), **fields}


def _decode_string(raw: str, line: int, column: int) -> str:
    if raw.startswith('"'):
        try:
            value = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ParseError(f"Line {line}, column {column + exc.colno}: invalid string escape.") from exc
        if not isinstance(value, str):
            raise ParseError(f"Line {line}, column {column + 1}: expected text.")
        return value
    body = raw[1:-1]
    return re.sub(
        r"\\([\\'\"nrt])",
        lambda match: {"n": "\n", "r": "\r", "t": "\t"}.get(match.group(1), match.group(1)),
        body,
    )


def _lex_expression(source: str, line: int, base_column: int) -> list[Token]:
    tokens: list[Token] = []
    pos = 0
    while pos < len(source):
        if source[pos].isspace():
            pos += 1
            continue
        start = pos
        rest = source[pos:]
        if source[pos] in "\"'":
            quote = source[pos]
            pos += 1
            escaped = False
            while pos < len(source):
                char = source[pos]
                pos += 1
                if escaped:
                    escaped = False
                elif char == "\\":
                    escaped = True
                elif char == quote:
                    break
            else:
                raise ParseError(f"Line {line}, column {base_column + start + 1}: unterminated string.")
            raw = source[start:pos]
            tokens.append(Token("literal", _decode_string(raw, line, base_column + start), start, pos))
            continue
        number = re.match(r"\d+(?:\.\d+)?", rest)
        if number:
            raw = number.group(0)
            value = float(raw) if "." in raw else int(raw)
            tokens.append(Token("literal", value, start, start + len(raw)))
            pos += len(raw)
            continue
        phrase = next((p for p in sorted(_PHRASES, key=len, reverse=True)
                       if source[pos:pos + len(p)].lower() == p
                       and (pos + len(p) == len(source) or not source[pos + len(p)].isalnum())), None)
        if phrase:
            end = pos + len(phrase)
            tokens.append(Token("operator", _PHRASES[phrase], start, end))
            pos = end
            continue
        op = next((candidate for candidate in (">=", "<=", "==", "!=", "//", "+", "-", "*", "/", "%", "(", ")", ">", "<")
                   if source.startswith(candidate, pos)), None)
        if op:
            tokens.append(Token("operator", op, start, start + len(op)))
            pos += len(op)
            continue
        ident = _IDENT.match(source, pos)
        if ident:
            raw = ident.group(0)
            lowered = raw.lower()
            if lowered in ("true", "false"):
                tokens.append(Token("literal", lowered == "true", start, ident.end()))
            elif lowered in ("and", "or", "not"):
                tokens.append(Token("operator", lowered, start, ident.end()))
            elif lowered == "is":
                tokens.append(Token("operator", "==", start, ident.end()))
            else:
                tokens.append(Token("identifier", raw, start, ident.end()))
            pos = ident.end()
            continue
        raise ParseError(f"Line {line}, column {base_column + pos + 1}: unexpected character {source[pos]!r}.")
    tokens.append(Token("end", None, len(source), len(source)))
    return tokens


class _ExpressionParser:
    def __init__(self, source: str, line: int, base_column: int):
        self.source = source
        self.line = line
        self.base_column = base_column
        self.tokens = _lex_expression(source, line, base_column)
        self.index = 0

    def current(self) -> Token:
        return self.tokens[self.index]

    def take(self) -> Token:
        token = self.current()
        self.index += 1
        return token

    def parse(self) -> dict[str, Any]:
        if self.current().kind == "end":
            raise ParseError(f"Line {self.line}, column {self.base_column + 1}: expected an expression.")
        result = self.expression(0)
        if self.current().kind != "end":
            token = self.current()
            raise ParseError(f"Line {self.line}, column {self.base_column + token.start + 1}: unexpected text after expression.")
        return result

    def expression(self, minimum: int) -> dict[str, Any]:
        first = self.take()
        if first.kind == "literal":
            left = _node("Literal", self.line, self.base_column + first.start, self.base_column + first.end, value=first.value)
        elif first.kind == "identifier":
            left = _node("Identifier", self.line, self.base_column + first.start, self.base_column + first.end, name=first.value)
        elif first.kind == "operator" and first.value in ("+", "-", "not"):
            operand = self.expression(6)
            left = _node("UnaryExpression", self.line,
                         first.start + self.base_column,
                         operand["span"]["end"]["column"] - 1,
                         operator=first.value, operand=operand)
        elif first.kind == "operator" and first.value == "(":
            left = self.expression(0)
            if self.current().value != ")":
                raise ParseError(f"Line {self.line}, column {self.base_column + self.current().start + 1}: expected ')'.")
            closing = self.take()
            # Parentheses affect grouping, not the semantic node kind; retain their full span.
            left = {**left, "span": _span(self.line, self.base_column + first.start, self.base_column + closing.end)}
        else:
            raise ParseError(f"Line {self.line}, column {self.base_column + first.start + 1}: expected a value or expression.")

        compared = False
        while self.current().kind == "operator" and self.current().value in _PRECEDENCE:
            operator = self.current()
            precedence = _PRECEDENCE[operator.value]
            if precedence == 3 and compared:
                raise ParseError(f"Line {self.line}, column {self.base_column + operator.start + 1}: chained comparisons are not supported.")
            if precedence == 3:
                compared = True
            if precedence < minimum:
                break
            self.take()
            right = self.expression(precedence + 1)
            left = _node(
                "BinaryExpression", self.line,
                left["span"]["start"]["column"] - 1,
                right["span"]["end"]["column"] - 1,
                operator=operator.value, left=left, right=right,
            )
        return left


class PrimoraParser:
    """Parse PRIMORA source into AST v1."""

    def __init__(self, source: str):
        if not isinstance(source, str):
            raise TypeError("PRIMORA source must be text.")
        if len(source) > 50_000:
            raise ParseError("Program too long (50,000 character limit).")
        self.source = source
        self.lines = [
            SourceLine(number, raw.strip(), raw)
            for number, raw in enumerate(source.splitlines(), 1)
            if raw.strip() and not raw.lstrip().startswith("#")
        ]
        if len(self.lines) > 5_000:
            raise ParseError("Too many lines (5,000 limit).")
        self.index = 0

    def parse(self) -> dict[str, Any]:
        body = self._block(set(), 0)
        if self.index != len(self.lines):
            line = self.lines[self.index]
            raise ParseError(f"Line {line.number}: unexpected '{line.text.split()[0]}'.")
        if self.lines:
            start_line, start_col = self.lines[0].number, len(self.lines[0].raw) - len(self.lines[0].raw.lstrip())
            last = self.lines[-1]
            end_col = len(last.raw.rstrip())
            end_line = last.number
        else:
            start_line, start_col, end_line, end_col = 1, 0, 1, 0
        return {
            "kind": "Program",
            "version": "1",
            "span": {
                "start": {"line": start_line, "column": start_col + 1},
                "end": {"line": end_line, "column": end_col + 1},
            },
            "body": body,
        }

    def _block(self, stops: set[str], depth: int) -> list[dict[str, Any]]:
        if depth > 64:
            raise ParseError("Blocks are nested too deeply (64 limit).")
        nodes: list[dict[str, Any]] = []
        while self.index < len(self.lines):
            line = self.lines[self.index]
            text = line.text
            word = text.split()[0].lower()
            if word in stops:
                break
            self.index += 1
            indent = len(line.raw) - len(line.raw.lstrip())
            start = indent
            if text.lower().startswith("if "):
                condition_source = text[3:]
                condition = _ExpressionParser(condition_source, line.number, indent + 3).parse()
                yes = self._block({"else", "end"}, depth + 1)
                no: list[dict[str, Any]] = []
                if self.index < len(self.lines) and self.lines[self.index].text.split()[0].lower() == "else":
                    self.index += 1
                    no = self._block({"end"}, depth + 1)
                self._expect_end(line.number, "if")
                end_line = self.lines[self.index - 1]
                nodes.append(_node("If", line.number, start, len(line.raw.rstrip()),
                                   condition=condition, then=yes, **{"else": no}))
                nodes[-1]["span"]["end"] = {"line": end_line.number, "column": len(end_line.raw.rstrip()) + 1}
            elif text.lower().startswith("repeat "):
                match = re.fullmatch(r"repeat\s+(.+)\s+times", text, re.IGNORECASE)
                if not match:
                    raise ParseError(f"Line {line.number}: write this as 'repeat number times'.")
                count_start = text.lower().find(match.group(1).lower())
                count = _ExpressionParser(match.group(1), line.number, indent + count_start).parse()
                body = self._block({"end"}, depth + 1)
                self._expect_end(line.number, "repeat")
                end_line = self.lines[self.index - 1]
                nodes.append(_node("Repeat", line.number, start, len(line.raw.rstrip()), count=count, body=body))
                nodes[-1]["span"]["end"] = {"line": end_line.number, "column": len(end_line.raw.rstrip()) + 1}
            elif word in ("else", "end"):
                raise ParseError(f"Line {line.number}: unexpected '{word}'.")
            elif text.lower().startswith("show "):
                expr = _ExpressionParser(text[5:], line.number, indent + 5).parse()
                nodes.append(_node("Show", line.number, start, len(line.raw.rstrip()), value=expr))
            elif text.lower().startswith("set "):
                match = re.fullmatch(r"set\s+([A-Za-z_][A-Za-z0-9_]*)\s+to\s+(.+)", text, re.IGNORECASE)
                if not match:
                    raise ParseError(f"Line {line.number}: write this as 'set name to value'.")
                expr_start = match.start(2)
                expr = _ExpressionParser(match.group(2), line.number, indent + expr_start).parse()
                nodes.append(_node("Set", line.number, start, len(line.raw.rstrip()), target=match.group(1), value=expr))
            elif text.lower().startswith("ask "):
                match = re.fullmatch(r"""ask\s+("(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')\s+and\s+save\s+as\s+([A-Za-z_][A-Za-z0-9_]*)""", text, re.IGNORECASE)
                if not match:
                    raise ParseError(f"Line {line.number}: write ask \"question\" and save as name.")
                prompt = _decode_string(match.group(1), line.number, indent + 4)
                nodes.append(_node("Ask", line.number, start, len(line.raw.rstrip()),
                                   prompt=prompt, target=match.group(2)))
            else:
                raise ParseError(f"Line {line.number}: unknown instruction. Try show, ask, set, if or repeat.")
        return nodes

    def _expect_end(self, opening_line: int, block_name: str) -> None:
        if self.index >= len(self.lines) or self.lines[self.index].text.split()[0].lower() != "end":
            raise ParseError(f"Line {opening_line}: this '{block_name}' block needs 'end'.")
        self.index += 1


def parse(source: str) -> dict[str, Any]:
    """Convenience API: parse source and return canonical AST v1."""
    return PrimoraParser(source).parse()
