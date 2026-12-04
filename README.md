# PRIMORA

**PRIMORA** is an LX Obsidian Labs research initiative exploring whether prime-number relationships can provide a rigorous framework for representing information, organising computational operations, coordinating execution and generating spatial structures.

PRIMORA is also being developed as a beginner-first programming language: its first syntax aims to read like clear instructions rather than conventional programming boilerplate.

## Current status

PRIMORA is in the research and early language-prototype phase. No compiler architecture, final language semantics or performance claims are frozen.

The research explicitly separates:
- established mathematics;
- PRIMORA hypotheses;
- engineering proposals;
- experimental observations;
- rejected or unresolved claims.

## Beginner language

See:
- [Beginner language specification](language/BEGINNER_LANGUAGE_SPEC.md)
- [Language prototype quickstart](language/README.md)
- [First example program](language/examples/hello.prm)
- [Beginner usability test protocol](language/LEARNING_AND_USABILITY_TESTS.md)
- [Experimental reference interpreter](language/interpreter.py)
- [Security model, secrets management and runtime safety requirements](security/SECURITY_MODEL.md)
- [Research integrity and safe experimentation protocol](research/RESEARCH_INTEGRITY_PROTOCOL.md)

The first prototype supports display, input, variables, arithmetic, conditions, repetition and nested blocks. It is not a production runtime. **Important:** the current interpreter still uses Python AST compilation/evaluation for expressions and is not safe for untrusted programs. Run only trusted local examples until the PRIMORA-owned evaluator and process isolation gates in the security model are implemented.

## Mathematical validation

See:
- [Research validation plan](research/VALIDATION_PLAN.md)
- [1093 and 3511 investigation](research/1093-3511-wieferich-investigation.md)
- [Joint modular structure and CRT result](research/joint-modular-structure-1093-3511.md)
- [Baseline test harness](experiments/baseline_validation.py)
- [Baseline test report](results/baseline-2026-12-04.md)

Run the baseline experiment:

```bash
python experiments/baseline_validation.py
```

Run the language and mathematical unit tests:

```bash
python -m unittest discover -s tests -v
```

GitHub Actions runs both commands on pushes and pull requests targeting `main`.

A passing test validates only the narrow property it measures. It does not prove the proposed unified theory or show that PRIMORA is easier to learn without human usability evidence.

## Research principles

1. Define before implementing.
2. Compare against conventional baselines.
3. Make hypotheses falsifiable.
4. Preserve negative results.
5. Do not claim novelty or advantage without evidence.
6. Keep mathematical facts distinct from proposed PRIMORA mechanisms.
7. Treat source code, packages, datasets and AI output as untrusted until verified.
9. Never commit real credentials; secrets require explicit access, redaction, rotation and revocation.
8. Never claim secure execution without threat-modelled controls and independent verification.

**Organisation:** LX Obsidian Labs
