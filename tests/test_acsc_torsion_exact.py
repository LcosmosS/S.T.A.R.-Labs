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

from tools.run_acsc_torsion_pilot import coefficients, transform, bounded_point_search
from tools.certify_acsc_torsion_exact import (
    POSSIBLE_ELEMENT_ORDERS,
    division_polynomials,
    exact_rational_torsion,
    short_weierstrass_model,
    _git_blob_oid,
    _write_json_atomically,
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


if __name__ == "__main__":
    unittest.main()
