# PRIMORA language prototype

This folder contains the first beginner-first syntax proposal and a small reference interpreter.

## Run the example

From the repository root, with Python 3.10 or newer:

```bash
python -c "from language.interpreter import run; print(run(open('language/examples/hello.prm').read(), ['Alex']).output)"
```

The optional input list supplies answers to `ask` statements in order. The prototype currently prints its captured output as a list; a command-line interface and live terminal input will be designed separately.

## Supported in this prototype

- `show expression`
- `set name to expression`
- `ask "question" and save as name`
- `if condition ... else ... end`
- `repeat count times ... end`
- nested conditional and repeat blocks
- basic arithmetic, comparisons and text concatenation

## Limitations

This is an experimental interpreter, not a production runtime. It does not yet implement functions, imports, files, networking, packages, a debugger, a formatter, static type checking or a stable language specification. The syntax and semantics can change as tests and beginner feedback arrive.
