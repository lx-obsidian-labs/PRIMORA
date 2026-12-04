PRIMORA beginner-first language specification

Status: Draft 0.2. Native source extension selected: .pri. Syntax remains provisional.

1. Design goal
PRIMORA lets a first-time programmer express useful instructions in clear, carefully written steps. It remains a strict language with predictable grammar, not free-form English.

2. Source files
- Native extension: .pri
- Encoding: UTF-8
- Line endings: LF or CRLF
- Comments: a line whose first non-whitespace character is #
- No mandatory imports, semicolons, classes or type declarations for beginner programs.

3. First syntax

show "Hello, world!"
ask "What is your name?" and save as name
show "Hello, " + name
set score to 10
if score is at least 10
    show "Ready."
else
    show "Keep practising."
end
repeat 3 times
    show "I am learning PRIMORA."
end

4. Core vocabulary
show displays a value; ask requests text input and stores it; set assigns a value; if begins a condition; else selects the alternative; end closes a block; repeat repeats a block a fixed number of times. make is reserved as a future design idea and is not implemented.

5. Values and expressions
The first subset supports text, whole numbers, decimal numbers, true/false, named values, arithmetic, comparisons, Boolean operators and parentheses. Input is text. Text concatenation uses + only for two strings; numeric addition uses + only for two numbers. Comparisons require compatible values.

6. Blocks
Blocks close with end. Indentation is recommended but boundaries are keyword-based. An if may have one else. Blocks may be nested.

7. Runtime boundaries
The browser playground is local-only and exposes no explicit filesystem, network, shell or server API to programs. This is not a security sandbox. Production execution requires process isolation, resource accounting, conformance tests and independent security review.

8. Open decisions
Function definitions and scope; collections; diagnostics and source spans; modules and packages; type system; visual node representation and round-trip editing; and whether mathematical research demonstrates useful engineering value. No prime-specific syntax or advantage is assumed.
