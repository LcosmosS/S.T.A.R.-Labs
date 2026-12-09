import json
import os
import tempfile
import unittest
import sys
from unittest.mock import patch
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

from tools.freeze_lmfdb_pilot import FreezeError, SQL, normalize, exact_int
from tools.run_acsc_lmfdb_pilot import (
    SnapshotVerificationError,
    ensure_output_is_distinct,
    execute,
    validate_cohort_declaration,
    weierstrass_invariants,
)
from tools.analyze_acsc_signature_fibers import main as analyze_signature_fibers_main


def row(analytic_rank=0, rank=0, jinv=None):
    return {
        "lmfdb_label":"11.a1", "lmfdb_iso":"11.a", "conductor":11, "absD":11,
        "jinv":jinv if jinv is not None else [Decimal("-52893159101157376"),Decimal("11")],
        "ainvs":[0,-1,1,-7820,-263580], "analytic_rank":analytic_rank, "rank":rank,
    }


class WeierstrassInvariantVerificationTests(unittest.TestCase):
    def test_lmfdb_11a1_exact_discriminant_and_j(self):
        out=weierstrass_invariants([0,-1,1,-7820,-263580])
        self.assertEqual(out["discriminant"],-11)
        self.assertEqual(out["abs_discriminant"],11)
        self.assertEqual(Fraction(out["j_invariant"]),Fraction(-52893159101157376,11))

    def test_nonminimal_example_is_distinguished(self):
        out=weierstrass_invariants([0,-1,1,-10,-20])
        self.assertIsInstance(out["discriminant"],int)
        self.assertNotEqual(out["abs_discriminant"],11)

    def test_bad_coefficients_and_singular_model_rejected(self):
        for values in ([0,0,0,0],[0,0,0,0.0,0],[0,0,0,0,0]):
            with self.subTest(values=values):
                with self.assertRaises(SnapshotVerificationError):
                    weierstrass_invariants(values)

class SQLNormalizerTests(unittest.TestCase):
    def test_exact_integer_and_rational_conversion(self):
        out=normalize(row())
        self.assertEqual(out["j_invariant"],"-52893159101157376/11")
        self.assertEqual(out["rank_status"],"certified")
        self.assertIn("ORDER BY conductor, lmfdb_label",SQL)

    def test_high_analytic_rank_and_disagreeing_claim_remain_unresolved(self):
        self.assertIsNone(normalize(row(2,2))["rank"])
        self.assertIsNone(normalize(row(1,2))["rank"])

    def test_invalid_j_denominator_and_float_are_rejected(self):
        with self.assertRaises(FreezeError):
            normalize(row(jinv=[1,0]))
        with self.assertRaises(FreezeError):
            exact_int(1.0,"float")

