from __future__ import annotations
import json
import unittest
from decimal import Decimal
from urllib.parse import parse_qs,urlparse
from tools.acquire_acsc_newform_records import normalize_sql_newform_row,query_url

class NewformAcquisitionTests(unittest.TestCase):
    def test_api_integer_prefix_syntax(self):
        query=parse_qs(urlparse(query_url(128,200)).query)
        self.assertEqual(query["level"],["i128"])
        self.assertEqual(query["weight"],["i2"])
        self.assertEqual(query["char_order"],["i1"])
        self.assertEqual(query["char_degree"],["i1"])
        self.assertEqual(query["dim"],["i1"])
        self.assertEqual(query["_format"],["json"])
        self.assertEqual(query["_offset"],["200"])
    def test_sql_row_normalization_preserves_exact_integer_coefficients(self):
        row={"label":"11.2.a.a","level":11,"weight":2,"dim":1,"char_orbit_label":"a","char_order":1,"char_degree":1,"fricke_eigenval":-1,"traces":[Decimal(1),Decimal(1),Decimal(-2),Decimal(1)]}
        record,raw=normalize_sql_newform_row(row)
        self.assertEqual(record["traces"],[1,1,-2,1])
        self.assertEqual(record["fricke_eigenval"],-1)
        self.assertEqual(json.loads(raw.decode("utf-8")),record)
        self.assertTrue(raw.endswith(b"\n"))
    def test_sql_row_normalization_rejects_nonintegral_traces(self):
        row={"label":"11.2.a.a","level":11,"weight":2,"dim":1,"char_orbit_label":"a","char_order":1,"char_degree":1,"fricke_eigenval":-1,"traces":[Decimal("1.5")]}
        with self.assertRaisesRegex(ValueError,"not integral"):
            normalize_sql_newform_row(row)
if __name__=="__main__": unittest.main()
