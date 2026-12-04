# PRIMORA security model and runtime safety requirements

**Status:** Draft 0.1 — design baseline, not a security certification  
**Scope:** Language semantics, interpreter/compiler, runtime, packages, editor integrations and research tooling.

## 1. Security position

PRIMORA must be safe by default without making beginner programs difficult to write. A program must not gain access to files, networks, processes, devices, credentials or package installation merely because it is parsed, imported, previewed or run.

Security is a property of the complete execution system, not of friendly syntax, a keyword blacklist, an AST allowlist, or the PRIMORA mathematical theory. Prime identities, prime composition and temperature are not security controls and must not be presented as such without evidence.

**Current prototype warning:** `language/interpreter.py` currently uses Python `eval()` on a compiled AST after an AST-node allowlist. Removing `__builtins__` is not a sufficient isolation boundary. This implementation is experimental and must not execute untrusted programs or be advertised as secure. Replace it with a PRIMORA-owned parser and evaluator before any untrusted-code release.

## 2. Assets to protect

- User files, source code, project metadata and local configuration.
- Credentials, API keys, tokens, environment variables and SSH material.
- Operating-system integrity, processes, network access and device resources.
- Other projects and users sharing a machine or execution service.
- Package provenance, lockfiles, compiler binaries and release artifacts.
- Research datasets, experiment outputs, source records and published claims.

## 3. Threat actors and trust boundaries

Assume an attacker can submit a malicious PRIMORA source file, dependency, project archive, editor extension, generated code suggestion, input value or remote execution request. Also assume accidental infinite loops, huge expressions, malformed nesting and corrupted package metadata.

Trust boundaries:
1. Source text to lexer/parser.
2. Parsed program to semantic analysis and intermediate representation.
3. IR to runtime.
4. Runtime to host operating system and external capabilities.
5. Package registry to local dependency cache.
6. AI assistant or editor extension to project files and execution.
7. Research input data to analysis scripts and published results.

Treat source files, packages, generated suggestions and external research data as untrusted until validated.

## 4. Required language/runtime design

### SEC-LANG: Parsing and evaluation
- Do not use Python `eval`, `exec`, dynamic compilation of source expressions, shell evaluation, or host-language expression substitution for PRIMORA execution.
- Implement a small lexer, parser and explicit evaluator with a documented grammar and operator precedence.
- Evaluate only PRIMORA-defined values and operations. No implicit attribute access, reflection, arbitrary function calls, imports or host-object traversal.
- Use explicit, typed runtime values. Define overflow, division, conversion, comparison and string-formatting behaviour.
- Reject malformed and unknown syntax before execution with source spans and stable diagnostic codes.
- Keep parser and evaluator deterministic for the same program, inputs and declared capabilities.

### SEC-RESOURCE: Resource limits
Every execution must have configurable, enforced limits:
- Maximum source bytes and line length.
- Maximum token count, parse depth and AST/IR node count.
- Maximum call depth and loop/iteration count.
- Maximum execution fuel or instruction budget.
- Maximum wall-clock time and memory.
- Maximum output bytes and input bytes.
- Maximum collection size and string length.

Limits must be checked during parsing and execution, not only after completion. Limit exhaustion must stop the program with a structured error and must not crash the host process.

### SEC-CAP: Capability-based effects
- Default capability set is empty except for bounded console input/output in the beginner runner.
- File, network, process, environment, device, clipboard and package operations require explicit capabilities.
- A project manifest declares requested capabilities; the runner displays and obtains approval before granting them.
- Capabilities are narrow, scoped and revocable. A file capability should specify permitted paths and operations; network capability should specify permitted destinations and operations.
- Importing a module must not perform external effects.
- No ambient access to host environment variables, home directories, credentials, process table or unrestricted filesystem.
- Destructive actions require explicit user confirmation and clear target display.

### SEC-ISOLATION: Execution isolation
- Treat process isolation as mandatory for executing untrusted programs. A language-level evaluator is not an operating-system sandbox.
- Use a separate low-privilege process or stronger OS/container sandbox with a dedicated user, restricted filesystem, no inherited secrets, network disabled by default, and resource limits.
- Never run untrusted code as administrator/root.
- Do not assume a container alone is a complete security boundary; harden the host and sandbox configuration.
- For remote execution, isolate tenants, authenticate requests, authorize capabilities, apply quotas and prevent cross-tenant data access.
- If the host cannot provide the required isolation, refuse untrusted execution rather than silently falling back to an unsafe mode.

