# PRIMORA Language Handbook

**Status:** Engineering handbook, draft 0.1  
**Target:** PRIMORA v0.1 executable subset  
**Native extension:** .pri  
**Owner:** LX Obsidian Labs  
**Maturity:** Research and early prototype

This handbook describes the language, its intended semantics, implementation boundaries and rules for extending it. It distinguishes current prototype behaviour from the target language contract.

## 1. What PRIMORA is

PRIMORA is a beginner-first programming language built around readable, explicit instructions. It aims to make first programs approachable without sacrificing formal grammar, predictable semantics, testability or maintainability.

PRIMORA is not free-form English. It is a formal language with lexical rules, grammar, value semantics, expression precedence, a parser, an evaluator and a versioned intermediate representation.

The readable vocabulary is a design choice. Strict parsing is essential: source must be consistently interpreted by every supported runtime and editor.

### Goals

1. Reduce the learning friction of first programming experiences.
2. Keep semantics explicit and predictable.
3. Support a progression from beginner programs to advanced tooling.
4. Give text and visual editors one shared executable representation.
5. Make host effects and resource consumption explicit.
6. Keep language semantics independent of Python, JavaScript, browser or cloud-provider quirks.
7. Evaluate the prime-number theory as a separate research track rather than assuming it improves the language.

### Non-goals for v0.1

- A replacement for Python, JavaScript, Rust or C.
- Arbitrary natural-language interpretation.
- Functions, classes, packages or imports.
- Direct filesystem, network, process or operating-system access.
- Concurrency or distributed execution syntax.
- Production-safe execution of hostile code.
- Claims of security or performance advantages from prime-number relationships.

## 2. Product components

| Component | Responsibility | Current maturity |
|---|---|---|
| Language | Syntax, values and semantics | Early v0.1 specification |
| Engine | Lexer, parser, AST, evaluator and runtime | Legacy source runtimes plus new AST runtime prototypes |
| Studio | Browser text editing and local execution through AST v1 | Prototype; AST execution integrated |
| Visual | Node-based authoring over canonical AST | Planned |
| Platform | Hosted jobs, tickets, workers, storage and caches | Proposed |
| Theory | Mathematical research into prime relationships | Research programme |

A feature in one component does not imply implementation in another.

## 3. Source and lexical conventions

### File format

- Extension: .pri.
- Encoding: UTF-8.
- Line endings: LF and CRLF.
- Statements are line-oriented in the current subset.
- Indentation is recommended but does not delimit blocks.
- Blocks close with the keyword end.
- A whole-line comment begins when the first non-whitespace character is #.
- Inline comments are not supported by the current conformance target.
- Semicolons are not required.

Example:

~~~primora
# A first PRIMORA program
show "Hello, world!"
~~~

### Identifiers

The specified pattern is:

~~~regex
[A-Za-z_][A-Za-z0-9_]*
~~~

Identifiers are case-sensitive. The names total and Total are distinct. Keywords are case-insensitive in the current design; canonical formatting should emit lowercase keywords. Reserved words should not be identifiers unless an escaping rule is introduced.

### Keywords

| Keyword | Meaning |
|---|---|
| show | Evaluate and display a value |
| ask | Request text input |
| save / as | Name the input destination |
| set / to | Assign a value |
| if | Begin a conditional |
| else | Begin the alternative branch |
| end | Close a block |
| repeat / times | Repeat a block a fixed number of times |
| true / false | Boolean literals |
| and / or / not | Boolean operators |
| is | Equality phrase in current syntax |

The word make has been discussed as a future design idea; it is not a v0.1 instruction.

### Strings

Current runtimes support single-quoted and double-quoted strings. Double-quoted strings use JSON-compatible decoding in the reference implementations; single-quoted strings decode a limited set of common escapes. This must be standardised before the language is frozen.

Examples:

~~~primora
show "Hello"
show 'Hello'
show "Line one\nLine two"
~~~

Open string decisions:
- complete escape table;
- Unicode escape support;
- invalid escape handling;
- multiline strings;
- Unicode normalisation policy.

### Numbers

The current grammar accepts decimal integer and fractional literals. Unary plus and minus express signs.

~~~primora
set count to 12
set price to 19.95
set difference to 10 - 4
~~~

