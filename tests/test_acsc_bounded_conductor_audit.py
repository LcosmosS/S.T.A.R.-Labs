from __future__ import annotations
import unittest
from tools.acsc_bounded_conductor_audit import build_report

class BoundedConductorAuditTests(unittest.TestCase):
    def test_counts_from_frozen_rows(self):
        cohort={"curves":[
          {"label":"11.a1","isogeny_class":"11.a","core_signature":{"conductor":11}},
          {"label":"11.a2","isogeny_class":"11.a","core_signature":{"conductor":11}},
          {"label":"37.a1","isogeny_class":"37.a","core_signature":{"conductor":37}}]}
        report=build_report(cohort,"test-sha",thresholds=(11,20,37),expected_count=3)
        self.assertEqual(report["thresholds"][0]["rational_isomorphism_classes"],2)
        self.assertEqual(report["thresholds"][0]["isogeny_classes"],1)
        self.assertEqual(report["thresholds"][1]["distinct_conductors"],1)
        self.assertEqual(report["overall"]["rational_isomorphism_classes"],3)
    def test_production_count_fails_closed(self):
        with self.assertRaisesRegex(ValueError,"exactly 222"):
            build_report({"curves":[]},"test-sha")
if __name__=="__main__": unittest.main()
