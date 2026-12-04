import math
import unittest

def is_prime(n):
    if n < 2:
        return False
    return all(n % d for d in range(2, math.isqrt(n) + 1))

def order(a, modulus):
    value = 1
    for exponent in range(1, 20_000_000):
        value = value * a % modulus
        if value == 1:
            return exponent
    raise AssertionError("multiplicative order search limit exceeded")

class WieferichPairTests(unittest.TestCase):
    def test_primality(self):
        self.assertTrue(is_prime(1093))
        self.assertTrue(is_prime(3511))

    def test_wieferich_congruences(self):
        self.assertEqual(pow(2, 1092, 1093**2), 1)
        self.assertEqual(pow(2, 3510, 3511**2), 1)

    def test_orders_at_p_and_p_squared(self):
        self.assertEqual(order(2, 1093), 364)
        self.assertEqual(order(2, 1093**2), 364)
        self.assertEqual(order(2, 3511), 1755)
        self.assertEqual(order(2, 3511**2), 1755)

    def test_shared_factor(self):
        self.assertEqual(math.gcd(364, 1755), 13)

    def test_common_bases_and_multiplicative_closure(self):
        def common(b):
            return pow(b, 1092, 1093**2) == 1 and pow(b, 3510, 3511**2) == 1
        self.assertTrue(common(2))
        self.assertTrue(common(4))
        self.assertTrue(common(8))
        self.assertFalse(common(3))
        self.assertTrue(common(2 * 4))

if __name__ == "__main__":
    unittest.main()
