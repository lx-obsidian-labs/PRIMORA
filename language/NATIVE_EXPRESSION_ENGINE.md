# Native PRIMORA expression engine

**Status:** Experimental implementation milestone

The reference interpreter now tokenises and evaluates PRIMORA expressions using PRIMORA-owned code. Expression parsing no longer uses Python's `ast.parse`, `compile`, or `eval`.

## Implemented in this milestone

- Tokenisation of numbers, strings, names, Boolean literals, operators and natural-language comparisons.
- Precedence-aware parsing for arithmetic, comparisons, Boolean operators and parentheses.
- Explicit variable lookup and readable errors.
- Rejection of unsupported syntax such as function calls and attribute access.
- Existing statement syntax remains: `show`, `set`, `ask`, `if`, `else`, `repeat`, `end`.

## Validation

The focused test module is `tests/test_native_expression_parser.py`. It covers precedence, parentheses, decimals, comparisons, Boolean operators, quoted text, invalid names, unsupported calls, attribute access, division by zero and trailing tokens.

## Important limitations

This is not a complete native lexer/parser for the whole language: statement parsing is still line-oriented and implemented in the Python host. It is also not a security sandbox. Resource limits, strict value typing, bounded output/input, process isolation and a full hostile-input test programme remain necessary before running untrusted programs.

The PRIMORA prime-number theory is not used to claim security or performance benefits in this implementation.
