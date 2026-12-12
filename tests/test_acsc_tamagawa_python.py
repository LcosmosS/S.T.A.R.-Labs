from fractions import Fraction
import unittest

from tools.acsc_tamagawa_python import finite_field_root_count, tate_local
from tools.build_acsc_tamagawa_independent_inputs import transform_ainvs


class FiniteFieldRootCountTests(unittest.TestCase):
    def test_gcd_root_count_matches_exhaustive_enumeration(self):
        polynomials = ([1, 0, 1], [0, 1, 1], [1, 1, 1],
                       [1, 2, 0, 1], [0, 0, 0, 1], [1, 0, 0, 1])
        for p in (2, 3, 5, 7, 11):
            for coefficients in polynomials:
                expected = sum(
                    sum(c * pow(x, i, p) for i, c in enumerate(coefficients)) % p == 0
                    for x in range(p)
                )
                self.assertEqual(finite_field_root_count(coefficients, p), expected,
                                 (p, coefficients))

    def test_zero_polynomial_is_rejected(self):
        with self.assertRaises(ValueError):
            finite_field_root_count([0, 0, 0], 5)


class SpreadsheetCsvSafetyTests(unittest.TestCase):
    def test_formula_prefixes_are_neutralized_after_leading_whitespace(self):
        from tools.run_acsc_tamagawa_python import spreadsheet_safe_cell

        for value in ("=1+1", " +cmd", "\\t=1+1", "-1", "@SUM(A1:A2)"):
            safe = spreadsheet_safe_cell(value)
            self.assertTrue(str(safe).startswith("'"))
        self.assertEqual(spreadsheet_safe_cell("I2"), "I2")


