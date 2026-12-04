# PRIMORA v0.1 — Canonical Grammar and AST Contract

Status: normative design contract for the v0.1 executable subset. Runtime adoption is tracked separately; a schema document alone does not establish parser parity.

## 1. Source model

A source file is UTF-8. Physical line endings may be LF or CRLF. A comment is a whole line whose first non-whitespace character is `#`. Indentation is insignificant. Keywords are case-insensitive; identifiers are case-sensitive and match `[A-Za-z_][A-Za-z0-9_]*`.

Inline comments are not supported. Each statement occupies one logical line, except that block statements contain nested statements terminated by `end`.

## 2. EBNF

The grammar below describes statement structure. Expression syntax is defined in section 3.

```ebnf
program          = { line } ;
line              = blank | comment | statement ;
blank             = whitespace ;
comment           = whitespace, "#", { any-character-except-newline } ;
statement         = show-statement
                  | ask-statement
                  | set-statement
                  | if-statement
                  | repeat-statement ;

show-statement   = "show", whitespace, expression ;
ask-statement    = "ask", whitespace, string,
                   whitespace, "and", whitespace, "save", whitespace,
                   "as", whitespace, identifier ;
set-statement    = "set", whitespace, identifier, whitespace,
                   "to", whitespace, expression ;
if-statement     = "if", whitespace, expression, newline,
                   { line-except-else-or-end },
                   [ "else", newline, { line-except-end } ],
                   "end" ;
repeat-statement = "repeat", whitespace, expression, whitespace,
                   "times", newline, { line-except-end }, "end" ;

identifier       = letter-or-underscore,
                   { letter-or-digit-or-underscore } ;
string           = double-quoted-string | single-quoted-string ;
expression       = logical-or ;
logical-or       = logical-and, { "or", logical-and } ;
logical-and      = comparison, { "and", comparison } ;
comparison       = additive, [ comparison-operator, additive ] ;
additive         = multiplicative, { ("+" | "-"), multiplicative } ;
multiplicative   = unary, { ("*" | "/" | "//" | "%"), unary } ;
unary            = [ "+" | "-" | "not" ], primary ;
primary          = number | string | boolean | identifier
                 | "(", expression, ")" ;
comparison-operator = "==" | "!=" | ">" | ">=" | "<" | "<="
                    | "is" | "is not" | "is at least" | "is at most"
                    | "is greater than" | "is less than" ;
```

The grammar is intentionally small. A parser must reject malformed or unsupported syntax with a source-located diagnostic. No host-language evaluation, function calls, attribute access, imports or implicit coercion are part of v0.1.

## 3. Expression semantics

Precedence, highest to lowest: unary; multiplicative; additive; comparison/equality; `and`; `or`. Binary operators are left-associative. Comparisons are non-chainable in v0.1. Parentheses group expressions.

Values are strings, finite numbers, booleans and variables. `ask` stores text. `+` accepts two numbers or two strings. Equality is type-sensitive. Ordering accepts two numbers or two strings. Boolean truth: false, numeric zero and empty string are false; true, non-zero numbers and non-empty strings are true. `and` and `or` are eager in v0.1; do not implement short-circuiting in one runtime only.

## 4. Canonical AST / IR

The canonical wire representation is JSON. Every node has `kind` and `span`. Spans are 1-based, end-exclusive source coordinates: `{ "start": {"line": 1, "column": 1}, "end": {"line": 1, "column": 8} }`. Columns count Unicode code points. The program node has `kind: "Program"`, `version: "1"`, and `body`.

Statement node contracts:
- `Show`: `value: Expression`
- `Ask`: `prompt: string`, `target: string`
- `Set`: `target: string`, `value: Expression`
- `If`: `condition: Expression`, `then: Statement[]`, `else: Statement[]`
- `Repeat`: `count: Expression`, `body: Statement[]`

Expression node contracts:
- `Literal`: `value: string | number | boolean`
- `Identifier`: `name: string`
- `UnaryExpression`: `operator: "+" | "-" | "not"`, `operand: Expression`
- `BinaryExpression`: `operator: canonical operator string`, `left: Expression`, `right: Expression`

No executable node may contain raw source in place of a parsed expression. Raw source may be retained separately as optional non-semantic tooling metadata, never used by evaluators.

## 5. Shared editor contract

The text parser maps .pri source to this AST. The node editor serializes its graph to this same AST, then the canonical printer emits .pri source. Both routes must pass the same parser, AST validation, semantic checks and runtime. Node IDs and visual layout coordinates belong in editor metadata outside the executable AST.

## 6. Compatibility and versioning

The AST `version` identifies the wire contract, not the language marketing version. Breaking node-shape changes require a new AST version and migration rules. Unknown node kinds and unknown required fields fail closed. Optional editor metadata must not change execution semantics.

## 7. Adoption status and acceptance criteria

This file defines the target contract; it does not claim both runtimes already implement it. Adoption is complete only when:
1. Python and JavaScript parsers emit structurally identical canonical AST JSON for the same corpus.
2. Both evaluators execute the AST, not their own source-line representations.
3. AST fixtures include nested blocks, precedence, literals, malformed syntax and source spans.
4. Conformance tests compare AST output and execution output across runtimes.
5. The visual editor round-trips AST → .pri → AST without semantic loss.

Until those checks pass, the two current parsers remain separate implementations and parity is incomplete.
