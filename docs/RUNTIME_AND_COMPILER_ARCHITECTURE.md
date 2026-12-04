# PRIMORA Runtime and Compiler Architecture

**Status:** Target architecture, draft 0.1  
**Scope:** Language implementation, shared AST, execution, diagnostics and future compilation

## 1. Objective

Every authoring method must converge on one canonical executable representation. Text, visual nodes, imported projects and future AI-assisted authoring are front ends. They must not implement separate semantics.

~~~text
.pri source -> Lexer -> Parser -> AST v1 -> Validation / Analysis
                                  ^                 |
Visual graph -> Graph serializer -+                 v
                                             Interpreter / VM
                                                    |
                                             Capability runtime
                                                    |
                                               Results
~~~

A future compiler may lower validated AST into another IR or bytecode. That is a later phase; do not add a compiler backend before the AST and semantics are stable.

## 2. Layer responsibilities

### Source reader
- Decode UTF-8 and reject invalid encoding.
- Normalise LF and CRLF while preserving source offsets.
- Enforce source-byte and line-length limits.
- Preserve comments and formatting as trivia if tooling needs them.
- Never silently discard malformed input.

### Lexer
- Convert characters into typed tokens.
- Track start/end offsets and line/column.
- Recognise identifiers, keywords, numbers, strings, operators, newlines and comments.
- Apply keyword case rules consistently.
- Never treat words inside strings as syntax.
- Apply one documented escape policy.
- Reject unknown characters with a source-located diagnostic.

Token representation may differ internally between implementations. The canonical AST is the cross-runtime contract.

### Parser
- Consume tokens according to the versioned grammar.
- Build typed AST nodes.
- Enforce block structure and precedence.
- Produce deterministic source spans.
- Reject unsupported syntax.
- Never execute expressions while parsing.
- Never embed unevaluated source fragments as executable AST payloads.

Parsing should be a pure transformation where practical: source plus language version yields AST or diagnostics, with no I/O or ambient environment access.

### AST validation
Validate schema version, known node kinds, exact allowed fields, source spans, identifiers, operators, node depth, node count and child structure. The Python and JavaScript AST runtime prototypes now perform these checks before execution, with a 64-level nesting cap and 10,000-node cap. JSON Schema validates shape; semantic checks still require code.

### Semantic analysis
Resolve names, validate types where possible, identify errors and prepare execution. For the initial subset, keep this small. Analysis must not execute the program or trigger effects.

### Evaluator
The evaluator consumes validated AST nodes only. It must not reparse source strings from AST nodes.

Conceptual interface:

~~~text
parse(source, options) -> ProgramAST | Diagnostics
validate(ast, options) -> ValidatedProgram | Diagnostics
execute(validatedProgram, runtimeContext) -> ExecutionResult
~~~

Runtime context is explicit: variable environment, input provider, output sink, execution budget, cancellation, granted capabilities and optional trace hooks.

### Runtime services
Provide bounded I/O, execution fuel, cancellation, diagnostics, tracing, capability checks and resource accounting. No ambient filesystem, network, environment, process or credential access.

## 3. Canonical AST requirements

The v1 contract is in language/PRIMORA_GRAMMAR_AND_AST_V1.md and language/ast-v1.schema.json.

Invariants:
1. Every node has kind and span.
2. Every program declares AST schema version.
3. Expressions are recursive typed nodes.
4. Statements are typed nodes.
5. Evaluators do not use raw source in place of expression nodes.
6. Visual metadata is separate.
7. Serialisation is deterministic.
8. Unknown required structures fail closed.

AST represents program meaning, not every formatting choice. If exact comment and formatting preservation becomes necessary, introduce a lossless syntax tree or trivia layer rather than overloading semantic nodes.

## 4. Why the AST is shared

Without a canonical AST, text and node editors can disagree about precedence, condition evaluation, assignment order, conversions, loop counts, source locations and errors.

The parsers may be written in different languages, but they must implement the same grammar and produce the same canonical structure. A shared schema and test corpus do not mean that parser code itself is shared.

## 5. Python and JavaScript parity migration

### Phase A: Freeze contracts
- Complete grammar and AST schema.
- Create canonical fixtures for every grammar production.
- **Numbers specified:** `language/NUMERIC_SEMANTICS_V1.md` defines binary64 values, safe integer bounds, division, remainder and display.
- Strings, Unicode and structured diagnostics still need full cross-runtime contracts.
- Define source-span and newline rules.

### Phase B: Python parser
- **Prototype implemented:** `language/parser.py` emits canonical AST v1 for the current statement and expression subset.
- Parser tests cover core statements, nested blocks, precedence, source spans and malformed syntax.
- The legacy Python interpreter remains in place for compatibility; the new AST evaluator is in `language/ast_runtime.py`.

