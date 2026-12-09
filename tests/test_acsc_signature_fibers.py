import hashlib
import json
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

from tools.analyze_acsc_signature_fibers import FiberAnalysisError, analyze_records, analyze_snapshot


def record(label, *, rank=0, rank_status="certified", j="1728", iso=None):
    return {
        "label": label,
        "isogeny_class": iso or label.rsplit(".", 1)[0],
        "conductor": 32,
        "abs_minimal_discriminant": 512,
        "j": Fraction(j),
        "j_invariant": j,
        "rank": rank if rank_status == "certified" else None,
        "rank_status": rank_status,
        "rank_method": "unit-test rule" if rank_status == "certified" else "unresolved",
        "rank_evidence": "unit-test evidence" if rank_status == "certified" else None,
    }


class SignatureFiberTests(unittest.TestCase):
    def test_equal_exact_four_coordinate_key_is_collision(self):
        result = analyze_records([record("32.a1"), record("32.a2")])
        self.assertEqual(result["summary"]["candidate_fibers"], 1)
        self.assertEqual(result["summary"]["collision_fibers"], 1)
        self.assertEqual(result["summary"]["collision_pairs"], 1)
        self.assertEqual(result["collision_pairs"][0]["isogeny_relation"], "same_isogeny_class")

    def test_different_rank_splits_candidate_fiber(self):
        result = analyze_records([
            record("96.a3", rank=0, iso="96.a"),
            record("96.b3", rank=1, iso="96.b"),
        ])
        self.assertEqual(result["summary"]["rank_separated_fibers"], 1)
        self.assertEqual(result["summary"]["collision_pairs"], 0)
        self.assertEqual(result["summary"]["rank_separated_split_distribution"], {"0:1": 1})

    def test_unresolved_rank_is_not_treated_as_collision_or_separation(self):
        result = analyze_records([
            record("11.a1", rank=0),
            record("11.b1", rank_status="unresolved"),
        ])
        self.assertEqual(result["summary"]["unresolved_fibers"], 1)
        self.assertEqual(result["summary"]["collision_pairs"], 0)

    def test_exact_rational_values_are_canonicalized(self):
        result = analyze_records([record("11.a1", j="2/4"), record("11.b1", j="1/2")])
        self.assertEqual(result["summary"]["collision_pairs"], 1)
        self.assertEqual(result["candidate_fibers"][0]["key_first_three"]["j_invariant"], "1/2")

    def test_local_refinement_cannot_separate_fixed_n_and_d(self):
        result = analyze_records([record("11.a1"), record("11.b1", rank=1)])
        self.assertEqual(result["local_refinement"]["candidate_fibers_with_identical_local_refinement"], 1)
        self.assertFalse(result["local_refinement"]["separates_any_observed_candidate_fiber"])

    def test_duplicate_labels_are_rejected(self):
        with self.assertRaisesRegex(FiberAnalysisError, "duplicate"):
            analyze_records([record("32.a1"), record("32.a1")])

    def test_snapshot_hash_and_audit_summary_are_cross_checked(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            snapshot, manifest_path, audit_path = root / "curves.jsonl", root / "manifest.json", root / "audit.json"
            raw_records = [
                {key: value for key, value in item.items() if key != "j"}
                for item in (record("32.a1"), record("32.a2"))
            ]
            raw = b"".join(
                (json.dumps(item, sort_keys=True) + "\n").encode()
                for item in raw_records
            )
            snapshot.write_bytes(raw)
            digest = hashlib.sha256(raw).hexdigest()
            manifest_path.write_text(json.dumps({"sha256": digest, "record_count": 2}), encoding="utf-8")
            audit = {
                "protocol_id": "ACSC-EXP-COLLISION-001",
                "experiment_status": "COMPLETED",
                "conclusion": "COLLISION_FOUND_IN_OBSERVED_COHORT",
                "dataset": {"sha256": digest, "record_count": 2},
                "summary": {
                    "records": 2, "distinct_first_three_coordinate_groups": 1,
                    "candidate_groups": 1, "collision_pairs": 1,
                    "unresolved_candidate_groups": 0,
                },
                "collision_pairs": [{
                    "left_label": "32.a1", "right_label": "32.a2",
                    "signature": {
                        "conductor": 32, "abs_minimal_discriminant": 512,
                        "j_invariant": "1728", "rank": 0,
                    },
                }],
            }
            audit_path.write_text(json.dumps(audit), encoding="utf-8")
            result = analyze_snapshot(snapshot, manifest_path, audit_path)
            self.assertEqual(result["summary"]["collision_pairs"], 1)
            audit["summary"]["collision_pairs"] = 0
            audit_path.write_text(json.dumps(audit), encoding="utf-8")
            with self.assertRaisesRegex(FiberAnalysisError, "differs from audit report"):
                analyze_snapshot(snapshot, manifest_path, audit_path)


if __name__ == "__main__":
    unittest.main()
