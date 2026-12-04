# PRIMORA 20-point approach test report

**Date:** 2026-12-04  
**Target:** `main` prototype, `language/interpreter.py`  
**Test suite:** `tests/test_twenty_point_approach.py` plus existing `tests/test_interpreter.py`  
**Status:** Local regression verification; not a release or security certification.

## Updated result

| Measure | Result |
|---|---:|
| Focused acceptance tests | 20 / 20 passed |
| Existing interpreter regression tests | 10 / 10 passed |
| Total tests executed locally | 30 |
| Passed | 30 |
| Failed | 0 |
| Errors | 0 |
| Focused acceptance pass rate | **100%** |
| Combined local pass rate | **100%** |

Calculations: (20/20 \times 100 = 100\%\); (30/30 \times 100 = 100\%\).

This is a test-suite pass rate only. It is not an overall quality, security, performance, or production-readiness score.

## Fixes applied

### 1. Preserve quoted strings during expression translation

The expression translator now scans for quoted string regions and applies PRIMORA comparison-word rewriting only to code outside those regions. Escaped quote characters are handled while scanning.

Consequently, string content such as `"is at least true false"` remains unchanged. The regression test explicitly checks that comparison phrases and Boolean words inside a string are preserved.

### 2. Recognise Boolean literals

Bare `true` and `false` are now translated to Boolean constants outside quoted strings. They evaluate as actual Boolean values rather than being treated as undefined variable names. The focused suite checks both values.

## Test outcomes

All 20 focused tests pass:

1. Display text
2. Assignment and addition
3. Parentheses
4. Natural-language comparison
5. Preserve comparison and Boolean words inside strings
6. Input and saved value
7. True conditional branch
8. Else branch
9. Nested blocks
10. Fixed repetition
11. Zero repetitions
12. `true` Boolean literal
13. `false` Boolean literal
14. Undefined-variable diagnostic
15. Reject import/function-call syntax
16. Reject attribute access
17. Reject subscript access
18. Division-by-zero diagnostic
19. Malformed assignment
20. Missing conditional `end`

The existing 10 interpreter regression tests also pass, covering the established greeting, assignment, input, conditional, repeat, nested block, undefined-name, restricted-expression and repeat-limit behaviour.

## Security interpretation and remaining limitation

The negative tests show that the specific import, attribute and subscript expressions tested are rejected. They do **not** prove that the interpreter is a secure sandbox.

The interpreter still uses Python AST compilation and `eval()`. This remains an unacceptable security boundary for untrusted programs. These 30 tests do not establish protection against all host escapes, filesystem or network access, resource exhaustion, dependency attacks, or secret leakage.

**Execution recommendation remains unchanged:** trusted local examples only. Do not run untrusted PRIMORA source with this prototype.

## Verification method and limitations

The 30 tests were run locally against a working copy reconstructed from the fetched repository source and the committed test files. All 30 passed with zero failures and zero errors.

GitHub Actions did not provide a workflow run or status for the commits when checked. Therefore, this report claims local verification only, not a successful GitHub CI run or independent security audit.

## Next engineering priorities

1. Replace Python AST/eval with a PRIMORA-owned lexer, parser and evaluator.
2. Add explicit type and conversion rules for numbers, text and Booleans.
3. Add resource, memory, recursion and output limits at the runtime boundary.
4. Expand adversarial tests and fuzz the parser.
5. Run the full suite in GitHub Actions and preserve the CI result.

**Conclusion:** The original three failures are fixed. The focused acceptance suite now passes **20/20 (100%)**, and the combined local regression run passes **30/30 (100%)**. This is a meaningful improvement in language behaviour, not a claim that PRIMORA is secure for untrusted execution.