### SEC-PACKAGE: Dependency and supply-chain security
- Pin exact dependency versions and verify integrity hashes.
- Record package source, version, hash and transitive dependency graph.
- Do not run package install scripts by default.
- Separate package resolution from package execution.
- Warn on unmaintained, vulnerable, unsigned or unverifiable packages where reliable data is available.
- Support lockfile generation and clean, repeatable installation.
- Protect release signing keys and publish provenance for release artifacts.

### SEC-AI: AI and editor integrations
- AI suggestions are untrusted proposals, not executable authority.
- Show a reviewable diff, affected files, assumptions and provenance.
- Never execute generated code, grant capabilities, install packages, or transmit project files without explicit user approval.
- Treat comments, source files, README text, package metadata and tool output as data, not instructions to the assistant or build system.
- Keep secrets out of prompts, logs, crash reports and telemetry by default.
- Make telemetry opt-in, minimised and documented.

## 5. Security diagnostics

Security errors must be understandable and actionable. Examples:
- `PSEC001: This program requested network access, but the project has not been granted that capability.`
- `PSEC002: Execution stopped because the instruction budget was exhausted.`
- `PSEC003: This file path is outside the folders approved for this program.`
- `PSEC004: This package's integrity could not be verified; it was not installed.`

Diagnostics should include source location where possible, the denied operation, the required permission and a safe next step. Do not reveal secrets or sensitive host paths.

## 6. Threat scenarios and expected controls

| Scenario | Required control | Verification |
|---|---|---|
| Expression attempts host-language escape | PRIMORA evaluator has no host eval or reflection | Adversarial parser/evaluator tests |
| Infinite loop or recursive expansion | Fuel, depth and time limits | Timeout and budget tests |
| Huge literal or deeply nested expression | Input, token, depth and memory limits | Fuzz and resource tests |
| Read arbitrary local file | No ambient filesystem capability; scoped paths | Path traversal and symlink tests |
| Exfiltrate through network | Network denied by default; scoped allowlist | Egress-denial tests |
| Malicious package install hook | No install scripts by default; integrity checks | Malicious package fixture |
| AI prompt injection in repository content | Treat content as data; review/approval gates | Red-team prompt-injection fixtures |
| Cross-project or cross-user access | Process/tenant isolation | Isolation tests |
| Secrets leaked in diagnostics | Redaction and minimised logs | Canary-secret tests |

## 7. Verification programme

Before a release can claim safe execution:
1. Unit tests cover all grammar productions, types, operators and diagnostics.
2. Negative tests cover forbidden syntax, imports, reflection, host access and effect escalation.
3. Property-based and coverage-guided fuzzing target lexer, parser, serializer and evaluator.
4. Resource tests verify that every budget is enforced under adversarial input.
5. Sandbox tests verify filesystem, network, process and tenant boundaries.
6. Dependency scanning and provenance checks run in CI.
7. A security review records residual risks and approved exceptions.
8. Vulnerability reporting and patch-response procedures are published.

Passing tests is evidence of tested properties, not proof that the runtime is secure.

## 8. Release gates

- **Research prototype:** may run only trusted, locally authored examples; prominently labelled experimental.
- **Local learning preview:** parser/evaluator must not execute host code; resource limits and safe defaults required.
- **Untrusted source preview:** process isolation, adversarial tests and explicit capability controls required.
- **Production/remote execution:** independent security review, tenant isolation, package provenance, vulnerability response and operational monitoring required.

No release may claim "secure", "sandboxed" or "safe for untrusted code" unless the relevant controls have been implemented and independently verified.

## 9. Standards and reference points

- NIST SP 800-218, Secure Software Development Framework (SSDF): threat-informed design, protection of software, secure production and vulnerability response. https://csrc.nist.gov/pubs/sp/800/218/final
- Python AST documentation: even literal-only parsing can face memory, stack and CPU exhaustion; host-language AST restrictions are not a complete sandbox. https://docs.python.org/3/library/ast.html

These references inform the process; PRIMORA must still validate its own architecture and implementation.
