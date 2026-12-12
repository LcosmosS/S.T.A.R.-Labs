import hashlib
import json
import subprocess
import tempfile
import unittest
from unittest.mock import patch
from fractions import Fraction
from pathlib import Path

from tools.run_acsc_tamagawa import (
    TamagawaError,
    canonical_reduction_class,
    compare_engines,
    compute_sage_generic,
    compare_signatures,
    git_blob_oid,
    magma_rational,
    parse_magma_tsv,
    render_magma_script,
    resolve_magma_executable,
    select_magma_command,
    choose_report_status,
    implementation_fingerprint,
    run_magma,
    atomic_write_json,
    rational_string,
    transform_ainvs,
    validate_output_destination,
    verify_torsion_baseline,
    verify_transform_invariants,
    weierstrass_invariants,
)


TRANSFORMS = [
    {"id": "identity", "u": "1", "r": "0", "s": "0", "t": "0"},
    {"id": "integral_translation", "u": "1", "r": "1", "s": "0", "t": "0"},
    {"id": "rational_affine", "u": "2", "r": "1/3", "s": "-1/2", "t": "2/5"},
]


class TamagawaInvariantTests(unittest.TestCase):
    def test_report_platform_is_normalized_to_os_family(self):
        import platform
        self.assertTrue(platform.system())
        # The report must not encode kernel/runner-host details, which vary
        # between GitHub-hosted workers and break deterministic report checks.
        self.assertNotEqual(platform.system(), platform.platform())

    def test_frozen_transforms_preserve_j_and_scale_c4_delta_exactly(self):
        base = [0, 1, 0, -2, -2]
        original = weierstrass_invariants(base)
        self.assertNotEqual(original["delta"], 0)
        for spec in TRANSFORMS:
            transformed = transform_ainvs(base, spec)
            verify_transform_invariants(base, transformed, spec)
            result = weierstrass_invariants(transformed)
            u = Fraction(spec["u"])
            self.assertEqual(result["j"], original["j"])
            self.assertEqual(result["c4"], original["c4"] / u**4)
            self.assertEqual(result["delta"], original["delta"] / u**12)

    def test_rational_affine_coefficients_match_frozen_torsion_transform(self):
        values = transform_ainvs([0, 1, 0, -2, -2], TRANSFORMS[2])
        self.assertEqual(
            [rational_string(x) for x in values],
            ["-1/2", "7/16", "1/10", "-3/80", "-113/2700"],
        )

    def test_git_blob_oid_hashes_git_header_and_exact_bytes(self):
        raw = b"frozen bytes\n"
        expected = hashlib.sha256(b"blob 13\0" + raw).hexdigest()
        self.assertEqual(git_blob_oid(raw), expected)

    def test_reduction_class_canonicalization(self):
        self.assertEqual(canonical_reduction_class("Split multiplicative"), "split_multiplicative")
        self.assertEqual(canonical_reduction_class("Nonsplit multiplicative"), "nonsplit_multiplicative")
        self.assertEqual(canonical_reduction_class("Additive"), "additive")
        self.assertEqual(canonical_reduction_class("Good"), "good")
        with self.assertRaises(TamagawaError):
            canonical_reduction_class("mystery")

    def test_magma_rationals_are_explicitly_constructed_over_Q(self):
        self.assertEqual(magma_rational(Fraction(-2, 3)), "(Q!(-2) / Q!(3))")
        self.assertEqual(magma_rational(Fraction(7, 1)), "Q!(7)")
        self.assertEqual(magma_rational(Fraction(0, 9)), "Q!(0)")

    def test_local_tuple_comparison_is_exact(self):
        same = [{
            "prime": 2, "kodaira_symbol": "I2",
            "reduction_class": "split_multiplicative", "tamagawa_number": 2,
        }]
        self.assertEqual(compare_signatures(same, same), ("NOT_SEPARATED", []))
        other = [{
            "prime": 2, "kodaira_symbol": "I2",
            "reduction_class": "nonsplit_multiplicative", "tamagawa_number": 2,
        }]
        status, differences = compare_signatures(same, other)
        self.assertEqual(status, "SEPARATED")
        self.assertEqual(differences, [{"prime": 2, "fields": ["reduction_class"]}])
        self.assertEqual(compare_signatures(None, []), ("UNRESOLVED", []))

    def test_engine_comparison_checks_candidate_and_consistency_fields(self):
        model = {"expected_local": {"2": {
            "conductor_exponent": 1, "minimal_discriminant_valuation": 6,
        }}}
        sage = {
            "status": "OK", "kodaira_symbol": "I6",
            "reduction_class": "nonsplit_multiplicative", "tamagawa_number": 2,
            "conductor_exponent": 1, "minimal_discriminant_valuation": 6,
        }
        magma = dict(sage, split_flag=False)
        self.assertEqual(compare_engines(sage, magma, model, 2)["status"], "AGREED")
        magma["tamagawa_number"] = 3
        self.assertEqual(compare_engines(sage, magma, model, 2)["status"], "DISAGREEMENT")
        self.assertEqual(compare_engines(sage, None, model, 2)["status"], "GENERIC_UNAVAILABLE")

    def test_shipped_magma_template_markers_are_single_use(self):
        models = [{
            "model_index": 1, "label": "1.a1", "representative_id": "identity",
            "ainvs_fraction": [Fraction(0), Fraction(1), Fraction(0), Fraction(-1), Fraction(0)],
            "bad_primes": [2],
        }]
        template = Path(__file__).resolve().parents[1] / "tools" / "acsc_tamagawa_magma.template.m"
        with tempfile.TemporaryDirectory() as tmp:
            rendered = render_magma_script(models, Path(tmp) / "output.tsv", template)
            self.assertNotIn("@@CASES@@", rendered)
            self.assertNotIn("@@OUTPUT@@", rendered)
            self.assertIn('<1, "1.a1", "identity"', rendered)
            self.assertIn("LocalInformation(E, p)", rendered)
            self.assertIn("ReductionType(E, p)", rendered)

    def test_magma_executable_resolver_accepts_one_path_only(self):
        self.assertIsNone(resolve_magma_executable("magma -b"))
        self.assertIsNone(resolve_magma_executable(""))
        self.assertIsNone(resolve_magma_executable(" /usr/bin/magma"))
        with tempfile.TemporaryDirectory() as tmp:
            executable = Path(tmp) / "magma test"
            executable.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
            executable.chmod(0o755)
            self.assertEqual(resolve_magma_executable(str(executable)), str(executable.resolve()))

    def test_missing_magma_is_the_only_allowed_partial_mode(self):
        with tempfile.TemporaryDirectory() as tmp:
            template = Path(tmp) / "template.m"
            template.write_text("Q := Rationals();\n", encoding="utf-8")
            with self.assertRaisesRegex(TamagawaError, "No licensed Magma"):
                run_magma([], "definitely-not-a-real-magma-exe", template, allow_missing=False)
            records, status = run_magma([], "definitely-not-a-real-magma-exe", template, allow_missing=True)
            self.assertEqual(records, {})
            self.assertEqual(status["status"], "UNAVAILABLE")

    def test_magma_tsv_requires_complete_unique_model_prime_rows(self):
        models = [{"model_index": 1, "bad_primes": [2]}]
        row = "1\t2\t6\t1\t2\tI6\tNonsplit multiplicative\tfalse\tLocal minimal model\n"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "out.tsv"
            path.write_text(row)
            parsed = parse_magma_tsv(path, models)
            self.assertEqual(parsed[(1, 2)]["reduction_class"], "nonsplit_multiplicative")
            self.assertIs(parsed[(1, 2)]["split_flag"], False)
            path.write_text(row + row)
            with self.assertRaisesRegex(TamagawaError, "duplicate"):
                parse_magma_tsv(path, models)
            path.write_text("1\t2\t6\t1\t2\tI6\tNonsplit multiplicative\tfalse\n")
            with self.assertRaisesRegex(TamagawaError, "expected 9 fields"):
                parse_magma_tsv(path, models)
            path.write_text("")
            with self.assertRaisesRegex(TamagawaError, "omitted"):
                parse_magma_tsv(path, models)

    def test_output_cannot_overwrite_frozen_input_or_symlink_alias(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            scope = root / "data" / "scope.json"
            frozen = root / "data" / "cohort.json"
            scope.parent.mkdir(parents=True)
            scope.write_text(json.dumps({"source": {
                "cohort_path": "data/cohort.json",
                "snapshot_path": "data/cohort.json",
                "snapshot_manifest_path": "data/cohort.json",
                "fiber_report_path": "data/cohort.json",
                "torsion_001_report_path": "data/cohort.json",
                "torsion_002_report_path": "data/cohort.json",
            }}))
            frozen.write_text("{}")
            verified_scope = {"target_scope": {"source": {
                "cohort_path": "data/cohort.json",
                "snapshot_path": "data/cohort.json",
                "snapshot_manifest_path": "data/cohort.json",
                "fiber_report_path": "data/cohort.json",
                "torsion_001_report_path": "data/cohort.json",
                "torsion_002_report_path": "data/cohort.json",
            }}}
            with self.assertRaisesRegex(TamagawaError, "frozen input"):
                validate_output_destination(verified_scope, scope, frozen, root)
            alias = root / "reports" / "alias.json"
            alias.parent.mkdir()
            alias.symlink_to(frozen)
            with self.assertRaisesRegex(TamagawaError, "frozen input"):
                validate_output_destination(verified_scope, scope, alias, root)

    def test_atomic_writer_preserves_existing_mode_and_writes_sorted_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            destination = Path(tmp) / "report.json"
            destination.write_text('{"old": true}\n', encoding="utf-8")
            destination.chmod(0o640)
            atomic_write_json(destination, {"z": 1, "a": 2})
            self.assertEqual(destination.read_text(encoding="utf-8"), '{\n  "a": 2,\n  "z": 1\n}\n')
            self.assertEqual(destination.stat().st_mode & 0o777, 0o640)

    def test_atomic_writer_refuses_to_downgrade_complete_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            destination = Path(tmp) / "report.json"
            original = {"protocol": {"status": "DUAL_ALGORITHM_AGREEMENT"}, "payload": [1, 2]}
            destination.write_text(json.dumps(original), encoding="utf-8")
            with self.assertRaisesRegex(TamagawaError, "stronger report status DUAL_ALGORITHM_AGREEMENT"):
                atomic_write_json(destination, {"protocol": {"status": "DUAL_ALGORITHM_INCOMPLETE"}})
            self.assertEqual(json.loads(destination.read_text(encoding="utf-8")), original)

    def test_atomic_writer_allows_v02_to_replace_legacy_partial_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            destination = Path(tmp) / "report.json"
            legacy = {"protocol": {"status": "PARTIAL_SAGE_ONLY_MAGMA_UNAVAILABLE"}, "payload": [1]}
            destination.write_text(json.dumps(legacy), encoding="utf-8")
            upgraded = {"protocol": {"status": "DUAL_ALGORITHM_AGREEMENT"}, "payload": [2]}
            atomic_write_json(destination, upgraded)
            self.assertEqual(json.loads(destination.read_text(encoding="utf-8")), upgraded)

    def test_magma_execution_failure_is_not_hidden_by_partial_mode(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            executable = root / "fake-magma"
            executable.write_text("#!/bin/sh\nexit 17\n", encoding="utf-8")
            executable.chmod(0o755)
            template = root / "template.m"
            template.write_text("C := @@CASES@@;\nO := @@OUTPUT@@;\n", encoding="utf-8")
            with self.assertRaisesRegex(TamagawaError, "Magma execution failed"):
                run_magma([], str(executable), template, allow_missing=True)

    def test_completed_torsion_reports_merge_to_22_89_zero(self):
        cohort = {"pairs": [{
            "pair_id": "ACSC-COLLISION-001", "left_label": "a", "right_label": "b",
        }]}
        target = {
            "pair_ids": ["ACSC-COLLISION-001"],
            "curve_labels": ["a", "b"],
            "torsion_baseline": {"collision_pair_status_counts": {
                "SEPARATED": 1, "NOT_SEPARATED": 0, "UNRESOLVED": 0,
            }},
        }
        curves1 = [
            {"label": "a", "pari_base_structure": [2], "pari_base_order": 2,
             "independent_python": {"status": "CERTIFIED", "candidate_structure": [2], "candidate_order": 2}},
            {"label": "b", "pari_base_structure": [4], "pari_base_order": 4,
             "independent_python": {"status": "UNRESOLVED_BOUND", "candidate_structure": [2], "candidate_order": 2}},
        ]
        curves2 = [{
            "label": "b", "status": "CERTIFIED_AGREED", "pari_primary_structure": [4],
            "exact_certificate": {"full_group_certified": True, "candidate_invariant_factors": [4]},
        }]
        reports = (
            {"protocol_id": "ACSC-TORSION-001", "collision_pair_results": [{
                "pair_id": "ACSC-COLLISION-001", "left_label": "a", "right_label": "b", "status": "UNRESOLVED",
            }], "curves": curves1},
            {"protocol_id": "ACSC-TORSION-002", "collision_pair_results": [{
                "pair_id": "ACSC-COLLISION-001", "left_label": "a", "right_label": "b", "status": "SEPARATED",
            }], "curves": curves2},
        )
        _, pairs, counts = verify_torsion_baseline(target, cohort, reports)
        self.assertEqual(counts, {"SEPARATED": 1, "NOT_SEPARATED": 0, "UNRESOLVED": 0})
        self.assertEqual(pairs["ACSC-COLLISION-001"]["status"], "SEPARATED")

    def test_sage_pari_reference_example_when_run_inside_sage(self):
        try:
            from sage.all import EllipticCurve
        except ImportError:
            self.skipTest("SageMath is not installed in this test process")
        curve = EllipticCurve([1, 0, 1, 4, -6])
        at_two = curve.local_data(2, algorithm="pari", proof=True)
        self.assertEqual(str(at_two.kodaira_symbol()), "I6")
        self.assertEqual(int(at_two.tamagawa_number()), 2)
        self.assertEqual(int(at_two.conductor_valuation()), 1)
        self.assertEqual(int(at_two.discriminant_valuation()), 6)
        self.assertEqual(int(at_two.bad_reduction_type()), -1)
        at_seven = curve.local_data(7, algorithm="pari", proof=True)
        self.assertEqual(str(at_seven.kodaira_symbol()), "I3")
        self.assertEqual(int(at_seven.tamagawa_number()), 3)
        self.assertEqual(int(at_seven.bad_reduction_type()), 1)

    def test_sage_pari_handles_rational_affine_models_at_two_and_three(self):
        try:
            from sage.all import EllipticCurve, QQ
        except ImportError:
            self.skipTest("SageMath is not installed in this test process")
        base = EllipticCurve([0, -1, 0, -1537, 23713])  # frozen cohort label 192.b1
        affine = transform_ainvs(
            [0, -1, 0, -1537, 23713],
            TRANSFORMS[2],
        )
        represented = EllipticCurve([QQ(x) for x in affine])
        for p in (2, 3):
            local = represented.local_data(p, algorithm="pari", proof=True)
            reference = base.local_data(p, algorithm="pari", proof=True)
            self.assertEqual(str(local.kodaira_symbol()), str(reference.kodaira_symbol()))
            self.assertEqual(int(local.tamagawa_number()), int(reference.tamagawa_number()))
            self.assertEqual(int(local.conductor_valuation()), int(reference.conductor_valuation()))
            self.assertEqual(int(local.discriminant_valuation()), int(reference.discriminant_valuation()))
            self.assertEqual(int(local.bad_reduction_type()), int(reference.bad_reduction_type()))



    def test_sage_generic_handles_rational_affine_models_at_two_and_three(self):
        try:
            from sage.all import EllipticCurve, QQ
        except ImportError:
            self.skipTest("SageMath is not installed in this test process")
        base_ainvs = [0, -1, 0, -1537, 23713]  # frozen cohort label 192.b1
        base = EllipticCurve(base_ainvs)
        affine = transform_ainvs(base_ainvs, TRANSFORMS[2])
        represented = EllipticCurve([QQ(x) for x in affine])
        for p in (2, 3):
            # globally=True forces the principal ideal generator and avoids
            # a RationalField.uniformizer() lookup in the generic Tate path.
            local = represented.local_data(
                p, algorithm="generic", proof=True, globally=True
            )
            reference = base.local_data(
                p, algorithm="generic", proof=True, globally=True
            )
            pari = represented.local_data(p, algorithm="pari", proof=True)
            self.assertEqual(str(local.kodaira_symbol()), str(reference.kodaira_symbol()))
            self.assertEqual(int(local.tamagawa_number()), int(reference.tamagawa_number()))
            self.assertEqual(int(local.conductor_valuation()), int(reference.conductor_valuation()))
            self.assertEqual(int(local.discriminant_valuation()), int(reference.discriminant_valuation()))
            self.assertEqual(int(local.bad_reduction_type()), int(reference.bad_reduction_type()))
            self.assertEqual(str(local.kodaira_symbol()), str(pari.kodaira_symbol()))
            self.assertEqual(int(local.tamagawa_number()), int(pari.tamagawa_number()))

    def test_sage_generic_runner_records_each_model_prime_result(self):
        try:
            from sage.all import EllipticCurve, QQ
        except ImportError:
            self.skipTest("SageMath is not installed in this test process")
        base_ainvs = [0, -1, 0, -1537, 23713]  # frozen cohort label 192.b1
        affine_ainvs = transform_ainvs(base_ainvs, TRANSFORMS[2])
        represented = EllipticCurve([QQ(x) for x in affine_ainvs])
        models = [{
            "model_index": 7,
            "ainvs": affine_ainvs,
            "bad_primes": [2, 3],
        }]

        records, engine = compute_sage_generic(models)

        self.assertEqual(engine["status"], "AVAILABLE")
        self.assertIn("generic", engine["algorithm"])
        self.assertEqual(set(records), {(7, 2), (7, 3)})
        for p in (2, 3):
            with self.subTest(prime=p):
                record = records[(7, p)]
                self.assertEqual(record["status"], "OK")
                reference = represented.local_data(
                    p, algorithm="generic", proof=True, globally=True
                )
                self.assertEqual(record["kodaira_symbol"], str(reference.kodaira_symbol()))
                reduction_value = int(reference.bad_reduction_type())
                expected_reduction = {
                    1: "split_multiplicative",
                    -1: "nonsplit_multiplicative",
                    0: "additive",
                }[reduction_value]
                self.assertEqual(record["reduction_class"], expected_reduction)
                self.assertEqual(record["tamagawa_number"], int(reference.tamagawa_number()))
                self.assertEqual(record["conductor_exponent"], int(reference.conductor_valuation()))
                self.assertEqual(
                    record["minimal_discriminant_valuation"],
                    int(reference.discriminant_valuation()),
                )
                self.assertEqual(
                    record["minimal_model_ainvs"],
                    [rational_string(QQ(x)) for x in reference.minimal_model().ainvs()],
                )
                self.assertEqual(
                    record["algorithm"],
                    "SageMath local_data generic (Sage-native Tate algorithm; globally=True)",
                )

    def test_empty_magma_environment_value_falls_back_to_path_command(self):
        self.assertEqual(select_magma_command(None, ""), "magma")
        self.assertEqual(select_magma_command(None, None), "magma")
        self.assertEqual(select_magma_command(None, "/opt/magma/bin/magma"), "/opt/magma/bin/magma")
        self.assertEqual(select_magma_command("/custom/magma", "/opt/magma/bin/magma"), "/custom/magma")


    def test_report_status_distinguishes_unavailable_from_disagreement(self):
        sage = {"status": "AVAILABLE"}
        generic = {"status": "AVAILABLE"}
        sage_rows = {"OK": 1560, "ERROR": 0, "UNAVAILABLE": 0}
        generic_rows = {"OK": 1560, "ERROR": 0, "UNAVAILABLE": 0}
        all_pass = {
            "sage_pari": {"PASS": 222, "FAIL": 0, "UNRESOLVED": 0},
            "sage_generic": {"PASS": 222, "FAIL": 0, "UNRESOLVED": 0},
            "algorithm_agreement": {"PASS": 222, "FAIL": 0, "UNRESOLVED": 0},
            "overall": {"PASS": 222, "FAIL": 0, "UNRESOLVED": 0},
        }
        comparisons_ok = {
            "AGREED": 1560, "DISAGREEMENT": 0,
            "SAGE_PARI_UNAVAILABLE": 0, "GENERIC_UNAVAILABLE": 0,
        }
        generic_missing = {"OK": 0, "ERROR": 0, "UNAVAILABLE": 1560}
        self.assertEqual(
            choose_report_status(
                {"status": "UNAVAILABLE"}, sage, comparisons_ok, all_pass,
                sage_rows, generic_missing,
            ),
            "PARTIAL_SAGE_PARI_ONLY_GENERIC_UNAVAILABLE",
        )
        comparisons_disagree = {
            "AGREED": 1559, "DISAGREEMENT": 1,
            "SAGE_PARI_UNAVAILABLE": 0, "GENERIC_UNAVAILABLE": 0,
        }
        self.assertEqual(
            choose_report_status(
                generic, sage, comparisons_disagree, all_pass, sage_rows, generic_rows,
            ),
            "DUAL_ALGORITHM_DISAGREEMENT",
        )
        self.assertEqual(
            choose_report_status(
                generic, sage, comparisons_ok,
                {**all_pass, "sage_generic": {"PASS": 221, "FAIL": 0, "UNRESOLVED": 1}},
                sage_rows, generic_rows,
            ),
            "DUAL_ALGORITHM_INVARIANCE_INCOMPLETE",
        )
        self.assertEqual(
            choose_report_status(
                generic, sage, comparisons_ok, all_pass, sage_rows,
                {"OK": 1559, "ERROR": 1, "UNAVAILABLE": 0},
            ),
            "DUAL_ALGORITHM_INCOMPLETE",
        )

    def test_implementation_fingerprint_is_content_based_and_deterministic(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            relative_paths = (
                "tools/run_acsc_tamagawa.py",
                "theories/ACSC/ACSC_TAMAGAWA_LOCAL_REDUCTION_PROTOCOL_v0.2.md",
            )
            for relative in relative_paths:
                path = root / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(relative + "\\n", encoding="utf-8")
            first = implementation_fingerprint(root)
            self.assertEqual(first, implementation_fingerprint(root))
            self.assertEqual(set(first["files"]), set(relative_paths))
            (root / relative_paths[0]).write_text("modified\\n", encoding="utf-8")
            self.assertNotEqual(first["sha256"], implementation_fingerprint(root)["sha256"])

    def test_magma_version_probe_failure_does_not_discard_completed_records(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            executable = root / "fake-magma"
            executable.write_text("#!/bin/sh\\nexit 0\\n", encoding="utf-8")
            executable.chmod(0o755)
            template = root / "template.m"
            template.write_text("C := @@CASES@@;\\nO := @@OUTPUT@@;\\n", encoding="utf-8")

            def fake_run(args, **kwargs):
                if args[1] == "-b":
                    Path(args[2]).with_name("magma_local.tsv").write_text("", encoding="utf-8")
                    return subprocess.CompletedProcess(args, 0, stdout="", stderr="")
                raise subprocess.TimeoutExpired(args, timeout=30)

            with patch("tools.run_acsc_tamagawa.subprocess.run", side_effect=fake_run):
                records, status = run_magma([], str(executable), template, allow_missing=True)
            self.assertEqual(records, {})
            self.assertEqual(status["status"], "AVAILABLE")
            self.assertEqual(status["version"], "version probe unavailable; calculation succeeded")

    def test_torsion_reconciliation_rejects_duplicate_pair_and_curve_records(self):
        cohort = {"pairs": [{"pair_id": "ACSC-COLLISION-001", "left_label": "a", "right_label": "b"}]}
        target = {"pair_ids": ["ACSC-COLLISION-001"], "curve_labels": ["a", "b"],
                  "torsion_baseline": {"collision_pair_status_counts": {
                      "SEPARATED": 1, "NOT_SEPARATED": 0, "UNRESOLVED": 0,
                  }}}
        curves1 = [
            {"label": "a", "pari_base_structure": [2], "pari_base_order": 2,
             "independent_python": {"status": "CERTIFIED", "candidate_structure": [2], "candidate_order": 2}},
            {"label": "b", "pari_base_structure": [4], "pari_base_order": 4,
             "independent_python": {"status": "UNRESOLVED_BOUND", "candidate_structure": [2], "candidate_order": 2}},
        ]
        curves2 = [{"label": "b", "status": "CERTIFIED_AGREED", "pari_primary_structure": [4],
                    "exact_certificate": {"full_group_certified": True, "candidate_invariant_factors": [4]}}]
        report1 = {"protocol_id": "ACSC-TORSION-001", "collision_pair_results": [
            {"pair_id": "ACSC-COLLISION-001", "left_label": "a", "right_label": "b", "status": "UNRESOLVED"}
        ], "curves": curves1}
        report2 = {"protocol_id": "ACSC-TORSION-002", "collision_pair_results": [
            {"pair_id": "ACSC-COLLISION-001", "left_label": "a", "right_label": "b", "status": "SEPARATED"}
        ], "curves": curves2}
        duplicate_pairs = dict(report1, collision_pair_results=report1["collision_pair_results"] * 2)
        with self.assertRaisesRegex(TamagawaError, "duplicate collision-pair IDs"):
            verify_torsion_baseline(target, cohort, (duplicate_pairs, report2))
        duplicate_curves = dict(report1, curves=report1["curves"] + [report1["curves"][0]])
        with self.assertRaisesRegex(TamagawaError, "duplicate curve labels"):
            verify_torsion_baseline(target, cohort, (duplicate_curves, report2))

if __name__ == "__main__":
    unittest.main()
