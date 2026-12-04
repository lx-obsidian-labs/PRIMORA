# PRIMORA language and developer-experience requirements

**Status:** Draft 0.1  
**Purpose:** Translate research into testable product requirements.

## Product promise

A person should be able to express useful instructions in PRIMORA without first learning a large collection of programming conventions. An experienced developer should be able to inspect, test, debug and maintain PRIMORA programs without fighting the toolchain.

The promise is not "English is the programming language". PRIMORA uses a small, formally defined grammar with readable words and consistent rules.

## 1. Two user groups

### New programmers
Need fast first success, understandable examples, minimal syntax overhead, friendly diagnostics, visible program behaviour and progressive learning rather than a blank page.

### Experienced programmers
Need predictable semantics, reliable tooling, strong diagnostics and debugging, explicit dependencies and effects, refactoring support, performance transparency, documentation and interoperability.

Every design decision must be reviewed against both groups.

## 2. Language design requirements

### Core grammar
- Start with a deliberately small number of keywords.
- Keep one canonical spelling for each core operation.
- Define precedence, types, scope, conversions and block boundaries precisely.
- Keep natural-language comparisons consistent.
- Avoid ambiguous free-form English.
- Keep advanced features out of the beginner path, not out of the language forever.

### Values and types
- Provide strings, numbers, booleans and collections with clear rules.
- Prefer predictable type inference with optional explicit type declarations.
- Do not silently convert values in ways that hide bugs.
- Explain type errors using examples from the current expression.
- Specify null and missing values before exposing them to beginners.

### Program structure
- Make small programs short.
- Support reusable actions/functions with clear inputs and outputs.
- Make scope visible and predictable.
- Avoid hidden global state.
- Provide explicit modules and imports when modularity is introduced.

### Effects and safety
- Make file, network, process and device access explicit.
- Do not perform network requests, package installation, shell execution or destructive file operations merely by importing a module.
- Provide safe defaults and clear permission boundaries.
- Make resource and failure behaviour inspectable.

## 3. Development environment requirements

| Capability | Requirement |
|---|---|
| Editor | Syntax highlighting, block matching, completion and clear diagnostics |
| Run | One obvious command to run a program |
| REPL | Safe interactive exploration and expression evaluation |
| Debugger | Breakpoints, step execution, variable inspection and call stack |
| Testing | Simple built-in test authoring and clear failure output |
| Formatter | One official deterministic formatter |
| Documentation | Searchable reference, task examples and versioned API docs |
| Packages | Reproducible dependency lock and explicit versions |
| Project setup | Minimal setup and clear generated files |
| Diagnostics | Source location, concise explanation, likely fix and linked rule |
| Visual mode | Optional node/block editor sharing the same program semantics as text |
| AI support | Suggestions with source context, tests and reviewable diffs; never authoritative |

## 4. Beginner learning flow

1. Read a complete working example.
2. Run it without configuration.
3. Change one value and see what changes.
4. Predict the output before running.
5. Complete a partially written example.
6. Arrange blocks into a working program.
7. Write a small program independently.
8. Debug a deliberately broken program.
9. Explain the program's behaviour.

Hints should gradually reduce as the learner gains competence. Hints must not conceal the underlying language rules.

## 5. Proposed starter syntax (not frozen)

~~~primora
show "Hello, world!"

ask "What is your name?" and save as name
show "Hello, " + name

set score to 10

if score is at least 10
    show "You passed."
else
    show "Try again."
end

repeat 3 times
    show "Keep practising."
end
~~~

Before this becomes a stable specification, define:
- whether input is always text;
- how number conversion works;
- whether plus concatenates text and adds numbers;
- comparison rules for different types;
- block indentation rules;
- scope and lifetime of values;
- how errors recover;
- how functions accept arguments and return values.

## 6. First milestone non-goals

- No claim that PRIMORA is faster than Python, Rust, C or Java.
- No new cryptography based on prime IDs.
- No mandatory cloud service or paid account.
- No AI-generated code silently executed.
- No unbounded natural-language parser.
- No advanced concurrency, metaprogramming or memory controls in the first learning path.
- No prime-specific syntax until mathematical experiments show a real semantic benefit.

