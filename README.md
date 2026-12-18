# PRIMORA

Prime-number-inspired programming language research project by **LX Obsidian Labs**.

PRIMORA explores whether prime-number relationships can be used as a rigorous framework for representing information and organizing computation, while also prototyping a beginner-first programming language (`.pri`) that is portable across runtimes.

> **Status:** Research / early language prototype. Not a production language or deployed platform.

## Why it’s interesting

- **Language design:** beginner-friendly `.pri` spec, grammar/AST contracts, and conformance corpus.
- **Interpreter/runtime work:** Python package/CLI (`primora-lang` / `pri`) plus a browser playground.
- **Systems thinking:** runtime/compiler architecture, visual-editor contract, and web-document IR proposals.
- **Research discipline:** explicit separation of established math, hypotheses, observations, and rejected claims; no unvalidated performance/novelty claims.

## What’s implemented (checked in)

- Python prototype interpreter package + CLI (`pri`)
- Shared AST v1 / grammar docs and JSON schema
- Browser Studio (`web/`) that parses/runs a limited `.pri` subset locally
- Native website-source subset (AST v2) that lowers to Web Document IR v1 and builds static pages
- Tests for Python runtime, browser conformance, and math baseline experiments

## Quick start (Python prototype)

```bash
python -m pip install "git+https://github.com/lx-obsidian-labs/PRIMORA.git"
pri --version
```

Native website subset:

```bash
pri check site.pri
pri build-web site.pri --out dist
```

## Try the browser prototype

Open [`web/index.html`](web/index.html) locally (or serve the repo) to edit/run the limited `.pri` subset in-browser. No server-side code execution.

## Repository map

```text
src/primora/   Python package, CLI, interpreter/runtime
language/      Language spec, grammar/AST contracts, numeric semantics
web/           Browser Studio prototype
examples/      Example .pri programs and website-source example
docs/          Architecture, platform, web studio, contributing roadmap
tests/         Python + JS conformance tests
research/      Research integrity protocol and experiment notes
```

## Development

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
node --test tests/browser_conformance.test.mjs
```

## Safety / honesty notes

- Python runtime and browser playground are learning prototypes, **not hostile-code sandboxes**.
- Do not run untrusted programs or place secrets in source.
- Shared conformance tests do not prove complete semantic equivalence.
- Hosted distributed execution platform and full visual editor are planned, not deployed.

## Docs

- [Installation](INSTALLATION.md)
- [Language handbook](language/LANGUAGE_HANDBOOK.md)
- [Grammar & AST v1](language/PRIMORA_GRAMMAR_AND_AST_V1.md)
- [Runtime/compiler architecture](docs/RUNTIME_AND_COMPILER_ARCHITECTURE.md)
- [Security model](security/SECURITY_MODEL.md)
- [Contributing & roadmap](docs/CONTRIBUTING_AND_ROADMAP.md)

Maintainer: [Nathan Vilane / LX Obsidian Labs](https://github.com/lx-obsidian-labs)
