PRIMORA Web Studio

First browser playground prototype. Open index.html in a modern browser or deploy this directory as a static site. No build step or server-side execution is required.

Features: edit PRIMORA source, run the supported subset locally, syntax highlighting, starter examples, open/save .pri files, readable errors and basic execution limits.

Supported: show, ask, set, if/else/end, repeat/end, arithmetic, text concatenation, comparisons and Boolean operators.

The browser engine is separate from the Python reference interpreter; a shared conformance suite is required before treating them as equivalent. This is not a hostile-code sandbox. Never paste secrets into programs. Programs are not granted filesystem, shell, network or server APIs.

Next gates: shared conformance tests, formal grammar and AST, source-span diagnostics, adversarial resource-budget tests, node editor over the same AST, deployment and cross-browser testing.
