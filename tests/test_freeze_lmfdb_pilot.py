import unittest
from decimal import Decimal

from tools.freeze_lmfdb_pilot import (
    FreezeError, SQL, COUNT_SQL, SOURCE_URL, exact_int, json_exact, normalize,
    comparison_supports_completeness, completeness_basis, source_url_from_connection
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


class ManifestProvenanceTests(unittest.TestCase):
    def test_source_url_preserves_default_connection_url(self):
        database = {
            "host": "devmirror.lmfdb.xyz",
            "port": 5432,
            "database": "lmfdb",
        }
        self.assertEqual(source_url_from_connection(database), SOURCE_URL)

    def test_source_url_tracks_effective_overridden_connection_without_credentials(self):
        database = {
            "host": "postgres.internal.example",
            "port": 5544,
            "database": "lmfdb_replica",
            "user": "reader",
            "password": "must-not-appear",
        }
        source_url = source_url_from_connection(database)
        self.assertEqual(
            source_url,
            "postgresql://postgres.internal.example:5544/lmfdb_replica",
        )
        self.assertNotIn("reader", source_url)
        self.assertNotIn("must-not-appear", source_url)

    def test_source_url_brackets_ipv6_host(self):
        database = {"host": "2001:db8::1", "port": 5432, "database": "lmfdb"}
        self.assertEqual(
            source_url_from_connection(database),
            "postgresql://[2001:db8::1]:5432/lmfdb",
        )

    def test_completeness_basis_reflects_clean_comparison(self):
        comparison = {
            "status": "PASS_FULL_LABEL_AND_MODEL_MATCH",
            "missing_from_ecdata": [],
            "extra_in_ecdata": [],
            "model_or_conductor_mismatches": [],
        }
        basis = completeness_basis(comparison)
        self.assertIn("PASS_FULL_LABEL_AND_MODEL_MATCH", basis)
        self.assertIn("no missing/extra labels", basis)
        self.assertNotIn("completeness is not established", basis)

    def test_completeness_basis_reports_actual_discrepancies(self):
        comparison = {
            "status": "DISCREPANCY",
            "missing_from_ecdata": ["11.a1"],
            "extra_in_ecdata": ["11.a2", "14.a1"],
            "model_or_conductor_mismatches": [{"label": "15.a1"}],
        }
        basis = completeness_basis(comparison)
        self.assertIn("status=DISCREPANCY", basis)
        self.assertIn("missing labels=1", basis)
        self.assertIn("extra labels=2", basis)
        self.assertIn("model/conductor mismatches=1", basis)
        self.assertIn("cohort completeness is not established", basis)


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
