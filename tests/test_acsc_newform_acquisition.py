from __future__ import annotations
import json
import unittest
from decimal import Decimal
from urllib.parse import parse_qs,urlparse
from tools.acquire_acsc_newform_records import (
    git_blob_sha256,
    normalize_sql_newform_row,
    query_url,
    verify_frozen_acquisition_inputs,
)

class NewformAcquisitionTests(unittest.TestCase):
    def test_api_integer_prefix_syntax(self):
        query=parse_qs(urlparse(query_url(128,200)).query)
        self.assertEqual(query["level"],["i128"])
        self.assertEqual(query["weight"],["i2"])
        self.assertEqual(query["char_order"],["i1"])
        self.assertEqual(query["char_degree"],["i1"])
        self.assertEqual(query["dim"],["i1"])
        self.assertEqual(query["_format"],["json"])
        self.assertEqual(query["_offset"],["200"])
    def test_sql_row_normalization_preserves_exact_integer_coefficients(self):
        row={"label":"11.2.a.a","level":11,"weight":2,"dim":1,"char_orbit_label":"a","char_order":1,"char_degree":1,"fricke_eigenval":-1,"traces":[Decimal(1),Decimal(1),Decimal(-2),Decimal(1)]}
        record,raw=normalize_sql_newform_row(row)
        self.assertEqual(record["traces"],[1,1,-2,1])
        self.assertEqual(record["fricke_eigenval"],-1)
        self.assertEqual(json.loads(raw.decode("utf-8")),record)
        self.assertTrue(raw.endswith(b"\n"))
    def test_sql_row_normalization_rejects_nonintegral_traces(self):
        row={"label":"11.2.a.a","level":11,"weight":2,"dim":1,"char_orbit_label":"a","char_order":1,"char_degree":1,"fricke_eigenval":-1,"traces":[Decimal("1.5")]}
        with self.assertRaisesRegex(ValueError,"not integral"):
            normalize_sql_newform_row(row)

    def test_frozen_template_pins_accept_only_exact_cohort_and_scope_bytes(self):
        cohort_raw = b'{"curves":[{"label":"32.a1"}]}'
        scope_raw = b'{"expected_counts":{"rational_isomorphism_classes":222}}'
        manifest = {
            "target": {
                "cohort_path": "data/ACSC-TORSION-001/representative_cohort.json",
                "cohort_git_blob_sha256": git_blob_sha256(cohort_raw),
                "target_scope_path": "data/ACSC-TAMAGAWA-001/target_scope.json",
                "target_scope_git_blob_sha256": git_blob_sha256(scope_raw),
                "expected_curve_rows": 222,
            }
        }
        expected = verify_frozen_acquisition_inputs(
            manifest,
            cohort_path="data/ACSC-TORSION-001/representative_cohort.json",
            cohort_raw=cohort_raw,
            target_scope_path="data/ACSC-TAMAGAWA-001/target_scope.json",
            target_scope_raw=scope_raw,
        )
        self.assertEqual(expected, 222)

        # A unique-label substitution must fail even when a caller could still
        # present a 222-row cohort: the acquisition layer is pinned to bytes,
        # not merely to row count and label uniqueness.
        with self.assertRaisesRegex(ValueError, "frozen cohort Git-blob SHA-256 mismatch"):
            verify_frozen_acquisition_inputs(
                manifest,
                cohort_path="data/ACSC-TORSION-001/representative_cohort.json",
                cohort_raw=cohort_raw + b" ",
                target_scope_path="data/ACSC-TAMAGAWA-001/target_scope.json",
                target_scope_raw=scope_raw,
            )

        with self.assertRaisesRegex(ValueError, "frozen target scope Git-blob SHA-256 mismatch"):
            verify_frozen_acquisition_inputs(
                manifest,
                cohort_path="data/ACSC-TORSION-001/representative_cohort.json",
                cohort_raw=cohort_raw,
                target_scope_path="data/ACSC-TAMAGAWA-001/target_scope.json",
                target_scope_raw=scope_raw + b" ",
            )

    def test_frozen_acquisition_rejects_wrong_input_path(self):
        raw = b"{}"
        manifest = {
            "target": {
                "cohort_path": "cohort.json",
                "cohort_git_blob_sha256": git_blob_sha256(raw),
                "target_scope_path": "scope.json",
                "target_scope_git_blob_sha256": git_blob_sha256(raw),
                "expected_curve_rows": 222,
            }
        }
        with self.assertRaisesRegex(ValueError, "cohort_path differs"):
            verify_frozen_acquisition_inputs(
                manifest,
                cohort_path="replacement.json",
                cohort_raw=raw,
                target_scope_path="scope.json",
                target_scope_raw=raw,
            )

    def test_acquisition_rejects_non_object_manifest(self):
        with self.assertRaisesRegex(ValueError, "source manifest must be a JSON object"):
            verify_frozen_acquisition_inputs(
                [],
                cohort_path="cohort.json",
                cohort_raw=b"{}",
                target_scope_path="scope.json",
                target_scope_raw=b"{}",
            )


if __name__=="__main__": unittest.main()