## 7. Acceptance gates

A feature is not done merely because it compiles. It must pass:
1. semantic tests;
2. invalid-input and error-message tests;
3. beginner comprehension review where relevant;
4. documentation and example review;
5. compatibility tests for existing programs;
6. performance and resource tests where relevant;
7. security review for effects and permissions.

## 8. Open decisions

- English-only initial keywords or localisable keyword aliases?
- Explicit end markers or indentation-sensitive blocks?
- How should text concatenation be distinguished from numeric addition?
- How should optional type annotations be introduced?
- Which functions and data structures belong in the core library?
- How should text and node-based programming map to the same intermediate representation?


## 9. Security and safety requirements

Security requirements are release gates, not optional future enhancements. The detailed threat model and verification plan are maintained in [the PRIMORA security model](../security/SECURITY_MODEL.md).

### Language and runtime
- The runtime MUST NOT evaluate PRIMORA expressions through Python `eval`, `exec`, shell evaluation or dynamic host-language compilation.
- The runtime MUST use a PRIMORA-defined parser and evaluator with an explicit grammar, typed values and deterministic semantics.
- The runtime MUST reject unsupported syntax and host-object access before execution.
- The runtime MUST enforce source, token, nesting, execution, time, memory, input, output and collection limits.
- Untrusted programs MUST execute in a separate low-privilege process or stronger OS sandbox. Language-level restrictions alone are not a sandbox.
- If the required isolation is unavailable, execution of untrusted code MUST be refused rather than downgraded silently.

### Effects and permissions
- Console input/output may be available in the beginner runner with bounded input/output.
- Filesystem, network, process, environment, device and destructive operations MUST require explicit, scoped capabilities.
- Imports MUST NOT trigger hidden external effects.
- No program may inherit ambient access to credentials or unrestricted host resources.
- AI-generated code MUST NOT execute, install dependencies or gain permissions without explicit user approval.



### Secrets and credentials
- The runtime MUST never expose host credentials or environment variables by default.
- Secrets MUST be accessed only through explicit, scoped capabilities and a dedicated secret-value representation.
- Secret values MUST be redacted from output, logs, exceptions, debugger views, traces, crash reports and telemetry.
- Secret-bearing values MUST retain sensitive classification through ordinary transformations where feasible.
- Real credentials MUST never be committed to source, examples, tests, manifests or lockfiles.
- The project MUST provide secret-scanning guidance and CI checks, plus documented rotation and revocation procedures.
- AI and editor integrations MUST NOT transmit secrets or secret-bearing files by default.
- Any future built-in vault MUST use established cryptographic libraries and externally protected keys; custom cryptography and prime-derived encryption keys are prohibited.

### Supply chain and maintenance
- Dependencies MUST be pinned and integrity-verified.
- Package install scripts MUST be disabled by default.
- Releases MUST record component provenance.
- CI MUST run semantic, adversarial, fuzz, resource-limit and dependency checks appropriate to the maturity of the runtime.
- A vulnerability reporting and response process MUST exist before production release.

### Security acceptance gates
A release MUST state its trust boundary and maturity. Passing tests does not prove security. No claim of safe untrusted-code execution is allowed until process isolation, capability enforcement, resource limits and adversarial verification have been implemented and reviewed.

## 10. Research integrity requirements

Research and theory claims follow [the PRIMORA research integrity protocol](../research/RESEARCH_INTEGRITY_PROTOCOL.md).

- Every hypothesis MUST be falsifiable and have explicit definitions, assumptions and a plausible null hypothesis.
- Mathematical proof MUST be distinguished from finite computational testing.
- Experiments MUST preserve source commit, configuration, dependencies, dataset provenance, seeds, metrics and raw results.
- Exploratory and confirmatory analysis MUST be labelled separately.
- Negative results, counterexamples and failed runs MUST be retained.
- Prime-based mechanisms MUST be compared with conventional baselines and subjected to ablation tests.
- AI output MUST be independently verified and MUST NOT be treated as proof or an authoritative citation.
- Claims MUST state limitations and MUST NOT exceed the evidence.
