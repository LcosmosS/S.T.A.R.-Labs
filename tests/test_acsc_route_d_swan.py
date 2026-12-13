import unittest
from fractions import Fraction
from tools.run_acsc_route_d_swan import fixed_dimension_mod_prime, swan_sum_from_lower_groups, validate_auxiliary_prime


class TestRouteDSwanPilot(unittest.TestCase):
    def test_auxiliary_primes(self):
        validate_auxiliary_prime(2, 3)
        validate_auxiliary_prime(3, 2)
        with self.assertRaises(ValueError):
            validate_auxiliary_prime(2, 2)
        with self.assertRaises(ValueError):
            validate_auxiliary_prime(4, 3)

    def test_fixed_subspaces(self):
        self.assertEqual(fixed_dimension_mod_prime([], 3), 2)
        self.assertEqual(fixed_dimension_mod_prime([[[1, 0], [0, 1]]], 3), 2)
        self.assertEqual(fixed_dimension_mod_prime([[[2, 0], [0, 1]]], 3), 1)
        self.assertEqual(fixed_dimension_mod_prime([[[2, 0], [0, 2]]], 3), 0)

    def test_exact_lower_numbering_swan_sum(self):
        groups = [{"order": 3, "codimension": 2}, {"order": 3, "codimension": 1}]
        self.assertEqual(swan_sum_from_lower_groups(6, groups, 3), Fraction(3, 2))
        self.assertEqual(swan_sum_from_lower_groups(6, [], 3), Fraction(0))

    def test_non_p_group_rejected(self):
        with self.assertRaises(ValueError):
            swan_sum_from_lower_groups(12, [{"order": 4, "codimension": 2}], 3)

    def test_non_nested_groups_rejected(self):
        with self.assertRaises(ValueError):
            swan_sum_from_lower_groups(8, [{"order": 4, "codimension": 2},
                                           {"order": 8, "codimension": 1}], 2)


if __name__ == "__main__":
    unittest.main()
