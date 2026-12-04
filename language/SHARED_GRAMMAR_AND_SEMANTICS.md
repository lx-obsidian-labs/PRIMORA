PRIMORA v0.1 shared grammar and semantics

Status: initial executable subset, draft. The JSON corpus in tests/conformance/cases.json is the normative executable acceptance set for this milestone. It is not yet a complete language standard.

Source: UTF-8 text, .pri extension, LF/CRLF lines, maximum 50,000 characters and 5,000 non-empty executable lines in the browser reference runtime. A comment is a whole line whose first non-whitespace character is #. Inline comments are not part of v0.1.

Statements:
show expression
ask "prompt" and save as identifier
set identifier to expression
if expression ... [else ...] end
repeat expression times ... end

Identifiers match [A-Za-z_][A-Za-z0-9_]* and are case-sensitive. Keywords are case-insensitive. Blocks are keyword-delimited; indentation is recommended but not significant. An if may have at most one else. Nested blocks are supported to depth 64.

Values: strings, finite binary64 numbers, booleans, and variables. Integer-valued numbers must be safe integers in the inclusive range ±9,007,199,254,740,991. ask returns text. + adds two numbers or concatenates two strings, never coerces between types. Arithmetic operators are + - * / // %. Comparisons support compatible number-number or string-string pairs; equality is type-sensitive. Boolean operators and/or/not use PRIMORA truth rules: booleans retain value, zero is false, nonzero numbers true, empty text false, non-empty text true. Both operands of and/or are evaluated in v0.1; short-circuit evaluation is deferred until both runtimes implement it identically. Precedence, high to low: unary (+ - not), multiplicative, additive, comparisons/equality, and, or. Parentheses override precedence.

Limits in the browser reference engine: 10,000 executed statement/branch steps, 1,000 repeat iterations per repeat statement, 1,000 output lines, 10,000 expression tokens, 64 block nesting levels. These are resource guardrails, not a hostile-code security sandbox.

Both runtime implementations are tested against the same JSON corpus, but passing a finite corpus does not prove full semantic equivalence. New grammar changes must update this document, corpus, both runtimes and tests in one change. Any unsupported syntax must fail with a readable error, not be silently reinterpreted.

Known gap: Python runtime currently has a different implementation and is not yet fully aligned with these semantics or resource limits. The conformance tests expose divergence rather than concealing it. This specification and corpus are the target for the next parity fixes.


Numeric operations, division, remainder, integer safety and display formatting are specified in `NUMERIC_SEMANTICS_V1.md`; both canonical AST runtimes enforce that contract.
