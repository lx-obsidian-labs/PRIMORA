PRIMORA language prototype

This folder contains the beginner-first syntax proposal and reference runtimes.

Browser Studio: open web/index.html or read web/README.md. It runs a limited subset locally and supports opening and saving .pri files.

Python reference interpreter, from repository root with Python 3.10+: python -c "from language.interpreter import run; print(run(open('language/examples/hello.pri').read(), ['Alex']).output)"

Supported prototype: show, set, ask, if/else/end, repeat/end, nested blocks, arithmetic, comparisons and text concatenation.

This is experimental, not production. Python and browser engines are separate implementations and are not yet guaranteed semantically identical. Do not run untrusted programs.
