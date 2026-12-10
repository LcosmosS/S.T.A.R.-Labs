import unittest
from fractions import Fraction
from tools.run_acsc_torsion_pilot import (
    TorsionPilotError, coefficients, structure_of, invariants, transform, verify_frozen_sources, verify_generator_orders,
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
        self.assertIsNone(add(E,P,P)); self.assertEqual(add(E,None,P),P); self.assertEqual(add(E,P,None),P)

    def test_pari_generator_orders_match_paired_invariant_factors(self):
        E=coefficients([0,5,0,4,0])  # E: y^2 = x(x+1)(x+4), with C2 x C4 torsion
        order_four=(Fraction(2),Fraction(6))
        order_two=(Fraction(-1),Fraction(0))
        self.assertEqual(order_of(E,order_four),4)
        self.assertEqual(order_of(E,order_two),2)
        # These points still generate an eight-element subgroup when supplied in the wrong order.
        self.assertEqual(len(subgroup_generated(E,[order_four,order_two])),8)
        with self.assertRaisesRegex(TorsionPilotError,"expected paired invariant factor 2"):
            verify_generator_orders(E,[2,4],[order_four,order_two],model_id="deliberately-swapped")
        self.assertEqual(verify_generator_orders(E,[2,4],[order_two,order_four]),[2,4])

    def test_pari_output_parser(self):
        out="TORSION_BEGIN|curve_1|4|[2, 2]|[[0, 0], [2, 0]]\n"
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

    def test_frozen_source_hashes_and_cohort_records_are_verified(self):
        import hashlib, json, tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            snapshot_path = root / "data/ACSC-COLLISION-001/curves.jsonl"
            fiber_path = root / "reports/ACSC-COLLISION-001/signature_fiber_analysis.json"
            snapshot_path.parent.mkdir(parents=True)
            fiber_path.parent.mkdir(parents=True)
            rows = [
                {"label":"32.a1","isogeny_class":"32.a","ainvs":[0,0,0,-4,0],"conductor":32,"abs_minimal_discriminant":512,"j_invariant":"1728","rank":0},
                {"label":"32.a2","isogeny_class":"32.a","ainvs":[0,0,0,-4,0],"conductor":32,"abs_minimal_discriminant":512,"j_invariant":"1728","rank":0},
            ]
            snapshot_raw = ("".join(json.dumps(row,sort_keys=True)+"\n" for row in rows)).encode()
            snapshot_path.write_bytes(snapshot_raw)
            pair = {"left_label":"32.a1","right_label":"32.a2","signature":{"conductor":32,"abs_minimal_discriminant":512,"j_invariant":"1728","rank":0},"isogeny_relation":"same_isogeny_class"}
            fiber = {"source_snapshot_sha256":hashlib.sha256(snapshot_raw).hexdigest(),"collision_pairs":[pair]}
            fiber_raw = (json.dumps(fiber,sort_keys=True)+"\n").encode()
            fiber_path.write_bytes(fiber_raw)
            cohort = {
                "protocol_id":"ACSC-TORSION-001",
                "provenance":{
                    "snapshot_path":"data/ACSC-COLLISION-001/curves.jsonl",
                    "snapshot_sha256":hashlib.sha256(snapshot_raw).hexdigest(),
                    "fiber_report_path":"reports/ACSC-COLLISION-001/signature_fiber_analysis.json",
                    "fiber_report_sha256":hashlib.sha256(fiber_raw).hexdigest(),
                    "source_record_count":2,"collision_pair_count":1,"unique_curve_count":2
                },
                "pairs":[{"pair_id":"ACSC-COLLISION-001","left_label":"32.a1","right_label":"32.a2","core_signature":pair["signature"],"isogeny_relation":"same_isogeny_class"}],
                "curves":[{
                    "label":row["label"],"isogeny_class":row["isogeny_class"],"ainvs":row["ainvs"],
                    "core_signature":{"conductor":row["conductor"],"abs_minimal_discriminant":row["abs_minimal_discriminant"],"j_invariant":row["j_invariant"],"rank":row["rank"]}
                } for row in rows]
            }
            verified = verify_frozen_sources(cohort,root)
            self.assertEqual(verified["snapshot_records_verified"],2)
            self.assertEqual(verified["collision_pairs_verified"],1)
            self.assertTrue(verified["fiber_report_sha256_verified"])
            snapshot_path.write_bytes(snapshot_raw+b" ")
            with self.assertRaisesRegex(TorsionPilotError,"snapshot SHA-256"):
                verify_frozen_sources(cohort,root)

    def test_transform_does_not_change_j(self):
        E=coefficients([0,1,0,-2,-2])
        E2=transform(E,{"u":"1","r":"1","s":"0","t":"0"})
        self.assertNotEqual(E,E2); self.assertEqual(invariants(E)["j"],invariants(E2)["j"])

if __name__=="__main__":
    unittest.main()
