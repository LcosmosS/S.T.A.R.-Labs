import hashlib
import json
import os
import tempfile
import unittest
from pathlib import Path

from tools.acsc_collision_audit import (
    AuditInputError,
    audit_bytes,
    load_manifest,
    run_audit,
)


def record(label, *, conductor=11, disc=11, j="1728", rank=0,
           rank_status="certified", rank_method="exact descent bounds",
           rank_evidence="certificate:unit-test"):
    return {
        "label": label,
        "isogeny_class": label.split(".")[0] + ".a",
        "conductor": conductor,
        "abs_minimal_discriminant": disc,
        "j_invariant": j,
        "rank": rank,
        "rank_status": rank_status,
        "rank_method": rank_method,
        "rank_evidence": rank_evidence if rank_status == "certified" else None,
    }


def snapshot(records, *, complete=True):
    raw = b"".join(
        (json.dumps(item, sort_keys=True) + "\n").encode("utf-8")
        for item in records
    )
    manifest = {
        "dataset_name": "synthetic-unit-test",
        "source_url": "https://example.invalid/synthetic",
        "retrieved_utc": "2026-12-07T00:00:00Z",
        "conductor_min": 1,
        "conductor_max": 1000,
        "cohort_complete": complete,
        "completeness_basis": "synthetic fixture; not a mathematical catalog claim",
        "record_count": len(records),
        "sha256": hashlib.sha256(raw).hexdigest(),
    }
    return raw, manifest