class ReportOutputSafetyTests(unittest.TestCase):
    def test_all_snapshot_and_reference_files_are_protected(self):
        with tempfile.TemporaryDirectory() as tmp:
            snapshot = Path(tmp) / "snapshot"
            protected_relpaths = (
                "curves.jsonl",
                "manifest.json",
                "source_rows.jsonl",
                "query.sql",
                "ecdata_comparison.json",
                "ecdata/ecdata_manifest.json",
                "ecdata/README.md",
                "ecdata/allcurves/allcurves.00000-09999",
            )
            for relpath in protected_relpaths:
                source = snapshot / relpath
                source.parent.mkdir(parents=True, exist_ok=True)
                source.write_text("protected", encoding="utf-8")
                with self.subTest(relpath=relpath):
                    with self.assertRaises(SnapshotVerificationError):
                        ensure_output_is_distinct(snapshot, source)

            external_output = Path(tmp) / "reports" / "audit_report.json"
            ensure_output_is_distinct(snapshot, external_output)

    def test_existing_hard_link_alias_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            snapshot = root / "snapshot"
            source = snapshot / "curves.jsonl"
            source.parent.mkdir(parents=True)
            source.write_text("snapshot", encoding="utf-8")
            alias = root / "report.json"
            os.link(source, alias)
            with self.assertRaises(SnapshotVerificationError):
                ensure_output_is_distinct(snapshot, alias)

    def test_existing_symlink_alias_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            snapshot = root / "snapshot"
            source = snapshot / "ecdata_comparison.json"
            source.parent.mkdir(parents=True)
            source.write_text("comparison", encoding="utf-8")
            alias = root / "report.json"
            alias.symlink_to(source)
            with self.assertRaises(SnapshotVerificationError):
                ensure_output_is_distinct(snapshot, alias)

    def test_corrupt_snapshot_writes_inconclusive_without_old_witnesses(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            snapshot = root / "snapshot"
            required = (
                "curves.jsonl",
                "manifest.json",
                "source_rows.jsonl",
                "query.sql",
                "ecdata/ecdata_manifest.json",
            )
            for relpath in required:
                path = snapshot / relpath
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("present", encoding="utf-8")

            output = root / "reports" / "audit_report.json"
            with patch(
                "tools.run_acsc_lmfdb_pilot.verify_snapshot",
                side_effect=FreezeError("normalization mismatch"),
            ):
                report = execute(snapshot, output)

            saved = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(report["experiment_status"], "INCONCLUSIVE")
            self.assertEqual(report["conclusion"], "INCONCLUSIVE")
            self.assertEqual(saved["experiment_status"], "INCONCLUSIVE")
            self.assertNotIn("collision_pairs", saved)
            self.assertNotIn("summary", saved)
            self.assertIn("normalization mismatch", saved["reason"])


class CohortDeclarationTests(unittest.TestCase):
    def test_incomplete_declared_cohort_is_valid_for_positive_witness_search(self):
        manifest = {
            "conductor_min": 1,
            "conductor_max": 1000,
            "cohort_complete": False,
        }
        self.assertFalse(validate_cohort_declaration(manifest))

    def test_complete_declared_cohort_is_preserved(self):
        manifest = {
            "conductor_min": 1,
            "conductor_max": 1000,
            "cohort_complete": True,
        }
        self.assertTrue(validate_cohort_declaration(manifest))

    def test_invalid_bounds_or_non_boolean_completeness_are_rejected(self):
        invalid_manifests = (
            {"conductor_min": 1, "conductor_max": 999, "cohort_complete": True},
            {"conductor_min": 1, "conductor_max": 1000, "cohort_complete": "false"},
        )
        for manifest in invalid_manifests:
            with self.subTest(manifest=manifest):
                with self.assertRaises(SnapshotVerificationError):
                    validate_cohort_declaration(manifest)


class PreflightTests(unittest.TestCase):
    def test_missing_snapshot_is_explicitly_not_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            out=root/"report.json"
            report=execute(root/"snapshot",out)
            self.assertEqual(report["experiment_status"],"BLOCKED_MISSING_SNAPSHOT")
            self.assertEqual(report["conclusion"],"NOT_RUN")
            self.assertTrue(out.is_file())



class ReportSemanticsTests(unittest.TestCase):
    def test_success_report_replaces_generic_classifier_limitations(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            snapshot = root / "snapshot"
            required = (
                "curves.jsonl",
                "manifest.json",
                "source_rows.jsonl",
                "query.sql",
                "ecdata/ecdata_manifest.json",
            )
            for relpath in required:
                path = snapshot / relpath
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("present", encoding="utf-8")

            output = root / "reports" / "audit_report.json"
            classifier_result = {
                "protocol_id": "ACSC-EXP-COLLISION-001",
                "experiment_status": "COMPLETED",
                "conclusion": "COLLISION_FOUND_IN_OBSERVED_COHORT",
                "summary": {"collision_pairs": 1},
                "collision_pairs": [{"left_label": "32.a1", "right_label": "32.a2"}],
                "limitations": [
                    "The program does not certify algebraic ranks or verify source invariants.",
                    "A collision conclusion requires independent validation of the two labels and all signature coordinates.",
                ],
            }
            verification = {
                "weierstrass_invariants_verified": 5113,
                "ecdata_cross_check": {"comparison_status": "PASS_FULL_LABEL_AND_MODEL_MATCH"},
            }
            with patch(
                "tools.run_acsc_lmfdb_pilot.verify_snapshot",
                return_value=(b"verified snapshot", {}, verification),
            ), patch(
                "tools.run_acsc_lmfdb_pilot.audit_bytes",
                return_value=classifier_result,
            ):
                report = execute(snapshot, output)

            saved = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(report["experiment_status"], "COMPLETED")
            self.assertEqual(saved["limitations"], report["limitations"])
            self.assertTrue(any("recomputed Weierstrass" in item for item in report["limitations"]))
            self.assertTrue(any("does not independently compute algebraic ranks" in item for item in report["limitations"]))
            self.assertTrue(any("replication lag are not measured" in item for item in report["limitations"]))
            self.assertFalse(any("does not certify algebraic ranks or verify source invariants" in item for item in report["limitations"]))
            self.assertFalse(any("requires independent validation of the two labels" in item for item in report["limitations"]))

class FullSnapshotSignatureFiberIntegrationTests(unittest.TestCase):
    def test_full_snapshot_fiber_analysis_matches_pilot_report(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "signature_fiber_analysis.json"
            argv = [
                "analyze_acsc_signature_fibers.py",
                "--snapshot", str(root / "data/ACSC-COLLISION-001/curves.jsonl"),
                "--manifest", str(root / "data/ACSC-COLLISION-001/manifest.json"),
                "--audit-report", str(root / "reports/ACSC-COLLISION-001/audit_report.json"),
                "--output", str(output),
            ]
            with patch.object(sys, "argv", argv):
                self.assertEqual(analyze_signature_fibers_main(), 0)
            self.assertTrue(output.is_file())
            analysis = json.loads(output.read_text(encoding="utf-8"))
            summary = analysis["summary"]
            self.assertEqual(analysis["protocol_id"], "ACSC-EXP-COLLISION-001")
            self.assertRegex(analysis["source_snapshot_sha256"], r"^[0-9a-f]{64}$")
            self.assertEqual(summary["records"], 5113)
            self.assertEqual(summary["certified_rank_records"], 5095)
            self.assertEqual(summary["unresolved_rank_records"], 18)
            self.assertEqual(summary["core_signature_fiber_size_distribution_scope"], "certified_rank_records_only")
            self.assertEqual(summary["certified_core_distribution_records_accounted_for"], 5095)
            self.assertEqual(summary["core_signature_distribution_excluded_unresolved_rank_records"], 18)
            self.assertEqual(summary["unresolved_rank_records_in_singleton_first_three_groups"], 18)
            self.assertEqual(summary["unresolved_rank_records_in_non_singleton_first_three_groups"], 0)
            self.assertEqual(summary["distinct_first_three_coordinate_groups"], 4896)
            self.assertEqual(summary["candidate_fibers"], 217)
            self.assertEqual(summary["collision_fibers"], 111)
            self.assertEqual(summary["rank_separated_fibers"], 106)
            self.assertEqual(summary["unresolved_fibers"], 0)
            self.assertEqual(summary["same_isogeny_class_collision_pairs"], 5)
            self.assertEqual(summary["different_isogeny_class_collision_pairs"], 106)
            self.assertEqual(summary["maximum_first_three_fiber_size"], 2)
            self.assertEqual(summary["maximum_core_signature_fiber_size"], 2)
            self.assertEqual(summary["first_three_fiber_size_distribution"], {"1": 4679, "2": 217})
            self.assertEqual(summary["core_signature_fiber_size_distribution"], {"1": 4873, "2": 111})
            self.assertEqual(summary["rank_separated_split_distribution"], {"0:1": 106})
            self.assertFalse(analysis["local_refinement"]["separates_any_observed_candidate_fiber"])


def load_tests(loader, standard_tests, pattern):
    """Also run the dedicated fiber unit tests through the existing PR CI entry point."""
    from test_acsc_signature_fibers import SignatureFiberTests
    suite = unittest.TestSuite()
    suite.addTests(standard_tests)
    suite.addTests(loader.loadTestsFromTestCase(SignatureFiberTests))
    return suite

if __name__=="__main__":
    unittest.main()
