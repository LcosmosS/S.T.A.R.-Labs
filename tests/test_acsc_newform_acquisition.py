from __future__ import annotations
import unittest
from urllib.parse import parse_qs, urlparse
from tools.acquire_acsc_newform_records import query_url

class NewformAcquisitionQueryTests(unittest.TestCase):
    def test_lmfdb_integer_filter_prefixes_match_documented_api_syntax(self):
        query=parse_qs(urlparse(query_url(128,200)).query)
        self.assertEqual(query["level"],["i128"])
        self.assertEqual(query["weight"],["i2"])
        self.assertEqual(query["char_order"],["i1"])
        self.assertEqual(query["char_degree"],["i1"])
        self.assertEqual(query["dim"],["i1"])
        self.assertEqual(query["_format"],["json"])
        self.assertEqual(query["_offset"],["200"])

if __name__=="__main__": unittest.main()
