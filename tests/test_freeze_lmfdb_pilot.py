import unittest
from decimal import Decimal

from tools.freeze_lmfdb_pilot import (
    FreezeError, SQL, COUNT_SQL, exact_int, json_exact, normalize,
    comparison_supports_completeness
)


def row(analytic_rank=0, rank=0, jinv=None):
    return {
        "lmfdb_label": "11.a1",
        "lmfdb_iso": "11.a",
        "conductor": 11,
        "absD": 11,
        "jinv": jinv if jinv is not None else [Decimal("-52893159101157376"), Decimal("11")],
        "ainvs": [0, -1, 1, -7820, -263580],
        "analytic_rank": analytic_rank,
        "rank": rank,
    }


class CohortCompletenessTests(unittest.TestCase):
    def test_full_label_and_model_match_supports_completeness(self):
        comparison = {
            "status": "PASS_FULL_LABEL_AND_MODEL_MATCH",
            "missing_from_ecdata": [],
            "extra_in_ecdata": [],
            "model_or_conductor_mismatches": [],
        }
        self.assertTrue(comparison_supports_completeness(comparison))

    def test_incomplete_comparison_payload_fails_closed(self):
        comparison = {
            "status": "PASS_FULL_LABEL_AND_MODEL_MATCH",
            "missing_from_ecdata": [],
            "extra_in_ecdata": [],
        }
        self.assertFalse(comparison_supports_completeness(comparison))

    def test_any_reference_discrepancy_blocks_completeness(self):
        cases = (
            {
                "status": "DISCREPANCY",
                "missing_from_ecdata": ["11.a1"],
                "extra_in_ecdata": [],
                "model_or_conductor_mismatches": [],
            },
            {
                "status": "DISCREPANCY",
                "missing_from_ecdata": [],
                "extra_in_ecdata": ["11.a2"],
                "model_or_conductor_mismatches": [],
            },
            {
                "status": "DISCREPANCY",
                "missing_from_ecdata": [],
                "extra_in_ecdata": [],
                "model_or_conductor_mismatches": [{"label": "11.a1"}],
            },
        )
        for comparison in cases:
            with self.subTest(comparison=comparison):
                self.assertFalse(comparison_supports_completeness(comparison))


class SQLSnapshotNormalizationTests(unittest.TestCase):
    def test_fixed_parameterized_query_scope_and_order(self):
        self.assertIn("conductor BETWEEN %s AND %s", SQL)
        self.assertIn('"absD"', SQL)
        self.assertIn("ORDER BY conductor, lmfdb_label", SQL)
        self.assertIn("COUNT(*)", COUNT_SQL)

    def test_exact_rational_and_rank_zero(self):
        out = normalize(row())
        self.assertEqual(out["j_invariant"], "-52893159101157376/11")
        self.assertEqual(out["rank"], 0)
        self.assertEqual(out["rank_status"], "certified")

    def test_analytic_rank_two_is_unresolved(self):
        out = normalize(row(analytic_rank=2, rank=2))
        self.assertIsNone(out["rank"])
        self.assertEqual(out["rank_status"], "unresolved")

    def test_disagreeing_rank_fields_are_unresolved(self):
        out = normalize(row(analytic_rank=1, rank=2))
        self.assertIsNone(out["rank"])
        self.assertEqual(out["rank_status"], "unresolved")

    def test_zero_j_denominator_is_rejected(self):
        with self.assertRaises(FreezeError):
            normalize(row(jinv=[1, 0]))

    def test_float_or_nonintegral_values_are_rejected(self):
        with self.assertRaises(FreezeError):
            exact_int(1.0, "float")
        with self.assertRaises(FreezeError):
            exact_int(Decimal("1.5"), "decimal")

    def test_boolean_is_not_accepted_as_integer(self):
        with self.assertRaises(FreezeError):
            exact_int(True, "boolean")

    def test_json_numeric_values_remain_exact(self):
        self.assertEqual(json_exact(Decimal("12345678901234567890.125")), "12345678901234567890.125")
        self.assertEqual(json_exact([Decimal("2"), Decimal("3")]), ["2", "3"])


if __name__ == "__main__":
    unittest.main()
