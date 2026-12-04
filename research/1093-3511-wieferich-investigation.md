# Investigation: 1093 and 3511

**Status:** established arithmetic facts plus open PRIMORA hypotheses  
**Date:** 2026-12-04

## 1. Established facts

A prime p is Wieferich to base 2 when:

```
2^(p-1) ≡ 1 (mod p^2)
```

The two currently known base-2 Wieferich primes are 1093 and 3511. This wording is deliberately "currently known", not "the only ones that exist".

For p = 1093:
- p² = 1,194,649
- 2^1092 ≡ 1 (mod 1,194,649)
- ord_1093(2) = 364
- ord_(1093²)(2) = 364

For p = 3511:
- p² = 12,327,121
- 2^3510 ≡ 1 (mod 12,327,121)
- ord_3511(2) = 1755
- ord_(3511²)(2) = 1755

The orders factor as:
- 364 = 2² × 7 × 13
- 1755 = 3³ × 5 × 13
- gcd(364, 1755) = 13

## 2. Research lead beyond base 2

OEIS A247208 records common bases b satisfying both:

```
b^1092 ≡ 1 (mod 1093²)
b^3510 ≡ 1 (mod 3511²)
```

This is a useful joint modular condition to investigate. The sequence includes powers of 2 and has a multiplicative structure as described in its entry. That structure is established number-theoretic context, not a PRIMORA discovery.

## 3. Questions to test

1. Recompute both Wieferich congruences using modular exponentiation.
2. Verify primality independently with deterministic trial division for these small values.
3. Compute multiplicative orders modulo p and p² independently.
4. Verify the common factor 13 in the two orders.
5. Test candidate bases b against both congruences and compare with each individual congruence.
6. Determine the structure of the joint solution set using modular arithmetic and the Chinese remainder theorem.
7. Test whether the shared order factor 13 yields any nontrivial theorem or is only a numerical feature of these two orders.
8. Only after the mathematics is understood, ask whether any derived signature has a useful computational application.

## 4. PRIMORA boundary

Do not infer from these congruences that:
- a prime ID is secure;
- a prime-derived identifier is collision-free in a distributed system;
- a scheduling advantage exists;
- the numbers define a new geometry;
- a new programming-language primitive is necessary.

Any computational application must be compared with conventional modular arithmetic, integer identifiers and graph structures.

## 5. References

- Keith Conrad, *Wieferich Primes*: https://kconrad.math.uconn.edu/blurbs/ugradnumthy/wieferich-primes.pdf
- OEIS A001220: https://oeis.org/A001220
- OEIS A305184: https://oeis.org/A305184
- OEIS A247208: https://oeis.org/A247208
