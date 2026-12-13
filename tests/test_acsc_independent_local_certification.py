from __future__ import annotations

import unittest

try:
    from sage.all import EllipticCurve, QQ
    from tools.acsc_independent_local_certification import (
        analyze_local_row,
        discriminant_from_ainvs,
        is_p_integral,
        tame_epsilon,
        valuation_q,
    )
    from tools.build_acsc_tamagawa_independent_inputs import transform_ainvs
    SAGE_AVAILABLE = True
except ImportError:
    SAGE_AVAILABLE = False


@unittest.skipUnless(SAGE_AVAILABLE, "SageMath is required for generic local-certification tests")
class IndependentLocalCertificateTests(unittest.TestCase):
    def test_exact_discriminant_and_valuation(self):
        delta = discriminant_from_ainvs([0, 0, 0, -1, 0])
        self.assertEqual(delta, 64)
        self.assertEqual(valuation_q(delta, 2), 6)

    def test_p_integrality_is_exact_for_rationals(self):
        self.assertTrue(is_p_integral([0, 1, -2, 3, 0], 2))
        self.assertFalse(is_p_integral([0, "1/2", 0, 0, 0], 2))
        self.assertTrue(is_p_integral([0, "1/2", 0, 0, 0], 3))

    def test_tame_exponent_is_determined_by_reduction_class(self):
        self.assertEqual(tame_epsilon("good"), 0)
        self.assertEqual(tame_epsilon("split_multiplicative"), 1)
        self.assertEqual(tame_epsilon("nonsplit_multiplicative"), 1)
        self.assertEqual(tame_epsilon("additive"), 2)

    def test_generic_local_data_certifies_identity_minimal_model(self):
        curve = EllipticCurve(QQ, [0, 0, 0, -1, 0])
        conductor = int(curve.conductor())
        delta_v = int(curve.discriminant().valuation(2))
        row = {
            "model_index": "1", "label": "sample", "representative_id": "identity",
            "p": "2", "a1": "0", "a2": "0", "a3": "0", "a4": "-1", "a6": "0",
            "expected_minimal_discriminant_valuation": str(delta_v),
            "reference_conductor": str(conductor),
        }
        form = {"level": str(conductor), "newform_label": "sample-newform"}
        result, certificate = analyze_local_row(row, form)
        self.assertEqual(result["status"], "OK")
        self.assertEqual(certificate["p_minimality_certificate"], "PASS")
        self.assertEqual(
            int(result["newform_total_conductor_exponent"]),
            int(result["independent_tame_epsilon"]) + int(result["independent_wild_delta_candidate"]),
        )

    def test_rational_affine_representative_matches_identity_local_signature(self):
        base = [0, 0, 0, -1, 0]
        transformation = {"u": "2", "r": "1/3", "s": "-1/2", "t": "2/5"}
        transformed = transform_ainvs(base, transformation)
        curve = EllipticCurve(QQ, base)
        conductor = int(curve.conductor())
        delta_v = int(curve.discriminant().valuation(2))
        common = {
            "label": "sample",
            "p": "2",
            "expected_minimal_discriminant_valuation": str(delta_v),
            "reference_conductor": str(conductor),
        }
        identity_row = dict(common, model_index="1", representative_id="identity")
        affine_row = dict(common, model_index="3", representative_id="rational_affine")
        for i, value in zip((1, 2, 3, 4, 6), transformed):
            affine_row[f"a{i}"] = str(value)
        for i, value in zip((1, 2, 3, 4, 6), base):
            identity_row[f"a{i}"] = str(value)

        form = {"level": str(conductor), "newform_label": "sample-newform"}
        identity_result, identity_certificate = analyze_local_row(identity_row, form)
        affine_result, affine_certificate = analyze_local_row(affine_row, form)
        self.assertEqual(identity_certificate["p_minimality_certificate"], "PASS")
        self.assertEqual(affine_certificate["p_minimality_certificate"], "NOT_BASE_REPRESENTATIVE")
        fields = (
            "kodaira_symbol", "reduction_class", "tamagawa_number",
            "sage_generic_conductor_exponent", "minimal_discriminant_valuation",
            "newform_total_conductor_exponent", "independent_tame_epsilon",
            "independent_wild_delta_candidate",
        )
        self.assertEqual(
            tuple(identity_result[field] for field in fields),
            tuple(affine_result[field] for field in fields),
        )


if __name__ == "__main__":
    unittest.main()
