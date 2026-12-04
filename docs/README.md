# PRIMORA Engineering Documentation

PRIMORA is a beginner-first programming language and a related mathematical/computational research programme by LX Obsidian Labs.

> Maturity: research and early prototype. Python and JavaScript canonical AST v1 parsers and AST-driven evaluator prototypes exist. CI runs the shared language corpus through both AST runtimes and checks parser structure across a finite fixture set. The browser Studio parses .pri source into canonical AST v1 and executes that AST through the JavaScript AST runtime. The Python package exposes the canonical AST parser and Python AST runtime through the pri command. The legacy source engine remains in the repository for migration comparison. A finite parity suite does not prove full equivalence. Neither runtime is a hostile-code sandbox.

## Start here

1. [Project overview](../README.md)
2. [Install PRIMORA with pip](../INSTALLATION.md)
3. [Language handbook](../language/LANGUAGE_HANDBOOK.md)
4. [Formal grammar and AST v1](../language/PRIMORA_GRAMMAR_AND_AST_V1.md)
5. [AST JSON Schema](../language/ast-v1.schema.json)
6. [Current executable subset](../language/SHARED_GRAMMAR_AND_SEMANTICS.md)
7. [Portable numeric semantics v1](../language/NUMERIC_SEMANTICS_V1.md)
8. [Runtime and compiler architecture](RUNTIME_AND_COMPILER_ARCHITECTURE.md)
9. [Visual editor contract](VISUAL_EDITOR_CONTRACT.md)
10. [Platform architecture](PLATFORM_ARCHITECTURE.md)
11. [Web Studio architecture](WEB_STUDIO_ARCHITECTURE.md)
12. [Web Document IR v1](../language/WEB_DOCUMENT_IR_V1.md)
13. [Native website source grammar and AST v2](../language/PRIMORA_WEBSITE_SOURCE_V2.md)
14. [Shoe-store example](../examples/shoe-store/README.md)
15. [Web Studio implementation status](WEB_STUDIO_IMPLEMENTATION_STATUS.md)
16. [Security model](../security/SECURITY_MODEL.md)
17. [Research integrity](../research/RESEARCH_INTEGRITY_PROTOCOL.md)
18. [Contribution guide and roadmap](CONTRIBUTING_AND_ROADMAP.md)

## Authority and status

When documents disagree:
1. Source code and tests establish behaviour for the exact commit being examined.
2. The versioned language specification defines intended semantics.
3. The AST schema defines the serialised AST shape.
4. Architecture documents describe target design, not implementation proof.
5. Roadmaps and proposals are non-normative until accepted and implemented.

Labels used throughout:
- **Implemented:** present in source and verified by identified tests or operational checks.
- **Specified:** formally described, not necessarily implemented.
- **Prototype:** partially implemented and not production-ready.
- **Proposed:** design awaiting implementation or validation.
- **Deferred:** intentionally excluded from the current version.

## Repository map

| Directory | Responsibility |
|---|---|
| language/ | Language specification, interpreter and AST contract |
| primora/ | Python package and command-line interface |
| web/ | Browser Studio and JavaScript engine |
| tests/ | Unit tests and shared conformance corpus |
| security/ | Threat model and security requirements |
| research/ | Mathematical and computational research |
| experiments/ | Reproducible research experiments |
| docs/ | Architecture and contributor documentation |

## Change discipline

A language change updates grammar, AST schema, both runtimes, shared tests, examples, diagnostics and documentation together. A visual-only interpretation is not allowed. Keep mathematical hypotheses separate from language semantics until independently validated.
