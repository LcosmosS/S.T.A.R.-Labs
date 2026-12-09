import unittest
from fractions import Fraction
from tools.run_acsc_torsion_pilot import (
    TorsionPilotError, coefficients, structure_of, invariants, transform,
    parse_pari, add, on_curve, order_of, subgroup_generated,
    cardinality_mod_p, reduction_certificate, bounded_point_search, independent_python
)

class TorsionPilotTests(unittest.TestCase):
    def test_rational_isomorphism_preserves_j_and_delta_scaling(self):
        E=coefficients([0,0,0,-4,0])
        spec={"u":"2","r":"1/3","s":"-1/2","t":"2/5"}
        E2=transform(E,spec)
        self.assertEqual(invariants(E)["j"],invariants(E2)["j"])
        self.assertEqual(invariants(E2)["delta"],invariants(E)["delta"]/Fraction(2)**12)

    def test_exact_group_law_and_c2xc2_structure(self):
        E=coefficients([0,0,0,-4,0])
        P=(Fraction(0),Fraction(0)); Q=(Fraction(2),Fraction(0))
        self.assertTrue(on_curve(E,P)); self.assertTrue(on_curve(E,Q))
        self.assertEqual(order_of(E,P),2); self.assertEqual(order_of(E,Q),2)
        G=subgroup_generated(E,[P,Q])
        self.assertEqual(len(G),4); self.assertEqual(structure_of(E,G),[2,2])

    def test_inverse_and_identity(self):
        E=coefficients([0,0,0,-4,0]); P=(Fraction(0),Fraction(0))
        self.assertIsNone(add(E,P,P)); self.assertEqual(add(E,None,P),P); self.assertIsNone(add(E,P,None))

    def test_pari_output_parser(self):
        out="TORSION_BEGIN|curve_1|4|[2, 2]|[[0, 0], [2, 0]]\\n"
        result=parse_pari(out,["curve_1"])
        self.assertEqual(result["curve_1"]["order"],4)
        self.assertEqual(result["curve_1"]["structure"],[2,2])
        self.assertEqual(result["curve_1"]["generators"],[(Fraction(0),Fraction(0)),(Fraction(2),Fraction(0))])

    def test_bounded_search_and_reduction_certificate(self):
        E=coefficients([0,0,0,-4,0])
        pts=bounded_point_search(E,10,2)
        G=subgroup_generated(E,pts)
        self.assertEqual(len(G),4)
        result=independent_python(E,10,2)
        self.assertEqual(result["candidate_structure"],[2,2])
        self.assertEqual(result["status"],"CERTIFIED")
        self.assertEqual(result["reduction_certificate"]["gcd_upper_bound"],4)

    def test_finite_field_count_and_reduction_primes(self):
        E=coefficients([0,0,0,-4,0])
        self.assertGreaterEqual(cardinality_mod_p(E,17),1)
        cert=reduction_certificate(E,4,10)
        self.assertEqual(cert["status"],"CERTIFIED")
        self.assertTrue(all(x["p"]>16 for x in cert["reductions"]))

    def test_transform_does_not_change_j(self):
        E=coefficients([0,1,0,-2,-2])
        E2=transform(E,{"u":"1","r":"1","s":"0","t":"0"})
        self.assertNotEqual(E,E2); self.assertEqual(invariants(E)["j"],invariants(E2)["j"])

if __name__=="__main__":
    unittest.main()
