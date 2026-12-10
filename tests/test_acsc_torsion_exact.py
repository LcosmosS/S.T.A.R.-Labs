import json
import unittest
import hashlib
import tempfile
from pathlib import Path
from unittest.mock import patch

try:
    import sympy  # noqa: F401
except ImportError as exc:
    raise unittest.SkipTest(
        "Exact torsion tests require SymPy; the dedicated ACSC-TORSION-002 workflow installs the pinned dependency."
    ) from exc

from fractions import Fraction

from tools.run_acsc_torsion_pilot import (
    TorsionPilotError,
    coefficients,
    transform,
    bounded_point_search,
)
from tools.certify_acsc_torsion_exact import (
    POSSIBLE_ELEMENT_ORDERS,
    division_polynomials,
    exact_rational_torsion,
    short_weierstrass_model,
    _git_blob_oid,
    _write_json_atomically,
    validate_output_destination,
    run as run_certification,
    X,
)


class ExactTorsionCertificationTests(unittest.TestCase):
    def test_short_model_conversion_is_exact(self):
        model = coefficients([0, 0, 0, -4, 0])
        A, B, shift = short_weierstrass_model(model)
        self.assertEqual(A, Fraction(-4))
        self.assertEqual(B, Fraction(0))
        self.assertEqual(shift, Fraction(0))

    def test_division_polynomial_initial_values(self):
        division = division_polynomials(Fraction(-4), Fraction(0), 12)
        self.assertEqual(division[2], (0, 2))
        self.assertEqual(division[3][0], 3 * X**4 - 24 * X**2 - 16)
        self.assertEqual(division[3][1], 0)
        self.assertEqual(division[4][0], 0)
        self.assertTrue(division[4][1].has(X))

    def test_c2_by_c4_group_is_recovered_exactly(self):
        # y^2 = x^3 + 5*x^2 + 4*x has E(Q)_tors ~= C2 x C4.
        model = coefficients([0, 5, 0, 4, 0])
        result = exact_rational_torsion(model)
        self.assertEqual(result["candidate_group_order"], 8)
        self.assertEqual(result["candidate_invariant_factors"], [2, 4])
        self.assertEqual(len(result["rational_torsion_points"]), 7)
        self.assertTrue(result["full_group_certified"])
        self.assertEqual(result["possible_element_orders"], list(POSSIBLE_ELEMENT_ORDERS))

    def test_exact_search_finds_points_beyond_the_old_height_box(self):
        base = coefficients([0, 5, 0, 4, 0])
        translated = transform(base, {"u": "1", "r": "1000", "s": "0", "t": "0"})
        self.assertEqual(bounded_point_search(translated, 200, 20), [])
        exact = exact_rational_torsion(translated)
        self.assertEqual(exact["candidate_group_order"], 8)
        self.assertEqual(exact["candidate_invariant_factors"], [2, 4])

    def test_curve_with_large_integral_two_torsion_coordinate(self):
        model = coefficients([0, 1, 0, -174753, 28059871])
        exact = exact_rational_torsion(model)
        self.assertEqual(exact["candidate_invariant_factors"], [2])
        self.assertIn(
            ["241", "0"],
            [point["point"] for point in exact["rational_torsion_points"]],
        )

    def test_curve_with_order_four_points(self):
        model = coefficients([0, -1, 0, -29025, -249375])
        exact = exact_rational_torsion(model)
        self.assertEqual(exact["candidate_invariant_factors"], [4])
        self.assertIn(
            ["425", "-8000"],
            [point["point"] for point in exact["rational_torsion_points"]],
        )
        self.assertIn(
            ["425", "8000"],
            [point["point"] for point in exact["rational_torsion_points"]],
        )

    def test_reduced_polynomial_certificate_describes_even_order_roots(self):
        model = coefficients([0, 0, 0, -11, -14])
        exact = exact_rational_torsion(model)
        records = {item["element_order_test"]: item for item in exact["division_polynomials"]}
        self.assertEqual(records[2]["polynomial_form"], "X^3 + A*X + B (2-division x-polynomial)")
        self.assertEqual(records[4]["polynomial_form"], "psi_4(X,Y)/(2Y)")
        self.assertIn("covered separately by n=2", records[4]["rational_root_scope"])
        self.assertIn("reduced quotient", records[4]["rational_root_scope"])

    def test_git_blob_oid_hashes_the_exact_captured_bytes(self):
        raw = b"frozen report bytes\n"
        expected = hashlib.sha256(
            b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw
        ).hexdigest()
        self.assertEqual(_git_blob_oid(raw), expected)

    def test_atomic_report_write_preserves_previous_file_on_replace_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory) / "report.json"
            destination.write_text("previous valid report\n", encoding="utf-8")
            with patch(
                "tools.certify_acsc_torsion_exact.os.replace",
                side_effect=OSError("simulated atomic-replace failure"),
            ):
                with self.assertRaisesRegex(OSError, "simulated atomic-replace failure"):
                    _write_json_atomically(destination, {"new": "report"})
            self.assertEqual(
                destination.read_text(encoding="utf-8"),
                "previous valid report\n",
            )
            self.assertEqual(
                sorted(item.name for item in Path(directory).iterdir()),
                ["report.json"],
            )

    def test_exact_root_enumeration_on_prior_unresolved_curve(self):
        model = coefficients([0, 0, 0, -11, -14])
        exact = exact_rational_torsion(model)
        self.assertEqual(exact["candidate_invariant_factors"], [2])
        self.assertEqual(exact["candidate_group_order"], 2)



    def test_output_cannot_overwrite_any_frozen_input_or_its_symlink(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            scope_path = root / "data" / "ACSC-TORSION-002" / "target_scope.json"
            scope_path.parent.mkdir(parents=True)
            report_path = root / "reports" / "ACSC-TORSION-001" / "report.json"
            cohort_path = root / "data" / "ACSC-TORSION-001" / "cohort.json"
            snapshot_path = root / "data" / "ACSC-COLLISION-001" / "curves.jsonl"
            fiber_path = root / "reports" / "ACSC-COLLISION-001" / "fiber.json"
            for path in (report_path, cohort_path, snapshot_path, fiber_path):
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("{}", encoding="utf-8")
            cohort_path.write_text(
                json.dumps({
                    "provenance": {
                        "snapshot_path": "data/ACSC-COLLISION-001/curves.jsonl",
                        "fiber_report_path": "reports/ACSC-COLLISION-001/fiber.json",
                    }
                }),
                encoding="utf-8",
            )
            scope_path.write_text(
                json.dumps({
                    "source": {
                        "report_path": "reports/ACSC-TORSION-001/report.json",
                        "cohort_path": "data/ACSC-TORSION-001/cohort.json",
                    }
                }),
                encoding="utf-8",
            )
            protected = (scope_path, report_path, cohort_path, snapshot_path, fiber_path)
            for frozen_input in protected:
                with self.subTest(frozen_input=frozen_input):
                    with self.assertRaisesRegex(TorsionPilotError, "frozen input"):
                        validate_output_destination(scope_path, frozen_input, root)

            output_link = root / "reports" / "output-alias.json"
            output_link.symlink_to(report_path)
            with self.assertRaisesRegex(TorsionPilotError, "frozen input"):
                validate_output_destination(scope_path, output_link, root)

            safe_output = root / "reports" / "ACSC-TORSION-002" / "report.json"
            self.assertEqual(
                validate_output_destination(scope_path, safe_output, root),
                safe_output.resolve(strict=False),
            )

    def test_atomic_report_write_preserves_existing_permissions(self):
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory) / "report.json"
            destination.write_text("previous report\n", encoding="utf-8")
            destination.chmod(0o644)
            _write_json_atomically(destination, {"status": "updated"})
            self.assertEqual(destination.stat().st_mode & 0o777, 0o644)
            self.assertEqual(
                json.loads(destination.read_text(encoding="utf-8")),
                {"status": "updated"},
            )

    def test_atomic_report_write_updates_symlink_target_without_replacing_link(self):
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory) / "report.json"
            alias = Path(directory) / "report-alias.json"
            destination.write_text("previous report\n", encoding="utf-8")
            try:
                alias.symlink_to(destination)
            except (OSError, NotImplementedError) as exc:
                self.skipTest(f"symlinks are unavailable: {exc}")
            _write_json_atomically(alias, {"status": "updated"})
            self.assertTrue(alias.is_symlink())
            self.assertEqual(
                json.loads(destination.read_text(encoding="utf-8")),
                {"status": "updated"},
            )

    def test_atomic_report_write_uses_short_temp_prefix_for_long_output_name(self):
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory) / ("r" * 250)
            _write_json_atomically(destination, {"status": "written"})
            self.assertEqual(
                json.loads(destination.read_text(encoding="utf-8")),
                {"status": "written"},
            )

    def test_atomic_report_write_keeps_publication_error_when_cleanup_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory) / "report.json"
            original_unlink = Path.unlink

            def fail_temporary_cleanup(path, *args, **kwargs):
                if path.name.startswith(".acsc-torsion-"):
                    raise OSError("simulated cleanup failure")
                return original_unlink(path, *args, **kwargs)

            with patch(
                "tools.certify_acsc_torsion_exact.os.replace",
                side_effect=OSError("simulated atomic-replace failure"),
            ):
                with patch.object(Path, "unlink", new=fail_temporary_cleanup):
                    with self.assertRaises(OSError) as raised:
                        _write_json_atomically(destination, {"new": "report"})

            message = str(raised.exception)
            self.assertIn("simulated atomic-replace failure", message)
            self.assertIn("simulated cleanup failure", message)
            self.assertIn("temporary file", message)
            leftovers = [path for path in Path(directory).iterdir() if path != destination]
            self.assertEqual(len(leftovers), 1)
            leftovers[0].unlink()


    def test_run_publishes_to_captured_validated_symlink_target(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            scope_path = root / "data" / "ACSC-TORSION-002" / "target_scope.json"
            scope_path.parent.mkdir(parents=True)
            report_path = root / "reports" / "ACSC-TORSION-001" / "frozen-report.json"
            cohort_path = root / "data" / "ACSC-TORSION-001" / "cohort.json"
            snapshot_path = root / "data" / "ACSC-COLLISION-001" / "snapshot.jsonl"
            fiber_path = root / "reports" / "ACSC-COLLISION-001" / "fiber.json"
            for frozen_path in (report_path, cohort_path, snapshot_path, fiber_path):
                frozen_path.parent.mkdir(parents=True, exist_ok=True)
                frozen_path.write_text("frozen input", encoding="utf-8")
            cohort_path.write_text(json.dumps({"provenance": {
                "snapshot_path": "data/ACSC-COLLISION-001/snapshot.jsonl",
                "fiber_report_path": "reports/ACSC-COLLISION-001/fiber.json",
            }}), encoding="utf-8")
            scope_path.write_text(json.dumps({"source": {
                "report_path": "reports/ACSC-TORSION-001/frozen-report.json",
                "cohort_path": "data/ACSC-TORSION-001/cohort.json",
            }}), encoding="utf-8")

            safe_target = root / "reports" / "safe-report.json"
            safe_target.write_text("old safe report", encoding="utf-8")
            alias = root / "reports" / "report-alias.json"
            try:
                alias.symlink_to(safe_target)
            except (OSError, NotImplementedError) as exc:
                self.skipTest(f"symlinks are unavailable: {exc}")

            fake_scope = {
                "target_scope": {
                    "counts": {},
                    "source": {},
                    "unresolved_curve_labels": ["test.curve"],
                },
                "source_report": {},
                "source_verification": {},
                "target_scope_raw": b"{}",
                "unresolved_pairs": [],
                "curve_by_label": {
                    "test.curve": {
                        "isogeny_class": "test.class",
                        "representatives": [{"ainvs": [0, 0, 0, -1, 0]}],
                        "pari_base_structure": [2],
                        "pari_base_order": 2,
                    }
                },
            }

            def calculate_after_retargeting(_model):
                # Simulate a local process retargeting the caller's alias after
                # run() has validated and captured its canonical destination.
                alias.unlink()
                alias.symlink_to(report_path)
                return {
                    "candidate_invariant_factors": [2],
                    "candidate_group_order": 2,
                    "division_polynomials": [],
                    "rational_torsion_points": [],
                    "possible_element_orders": list(POSSIBLE_ELEMENT_ORDERS),
                    "full_group_certified": True,
                }

            with patch(
                "tools.certify_acsc_torsion_exact.verify_target_scope",
                return_value=fake_scope,
            ):
                with patch(
                    "tools.certify_acsc_torsion_exact.exact_rational_torsion",
                    side_effect=calculate_after_retargeting,
                ):
                    report = run_certification(scope_path, alias, root)

            self.assertEqual(report["summary"]["unresolved_curves_targeted"], 1)
            self.assertEqual(
                json.loads(safe_target.read_text(encoding="utf-8"))["protocol_id"],
                "ACSC-TORSION-002",
            )
            self.assertTrue(alias.is_symlink())
            self.assertEqual(alias.resolve(), report_path.resolve())
            self.assertEqual(report_path.read_text(encoding="utf-8"), "frozen input")


if __name__ == "__main__":
    unittest.main()
