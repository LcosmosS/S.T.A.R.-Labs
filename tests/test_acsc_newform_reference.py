from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from tools.validate_acsc_newform_reference import (
    canonical_coefficients,
    curve_coefficients,
    sha256,
    sturm_bound_weight_two,
    local_reduction_data,
    validate_reference,
)


def fixture():
    # E: y^2 = x^3 - x, a global minimal model of conductor 32.
    ainvs = [0, 0, 0, -1, 0]
    bound = sturm_bound_weight_two(32)
    coefficients, local = curve_coefficients(ainvs, 32, bound)
    raw_record = {
        "label": "32.2.a.a",
        "char_orbit_label": "a",
        "level": 32,
        "weight": 2,
        "dim": 1,
        "char_order": 1,
        "char_degree": 1,
        "traces": coefficients,
    }
    raw = (json.dumps(raw_record, separators=(",", ":"), sort_keys=True) + "\n").encode("utf-8")
    record_sha = sha256(raw)
    fingerprint_primes = [3, 5, 7, 11, 13, 17, 19, 23, 29, 31]
    fingerprint_values = [
        local_reduction_data(ainvs, p)[2] for p in fingerprint_primes
    ]
    row = {
        "curve_label": "32.a1",
        "isogeny_class_label": "32.a",
        "newform_label": "32.2.a.a",
        "weight": "2",
        "nebentypus_label": "a",
        "level": "32",
        "root_number": "1",
        "good_prime_fingerprint_primes": ";".join(map(str, fingerprint_primes)),
        "good_prime_fingerprint_values": ";".join(map(str, fingerprint_values)),
        "sturm_bound": str(bound),
        "q_expansion_coefficient_range": f"1..{bound}",
        "q_expansion_through_sturm_sha256": sha256(canonical_coefficients(coefficients)),
        "level_source_id": "lmfdb-mf_newforms-test",
        "root_number_source_id": "fixture-root-number-source",
        "coefficient_source_id": "lmfdb-mf_newforms-test",
        "linkage_method": "exact-coefficients-through-sturm-bound",
        "source_manifest_id": "fixture-manifest",
        "source_url": "https://www.lmfdb.org/api/mf_newforms/fixture",
        "source_sha256": record_sha,
        "record_status": "SOURCE_RECORD_FROZEN",
        "notes": "Synthetic unit-test fixture; not repository evidence.",
    }
    cohort = {
        "curves": [{
            "label": "32.a1",
            "ainvs": ainvs,
            "core_signature": {
                "conductor": 32,
                "abs_minimal_discriminant": 64,
                "j_invariant": "1728",
                "rank": 0,
            },
        }]
    }
    return cohort, row, raw, local


class NewformReferenceTests(unittest.TestCase):
    def test_sturm_bound_exact_formula(self):
        self.assertEqual(sturm_bound_weight_two(32), 8)
        self.assertEqual(sturm_bound_weight_two(128), 32)
        self.assertEqual(sturm_bound_weight_two(192), 64)

    def test_exact_curve_coefficients_on_known_curve(self):
        coefficients, local = curve_coefficients([0, 0, 0, -1, 0], 32, 8)
        self.assertEqual(coefficients[0], 1)
        self.assertEqual(coefficients[1], 0)   # additive at 2
        self.assertEqual(coefficients[2], 0)   # p=3 is inert for CM by i
        self.assertEqual(coefficients[4], -2)  # a_5
        self.assertEqual(local[2]["reduction_class_from_supplied_model"], "additive")
        self.assertEqual(local[2]["p_minimality"], "NOT_CERTIFIED_BY_THIS_TOOL")

    def test_exact_sturm_match_is_only_form_level_match(self):
        cohort, row, raw, _ = fixture()
        with tempfile.TemporaryDirectory() as temp:
            source_dir = Path(temp)
            (source_dir / "32.a1.json").write_bytes(raw)
            report = validate_reference(cohort, [row], source_dir, expected_count=1)
        self.assertEqual(report["status"], "FORM_LEVEL_MATCH_ONLY")
        self.assertEqual(report["matched_curve_count"], 1)
        self.assertEqual(report["rows"][0]["status"], "FORM_LEVEL_MATCH_ONLY")
        self.assertIn("No p-minimality certificate", " ".join(report["non_claims"]))

    def test_source_hash_mismatch_fails_closed(self):
        cohort, row, raw, _ = fixture()
        bad = dict(row)
        bad["source_sha256"] = "0" * 64
        with tempfile.TemporaryDirectory() as temp:
            source_dir = Path(temp)
            (source_dir / "32.a1.json").write_bytes(raw)
            report = validate_reference(cohort, [bad], source_dir, expected_count=1)
        self.assertEqual(report["status"], "UNRESOLVED")
        self.assertIn("raw source response SHA-256 mismatch", report["errors"][0]["error"])

    def test_changed_newform_coefficient_fails_sturm_comparison(self):
        cohort, row, raw, _ = fixture()
        record = json.loads(raw)
        record["traces"][4] += 1
        changed_raw = (json.dumps(record, separators=(",", ":"), sort_keys=True) + "\n").encode("utf-8")
        changed_row = dict(row)
        changed_row["source_sha256"] = sha256(changed_raw)
        changed_row["q_expansion_through_sturm_sha256"] = sha256(
            canonical_coefficients(record["traces"])
        )
        with tempfile.TemporaryDirectory() as temp:
            source_dir = Path(temp)
            (source_dir / "32.a1.json").write_bytes(changed_raw)
            report = validate_reference(cohort, [changed_row], source_dir, expected_count=1)
        self.assertEqual(report["status"], "UNRESOLVED")
        self.assertIn("q-expansions disagree", report["errors"][0]["error"])

    def test_missing_curve_in_registry_is_not_accepted(self):
        cohort, row, raw, _ = fixture()
        other = dict(row)
        other["curve_label"] = "999.a1"
        with tempfile.TemporaryDirectory() as temp:
            source_dir = Path(temp)
            (source_dir / "32.a1.json").write_bytes(raw)
            with self.assertRaisesRegex(ValueError, "registry/cohort label mismatch"):
                validate_reference(cohort, [other], source_dir, expected_count=1)


if __name__ == "__main__":
    unittest.main()
