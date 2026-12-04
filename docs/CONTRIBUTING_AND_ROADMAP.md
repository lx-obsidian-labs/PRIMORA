# PRIMORA Contribution Guide and Engineering Roadmap

**Status:** Project process, draft 0.1

## 1. Principles

- Correctness before feature count.
- Small, reviewable changes.
- Contracts before parallel implementations.
- Security boundaries before public untrusted execution.
- Reproducible experiments before performance claims.
- Beginner usability and expert maintainability both matter.
- No placeholders presented as working functionality.
- No undocumented semantic changes.

## 2. Change categories

Identify each contribution as one or more of: language syntax/semantics, parser/AST, runtime, Studio/editor, visual editor, platform/operations, security, mathematical research or documentation.

A change spanning categories must explain compatibility and migration.

## 3. Workflow for a language feature

1. Describe the user problem.
2. Write a design proposal.
3. Define exact syntax and grammar.
4. Define AST mapping.
5. Define types, evaluation order and errors.
6. Review security and resource implications.
7. Implement parser and evaluator changes.
8. Add positive, negative and boundary tests.
9. Add cross-runtime fixtures.
10. Update examples, reference and migration notes.
11. Run CI and record the tested commit.
12. Mark implemented only when gates pass.

A syntax change must not land in only one runtime.

## 4. Required tests

- positive examples;
- malformed source;
- unknown and missing names;
- invalid types;
- numeric boundaries;
- strings and escaping;
- nested blocks;
- precedence and associativity;
- source spans;
- resource exhaustion;
- cross-runtime AST equality;
- cross-runtime execution equality;
- visual round trips;
- security tests for new capabilities.

Assert error codes and structured fields when available, not brittle message fragments.

## 5. Repository hygiene

Keep docs in relevant directories. Pin dependencies and justify new dependencies. Never commit credentials, private data or unintended build artifacts. Use small licensed fixtures. Preserve experiment configurations and negative results. Use clear commit messages. Keep README claims aligned with implementation.

## 6. Roadmap

### Milestone 0 — Language contract
- [x] Select .pri extension.
- [x] Draft beginner syntax and executable subset.
- [x] Add shared execution conformance corpus.
- [x] Draft grammar and AST v1 schema.
- [ ] Resolve grammar edge cases and contradictions.
- [ ] Define numeric representation and formatting.
- [ ] Define string escapes and Unicode rules.
- [ ] Define diagnostic codes and source spans.
- [ ] Validate schema with positive/negative fixtures.

### Milestone 1 — Canonical AST implementation
- [ ] Python lexer/parser emits AST v1.
- [ ] JavaScript lexer/parser emits AST v1.
- [ ] Compare canonical AST fixtures across runtimes.
- [ ] Python evaluator consumes AST.
- [ ] JavaScript evaluator consumes AST.
- [ ] Remove source-fragment reparsing.
- [ ] Expand semantic conformance.
- [ ] Fuzz parser and compare failure categories.

### Milestone 2 — Developer experience
- [ ] Canonical source formatter.
- [ ] Stable diagnostics with codes and spans.
- [ ] Syntax highlighting from grammar/keyword registry.
- [ ] Autocomplete and hover documentation.
- [ ] Test runner and debugger.
- [ ] Project manifest and deterministic project structure.
- [ ] Browser and mobile usability testing.

### Milestone 3 — Visual programming
- [ ] AST-to-graph projection.
- [ ] Graph-to-AST serializer.
- [ ] Typed sockets and connection validation.
- [ ] AST/source/graph round-trip tests.
- [ ] Undo/redo and editor metadata persistence.
- [ ] Accessibility and keyboard support.

### Milestone 4 — Local engine hardening
- [ ] Explicit runtime context and effect boundary.
- [ ] Enforced parse and execution budgets.
- [ ] Cancellation and structured results.
- [ ] Fuzzing and resource tests.
- [ ] Process isolation for untrusted source.
- [ ] Security review and residual-risk record.

### Milestone 5 — Compilation and project tooling
- [ ] Stable project format.
- [ ] Dependency manifest and lockfile.
- [ ] Static analysis and type-checking proposal.
- [ ] Incremental dependency graph.
- [ ] Reproducible artifacts.
- [ ] Differential testing for compiled backend.

### Milestone 6 — Hosted platform
- [ ] Durable job tickets and state machine.
- [ ] Authenticated status and cancellation API.
- [ ] Worker process and durable queue.
- [ ] Capacity-aware load balancing.
- [ ] Artifact storage and retention.
- [ ] Project/ticket indexes.
- [ ] Correctness-first AST/build cache.
- [ ] Multi-tenant security review and observability.

### Milestone 7 — Advanced language design
Only after proposals and evidence: functions, collections, modules, packages, explicit types, async/concurrency, capabilities and safe I/O, bytecode/native compilation.

### Parallel research track — PRIMORA Theory
- [ ] Formalise definitions and hypotheses.
- [ ] Compare with graph, scheduling and data-structure baselines.
- [ ] Build reproducible experiments and ablations.
- [ ] Preserve negative results and counterexamples.
- [ ] Seek independent mathematical and engineering review.
- [ ] Integrate theory-derived features only after measurable benefit.

## 7. Definition of done

A feature is done only when behaviour is specified, implementation is complete, normal/invalid/boundary tests pass, cross-runtime parity is addressed, security/resource implications are reviewed, docs/examples are updated, CI passes on the exact commit and remaining limitations are recorded.

## 8. Known limitations

Python and JavaScript runtimes still parse source independently. The AST contract is specified but is not yet the shared execution representation. The conformance corpus is finite. Numeric portability and diagnostic/span parity need work. The browser playground is not a hostile-code sandbox. Visual editor, hosted jobs, load balancer, ticket store, indexing and distributed cache remain proposals, not verified deployed services.