NaN and infinities are not valid source literals. Canonical AST runtimes use IEEE-754 binary64; integer-valued numbers are restricted to the safe integer range ±9,007,199,254,740,991. Fractional operations follow binary64 rounding. See `NUMERIC_SEMANTICS_V1.md` for the exact division, remainder, display and repeat-count rules.

## 4. Statements

### show

Syntax: show followed by an expression.

~~~primora
show "Welcome to PRIMORA"
set answer to 40 + 2
show answer
~~~

The expression is evaluated and converted to the runtime display representation. Output order is preserved. The AST evaluator prototypes currently default to a 1,000-line output limit and 10,000 execution steps; hosts may supply stricter limits.

### ask

Syntax: ask, a quoted prompt, and save as an identifier.

~~~primora
ask "What is your name?" and save as name
show "Hello, " + name
~~~

Input is text in the current design. It must not silently parse numbers. Explicit conversion functions require a future proposal. Cancellation or missing input must be represented as an error or explicit result, not an invented value.

### set

Syntax: set identifier to expression.

~~~primora
set score to 10
set next_score to score + 1
show next_score
~~~

The expression is evaluated before assignment is committed. The current prototype uses a simple variable environment. Scope, declaration versus reassignment and lifetime remain open design decisions.

### if / else / end

~~~primora
if score is at least 10
    show "Ready."
else
    show "Keep practising."
end
~~~

An if has one condition, a required true branch and an optional else branch. At most one else is allowed. Blocks may nest.

### repeat / times / end

~~~primora
repeat 3 times
    show "Practise."
end
~~~

The intended semantics evaluate the count once on loop entry. It must be a non-negative whole number. Negative, fractional or excessive counts are rejected. The AST evaluator prototypes limit one repeat count to 1,000. There is no while, break or continue in v0.1.

## 5. Values and expressions

### Values

Current subset:
- strings;
- finite numbers;
- booleans;
- identifiers resolved from the variable environment.

Null, missing values, arrays, maps, functions and user-defined objects are not in the current executable subset.

### Operator precedence

Highest to lowest:

| Level | Operators | Associativity |
|---:|---|---|
| 1 | Unary +, -, not | Prefix |
| 2 | *, /, //, % | Left |
| 3 | +, - | Left |
| 4 | ==, !=, >, >=, <, <= | Target: non-chainable |
| 5 | and | Left |
| 6 | or | Left |

Parentheses override precedence.

~~~primora
show 2 + 3 * 4
show (2 + 3) * 4
~~~

Expected output: 14, then 20.

Natural comparison phrases in the current runtime include is at least, is at most, is greater than, is less than and is not. The canonical AST should store normalised operators.

### Arithmetic

| Operator | Meaning |
|---|---|
| + | Add two numbers or concatenate two strings |
| - | Numeric subtraction |
| * | Numeric multiplication |
| / | Numeric division |
| // | Floor division |
| % | Remainder with the sign of the dividend (JavaScript-style) |

Mixed string-number addition is rejected. Division by zero is an error. The canonical AST runtimes use the shared binary64 numeric contract in `NUMERIC_SEMANTICS_V1.md`. Non-finite values and unsafe integer-valued results are rejected; `//` uses floor division and `%` uses the dividend's sign. This is not decimal fixed-point arithmetic.

### Comparisons

Equality is intended to be type-sensitive. Ordering is intended only for two numbers or two strings of the same type. Incompatible comparisons must fail with a language diagnostic. Comparison chains are not part of v0.1.

### Boolean operations

Target truth rules:
- false is false;
- true is true;
- numeric zero is false;
- non-zero numbers are true;
- empty text is false;
- non-empty text is true.

The AST runtime prototypes implement eager evaluation for and/or: both operands are evaluated. Short-circuit evaluation is deferred until specified and implemented identically across runtimes. A future version may choose strict Boolean operands instead of general truthiness.

## 6. Blocks, parsing and diagnostics

Blocks close with end; indentation is a readability convention. The parser must detect:
- unexpected else or end;
- missing end;
- duplicate else;
- malformed statement headers;
- invalid expression syntax;
- unknown variables;
- invalid operand types;
- division by zero;
- resource-limit exhaustion.

Diagnostics should contain a stable code, severity, message, source span and optional help. Normal language errors should not expose host stack traces.

The AST target uses 1-based line and column positions with end-exclusive spans. Unicode column counting must match across implementations.

## 7. Canonical AST

The canonical AST is the shared representation for parsing, evaluation, formatting, static analysis, debugging, visual editing and future compilation.