### Phase C: JavaScript parser
- **Prototype implemented:** `web/parser.mjs` emits the same canonical node kinds and fields.
- CI compares Python and JavaScript AST JSON for representative programs, including nested blocks, Unicode text and expression precedence.
- The finite fixture set is an initial parity check, not proof of complete grammar equivalence.

### Phase D: AST evaluators
- **Prototype implemented:** `language/ast_runtime.py` and `web/ast-runtime.mjs` execute canonical AST v1 directly; neither reparses source.
- Both AST runtimes run the shared conformance corpus in CI, including input, nested blocks, errors, and edge-case tests.
- **Studio integration implemented:** `web/app.mjs` now calls `parse()` and passes the AST to `web/ast-runtime.mjs`; `web/engine.mjs` remains as a legacy reference path for migration comparison.
- The Python legacy interpreter remains available; the new AST evaluator is independently tested.
- **Numeric contract implemented:** both canonical AST runtimes enforce binary64 values, safe-integer checks, floor division, dividend-sign remainder and matching number/boolean display. Thirteen numeric edge cases run in both runtimes through `tests/conformance/numeric_cases.json`.
- The legacy source-based Python and JavaScript engines have not yet been migrated to this numeric contract; they remain separate compatibility baselines.

### Phase E: Integration and retirement
- Integrate the AST parser/evaluator into the browser Studio and Python public entry points.
- Run the same corpus against both parsers and evaluators.
- Add generated and fuzzed inputs.
- Retire legacy parsers only after parity is demonstrated.
- Keep fixtures for released language versions.

The long-term ideal is one grammar source with generated parser implementations, or a genuinely shared parser package where practical. Do not claim one shared parser merely because schemas match.

## 6. Numeric portability

**Selected model:** IEEE-754 binary64, with integer-valued numbers restricted to the safe integer interval ±9,007,199,254,740,991. The canonical AST runtimes enforce this contract. See `language/NUMERIC_SEMANTICS_V1.md` for normative details.

- `/` uses binary64 division.
- `//` uses floor division.
- `%` uses remainder with the sign of the dividend.
- Non-finite results and unsafe integer-valued results are rejected.
- Numeric output uses shortest round-trippable formatting with ECMAScript-compatible exponent thresholds.
- Negative zero displays as `0`.

The contract is covered by a shared 13-case numeric corpus in both AST runtimes. The legacy source engines are not yet migrated. The finite corpus is evidence of tested examples, not proof over all possible binary64 values.

This is not decimal fixed-point or arbitrary-precision arithmetic. Financial calculations requiring exact decimal behaviour need an explicit future decimal type and conversion rules.

## 7. Strings and Unicode

Specify UTF-8 validity, escapes, Unicode scalar handling, comparison ordering, normalisation, column counting and output encoding. The AST target uses 1-based, end-exclusive line/column spans and Unicode code-point columns. Test supplementary characters and combining marks across both runtimes.

## 8. Diagnostics

Diagnostics are structured data:
- stable code;
- severity;
- human-readable message;
- primary span;
- related spans;
- optional hint;
- optional documentation reference.

Execution traces should be bounded and opt-in. Logs must not leak secret values. A trace should identify the AST node being executed.

## 9. Future compilation

Do not introduce a compiler backend until the AST and semantics are stable.

~~~text
Source -> AST -> Semantic IR -> Optimisation -> Bytecode / Native backend
~~~

Optimisations must preserve observable semantics. Use differential execution: run identical programs through the reference interpreter and compiled backend, comparing results, diagnostics and permitted effects.

Possible later features include constant folding, dead-code analysis, common-subexpression analysis, incremental compilation, dependency-aware rebuilds and source maps. Benchmark every optimisation against a baseline.

## 10. Incremental compilation and cache correctness

A build cache key must include all output-relevant inputs:
- canonical source or AST digest;
- language and AST schema versions;
- compiler/runtime build identifier;
- target platform;
- dependency lockfile digest;
- build flags and configuration;
- relevant feature/capability configuration.

A cache hit is valid only when the full key matches. Correctness is more important than hit rate. Do not share private artifacts across tenants without a reviewed isolation design.

## 11. Testing strategy

Required layers: lexer tests, parser production tests, schema tests, AST snapshots, semantic analysis tests, evaluator tests, cross-runtime AST equality, execution conformance, malformed syntax, source-span tests, property-based/fuzz tests, resource tests, differential compiler tests and visual round-trip tests.

A finite shared corpus is useful but cannot establish complete parity.

## 12. Current implementation status

The repository contains separate Python and JavaScript source parsers/evaluators and a shared JSON execution corpus. The canonical AST contract is documented, but both engines have not yet been refactored to parse and execute that AST. This is target architecture, not a claim of completed migration.
