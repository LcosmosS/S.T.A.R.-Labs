from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from tools.compare_acsc_independent_local_certification import (
    read_csv_rows,
    require_same_keys,
)


class LocalCertificationComparatorTests(unittest.TestCase):
    def test_exact_key_coverage_passes(self):
        keys = {("1", "2"), ("2", "3")}
        require_same_keys("fixture", keys, keys)

    def test_missing_and_extra_keys_are_rejected(self):
        expected = {("1", "2"), ("2", "3")}
        with self.assertRaisesRegex(ValueError, "key coverage differs"):
            require_same_keys("missing", expected, {("1", "2")})
        with self.assertRaisesRegex(ValueError, "key coverage differs"):
            require_same_keys("extra", expected, {("1", "2"), ("2", "3"), ("3", "5")})

    def test_duplicate_local_rows_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "rows.csv"
            path.write_text("model_index,p,value\n1,2,a\n1,2,b\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "duplicate row key"):
                read_csv_rows(path)


if __name__ == "__main__":
    unittest.main()
