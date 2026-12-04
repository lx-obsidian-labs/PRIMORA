PRIMORA

PRIMORA is an LX Obsidian Labs research initiative exploring whether prime-number relationships can provide a rigorous framework for representing information, organising computational operations, coordinating execution and generating spatial structures.

PRIMORA is also being developed as a beginner-first programming language. Its native source extension is .pri.

TRY IT IN YOUR BROWSER
Open web/index.html or read web/README.md. The first playground edits and runs a limited language subset locally in the browser, supports starter examples and opens/saves .pri files. It has no server-side code execution.

CURRENT STATUS
PRIMORA is in the research and early language-prototype phase. No compiler architecture, final language semantics or performance claims are frozen. Research separates established mathematics, hypotheses, engineering proposals, observations, rejected claims and formally verified results.

LANGUAGE AND RESEARCH
- language/BEGINNER_LANGUAGE_SPEC.md
- language/interpreter.py
- language/NATIVE_EXPRESSION_ENGINE.md
- language/LEARNING_AND_USABILITY_TESTS.md
- security/SECURITY_MODEL.md
- research/RESEARCH_INTEGRITY_PROTOCOL.md
- research/VALIDATION_PLAN.md

Run Python tests from repository root: python -m unittest discover -s tests -v

The browser runtime is a separate implementation and is not yet covered by a shared conformance suite. Do not assume the engines are identical. The web playground is a learning prototype, not a hostile-code sandbox. Do not run untrusted programs or place secrets in source code.
