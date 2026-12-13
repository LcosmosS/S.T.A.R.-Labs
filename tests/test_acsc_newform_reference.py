from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

from tools.validate_acsc_newform_reference import (
    canonical_coefficients,
    curve_coefficients,
    git_blob_sha256,
    sha256,
    sturm_bound_weight_two,
    local_reduction_data,
    validate_reference,
    verify_pinned_inputs,
    main,
    REGISTRY_COLUMNS,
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
        "fricke_eigenval": -1,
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

    def test_empty_nebentypus_labels_are_rejected(self):
        cohort, row, raw, _ = fixture()
        record = json.loads(raw)
        record["char_orbit_label"] = ""
        changed_raw = (json.dumps(record, separators=(",", ":"), sort_keys=True) + "\n").encode("utf-8")
        changed_row = dict(row)
        changed_row["nebentypus_label"] = ""
        changed_row["source_sha256"] = sha256(changed_raw)
        with tempfile.TemporaryDirectory() as temp:
            source_dir = Path(temp)
            (source_dir / "32.a1.json").write_bytes(changed_raw)
            report = validate_reference(cohort, [changed_row], source_dir, expected_count=1)
        self.assertEqual(report["status"], "UNRESOLVED")
        self.assertIn("nebentypus labels must be nonempty", report["errors"][0]["error"])

    def test_git_blob_hash_uses_object_header(self):
        raw = b"abc"
        self.assertEqual(
            git_blob_sha256(raw),
            hashlib.sha256(b"blob 3\0abc").hexdigest(),
        )
        self.assertNotEqual(git_blob_sha256(raw), sha256(raw))

    def test_manifest_pins_all_three_inputs(self):
        cohort_raw = b'{"curves":[]}'
        scope_raw = b'{"scope":"frozen"}'
        registry_raw = (",".join(REGISTRY_COLUMNS) + "\n").encode("utf-8")
        manifest = {
            "target": {
                "cohort_path": "cohort.json",
                "cohort_git_blob_sha256": git_blob_sha256(cohort_raw),
                "target_scope_path": "target_scope.json",
                "target_scope_git_blob_sha256": git_blob_sha256(scope_raw),
            },
            "integrity": {
                "normalized_registry_path": "registry.csv",
                "normalized_registry_git_blob_sha256": git_blob_sha256(registry_raw),
                "normalized_registry_sha256": sha256(registry_raw),
            },
        }
        verify_pinned_inputs(
            manifest,
            cohort_path="cohort.json",
            cohort_raw=cohort_raw,
            target_scope_path="target_scope.json",
            target_scope_raw=scope_raw,
            registry_path="registry.csv",
            registry_raw=registry_raw,
        )
        with self.assertRaisesRegex(ValueError, "cohort Git-blob SHA-256 mismatch"):
            verify_pinned_inputs(
                manifest,
                cohort_path="cohort.json",
                cohort_raw=b'{"curves":[{}]}',
                target_scope_path="target_scope.json",
                target_scope_raw=scope_raw,
                registry_path="registry.csv",
                registry_raw=registry_raw,
            )

    def test_manifest_and_nested_containers_must_be_objects(self):
        cohort_raw = b'{"curves":[]}'
        scope_raw = b'{"scope":"frozen"}'
        registry_raw = (",".join(REGISTRY_COLUMNS) + "\\n").encode("utf-8")
        valid_target = {
            "cohort_path": "cohort.json",
            "cohort_git_blob_sha256": git_blob_sha256(cohort_raw),
            "target_scope_path": "target_scope.json",
            "target_scope_git_blob_sha256": git_blob_sha256(scope_raw),
        }
        valid_integrity = {
            "normalized_registry_path": "registry.csv",
            "normalized_registry_git_blob_sha256": git_blob_sha256(registry_raw),
            "normalized_registry_sha256": sha256(registry_raw),
        }
        manifests = [
            [],
            {"target": [], "integrity": valid_integrity},
            {"target": valid_target, "integrity": []},
        ]
        expected_messages = [
            "source manifest must be a JSON object",
            "source manifest target must be a JSON object",
            "source manifest integrity must be a JSON object",
        ]
        for manifest, message in zip(manifests, expected_messages):
            with self.subTest(message=message):
                with self.assertRaisesRegex(ValueError, message):
                    verify_pinned_inputs(
                        manifest,
                        cohort_path="cohort.json",
                        cohort_raw=cohort_raw,
                        target_scope_path="target_scope.json",
                        target_scope_raw=scope_raw,
                        registry_path="registry.csv",
                        registry_raw=registry_raw,
                    )

    def test_cli_overwrites_stale_success_report_with_unresolved(self):
        cohort, _, _, _ = fixture()
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            cohort_path = root / "cohort.json"
            scope_path = root / "target_scope.json"
            registry_path = root / "registry.csv"
            manifest_path = root / "manifest.json"
            output_path = root / "report.json"
            cohort_raw = (json.dumps(cohort) + "\n").encode("utf-8")
            scope_raw = b'{"scope":"synthetic test"}'
            registry_raw = (",".join(REGISTRY_COLUMNS) + "\n").encode("utf-8")
            cohort_path.write_bytes(cohort_raw)
            scope_path.write_bytes(scope_raw)
            registry_path.write_bytes(registry_raw)
            manifest = {
                "target": {
                    "cohort_path": str(cohort_path),
                    "cohort_git_blob_sha256": git_blob_sha256(cohort_raw),
                    "target_scope_path": str(scope_path),
                    "target_scope_git_blob_sha256": git_blob_sha256(scope_raw),
                },
                "integrity": {
                    "normalized_registry_path": str(registry_path),
                    "normalized_registry_git_blob_sha256": git_blob_sha256(registry_raw),
                    "normalized_registry_sha256": sha256(registry_raw),
                },
            }
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
            output_path.write_text('{"status":"FORM_LEVEL_MATCH_ONLY"}', encoding="utf-8")
            argv = [
                "validate_acsc_newform_reference.py",
                "--cohort", str(cohort_path),
                "--target-scope", str(scope_path),
                "--registry", str(registry_path),
                "--manifest", str(manifest_path),
                "--source-records-dir", str(root / "records"),
                "--output", str(output_path),
            ]
            with patch("sys.argv", argv):
                exit_code = main()
            report = json.loads(output_path.read_text(encoding="utf-8"))
            self.assertEqual(exit_code, 1)
            self.assertEqual(report["status"], "UNRESOLVED")
            self.assertIn("cohort must contain", report["errors"][0]["error"])


            # A syntactically valid JSON list is not a valid manifest object.
            manifest_path.write_text("[]", encoding="utf-8")
            output_path.write_text('{"status":"FORM_LEVEL_MATCH_ONLY"}', encoding="utf-8")
            with patch("sys.argv", argv):
                exit_code = main()
            report = json.loads(output_path.read_text(encoding="utf-8"))
            self.assertEqual(exit_code, 1)
            self.assertEqual(report["status"], "UNRESOLVED")
            self.assertIn("source manifest must be a JSON object", report["errors"][0]["error"])


if __name__ == "__main__":
    unittest.main()
