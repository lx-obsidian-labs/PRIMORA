# PRIMORA 20-point approach test report

**Date:** 2026-12-04  
**Target:** Current `main` prototype, `language/interpreter.py`  
**Test suite:** `tests/test_twenty_point_approach.py`  
**Status:** Initial local verification; not a release certification.

## Result

| Measure | Result |
|---|---:|
| Tests executed | 20 |
| Passed | 17 |
| Failed assertions | 1 |
| Errors | 2 |
| Total unsuccessful | 3 |
| Pass rate | **85%** |

Calculation: (17 / 20 	imes 100 = 85\%\).

The 85% is the pass rate for this deliberately small acceptance suite only. It is not an overall quality, security, performance, or readiness score.

## Test outcomes

| # | Area | Result | Finding |
|---:|---|---|---|
| 1 | Display text | PASS | Basic output works |
| 2 | Assignment and addition | PASS | Variables and integer addition work |
| 3 | Parentheses | PASS | Grouped arithmetic works |
| 4 | Natural-language comparison | PASS | `is at least` works in a condition |
| 5 | Preserve comparison words inside strings | FAIL | The expression preprocessor rewrites text inside quoted strings; `"is at least"` becomes `">="` |
| 6 | Input and saved value | PASS | Supplied input is stored and reused |
| 7 | True conditional branch | PASS | Numeric comparison selects the expected branch |
| 8 | Else branch | PASS | Alternative branch executes |
| 9 | Nested blocks | PASS | Nested repeat/if works in this example |
| 10 | Fixed repetition | PASS | Repeats the requested number of times |
| 11 | Zero repetitions | PASS | Body executes zero times |
| 12 | `true` boolean literal | ERROR | `true` is treated as an undefined variable |
| 13 | `false` boolean literal | ERROR | `false` is treated as an undefined variable |
| 14 | Undefined variable diagnostic | PASS | Helpful undefined-name message appears |
| 15 | Reject import/function-call syntax | PASS | This attempted expression is rejected |
| 16 | Reject attribute access | PASS | This attempted expression is rejected |
| 17 | Reject subscript access | PASS | This attempted expression is rejected |
| 18 | Division by zero | PASS | Converted to a PRIMORA runtime error |
| 19 | Malformed assignment | PASS | Invalid assignment is rejected |
| 20 | Missing conditional `end` | PASS | Unclosed conditional is rejected |

## Defects exposed

### P1 — Expression rewriting corrupts string literals

The current implementation applies regular-expression substitutions to the entire expression before parsing. It does not distinguish quoted text from operators. This changes valid user data and can make otherwise valid strings unusable.

**Required correction:** Replace whole-string substitutions with token-aware lexical analysis. Comparison phrases must be recognised only outside string literals.

### P1 — Boolean literals are specified but not implemented

The beginner language specification lists `true` and `false` as initial values, but the interpreter currently treats them as variable names.

**Required correction:** Add explicit boolean tokens/values in the PRIMORA lexer and evaluator. Do not special-case them by injecting host-language names into an unrestricted expression evaluator.

## Security interpretation

The three negative tests show that these specific import, attribute and subscript expressions are rejected by the current allowlist. They do **not** demonstrate that the interpreter is a secure sandbox.

The prototype still uses Python AST compilation and `eval()`. As stated in `security/SECURITY_MODEL.md`, this is not an acceptable boundary for untrusted programs. These tests do not assess process isolation, filesystem/network access, resource exhaustion, dependency attacks, secret leakage, or other host escape paths.

**Current execution recommendation:** Trusted local examples only. Do not run untrusted PRIMORA source with this prototype.

## Method and limitations

The 20 tests were run locally against a working copy reconstructed from the fetched current `language/interpreter.py` source and the committed test cases. The run produced 17 passes, one failed assertion and two errors.

The GitHub Actions run was not available for this commit at the time of reporting; no CI pass is claimed. The local result is a focused regression signal, not an independent security audit or a full conformance suite.

## Next engineering order

1. Implement token-aware lexing so operator phrases cannot mutate string contents.
2. Implement true/false as native PRIMORA boolean literals.
3. Replace Python AST/eval execution with a PRIMORA-owned parser and evaluator.
4. Expand tests for numeric types, precedence, malformed syntax, resource limits and adversarial inputs.
5. Run the complete suite in GitHub Actions and preserve the result.

**Conclusion:** The current prototype passes 17 of these 20 checks (**85%**). The three failures are concrete and fixable, but the security architecture remains a prototype and must not be described as safe for untrusted code.
