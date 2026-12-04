#!/usr/bin/env python3
"""Dependency-free PRIMORA mathematical baseline tests.

Run:
    python experiments/baseline_validation.py

This script tests narrow computational properties. It does not prove the
PRIMORA hypotheses or claim that a prime-based method is universally better.
"""
from __future__ import annotations

import itertools
import json
import math
import random
import statistics


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    for divisor in range(2, math.isqrt(n) + 1):
        if n % divisor == 0:
            return False
    return True


def prime_list(count: int) -> list[int]:
    values: list[int] = []
    candidate = 2
    while len(values) < count:
        if is_prime(candidate):
            values.append(candidate)
        candidate += 1
    return values


def radical_inverse(index: int, base: int) -> float:
    """Return the base-b radical inverse of a non-negative integer."""
    if index < 0 or base < 2:
        raise ValueError("index must be >= 0 and base must be >= 2")
    value = 0.0
    factor = 1.0 / base
    while index:
        index, digit = divmod(index, base)
        value += digit * factor
        factor /= base
    return value


def halton(index: int, bases: tuple[int, ...]) -> tuple[float, ...]:
    return tuple(radical_inverse(index, base) for base in bases)


def min_pair_distance(points: list[tuple[float, float]]) -> float:
    best = float("inf")
    for i, (x1, y1) in enumerate(points):
        for x2, y2 in points[:i]:
            best = min(best, math.hypot(x1 - x2, y1 - y2))
    return best


def occupancy_cv(points: list[tuple[float, float]], bins: int = 16) -> float:
    """Coefficient of variation of counts in equal-area 2D bins."""
    counts = [0] * (bins * bins)
    for x, y in points:
        ix = min(bins - 1, int(x * bins))
        iy = min(bins - 1, int(y * bins))
        counts[iy * bins + ix] += 1
    mean = statistics.mean(counts)
    return statistics.pstdev(counts) / mean if mean else 0.0


def random_seed_sweep(sample_count: int = 512, seed_count: int = 30) -> dict:
    """Compare one fixed Halton set with a reproducible ensemble of random sets."""
    halton_points = [halton(i + 1, (2, 3)) for i in range(sample_count)]
    random_minima: list[float] = []
    random_occupancies: list[float] = []
    for seed in range(seed_count):
        rng = random.Random(seed)
        points = [(rng.random(), rng.random()) for _ in range(sample_count)]
        random_minima.append(min_pair_distance(points))
        random_occupancies.append(occupancy_cv(points))
    return {
        "sample_count": sample_count,
        "random_seed_range": [0, seed_count - 1],
        "halton_minimum_pair_distance": min_pair_distance(halton_points),
        "random_minimum_pair_distance_mean": statistics.mean(random_minima),
        "random_minimum_pair_distance_sd": statistics.pstdev(random_minima),
        "halton_occupancy_cv": occupancy_cv(halton_points),
        "random_occupancy_cv_mean": statistics.mean(random_occupancies),
        "random_occupancy_cv_sd": statistics.pstdev(random_occupancies),
    }


def run() -> dict:
    primes = prime_list(30)

    # Pillar 1: unique prime labels are distinct in this finite allocation.
    identity = {
        "labels_allocated": len(primes),
        "all_unique": len(primes) == len(set(primes)),
        "status": "PASS for finite uniqueness only; identity semantics remain a design proposal",
    }

    # Pillar 2: square-free products encode finite sets; multiplication is
    # commutative and a set representation discards repeated occurrences.
    label_sets = [{2, 3}, {2, 5}, {3, 5}, {2, 3, 5}]
    products = [math.prod(labels) for labels in label_sets]
    composition = {
        "distinct_test_sets_have_distinct_products": len(products) == len(set(products)),
        "order_is_lost": math.prod([2, 3, 5]) == math.prod([5, 3, 2]),
        "set_encoding_discards_multiplicity": math.prod(set([2, 2, 3])) == math.prod(set([2, 3])),
        "status": "PASS for set encoding under fixed distinct prime labels; order/multiplicity limitations confirmed",
    }

    # Pillar 3: deliberately not fabricated. No temperature equation or
    # operational measurements have been defined yet.
    temperature = {
        "status": "BLOCKED",
        "reason": "No operational definition, units, update law or falsifiable prediction has been specified",
    }

    # Pillar 4: all pairs of distinct primes have GCD 1. GCD cannot encode
    # which pair is connected by an application-level edge.
    pairs = list(itertools.combinations(primes[:10], 2))
    gcd_values = sorted({math.gcd(a, b) for a, b in pairs})
    interaction = {
        "distinct_prime_pair_count": len(pairs),
        "gcd_values_observed": gcd_values,
        "gcd_distinguishes_edges": len(gcd_values) > 1,
        "status": "LIMITED: GCD of distinct prime IDs is constant and cannot encode arbitrary interaction edges",
    }

    # Spatial distribution: compare deterministic Halton points, seeded
    # pseudo-random points, and a regular grid at equal sample size.
    sample_count = 1024
    halton_points = [halton(i + 1, (2, 3)) for i in range(sample_count)]
    rng = random.Random(20261204)
    random_points = [(rng.random(), rng.random()) for _ in range(sample_count)]
    side = math.isqrt(sample_count)
    grid_points = [
        ((i + 0.5) / side, (j + 0.5) / side)
        for i in range(side)
        for j in range(side)
    ]
    spatial = {
        "sample_count": sample_count,
        "random_seed": 20261204,
        "metrics": {
            "minimum_pair_distance": {
                "halton": min_pair_distance(halton_points),
                "seeded_random": min_pair_distance(random_points),
                "regular_grid": min_pair_distance(grid_points),
            },
            "16x16_occupancy_coefficient_of_variation": {
                "halton": occupancy_cv(halton_points),
                "seeded_random": occupancy_cv(random_points),
                "regular_grid": occupancy_cv(grid_points),
            },
        },
        "interpretation": (
            "A single deterministic sample illustrates metric differences only. "
            "It does not establish universal superiority, visual quality, collision-free "
            "placement, or a new prime-space law."
        ),
        "status": "PARTIAL: reproducible point-distribution baseline executed",
        "random_seed_sweep": random_seed_sweep(),
    }

    # Candidate prime-derived UI tokens are generated, not assessed for
    # aesthetics, accessibility or responsive quality.
    ui_unit_px = 2
    ui_primes = [2, 3, 5, 7, 11, 13, 17]
    ui_tokens = [p * ui_unit_px for p in ui_primes]
    ui = {
        "base_unit_px": ui_unit_px,
        "prime_candidate_tokens_px": ui_tokens,
        "conventional_4_8_point_tokens_px": [4, 8, 12, 16, 24, 32],
        "status": "GENERATION ONLY: no claim about layout quality without constraint and user evaluation",
    }

    return {
        "programme": "PRIMORA baseline validation",
        "version": 1,
        "pillars": {
            "prime_identity": identity,
            "prime_composition": composition,
            "prime_temperature": temperature,
            "prime_interaction": interaction,
            "prime_spatial": spatial,
        },
        "additional_proposals": {
            "ui_spacing": ui,
            "prime_ratios": {
                "example": "7/11",
                "is_rational": True,
                "is_in_lowest_terms": math.gcd(7, 11) == 1,
                "status": "ARITHMETIC CONFIRMED; design advantage untested",
            },
            "procedural_geometry": {
                "status": "BLOCKED",
                "reason": "Needs explicit shapes, boundary conditions, collision rules and objective metrics",
            },
            "unified_theory": {
                "status": "BLOCKED",
                "reason": "Cross-pillar predictions and operational definitions are not yet specified",
            },
        },
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