class TateLocalAlgorithmTests(unittest.TestCase):
    # Expected values are copied from examples in the pinned Hecke 0.41.4
    # test suite; these fixtures do not invoke Hecke at runtime.
    FIXTURES = (
        ([1, 1, 0, 40050, 7557750], (
            (2, "I1", 1, 1, "nonsplit_multiplicative"),
            (3, "I2", 1, 2, "nonsplit_multiplicative"),
            (5, "III*", 2, 2, "additive"),
            (13, "IV*", 2, 1, "additive"),
            (17, "I0", 0, 1, "good"),
        )),
        ([1, 1, 0, -20700, 1134000], (
            (2, "I5", 1, 1, "nonsplit_multiplicative"),
            (3, "I10", 1, 2, "nonsplit_multiplicative"),
            (5, "III*", 2, 2, "additive"),
        )),
        ([0, 0, 0, 2, 2], (
            (2, "II", 6, 1, "additive"),
            (5, "I1", 1, 1, "nonsplit_multiplicative"),
            (7, "I1", 1, 1, "nonsplit_multiplicative"),
        )),
        ([0, 0, 0, 0, -1], (
            (2, "II", 4, 1, "additive"),
            (3, "III", 2, 2, "additive"),
        )),
        ([0, 0, 0, 108, 0], (
            (2, "I2*", 6, 2, "additive"),
            (3, "III*", 2, 2, "additive"),
        )),
        ([0, -1, 0, -208, 1412], (
            (2, "I0*", 5, 2, "additive"),
            (5, "IV*", 2, 3, "additive"),
        )),
        ([0, 0, 0, 0, -9], (
            (2, "II", 4, 1, "additive"),
            (3, "IV", 5, 1, "additive"),
        )),
        ([0, 0, 0, 75, 657625], (
            (2, "IV", 2, 1, "additive"),
            (3, "III", 2, 2, "additive"),
            (5, "I5*", 2, 4, "additive"),
            (17, "I1", 1, 1, "split_multiplicative"),
            (521, "I1", 1, 1, "nonsplit_multiplicative"),
        )),
        ([1, 0, 4, 7, 14], (
            (3, "I2", 1, 2, "split_multiplicative"),
            (19433, "I1", 1, 1, "nonsplit_multiplicative"),
        )),
        ([0, 0, 0, 1, Fraction(1, 2)], (
            (2, "II*", 6, 1, "additive"),
            (43, "I1", 1, 1, "nonsplit_multiplicative"),
        )),
    )

    def test_reference_fixtures_cover_residue_characteristics_and_kodaira_families(self):
        for ainvs, expected_rows in self.FIXTURES:
            for p, symbol, conductor, tamagawa, reduction in expected_rows:
                with self.subTest(p=p, ainvs=ainvs):
                    result = tate_local(ainvs, p)
                    self.assertEqual(result.kodaira_symbol, symbol)
                    self.assertEqual(result.conductor_exponent, conductor)
                    self.assertEqual(result.tamagawa_number, tamagawa)
                    self.assertEqual(result.reduction_class, reduction)
                    self.assertTrue(result.ogg_identity_holds)
                    expected_epsilon = 0 if reduction == "good" else (1 if "multiplicative" in reduction else 2)
                    self.assertEqual(result.tame_epsilon_p, expected_epsilon)
                    self.assertEqual(result.tate_branch_conductor_exponent,
                                     result.tame_epsilon_p + result.wild_swan_exponent_candidate)
                    if p >= 5:
                        self.assertEqual(result.wild_swan_exponent_candidate, 0)
                        self.assertEqual(result.independent_tame_conductor_exponent, conductor)
                    else:
                        self.assertIsNone(result.independent_tame_conductor_exponent)

    def test_rational_affine_representative_is_handled_exactly(self):
        base = [0, 1, 0, -2, -2]  # 128.b1 in the locked source cohort
        transformations = (
            {"u": "1", "r": "0", "s": "0", "t": "0"},
            {"u": "1", "r": "1", "s": "0", "t": "0"},
            {"u": "2", "r": "1/3", "s": "-1/2", "t": "2/5"},
        )
        for p in (2,):
            results = [tate_local(transform_ainvs(base, spec), p) for spec in transformations]
            self.assertEqual(len({tuple(sorted(result.invariant_payload().items())) for result in results}), 1)
            self.assertEqual(results[0].minimal_discriminant_valuation, 7)

    def test_p_ge_5_tame_exponent_has_separate_invariant_derivation(self):
        # Hecke's pinned fixture has additive reduction at p=5.
        result = tate_local([1, 1, 0, 40050, 7557750], 5)
        self.assertEqual(result.tame_epsilon_p, 2)
        self.assertEqual(result.wild_swan_exponent_candidate, 0)
        self.assertEqual(result.independent_tame_conductor_exponent, 2)
        self.assertEqual(result.conductor_derivation, "p_gt_3_minimal_invariant_criterion")

    def test_highly_scaled_model_minimizes_without_iteration_cap(self):
        # This is a 70-step non-minimal scaling of y^2=x^3+x+1 at p=5.
        # It exercises more than the former hard-coded 64 outer iterations.
        p = 5
        scale_power = 70
        result = tate_local([0, 0, 0, p ** (4 * scale_power), p ** (6 * scale_power)], p)
        self.assertEqual(result.reduction_class, "good")
        self.assertEqual(result.kodaira_symbol, "I0")
        self.assertEqual(result.conductor_exponent, 0)
        self.assertEqual(result.minimal_discriminant_valuation, 0)
        self.assertGreater(result.minimalization_rounds, 64)
        self.assertEqual(result.independent_tame_conductor_exponent, 0)

    def test_p2_p3_wild_term_is_explicitly_only_a_candidate(self):
        result2 = tate_local([0, 0, 0, 0, -1], 2)
        result3 = tate_local([0, 0, 0, 0, -1], 3)
        for result in (result2, result3):
            self.assertGreaterEqual(result.wild_swan_exponent_candidate, 0)
            self.assertEqual(
                result.tate_branch_conductor_exponent,
                result.tame_epsilon_p + result.wild_swan_exponent_candidate,
            )
            self.assertIsNone(result.independent_tame_conductor_exponent)
            self.assertIn("pending_independent_swan", result.conductor_derivation)

    def test_modular_functional_equation_t_split_smoke(self):
        import mpmath as mp
        from tools.check_acsc_modular_functional_equation import (
            build_coefficients, central_value,
        )

        # E: y^2 = x^3 - x has conductor 32 and a known attached newform
        # root number +1. This smoke test exercises the AFE machinery only;
        # the full 222-class registry remains a separate sourced data gate.
        ainvs = [0, 0, 0, -1, 0]
        bad_rows = [
            {"p": "2", "label": "32.a", "representative_id": rid,
             "reduction_class": "additive", "conductor_exponent": "5",
             "kodaira_symbol": "III", "tamagawa_number": "2"}
            for rid in ("rep1", "rep2", "rep3")
        ]
        old_dps = mp.mp.dps
        try:
            mp.mp.dps = 80
            coefficients, _ = build_coefficients(ainvs, 32, bad_rows, 400)
            t1, tail1 = central_value(coefficients, 32, 1, mp.mpf(1), 80)
            t12, tail12 = central_value(coefficients, 32, 1, mp.mpf("1.2"), 80)
            from tools.check_acsc_modular_functional_equation import geometric_tail_bound
            c = 2 * mp.pi / mp.sqrt(32)
            self.assertLessEqual(tail1, geometric_tail_bound(c, mp.mpf(1), 400, mp))
            self.assertLessEqual(tail12, geometric_tail_bound(c, mp.mpf("1.2"), 400, mp))
            self.assertLessEqual(abs(t1 - t12), tail1 + tail12 + mp.mpf("1e-70"))
        finally:
            mp.mp.dps = old_dps

    def test_input_shape_and_prime_are_checked(self):
        with self.assertRaises(ValueError):
            tate_local([0, 0, 0, 0], 5)
        with self.assertRaises(ValueError):
            tate_local([0, 0, 0, 1, 1], 9)


if __name__ == "__main__":
    unittest.main()
