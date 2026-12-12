#!/usr/bin/env python3
"""Fail-closed, field-by-field comparison of Python and Hecke local data."""
from __future__ import annotations
import argparse
import csv
import json
from pathlib import Path

KEY = ("model_index", "p")
FIELDS = ("kodaira_symbol", "reduction_class", "conductor_exponent",
          "minimal_discriminant_valuation", "tamagawa_number")


def read_rows(path: Path) -> dict[tuple[str, str], dict]:
    with path.open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    indexed = {}
    for row in rows:
        key = tuple(row[k] for k in KEY)
        if key in indexed:
            raise SystemExit(f"duplicate engine key {key} in {path}")
        indexed[key] = row
    return indexed


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=Path("independent-inputs.csv"))
    parser.add_argument("--python", type=Path, default=Path("python-local-results.csv"))
    parser.add_argument("--hecke", type=Path, default=Path("hecke-local-results.csv"))
    parser.add_argument("--output", type=Path, default=Path("engine-comparison.json"))
    args = parser.parse_args()

    with args.input.open(newline="", encoding="utf-8") as stream:
        inputs = list(csv.DictReader(stream))
    expected = {(r["model_index"], r["p"]): r for r in inputs}
    if len(expected) != 1560:
        raise SystemExit(f"frozen input key count must be 1560, got {len(expected)}")
    python_rows = read_rows(args.python)
    hecke_rows = read_rows(args.hecke)
    for name, rows in (("python", python_rows), ("hecke", hecke_rows)):
        missing, extra = set(expected) - set(rows), set(rows) - set(expected)
        if missing or extra:
            raise SystemExit(f"{name} exact key coverage failure: missing={len(missing)}, extra={len(extra)}")
        bad = [key for key, row in rows.items() if row.get("status") != "OK"]
        if bad:
            raise SystemExit(f"{name} contains non-OK rows: {len(bad)}")

    disagreements = []
    for key, source in expected.items():
        left, right = python_rows[key], hecke_rows[key]
        for field in FIELDS:
            if left.get(field) != right.get(field):
                disagreements.append({"key": key, "field": field,
                                       "python": left.get(field), "hecke": right.get(field)})
        for engine, row in (("python", left), ("hecke", right)):
            expected_f = source["expected_conductor_exponent"]
            expected_v = source["expected_minimal_discriminant_valuation"]
            if row.get("conductor_exponent") != expected_f:
                disagreements.append({"key": key, "engine": engine,
                                       "field": "conductor_exponent_vs_frozen_reference",
                                       "actual": row.get("conductor_exponent"), "expected": expected_f})
            if row.get("minimal_discriminant_valuation") != expected_v:
                disagreements.append({"key": key, "engine": engine,
                                       "field": "minimal_discriminant_valuation_vs_frozen_reference",
                                       "actual": row.get("minimal_discriminant_valuation"), "expected": expected_v})

    report = {
        "protocol_id": "ACSC-TAMAGAWA-001",
        "comparison": "standalone_python_vs_hecke",
        "expected_rows": len(expected),
        "python_rows": len(python_rows),
        "hecke_rows": len(hecke_rows),
        "agreement_rows": len(expected) if not disagreements else None,
        "disagreement_count": len(disagreements),
        "disagreements": disagreements,
        "minimal_model_coefficients_compared": False,
        "non_claims": [
            "The frozen input matrix is not an independent source dataset.",
            "Ogg's identity is not counted as an independent conductor derivation.",
            "No ACSC signature update is authorized.",
        ],
        "status": "AGREEMENT" if not disagreements else "DISAGREEMENT",
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("expected_rows", "agreement_rows",
                                             "disagreement_count", "status")}, sort_keys=True))
    return 0 if not disagreements else 1


if __name__ == "__main__":
    raise SystemExit(main())
