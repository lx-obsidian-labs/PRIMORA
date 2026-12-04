# Joint modular structure for 1093 and 3511

**Status:** established arithmetic equivalence; application to PRIMORA remains unproven.

Let P = 1093 and Q = 3511. Their predecessor exponents are:

- P - 1 = 1092
- Q - 1 = 3510
- gcd(1092, 3510) = 78
- lcm(1092, 3510) = 49,140

Their squared moduli are coprime, and:

```
P² × Q² = 14,726,582,775,529
```

A base b satisfies both common-base conditions precisely when:

```
b^1092 ≡ 1 (mod 1093²)
b^3510 ≡ 1 (mod 3511²)
```

For these particular moduli, this is equivalent to the single combined congruence:

```
b^49,140 ≡ 1 (mod 1093² × 3511²)
```

## Why the equivalence holds

If both individual congruences hold, then each modular multiplicative order divides its corresponding exponent. Since 49,140 is the least common multiple of 1092 and 3510, the combined exponent condition holds modulo each square. The Chinese remainder theorem then gives the congruence modulo the product.

Conversely, suppose the combined congruence holds. Modulo P², the multiplicative order of b divides both 49,140 and Euler's totient φ(P²) = P(P - 1). For P = 1093:

```
gcd(49,140, 1093 × 1092) = 1092
```

Therefore the order divides 1092, giving b^1092 ≡ 1 (mod 1093²). Similarly:

```
gcd(49,140, 3511 × 3510) = 3510
```

which gives the second congruence. A value divisible by P or Q cannot satisfy the corresponding congruence to 1, so the multiplicative-order argument applies to units.

## Reproducible checks

`tests/test_joint_modular_structure.py` verifies:
- the gcd and least common multiple;
- the combined modulus;
- the combined congruence for base 2;
- equivalence of the joint and combined conditions for bases 1 through 500;
- multiplicative closure for selected examples.

The finite base sweep is a computational check, not the proof above. The proof is the order-divisibility argument plus the Chinese remainder theorem.

## Research significance

This gives a compact joint modular description of the 1093/3511 common-base condition. It is a known number-theoretic structure (also catalogued in OEIS A247208), not evidence of a new PRIMORA theorem. The next question is whether any property of this joint solution set can support a useful computational representation or operation that beats a conventional modular/graph/set representation.
