# PRIMORA v0.1 numeric semantics

Status: adopted for the canonical AST runtime prototype. This document defines the portable numeric subset used by the Python and JavaScript AST evaluators.

## Numeric representation

- Runtime numeric values use IEEE-754 binary64 (the JavaScript Number model).
- Integer literals and integer-valued intermediate results must be safe integers: from -9,007,199,254,740,991 through 9,007,199,254,740,991 inclusive.
- An integer outside that range is rejected rather than silently rounded or represented with Python-only arbitrary precision.
- Finite fractional binary64 values are supported. Their arithmetic follows binary64 rounding; decimal fractions are not exact decimal arithmetic.
- NaN, positive/negative infinity and non-finite operation results are rejected.
- Negative zero is permitted as an intermediate binary64 value but displays as 0.
- No implicit decimal, integer or string coercion is performed.

## Operators

| Operator | Definition |
|---|---|
| + | Add two numbers, or concatenate two strings |
| - | Binary numeric subtraction; unary numeric negation |
| * | Binary64 multiplication |
| / | Binary64 division; division by zero is an error |
| // | Floor division: floor(a / b); division by zero is an error |
| % | Remainder with the sign of the dividend, equivalent to JavaScript %; zero divisor is an error |

Floor division and remainder are deliberately different operations. For example, -5 // 3 is -2, while -5 % 3 is -2. 5 % -3 is 2.

## Display

Numbers use the shortest round-trippable binary64 decimal representation with ECMAScript-compatible formatting: fixed notation for absolute values from 1e-6 inclusive to 1e21 exclusive; exponent notation outside that interval; no unnecessary trailing fractional zeroes; lowercase e, no leading exponent zeroes and explicit + for positive exponents. Both positive and negative zero display as 0. Booleans display as lowercase true and false.

## Repetition

A repeat count must be an integer-valued numeric value from zero through the configured repeat limit. A value such as 2.0 is accepted; 2.5, negative values and values over the limit are rejected.

## Portability caveat

This is binary floating-point arithmetic, not arbitrary-precision integer arithmetic, decimal fixed-point arithmetic or a financial calculation model. Applications needing exact money or arbitrary precision require a future explicit decimal/integer type design. These rules are part of the v0.1 AST runtime target and must be tested in both runtimes whenever changed.
