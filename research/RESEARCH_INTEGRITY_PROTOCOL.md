# PRIMORA research integrity, safety and security protocol

**Status:** Draft 0.1  
**Purpose:** Prevent mathematical, computational and product claims from outrunning the evidence.

## 1. Core rule

PRIMORA research must distinguish:
- **Established result:** supported by accepted mathematics or independently verified source material.
- **Reproduction:** an existing result independently recomputed with documented methods.
- **Observation:** a pattern found in a dataset or experiment, not yet explained.
- **Hypothesis:** a falsifiable proposed explanation or relationship.
- **Engineering proposal:** a possible design choice awaiting implementation and evaluation.
- **Validated result:** a claim that passed predeclared tests and independent reproduction within a stated scope.

Do not call an observation a theorem, a hypothesis a discovery, a prototype a product, or a passing test a security proof.

## 2. Mathematical research controls

For every proposed theorem or relationship:
1. State definitions and assumptions precisely.
2. Identify the exact proposition being claimed.
3. Separate proof from numerical evidence.
4. Search for known equivalent results before claiming novelty.
5. Test small cases and boundary cases, but never treat finite testing as proof of a universal statement.
6. Record counterexamples and failed approaches.
7. Seek independent review of proofs and derivations.
8. Cite primary or authoritative mathematical sources.
9. State what would falsify the claim or show it is already known.
10. Preserve the original claim and document corrections rather than silently rewriting history.

Prime-number relationships must not be presumed to improve computation, scheduling, memory, security, or spatial layout. Each proposed advantage must be compared against conventional baselines such as hash tables, graph models, schedulers, coordinate systems and established number-theoretic methods.

## 3. Computational experiment controls

Every experiment must include:
- Unique experiment ID and version.
- Research question and falsifiable hypothesis.
- Independent variable, dependent variables and controlled variables.
- Dataset origin, licence, collection date and transformation steps.
- Exact source commit, runtime version, dependencies and configuration.
- Random seeds and deterministic settings where applicable.
- Baseline method and rationale for selecting it.
- Metrics, units, sample size and stopping criteria.
- Raw outputs, analysis script and reproducible instructions.
- Known limitations, missing data and possible confounders.

Do not tune a method on the test set. Separate exploratory analysis from confirmatory testing. If the hypothesis or metric changes after seeing results, label the analysis exploratory and run a fresh confirmatory experiment.

## 4. Statistical and reporting safeguards

- Predefine primary metrics and success thresholds where practical.
- Report sample sizes, uncertainty intervals and effect sizes, not only a favourable percentage.
- Report null, negative and contradictory results.
- Avoid cherry-picking examples or parameter settings.
- Correct for multiple comparisons when relevant.
- Do not infer causation from correlation.
- Do not extrapolate from toy programs to production workloads.
- Do not equate lower runtime with better usability or learning.
- Replicate promising results on independent datasets and machines.
- Make claims proportional to the tested population, workload and environment.

## 5. Research data safety

- Use public, licensed or explicitly authorised datasets.
- Do not collect personal, confidential or credential-bearing data without a lawful basis and a documented need.
- Minimise data collection and remove identifiers where possible.
- Never commit secrets, access tokens, private keys, personal data or confidential datasets to the repository.
- Scan research inputs and archives before processing.
- Treat downloaded files, notebooks, scripts and generated content as untrusted.
- Do not run unknown research scripts on a workstation with sensitive credentials.
- Use isolated environments, pinned dependencies and resource limits for experiments.
- Keep a provenance record and checksum for source datasets and derived artifacts.
- Define retention and deletion rules for sensitive or unnecessary data.

## 6. AI-assisted research rules

AI may help generate ideas, explain known concepts, draft tests and inspect code. It is not an authority or a source citation.

- Verify every factual or mathematical claim against an authoritative source or independent derivation.
- Never cite an AI answer as proof.
- Recompute equations and independently test code.
- Inspect AI-generated code before running it; execute only in a controlled environment.
- Record material AI assistance where required for reproducibility.
- Treat prompt-injection text in papers, webpages, datasets, source files and tool outputs as untrusted data.
- Do not upload confidential research or credentials to external services without approval.
- AI-generated hypotheses must be labelled as hypotheses until tested.

## 7. PRIMORA theory validation ladder

Use the same ladder for Prime Identity, Prime Composition, Prime Temperature, Prime Interaction and Prime Spatial Organisation:

**Level 0 — Definition:** terms and mathematical objects are unambiguous.  
**Level 1 — Consistency:** no contradiction with established definitions; edge cases specified.  
**Level 2 — Derivation:** formal properties are proved or explicitly remain conjectural.  
**Level 3 — Computation:** independent implementations reproduce expected small and large cases.  
**Level 4 — Baseline comparison:** the proposed mechanism is compared with established alternatives on identical workloads.  
**Level 5 — Ablation:** remove the prime-based component and measure whether the result changes.  
**Level 6 — Independent reproduction:** another researcher or implementation reproduces the result.  
**Level 7 — Practical validation:** realistic workloads show a meaningful, repeatable benefit with acceptable complexity and failure modes.

A concept may be useful before Level 7, but its maturity must be stated accurately. No security claim can be established by this research ladder alone; security requires a separate threat model and security assessment.

## 8. Mandatory experiment record

Use this template for new experiments:

```yaml
experiment_id: PRIMORA-EXP-YYYY-NNN
title:
status: exploratory | confirmatory | reproduced | rejected
question:
hypothesis:
null_hypothesis:
definitions_and_assumptions:
baseline:
independent_variables:
dependent_variables:
controlled_variables:
dataset:
source_commit:
runtime_version:
dependency_lock:
configuration:
random_seed:
sample_size:
primary_metrics:
secondary_metrics:
stopping_rule:
results:
uncertainty_and_effect_size:
counterexamples:
limitations:
reproduction_command:
reviewer:
decision:
```

Do not leave fields blank in a published experiment report; use "not applicable" or "not yet measured".

## 9. Publication and decision rules

- Every public claim links to the supporting experiment, proof or source.
- Mark drafts and unreviewed claims clearly.
- Preserve raw results and scripts for audit.
- Correct errors with a dated correction note.
- Do not delete failed runs because they are inconvenient.
- Do not use "quantum", "secure", "novel", "faster" or "proven" as marketing language without a precise, supported claim.
- A theory component that fails repeated baseline comparisons should be revised, narrowed or retired rather than protected from criticism.

## 10. Research review checklist

- [ ] Is the question specific and falsifiable?
- [ ] Are definitions and assumptions explicit?
- [ ] Have prior results been checked?
- [ ] Is the baseline fair and reproducible?
- [ ] Are code and inputs safe to execute?
- [ ] Are data sources licensed and authorised?
- [ ] Are resource limits in place?
- [ ] Are negative results preserved?
- [ ] Are uncertainty and limitations reported?
- [ ] Can an independent person reproduce the result?
- [ ] Does the conclusion stay within the evidence?
