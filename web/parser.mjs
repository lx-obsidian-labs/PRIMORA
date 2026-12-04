// PRIMORA v1 source parser. Emits the canonical JSON-compatible AST.
export class PrimoraParseError extends Error {}

const PRECEDENCE = {
  or: 1, and: 2, "==": 3, "!=": 3, ">": 3, ">=": 3, "<": 3, "<=": 3,
  "+": 4, "-": 4, "*": 5, "/": 5, "//": 5, "%": 5,
};
const PHRASES = new Map([
  ["is at least", ">="], ["is at most", "<="], ["is greater than", ">"],
  ["is less than", "<"], ["is not", "!="],
]);
const IDENT = /^[A-Za-z_][A-Za-z0-9_]*/;

function span(line, start, end) {
  return { start: { line, column: start + 1 }, end: { line, column: end + 1 } };
}
function node(kind, line, start, end, fields = {}) {
  return { kind, span: span(line, start, end), ...fields };
}
function decodeString(raw, line, column) {
  if (raw.startsWith('"')) {
    try { return JSON.parse(raw); }
    catch { throw new PrimoraParseError("Line " + line + ", column " + (column + 1) + ": invalid string escape."); }
  }
  return raw.slice(1, -1).replace(/\\([\\'"nrt])/g, (_, c) => ({ n: "\n", r: "\r", t: "\t" }[c] ?? c));
}
function lex(source, line, base) {
  const out = [];
  let i = 0;
  while (i < source.length) {
    if (/\s/.test(source[i])) { i++; continue; }
    const start = i, rest = source.slice(i);
    if (source[i] === '"' || source[i] === "'") {
      const quote = source[i++];
      let escaped = false, closed = false;
      while (i < source.length) {
        const ch = source[i++];
        if (escaped) escaped = false;
        else if (ch === "\\") escaped = true;
        else if (ch === quote) { closed = true; break; }
      }
      if (!closed) throw new PrimoraParseError("Line " + line + ", column " + (base + start + 1) + ": unterminated string.");
      const raw = source.slice(start, i);
      out.push({ kind: "literal", value: decodeString(raw, line, base + start), start, end: i });
      continue;
    }
    const number = rest.match(/^\d+(?:\.\d+)?/);
    if (number) {
      const raw = number[0];
      out.push({ kind: "literal", value: Number(raw), start, end: start + raw.length });
      i += raw.length; continue;
    }
    let phrase = null;
    for (const p of [...PHRASES.keys()].sort((a, b) => b.length - a.length)) {
      if (source.slice(i, i + p.length).toLowerCase() === p &&
          (i + p.length === source.length || !/[A-Za-z0-9_]/.test(source[i + p.length]))) { phrase = p; break; }
    }
    if (phrase) {
      out.push({ kind: "operator", value: PHRASES.get(phrase), start, end: i + phrase.length });
      i += phrase.length; continue;
    }
    const op = [">=", "<=", "==", "!=", "//", "+", "-", "*", "/", "%", "(", ")", ">", "<"]
      .find(candidate => source.startsWith(candidate, i));
    if (op) { out.push({ kind: "operator", value: op, start, end: i + op.length }); i += op.length; continue; }
    const ident = rest.match(IDENT);
    if (ident) {
      const raw = ident[0], lower = raw.toLowerCase();
      if (lower === "true" || lower === "false") out.push({ kind: "literal", value: lower === "true", start, end: i + raw.length });
      else if (["and", "or", "not"].includes(lower)) out.push({ kind: "operator", value: lower, start, end: i + raw.length });
      else if (lower === "is") out.push({ kind: "operator", value: "==", start, end: i + raw.length });
      else out.push({ kind: "identifier", value: raw, start, end: i + raw.length });
      i += raw.length; continue;
    }
    throw new PrimoraParseError("Line " + line + ", column " + (base + i + 1) + ": unexpected character " + JSON.stringify(source[i]) + ".");
  }
  out.push({ kind: "end", value: null, start: source.length, end: source.length });
  return out;
}

class ExpressionParser {
  constructor(source, line, base) {
    this.line = line; this.base = base; this.tokens = lex(source, line, base); this.index = 0;
  }
  current() { return this.tokens[this.index]; }
  take() { return this.tokens[this.index++]; }
  parse() {
    if (this.current().kind === "end") throw new PrimoraParseError("Line " + this.line + ", column " + (this.base + 1) + ": expected an expression.");
    const result = this.expression(0);
    if (this.current().kind !== "end") throw new PrimoraParseError("Line " + this.line + ", column " + (this.base + this.current().start + 1) + ": unexpected text after expression.");
    return result;
  }
  expression(minimum) {
    const first = this.take();
    let left;
    if (first.kind === "literal") left = node("Literal", this.line, this.base + first.start, this.base + first.end, { value: first.value });
    else if (first.kind === "identifier") left = node("Identifier", this.line, this.base + first.start, this.base + first.end, { name: first.value });
    else if (first.kind === "operator" && ["+", "-", "not"].includes(first.value)) {
      const operand = this.expression(6);
      left = node("UnaryExpression", this.line, this.base + first.start, operand.span.end.column - 1, { operator: first.value, operand });
    } else if (first.kind === "operator" && first.value === "(") {
      left = this.expression(0);
      if (this.current().value !== ")") throw new PrimoraParseError("Line " + this.line + ", column " + (this.base + this.current().start + 1) + ": expected ')'.");
      const close = this.take();
      left = { ...left, span: span(this.line, this.base + first.start, this.base + close.end) };
    } else throw new PrimoraParseError("Line " + this.line + ", column " + (this.base + first.start + 1) + ": expected a value or expression.");
    let compared = false;
    while (this.current().kind === "operator" && Object.hasOwn(PRECEDENCE, this.current().value)) {
      const operator = this.current(), precedence = PRECEDENCE[operator.value];
      if (precedence === 3 && compared) throw new PrimoraParseError("Line " + this.line + ", column " + (this.base + operator.start + 1) + ": chained comparisons are not supported.");
      if (precedence === 3) compared = true;
      if (precedence < minimum) break;
      this.take();
      const right = this.expression(precedence + 1);
      left = node("BinaryExpression", this.line, left.span.start.column - 1, right.span.end.column - 1,
        { operator: operator.value, left, right });
    }
    return left;
  }
}

export function parse(source) {
  if (typeof source !== "string") throw new TypeError("PRIMORA source must be text.");
  if (source.length > 50000) throw new PrimoraParseError("Program too long (50,000 character limit).");
  const lines = source.split(/\r?\n/).map((raw, i) => ({
    number: i + 1, raw, text: raw.trim(), indent: raw.length - raw.trimStart().length,
  })).filter(line => line.text && !line.raw.trimStart().startsWith("#"));
  if (lines.length > 5000) throw new PrimoraParseError("Too many lines (5,000 limit).");
  let index = 0;
  function expectEnd(openingLine, name) {
    if (index >= lines.length || lines[index].text.split(/\s+/)[0].toLowerCase() !== "end")
      throw new PrimoraParseError("Line " + openingLine + ": this '" + name + "' block needs 'end'.");
    index++;
  }
  function block(stops = new Set(), depth = 0) {
    if (depth > 64) throw new PrimoraParseError("Blocks are nested too deeply (64 limit).");
    const body = [];
    while (index < lines.length) {
      const line = lines[index], text = line.text, word = text.split(/\s+/)[0].toLowerCase();
      if (stops.has(word)) break;
      index++;
      const start = line.indent, end = line.raw.trimEnd().length;
      if (/^if\s/i.test(text)) {
        const condition = new ExpressionParser(text.slice(3), line.number, start + 3).parse();
        const yes = block(new Set(["else", "end"]), depth + 1);
        let no = [];
        if (index < lines.length && lines[index].text.split(/\s+/)[0].toLowerCase() === "else") { index++; no = block(new Set(["end"]), depth + 1); }
        expectEnd(line.number, "if");
        const n = node("If", line.number, start, end, { condition, then: yes, else: no });
        const closing = lines[index - 1]; n.span.end = { line: closing.number, column: closing.raw.trimEnd().length + 1 }; body.push(n);
      } else if (/^repeat\s/i.test(text)) {
        const match = text.match(/^repeat\s+(.+)\s+times$/i);
        if (!match) throw new PrimoraParseError("Line " + line.number + ": write this as 'repeat number times'.");
        const count = new ExpressionParser(match[1], line.number, start + match.index + match[0].indexOf(match[1])).parse();
        const nested = block(new Set(["end"]), depth + 1);
        expectEnd(line.number, "repeat");
        const n = node("Repeat", line.number, start, end, { count, body: nested });
        const closing = lines[index - 1]; n.span.end = { line: closing.number, column: closing.raw.trimEnd().length + 1 }; body.push(n);
      } else if (word === "else" || word === "end") throw new PrimoraParseError("Line " + line.number + ": unexpected '" + word + "'.");
      else if (/^show\s/i.test(text)) {
        const value = new ExpressionParser(text.slice(5), line.number, start + 5).parse();
        body.push(node("Show", line.number, start, end, { value }));
      } else if (/^set\s/i.test(text)) {
        const match = text.match(/^set\s+([A-Za-z_][A-Za-z0-9_]*)\s+to\s+(.+)$/i);
        if (!match) throw new PrimoraParseError("Line " + line.number + ": write this as 'set name to value'.");
        const value = new ExpressionParser(match[2], line.number, start + match.index + match[0].lastIndexOf(match[2])).parse();
        body.push(node("Set", line.number, start, end, { target: match[1], value }));
      } else if (/^ask\s/i.test(text)) {
        const match = text.match(/^ask\s+("(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')\s+and\s+save\s+as\s+([A-Za-z_][A-Za-z0-9_]*)$/i);
        if (!match) throw new PrimoraParseError('Line ' + line.number + ': write ask "question" and save as name.');
        body.push(node("Ask", line.number, start, end, { prompt: decodeString(match[1], line.number, start + 4), target: match[2] }));
      } else throw new PrimoraParseError("Line " + line.number + ": unknown instruction. Try show, ask, set, if or repeat.");
    }
    return body;
  }
  const body = block();
  if (index !== lines.length) throw new PrimoraParseError("Line " + lines[index].number + ": unexpected '" + lines[index].text.split(/\s+/)[0] + "'.");
  const first = lines[0], last = lines[lines.length - 1];
  return {
    kind: "Program", version: "1",
    span: {
      start: { line: first?.number ?? 1, column: first ? first.indent + 1 : 1 },
      end: { line: last?.number ?? 1, column: last ? last.raw.trimEnd().length + 1 : 1 },
    },
    body,
  };
}
