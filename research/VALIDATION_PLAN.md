# PRIMORA validation programme

**Status:** baseline research, not a proof of a new unified theory  
**Started:** 2026-12-04  
**Rule:** every claim must have an operational definition, a comparator, reproducible inputs, and an explicit failure condition.

## Evidence labels

- **Established mathematics:** standard definitions or theorems independent of PRIMORA.
- **Validated within experiment:** a narrowly scoped computational result reproduced by the committed test harness.
- **Hypothesis:** a proposed relationship whose explanatory or practical value is unproven.
- **Blocked / underdefined:** not testable until its variables and rules are specified.
- **Rejected / limited:** a counterexample or limitation prevents the claim in its current form.

A passing implementation test does not prove a mathematical theorem or establish that a method is better in general.

## Research inventory

| Pillar / proposal | Current testability | Initial test |
|---|---|---|
| Prime identity | Testable as an identifier scheme | Uniqueness, allocation, collision and lifecycle requirements |
| Prime composition | Partly testable | Unique factorisation; loss of order and repeated occurrences in plain products |
| Prime temperature | Blocked | No operational equation, units, update law or measurable state mapping has been fixed |
| Prime interaction | Partly testable | Test whether arithmetic relations between IDs encode edges; compare with explicit graphs |
| Spatial measurements | Testable as candidate generation | Prime multipliers and unit conversion; compare with conventional token systems |
| Spatial proportions / scaling | Testable as candidate generation | Ratios, transformations, responsive constraints and distortion |
| Spatial distribution | Testable | Prime-base Halton sequence against seeded random and regular-grid baselines |
| Procedural geometry | Partly testable | Distribution and transformation properties; collision and packing require defined geometry |
| Unified theory | Blocked | Requires independently specified pillars and falsifiable cross-pillar predictions |

## Current mathematical baseline

1. Every integer greater than 1 has a unique prime factorisation.
2. Distinct primes are pairwise coprime.
3. A product of distinct prime labels uniquely identifies a finite set of those labels, provided the label-to-prime mapping is fixed.
4. Such a product does **not** preserve ordering. Using a set of labels also discards repeated occurrences. Prime-exponent vectors preserve multiplicity, but still do not preserve order.
5. For distinct prime IDs, their GCD is always 1. Therefore GCD of distinct prime IDs cannot distinguish one interaction edge from another.
6. Prime-valued lengths are ordinary unit-scaled measurements. The use of a prime multiplier alone does not establish an optimisation property.
7. The Halton sequence is an established low-discrepancy construction using radical inverses in pairwise coprime bases, often prime bases. It is a baseline, not a PRIMORA invention.

## Experimental protocol

- Use deterministic seeds and publish exact sample sizes.
- Compare against at least one conventional baseline.
- Report the metric definition, not just a chart or score.
- Keep generation quality, geometric validity, aesthetics, readability and execution cost separate.
- Do not combine unrelated dimensions into a scalar score without justified weights.
- Record negative results and counterexamples.
- Do not label a hypothesis "proven" because a sample run succeeds.

## Required definitions before temperature testing

The temperature proposal currently combines activity, interaction intensity, dynamic state and execution priority. These are heterogeneous variables. Before a formula can be tested, specify:

- observable input for each dimension;
- units / normalisation and sampling interval;
- whether each variable is measured, estimated or assigned;
- update rule and time dependence;
- handling of missing, stale or contradictory measurements;
- expected monotonicity or invariance properties;
- predictions that differ from a conventional scheduler / telemetry model.

Until then, temperature remains **underdefined**, not failed and not validated.

## Required definitions before interaction testing

Specify whether an interaction means data dependency, message exchange, shared resource, control dependency, spatial proximity or another relation. Define edge direction, weight, lifetime and evidence source. Arithmetic relations between IDs must predict edges on unseen cases to be considered explanatory.

## Spatial test plan

- Measurements: compare candidate prime multiples with a conventional 4/8-point token scale; measure token density, rounding, viewport fit and constraint violations. Aesthetic quality requires a separate human or validated perceptual evaluation.
- Ratios: compare prime ratios with conventional aspect ratios under resize and content constraints.
- Distribution: compare Halton, seeded pseudo-random and regular-grid points using discrepancy / occupancy and nearest-neighbour metrics. No single metric establishes universal superiority.
- Geometry: add shape-aware collision, boundary, packing and transformation tests after geometry and objective functions are specified.

## Acceptance criteria

A PRIMORA proposal earns a positive result only if it:
1. is precisely defined;
2. has a reproducible implementation;
3. is compared fairly with a strong baseline;
4. shows a repeatable advantage or a useful property not already supplied by the baseline;
5. states its scope and limitations;
6. does not overclaim beyond the tested conditions.