class ExactCollisionAuditTests(unittest.TestCase):
    def test_exact_collision_between_distinct_isomorphism_classes(self):
        raw, manifest = snapshot([
            record("11.a1"),
            record("11.b1"),
        ])
        report = audit_bytes(raw, manifest)
        self.assertEqual(report["conclusion"], "COLLISION_FOUND_IN_OBSERVED_COHORT")
        self.assertEqual(report["summary"]["collision_pairs"], 1)
        self.assertEqual(
            report["collision_pairs"][0]["signature"]["j_invariant"], "1728"
        )

    def test_different_certified_ranks_are_not_a_collision(self):
        raw, manifest = snapshot([
            record("11.a1", rank=0),
            record("11.b1", rank=1),
        ])
        report = audit_bytes(raw, manifest)
        self.assertEqual(
            report["conclusion"], "NO_COLLISION_IN_DECLARED_COMPLETE_COHORT"
        )
        self.assertEqual(report["summary"]["collision_pairs"], 0)

    def test_unresolved_rank_in_candidate_group_is_inconclusive(self):
        raw, manifest = snapshot([
            record("11.a1", rank=0),
            record("11.b1", rank=None, rank_status="unresolved",
                   rank_method="rank not certified"),
        ])
        report = audit_bytes(raw, manifest)
        self.assertEqual(report["conclusion"], "INCONCLUSIVE")
        self.assertEqual(report["summary"]["unresolved_candidate_groups"], 1)

    def test_exact_rational_normalization_groups_equivalent_strings(self):
        raw, manifest = snapshot([
            record("11.a1", j="2/4"),
            record("11.b1", j="1/2"),
        ])
        report = audit_bytes(raw, manifest)
        self.assertEqual(report["conclusion"], "COLLISION_FOUND_IN_OBSERVED_COHORT")
        self.assertEqual(
            report["collision_pairs"][0]["signature"]["j_invariant"], "1/2"
        )

    def test_distinct_exact_rationals_do_not_merge(self):
        raw, manifest = snapshot([
            record("11.a1", j="1/2"),
            record("11.b1", j="500000000000000001/1000000000000000000"),
        ])
        report = audit_bytes(raw, manifest)
        self.assertEqual(
            report["conclusion"], "NO_COLLISION_IN_DECLARED_COMPLETE_COHORT"
        )

    def test_unresolved_rank_is_irrelevant_for_singleton_first_three_key(self):
        raw, manifest = snapshot([
            record("11.a1", rank=None, rank_status="unresolved",
                   rank_method="rank not certified"),
            record("14.a1", conductor=14, disc=28, j="-1", rank=None,
                   rank_status="unresolved", rank_method="rank not certified"),
        ])
        report = audit_bytes(raw, manifest)
        self.assertEqual(
            report["conclusion"], "NO_COLLISION_IN_DECLARED_COMPLETE_COHORT"
        )
        self.assertEqual(report["summary"]["candidate_groups"], 0)

    def test_incomplete_cohort_cannot_produce_no_collision_conclusion(self):
        raw, manifest = snapshot([record("11.a1")], complete=False)
        report = audit_bytes(raw, manifest)
        self.assertEqual(report["conclusion"], "INCONCLUSIVE")

    def test_duplicate_isomorphism_label_is_rejected(self):
        raw, manifest = snapshot([
            record("11.a1"),
            record("11.a1", conductor=14, disc=28, j="-1"),
        ])
        with self.assertRaisesRegex(AuditInputError, "duplicate"):
            audit_bytes(raw, manifest)

    def test_unresolved_rank_must_not_contain_a_rank_value(self):
        raw, manifest = snapshot([
            record("11.a1", rank=0, rank_status="unresolved",
                   rank_method="not certified"),
        ])
        with self.assertRaisesRegex(AuditInputError, "must be JSON null"):
            audit_bytes(raw, manifest)

    def test_manifest_snapshot_hash_is_enforced(self):
        raw, manifest = snapshot([record("11.a1")])
        manifest["sha256"] = "0" * 64
        with self.assertRaisesRegex(AuditInputError, "SHA-256 mismatch"):
            load_manifest_from_dict_for_test(raw, manifest)



    def test_collision_in_incomplete_cohort_takes_precedence(self):
        raw, manifest = snapshot([
            record("11.a1"),
            record("11.b1"),
        ], complete=False)
        report = audit_bytes(raw, manifest)
        self.assertEqual(
            report["conclusion"], "COLLISION_FOUND_IN_OBSERVED_COHORT"
        )

    def test_collision_takes_precedence_over_unresolved_other_candidate_group(self):
        raw, manifest = snapshot([
            record("11.a1", conductor=11, disc=11, j="1728", rank=0),
            record("11.b1", conductor=11, disc=11, j="1728", rank=0),
            record("14.a1", conductor=14, disc=28, j="-1", rank=0),
            record("14.b1", conductor=14, disc=28, j="-1", rank=None,
                   rank_status="unresolved", rank_method="rank not certified"),
        ])
        report = audit_bytes(raw, manifest)
        self.assertEqual(
            report["conclusion"], "COLLISION_FOUND_IN_OBSERVED_COHORT"
        )
        self.assertEqual(report["summary"]["unresolved_candidate_groups"], 1)
        self.assertEqual(report["summary"]["collision_pairs"], 1)

    def test_invalid_utf8_manifest_is_audit_input_error(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "manifest.json"
            path.write_bytes(b"\xff\xfe")
            with self.assertRaisesRegex(AuditInputError, "cannot read manifest"):
                load_manifest(path, b"")

    def test_output_cannot_overwrite_snapshot_or_manifest(self):
        raw, manifest = snapshot([record("11.a1")])
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            snapshot_path = root / "snapshot.jsonl"
            manifest_path = root / "manifest.json"
            snapshot_path.write_bytes(raw)
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

            for output_path, original in (
                (snapshot_path, raw),
                (manifest_path, manifest_path.read_bytes()),
            ):
                with self.subTest(output=str(output_path)):
                    with self.assertRaisesRegex(
                        AuditInputError, "must not identify"
                    ):
                        run_audit(snapshot_path, manifest_path, output_path)
                    self.assertEqual(output_path.read_bytes(), original)

    def test_output_rejects_symlink_and_hard_link_aliases(self):
        raw, manifest = snapshot([record("11.a1")])
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            snapshot_path = root / "snapshot.jsonl"
            manifest_path = root / "manifest.json"
            snapshot_path.write_bytes(raw)
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

            symlink_output = root / "snapshot-alias.jsonl"
            symlink_output.symlink_to(snapshot_path)
            with self.assertRaisesRegex(AuditInputError, "must not identify the snapshot"):
                run_audit(snapshot_path, manifest_path, symlink_output)

            hardlink_output = root / "manifest-alias.json"
            os.link(manifest_path, hardlink_output)
            with self.assertRaisesRegex(AuditInputError, "must not identify the manifest"):
                run_audit(snapshot_path, manifest_path, hardlink_output)

            self.assertEqual(snapshot_path.read_bytes(), raw)
            self.assertEqual(
                manifest_path.read_text(encoding="utf-8"), json.dumps(manifest)
            )

    def test_distinct_report_destination_remains_valid(self):
        raw, manifest = snapshot([record("11.a1")])
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            snapshot_path = root / "snapshot.jsonl"
            manifest_path = root / "manifest.json"
            report_path = root / "report.json"
            snapshot_path.write_bytes(raw)
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

            report = run_audit(snapshot_path, manifest_path, report_path)
            self.assertEqual(
                report["conclusion"], "NO_COLLISION_IN_DECLARED_COMPLETE_COHORT"
            )
            self.assertTrue(report_path.is_file())

def load_manifest_from_dict_for_test(raw, manifest):
    # Exercise the production manifest loader without writing temporary files.
    import tempfile
    from pathlib import Path

    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "manifest.json"
        path.write_text(json.dumps(manifest), encoding="utf-8")
        return load_manifest(path, raw)



if __name__ == "__main__":
    unittest.main()
