# PRIMORA beginner-first language specification

**Status:** Draft 0.1 — syntax proposal, not a frozen language standard  
**Project:** LX Obsidian Labs / PRIMORA

## 1. Design goal

PRIMORA should let a person who has never programmed express useful instructions quickly. A program should read like a short, carefully written set of instructions.

The goal is not to imitate conversational English without rules. The goal is a small, consistent language with predictable meanings and helpful error messages.

## 2. Non-negotiable design principles

1. **Small vocabulary:** begin with a handful of everyday verbs.
2. **One obvious way:** avoid multiple spellings for the same operation in the first release.
3. **Readable structure:** indentation is encouraged; explicit block endings keep parsing simple.
4. **Progressive learning:** a beginner can use display, input, values, decisions and repetition before learning advanced concepts.
5. **Useful errors:** errors should explain what is wrong and show a correction.
6. **Safe defaults:** no hidden network access, file deletion, shell execution or background activity.
7. **No ceremony:** no mandatory imports, classes, semicolons, type declarations or project boilerplate for the first lesson.
8. **Deterministic core:** the same program and inputs should produce the same result.
9. **Accessibility:** syntax highlighting, readable diagnostics and keyboard-friendly tooling are part of the language experience.
10. **Evidence-led design:** syntax decisions must be tested with actual novice users.

## 3. First syntax proposal

### Display

```primora
show "Hello, world!"
```

### Ask for input

```primora
ask "What is your name?" and save as name
show "Hello, " + name
```

### Store a value

```primora
set score to 10
show score
```

### Make a decision

```primora
set age to 20

if age is at least 18
    show "You are an adult."
else
    show "You are under 18."
end
```

### Repeat

```primora
repeat 3 times
    show "I am learning."
end
```

### Reusable action

```primora
make greet
    show "Welcome to PRIMORA!"
end

greet
```

The reusable-action example is illustrative. Function parameters, return values, scope and recursion are deliberately not specified in Draft 0.1.

## 4. Initial core vocabulary

| Word | Meaning |
|---|---|
| `show` | Display a value |
| `ask` | Request input and optionally store it |
| `set` | Assign a value to a name |
| `if` | Start a conditional block |
| `else` | Select the alternative branch |
| `end` | Close a block |
| `repeat` | Repeat a block a fixed number of times |
| `make` | Define a reusable action (provisional) |

## 5. Values and expressions

Draft 0.1 should begin with:
- text strings in double quotes;
- whole numbers;
- decimal numbers;
- true and false;
- named values;
- basic arithmetic;
- comparisons;
- parentheses.

The exact conversion rules for input, number/string addition, truthiness and operator precedence must be specified before implementation. Prefer explicit conversion over surprising automatic conversion.

## 6. Decisions and comparisons

The first release should support:
- `is` / equality;
- `is not`;
- `is greater than`;
- `is at least`;
- `is less than`;
- `is at most`.

Symbolic aliases such as `==`, `>=` and `<` may be considered later. Do not add synonyms until usability testing shows they help rather than confuse.

## 7. Deliberately excluded from the first beginner release

- classes and inheritance;
- pointers and manual memory management;
- macros and metaprogramming;
- concurrency and asynchronous execution;
- implicit network access;
- package management;
- advanced type systems;
- prime-specific syntax that has not earned its place through research.

These capabilities may be added later without making the first lesson harder.

## 8. Error-message standard

Errors should identify:
1. the line and position;
2. what the interpreter expected;
3. what it found;
4. a minimal corrected example.

Example:

```text
Line 3: I expected a value after 'show'.
You wrote: show
Try:       show "Hello"
```

## 9. First learning milestone

A new learner should be able to write a program that:
1. displays a greeting;
2. asks for a name;
3. stores the answer;
4. makes one decision;
5. repeats a message.

We will measure time-to-first-success, completion rate, syntax errors, help requests and the learner's ability to explain the program.

## 10. Open decisions

- Should block endings use `end`, or should indentation alone close blocks?
- Should input always be text, with explicit number conversion?
- Should variables be created by `set` only?
- Should `make` define a function, a command, or both?
- Which natural-language comparison phrases are clearest for learners?
- What should the first non-English/localisation strategy be?

No decision above is final until tested.
