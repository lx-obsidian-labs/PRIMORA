"""Reproducible arithmetic checks for the PRIMORA 1093/3511 investigation."""
import math
import unittest

def is_prime(n):
    if n < 2:
        return False
    return all(n % d for d in range(2, math.isqrt(n) + 1))

def multiplicative_order(a, modulus):
    if math.gcd(a, modulus) != 1:
        raise ValueError("a and modulus must be coprime")
    value = 1
    for order in range(1, 20_000_000):
        value = value * a % modulus
        if value == 1:
            return order
    raise RuntimeError("order search bound exceeded")

class WieferichAnchorPairTests(unittest.TestCase):
    def test_both_values_are_prime(self):
        self.assertTrue(is_prime(1093))
        self.assertTrue(is_prime(3511))

    def test_base_two_wieferich_congruences(self):
        self.assertEqual(pow(2, 1092, 1093**2), 1)
        self.assertEqual(pow(2, 3510, 3511**2), 1)

    def test_orders_match_at_prime_and_prime_square(self):
        self.assertEqual(multiplicative_order(2, 1093), 364)
        self.assertEqual(multiplicative_order(2, 1093**2), 364)
        self.assertEqual(multiplicative_order(2, 3511), 1755)
        self.assertEqual(multiplicative_order(2, 3511**2), 1755)

    def test_shared_order_factor_is_thirteen(self):
        self.assertEqual(math.gcd(364, 1755), 13)

    def test_common_base_condition_for_small_examples(self):
        def common_base(b):
            return (pow(b, 1092, 1093**2) == 1 and
                    pow(b, 3510, 3511**2) == 1)
        self.assertTrue(common_base(2))
        self.assertTrue(common_base(4))
        self.assertTrue(common_base(8))
        self.assertFalse(common_base(3))

    def test_common_base_condition_is_multiplicative(self):
        def common_base(b):
            return (pow(b, 1092, 1093**2) == 1 and
                    pow(b, 3510, 3511**2) == 1)
        self.assertTrue(common_base(2) and common_base(4))
        self.assertTrue(common_base(2 * 4))

if __name__ == "__main__":
    unittest.main(verbosity=2)
