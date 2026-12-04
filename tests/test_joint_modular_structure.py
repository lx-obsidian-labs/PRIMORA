import math
import unittest

P, Q = 1093, 3511
M = P**2 * Q**2
E = math.lcm(P - 1, Q - 1)

def common_base(b):
    return (pow(b, P - 1, P**2) == 1 and
            pow(b, Q - 1, Q**2) == 1)

class JointWieferichModulusTests(unittest.TestCase):
    def test_lcm_exponent(self):
        self.assertEqual(math.gcd(P - 1, Q - 1), 78)
        self.assertEqual(E, 49140)

    def test_crt_modulus(self):
        self.assertEqual(M, 14726582775529)
        self.assertEqual(pow(2, E, M), 1)

    def test_equivalence_for_small_base_range(self):
        for b in range(1, 501):
            joint = pow(b, E, M) == 1
            self.assertEqual(joint, common_base(b), msg=f"base {b}")

    def test_multiplicative_closure_for_coprime_or_non_coprime_examples(self):
        for a, b in ((2, 4), (4, 8), (8, 16), (429327, 2)):
            if common_base(a) and common_base(b):
                self.assertTrue(common_base(a * b))

if __name__ == "__main__":
    unittest.main()
