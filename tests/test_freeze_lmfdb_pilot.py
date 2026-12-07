import unittest
from tools.freeze_lmfdb_pilot import FreezeError, normalize_curve


def row(analytic_rank=0, rank=0, jinv=None):
    return {
        "lmfdb_label": "11.a1", "lmfdb_iso": "11.a",
        "conductor": 11, "absD": 11,
        "jinv": jinv if jinv is not None else [-52893159101157376, 11],
        "ainvs": [0, -1, 1, -7820, -263580],
        "analytic_rank": analytic_rank, "rank": rank,
    }


class SnapshotNormalizationTests(unittest.TestCase):
    def test_exact_rational_and_rank_zero(self):
        out = normalize_curve(row())
        self.assertEqual(out["j_invariant"], "-52893159101157376/11")
        self.assertEqual(out["rank"], 0)
        self.assertEqual(out["rank_status"], "certified")

    def test_analytic_rank_two_is_unresolved(self):
        out = normalize_curve(row(analytic_rank=2, rank=2))
        self.assertIsNone(out["rank"])
        self.assertEqual(out["rank_status"], "unresolved")

    def test_disagreeing_rank_fields_are_unresolved(self):
        out = normalize_curve(row(analytic_rank=1, rank=2))
        self.assertEqual(out["rank_status"], "unresolved")

    def test_zero_denominator_is_rejected(self):
        with self.assertRaises(FreezeError):
            normalize_curve(row(jinv=[1, 0]))

    def test_floats_are_rejected(self):
        with self.assertRaises(FreezeError):
            normalize_curve(row(jinv=[1.0, 2]))


if __name__ == "__main__":
    unittest.main()
