# PRIMORA Engineering Documentation

PRIMORA is a beginner-first programming language and a related mathematical/computational research programme by LX Obsidian Labs.

> Maturity: research and early prototype. Python and JavaScript canonical AST v1 parsers and AST-driven evaluator prototypes with strict structural validation now exist. CI runs the shared language corpus through both AST runtimes and checks parser structure across a finite fixture set. The browser Studio now parses `.pri` source into canonical AST v1 and executes that AST through the JavaScript AST runtime. The legacy source engine remains in the repository for migration comparison, not as the Studio's active Run path. A finite parity suite does not prove full equivalence. The browser playground is not a hostile-code sandbox.

## Start here

1. [Project overview](../README.md)
2. [Language handbook](../language/LANGUAGE_HANDBOOK.md)
3. [Formal grammar and AST v1](../language/PRIMORA_GRAMMAR_AND_AST_V1.md)
4. [AST JSON Schema](../language/ast-v1.schema.json)
5. [Current executable subset](../language/SHARED_GRAMMAR_AND_SEMANTICS.md)
6. [Portable numeric semantics v1](../language/NUMERIC_SEMANTICS_V1.md)
6. [Runtime and compiler architecture](RUNTIME_AND_COMPILER_ARCHITECTURE.md)
7. [Visual editor contract](VISUAL_EDITOR_CONTRACT.md)
8. [Platform architecture](PLATFORM_ARCHITECTURE.md)
9. [Security model](../security/SECURITY_MODEL.md)
10. [Research integrity](../research/RESEARCH_INTEGRITY_PROTOCOL.md)
11. [Contribution guide and roadmap](CONTRIBUTING_AND_ROADMAP.md)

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
| web/ | Browser Studio and JavaScript engine |
| tests/ | Unit tests and shared conformance corpus |
| security/ | Threat model and security requirements |
| research/ | Mathematical and computational research |
| experiments/ | Reproducible research experiments |
| docs/ | Architecture and contributor documentation |

## Change discipline

A language change updates grammar, AST schema, both runtimes, shared tests, examples, diagnostics and documentation together. A visual-only interpretation is not allowed. Keep mathematical hypotheses separate from language semantics until independently validated.
