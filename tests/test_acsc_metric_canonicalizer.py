from __future__ import annotations
import unittest

try:
    from sage.all import EllipticCurve, QQ, RealField
    from tools.acsc_metric_canonicalizer import (
        canonical_minimal_coefficients,
        metric_distance,
        signed_log,
        transform_ainvs,
    )
    SAGE_AVAILABLE = True
except ImportError:
    SAGE_AVAILABLE = False

@unittest.skipUnless(SAGE_AVAILABLE, "SageMath is required for canonicalizer tests")
class ACSCMetricCanonicalizerTests(unittest.TestCase):
    def test_frozen_transformations_have_one_canonical_model(self):
        base=[0,0,0,-1,0]
        specs=[{"u":"1","r":"0","s":"0","t":"0"},{"u":"1","r":"1","s":"0","t":"0"},{"u":"2","r":"1/3","s":"-1/2","t":"2/5"}]
        canonical=canonical_minimal_coefficients(base)
        for spec in specs:
            self.assertEqual(canonical_minimal_coefficients(list(transform_ainvs(base,spec))),canonical)
    def test_reduced_minimal_model_is_idempotent(self):
        first=canonical_minimal_coefficients([0,0,0,-1,0])
        self.assertEqual(canonical_minimal_coefficients(list(first)),first)
        self.assertTrue(EllipticCurve(QQ,list(first)).is_minimal())
    def test_signed_log_is_injective_on_test_integers(self):
        R=RealField(128); values=[-1000,-2,-1,0,1,2,1000]
        self.assertEqual(len({str(signed_log(v,R)) for v in values}),len(values))
    def test_distinct_canonical_tuples_have_positive_distance(self):
        R=RealField(128)
        left=canonical_minimal_coefficients([0,0,0,-1,0])
        right=canonical_minimal_coefficients([0,0,0,-11,0])
        self.assertGreater(metric_distance(left,right,R),0)

if __name__=="__main__": unittest.main()
