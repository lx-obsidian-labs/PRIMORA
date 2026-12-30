# PRIMORA

**Documentation:** [Documentation index](docs/DOCS_INDEX.md)

PRIMORA is an LX Obsidian Labs research initiative exploring whether prime-number relationships can provide a rigorous framework for representing information, organising computational operations, coordinating execution and generating spatial structures.

PRIMORA is also being developed as a beginner-first programming language. Its native source extension is .pri. The language is intended to be formally specified, portable across runtimes and accessible through both text and visual authoring.

## Install the Python prototype

PRIMORA has an experimental pip-installable package and a command-line tool. See the [installation guide](INSTALLATION.md). Install directly from GitHub with:

~~~bash
python -m pip install "git+https://github.com/lx-obsidian-labs/PRIMORA.git"
pri --version
~~~

The package distribution is named primora-lang and the terminal command is pri. A release has not yet been published to PyPI.

The CLI also supports an initial native declarative website subset using Website AST v2, including reusable parameterized components for shared headers and footers. Check a site with `pri check site.pri` and build static pages with `pri build-web site.pri --out dist`. See the [native website grammar](language/PRIMORA_WEBSITE_SOURCE_V2.md) and [shoe-store example](examples/shoe-store/README.md).

## Try the browser prototype

Open [web/index.html](web/index.html) or read [web/README.md](web/README.md). The current playground edits and runs a limited language subset locally in the browser, supports starter examples and opens/saves .pri files. It has no server-side code execution.

## Current status

PRIMORA remains in the research and early language-prototype phase. The repository contains a beginner language specification, a shared execution conformance corpus, a formal grammar/AST contract, a Python package and a browser Studio.

Important implementation distinction:
- The Python CLI and browser Studio both parse .pri source into canonical AST v1 and execute through their respective AST runtimes.
- Both runtimes are tested against a shared finite execution corpus; this does not prove complete semantic equivalence.
- The Python package is an experimental interpreter distribution, not a standalone native compiler.
- Native website source is an early AST v2 declarative subset that lowers to Web Document IR v1. Its reusable components are static templates with required string properties; it is not yet a complete website language or visual editor.
- The browser playground and Python runtime are not hostile-code sandboxes.
- The visual node editor and hosted distributed execution platform are planned architecture, not deployed services.
- No mathematical novelty or performance advantage is claimed without independent validation.

Research separates established mathematics, hypotheses, engineering proposals, observations, rejected claims and formally verified results. Prime-based mechanisms must be compared with conventional baselines before they are adopted.

## Documentation

Start with the [engineering documentation index](docs/README.md).

Core documents:
- [Installation guide](INSTALLATION.md)
- [Language handbook](language/LANGUAGE_HANDBOOK.md)
- [Beginner language specification](language/BEGINNER_LANGUAGE_SPEC.md)
- [Formal grammar and AST v1](language/PRIMORA_GRAMMAR_AND_AST_V1.md)
- [AST JSON Schema](language/ast-v1.schema.json)
- [Current shared grammar and semantics](language/SHARED_GRAMMAR_AND_SEMANTICS.md)
- [Portable numeric semantics v1](language/NUMERIC_SEMANTICS_V1.md)
- [Runtime and compiler architecture](docs/RUNTIME_AND_COMPILER_ARCHITECTURE.md)
- [Visual editor contract](docs/VISUAL_EDITOR_CONTRACT.md)
- [Platform architecture: jobs, tickets, load balancing, indexing and caching](docs/PLATFORM_ARCHITECTURE.md)
- [Web Studio architecture and delivery plan](docs/WEB_STUDIO_ARCHITECTURE.md)
- [Web Document IR v1 proposal](language/WEB_DOCUMENT_IR_V1.md)
- [Native website source grammar and AST v2](language/PRIMORA_WEBSITE_SOURCE_V2.md)
- [Native SOLE DISTRICT shoe-store example](examples/shoe-store/sole-district.pri)
- [Shoe-store build walkthrough](examples/shoe-store/README.md)
- [Contribution guide and roadmap](docs/CONTRIBUTING_AND_ROADMAP.md)
- [Security model](security/SECURITY_MODEL.md)
- [Research integrity protocol](research/RESEARCH_INTEGRITY_PROTOCOL.md)

## Development

Install the project and run Python tests from the repository root:

~~~bash
python -m pip install -e .
python -m unittest discover -s tests -v
~~~

Run browser-engine conformance tests with Node.js:

~~~bash
node --test tests/browser_conformance.test.mjs
~~~

The CI workflow tests the package installation, Python suite, JavaScript syntax, shared browser conformance and mathematical baseline experiment.

## Safety notice

The browser playground and Python runtime are learning prototypes, not hostile-code sandboxes. Do not run untrusted programs or place secrets in source code. Language-level parsing restrictions and finite test results are not substitutes for process isolation, capability enforcement and independent security review.

## License

Licensed under the [MIT License](LICENSE).
