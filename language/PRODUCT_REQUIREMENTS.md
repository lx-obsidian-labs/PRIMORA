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
