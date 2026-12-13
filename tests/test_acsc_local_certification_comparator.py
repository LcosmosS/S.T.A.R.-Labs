from __future__ import annotations

import csv
import json
import tempfile
import unittest
from pathlib import Path

from tools.compare_acsc_independent_local_certification import (
    compare,
    read_csv_rows,
    require_same_keys,
)


def _write_csv(path: Path, rows: list[dict[str, str]], fieldnames: list[str]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def _write_comparison_fixture(directory: Path) -> dict[str, Path]:
    """Build a complete synthetic 1,560-row comparator fixture.

    This tests comparator control flow only; the fixture is not research evidence.
    """
    directory.mkdir(parents=True, exist_ok=True)
    labels = [f"curve_{index:03d}" for index in range(222)]
    groups = [(label, 2) for label in labels]
    extra_groups: list[tuple[str, int]] = []
    for prime in (5, 7, 11):
        for label in labels:
            if len(extra_groups) == 298:
                break
            extra_groups.append((label, prime))
        if len(extra_groups) == 298:
            break
    groups.extend(extra_groups)
    if len(groups) != 520 or len(set(groups)) != 520:
        raise AssertionError("fixture must contain 520 unique class/prime groups")

    input_rows: list[dict[str, str]] = []
    python_rows: list[dict[str, str]] = []
    hecke_rows: list[dict[str, str]] = []
    sage_rows: list[dict[str, str]] = []
    minimality_rows: list[dict[str, str]] = []

    for group_index, (label, prime) in enumerate(groups):
        for representative_id in ("identity", "representative_2", "representative_3"):
            model_index = f"{group_index:04d}-{representative_id}"
            source = {
                "model_index": model_index,
                "p": str(prime),
                "label": label,
                "representative_id": representative_id,
                "reference_conductor": "770",
            }
            input_rows.append(source)
            common = {
                "model_index": model_index,
                "p": str(prime),
                "status": "OK",
                "label": label,
                "representative_id": representative_id,
                "kodaira_symbol": "I1",
                "reduction_class": "multiplicative",
                "minimal_discriminant_valuation": "1",
                "tamagawa_number": "1",
            }
            python_rows.append({
                **common,
                "conductor_exponent": "1",
                "tame_epsilon_p": "1",
                "wild_swan_exponent_candidate": "0",
            })
            hecke_rows.append({
                **common,
                "conductor_exponent": "1",
                "tame_epsilon_p": "1",
                "wild_swan_exponent_candidate": "0",
            })
            sage_rows.append({
                **common,
                "sage_generic_conductor_exponent": "1",
                "newform_total_conductor_exponent": "1",
                "independent_tame_epsilon": "1",
                "independent_wild_delta_candidate": "0",
            })
            if representative_id == "identity":
                minimality_rows.append({
                    "label": label,
                    "p": str(prime),
                    "representative_id": "identity",
                    "p_minimality_certificate": "PASS",
                })

    input_fields = [
        "model_index", "p", "label", "representative_id", "reference_conductor",
    ]
    python_fields = [
        "model_index", "p", "status", "label", "representative_id",
        "kodaira_symbol", "reduction_class", "minimal_discriminant_valuation",
        "tamagawa_number", "conductor_exponent", "tame_epsilon_p",
        "wild_swan_exponent_candidate",
    ]
    sage_fields = [
        "model_index", "p", "status", "label", "representative_id",
        "kodaira_symbol", "reduction_class", "minimal_discriminant_valuation",
        "tamagawa_number", "sage_generic_conductor_exponent",
        "newform_total_conductor_exponent", "independent_tame_epsilon",
        "independent_wild_delta_candidate",
    ]
    minimality_fields = [
        "label", "p", "representative_id", "p_minimality_certificate",
    ]

    paths = {
        "input_path": directory / "input.csv",
        "python_path": directory / "python.csv",
        "hecke_path": directory / "hecke.csv",
        "sage_path": directory / "sage.csv",
        "minimality_path": directory / "minimality.csv",
        "registry_path": directory / "registry.csv",
        "validation_report_path": directory / "validation.json",
        "manifest_path": directory / "manifest.json",
    }
    _write_csv(paths["input_path"], input_rows, input_fields)
    _write_csv(paths["python_path"], python_rows, python_fields)
    _write_csv(paths["hecke_path"], hecke_rows, python_fields)
    _write_csv(paths["sage_path"], sage_rows, sage_fields)
    _write_csv(paths["minimality_path"], minimality_rows, minimality_fields)
    _write_csv(
        paths["registry_path"],
        [{
            "curve_label": label,
            "newform_label": f"1.2.a.{index + 1}",
            "source_sha256": "a" * 64,
            "level": "770",
        } for index, label in enumerate(labels)],
        ["curve_label", "newform_label", "source_sha256", "level"],
    )
    paths["validation_report_path"].write_text(
        json.dumps({
            "status": "FORM_LEVEL_MATCH_ONLY",
            "matched_curve_count": 222,
            "unresolved_or_failed_curve_count": 0,
            "errors": [],
        }),
        encoding="utf-8",
    )
    paths["manifest_path"].write_text(
        json.dumps({
            "status": "ACQUIRED_PENDING_VALIDATION",
            "source": {"database_timestamp": "2026-12-13T04:01:29.566439+00:00"},
        }),
        encoding="utf-8",
    )
    return paths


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

    def test_complete_fixture_agrees_and_tamagawa_mismatch_disagrees(self):
        with tempfile.TemporaryDirectory() as directory:
            paths = _write_comparison_fixture(Path(directory))
            agreed = compare(**paths)
            self.assertEqual(agreed["status"], "AGREEMENT")
            self.assertEqual(agreed["componentwise_comparison"]["disagreement_count"], 0)

            rows = _read_csv(paths["python_path"])
            rows[0]["tamagawa_number"] = "2"
            _write_csv(paths["python_path"], rows, list(rows[0].keys()))
            disagreed = compare(**paths)
            self.assertEqual(disagreed["status"], "DISAGREEMENT")
            self.assertEqual(disagreed["componentwise_comparison"]["disagreement_count"], 1)
            self.assertEqual(
                disagreed["mismatches"][0]["field"],
                "Sage generic vs Python Tamagawa",
            )
            self.assertEqual(disagreed["mismatches"][0]["sage_or_source_value"], "1")
            self.assertEqual(disagreed["mismatches"][0]["other_value"], "2")

    def test_malformed_python_identity_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            paths = _write_comparison_fixture(Path(directory))
            rows = _read_csv(paths["python_path"])
            rows[0]["representative_id"] = "representative_2"
            _write_csv(paths["python_path"], rows, list(rows[0].keys()))
            with self.assertRaisesRegex(ValueError, "Python output identity differs from input"):
                compare(**paths)

    def test_malformed_hecke_label_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            paths = _write_comparison_fixture(Path(directory))
            rows = _read_csv(paths["hecke_path"])
            rows[0]["label"] = "wrong_curve"
            _write_csv(paths["hecke_path"], rows, list(rows[0].keys()))
            with self.assertRaisesRegex(ValueError, "Hecke output identity differs from input"):
                compare(**paths)

    def test_missing_or_blank_classification_fields_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            paths = _write_comparison_fixture(Path(directory))
            rows = _read_csv(paths["python_path"])
            fields = [field for field in rows[0] if field != "kodaira_symbol"]
            _write_csv(paths["python_path"], rows, fields)
            with self.assertRaisesRegex(ValueError, "classification field kodaira_symbol"):
                compare(**paths)

        with tempfile.TemporaryDirectory() as directory:
            paths = _write_comparison_fixture(Path(directory))
            rows = _read_csv(paths["hecke_path"])
            rows[0]["reduction_class"] = "   "
            _write_csv(paths["hecke_path"], rows, list(rows[0].keys()))
            with self.assertRaisesRegex(ValueError, "classification field reduction_class"):
                compare(**paths)


if __name__ == "__main__":
    unittest.main()