Top-level shape:

~~~json
{
  "kind": "Program",
  "version": "1",
  "span": {
    "start": {"line": 1, "column": 1},
    "end": {"line": 1, "column": 20}
  },
  "body": []
}
~~~

Node families:

| Node | Semantic payload |
|---|---|
| Program | version, body |
| Show | value |
| Ask | prompt, target |
| Set | target, value |
| If | condition, then, else |
| Repeat | count, body |
| Literal | value |
| Identifier | name |
| UnaryExpression | operator, operand |
| BinaryExpression | operator, left, right |

Every node has kind and span. The machine-readable schema is ast-v1.schema.json; detailed grammar is in PRIMORA_GRAMMAR_AND_AST_V1.md. Executable AST nodes must contain parsed expressions, not opaque source fragments. Source text may be kept separately as non-semantic metadata.

## 8. Type system direction

The current subset is dynamically typed. Values get their runtime type from literals, input or expressions.

Proposed direction:
- infer simple types where possible;
- make conversions explicit;
- reject ambiguous mixed operations;
- introduce annotations only when they add practical value;
- distinguish missing from null;
- define function parameter and return types before adding functions;
- keep diagnostics beginner-readable.

A type checker may analyse the canonical AST before execution. Static analysis must not change runtime semantics.

## 9. Future modules, functions and packages

These are not v0.1 features. A proposal must define module identity, import resolution, dependency locking, visibility, function declarations, parameters, return values, recursion, call-depth limits, package integrity, effects and capability requests.

Importing a module must not trigger hidden network, filesystem or process actions. Package installation must be separate from program execution.

## 10. Diagnostic contract

A future stable diagnostic can use this structure:

~~~json
{
  "code": "P0012",
  "severity": "error",
  "message": "I couldn't add text to a number.",
  "span": {
    "start": {"line": 3, "column": 10},
    "end": {"line": 3, "column": 21}
  },
  "help": "Use two numbers or two pieces of text with +."
}
~~~

The code is illustrative until a diagnostic catalogue is registered. Wording may be localised; codes and structural fields should remain stable. Tooling should not parse message text when a code is available.

## 11. Versioning

Language version and AST schema version are distinct. A language version defines syntax and semantics. An AST version defines serialised representation. Breaking AST changes require a new schema version and migration strategy. Syntax additions need grammar, AST mapping, runtime semantics and tests. Unknown node kinds fail closed. Editor metadata must not affect execution.

## 12. Learning path

1. Display text with show.
2. Store values with set.
3. Combine text and variables.
4. Request input with ask.
5. Perform arithmetic.
6. Compare values.
7. Make decisions with if.
8. Repeat instructions.
9. Read and correct diagnostics.
10. Build the same program with visual nodes and inspect generated source.

Every tutorial should include a complete runnable program, expected output, one exercise and an explanation of the rule.

## 13. Feature acceptance criteria

A feature requires:
1. a real user problem;
2. unambiguous syntax;
3. grammar production;
4. AST mapping;
5. type, evaluation and error semantics;
6. resource and security review;
7. cross-runtime tests;
8. documentation and examples;
9. compatibility and versioning plan;
10. evidence it helps beginners without making expert use unreliable.

## 14. Current implementation caveats

The repository contains a Python reference interpreter and a separate JavaScript browser engine. Both are exercised against a shared finite execution corpus. A formal grammar and AST target contract exist. The runtimes have not yet both been refactored to parse source into the canonical AST and execute that AST. Numeric, type, diagnostic, parsing and resource-limit differences remain possible.

The browser playground is not a hostile-code sandbox. Do not execute untrusted programs or put secrets in source code.

## 15. Release readiness checklist

- [ ] Grammar complete and unambiguous.
- [ ] AST schema validates all nodes.
- [ ] Python and JS parsers emit identical AST fixtures.
- [ ] Both evaluators execute AST, not source fragments.
- [ ] Numeric semantics are portable.
- [ ] String escapes and Unicode positions are specified.
- [ ] Diagnostics have stable codes and spans.
- [ ] Fuzzing and negative tests cover malformed input.
- [ ] Resource limits enforced during parsing and execution.
- [ ] Text and node editors round-trip without semantic loss.
- [ ] Security boundary documented and verified.
- [ ] Versioned examples and migration policy exist.

Until these gates pass, describe PRIMORA as an experimental language prototype, not a stable production language.
