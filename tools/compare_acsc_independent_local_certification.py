#!/usr/bin/env python3
"""Compare generic-Sage local certificates with Python and Hecke on all 1,560 keys."""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any

KEY = ("model_index", "p")


def read_csv_rows(path: Path, key_fields: tuple[str, ...] = KEY) -> dict[tuple[str, ...], dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        rows = list(reader)
        columns = set(reader.fieldnames or [])
    indexed: dict[tuple[str, ...], dict[str, str]] = {}
    for row in rows:
        key = tuple(row.get(field, "").strip() for field in key_fields)
        if not all(key):
            raise ValueError(f"{path}: blank row key")
        if key in indexed:
            raise ValueError(f"{path}: duplicate row key {key}")
        indexed[key] = row
    return indexed


def require_same_keys(
    name: str,
    expected: set[tuple[str, ...]],
    actual: set[tuple[str, ...]],
) -> None:
    missing = sorted(expected - actual)
    extra = sorted(actual - expected)
    if missing or extra:
        raise ValueError(f"{name} key coverage differs: missing={len(missing)}, extra={len(extra)}")


def integer(row: dict[str, str], field: str) -> int:
    value = row.get(field, "").strip()
    if not value:
        raise ValueError(f"empty integer field {field}")
    return int(value)


CLASSIFICATION_FIELDS = ("kodaira_symbol", "reduction_class")


def require_classification_fields(
    name: str,
    rows: dict[tuple[str, ...], dict[str, str]],
) -> None:
    """Reject missing or blank classification values before equality checks."""
    for key, row in rows.items():
        for field in CLASSIFICATION_FIELDS:
            value = row.get(field)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(
                    f"{name} row {key} has missing or blank classification field {field}"
                )


def comparison_status(mismatches: list[dict[str, str]]) -> str:
    return "AGREEMENT" if not mismatches else "DISAGREEMENT"


def compare(
    input_path: Path,
    python_path: Path,
    hecke_path: Path,
    sage_path: Path,
    minimality_path: Path,
    registry_path: Path,
    validation_report_path: Path,
    manifest_path: Path,
) -> dict[str, Any]:
    inputs = read_csv_rows(input_path)
    python_rows = read_csv_rows(python_path)
    hecke_rows = read_csv_rows(hecke_path)
    sage_rows = read_csv_rows(sage_path)
    expected = set(inputs)
    if len(expected) != 1560:
        raise ValueError(f"expected 1,560 input keys, found {len(expected)}")
    for name, rows in (
        ("Python", python_rows),
        ("Hecke", hecke_rows),
        ("Sage generic", sage_rows),
    ):
        require_same_keys(name, expected, set(rows))
        bad = [key for key, row in rows.items() if row.get("status") != "OK"]
        if bad:
            raise ValueError(f"{name} contains {len(bad)} non-OK rows")
        require_classification_fields(name, rows)

    with registry_path.open(newline="", encoding="utf-8") as handle:
        registry_rows = list(csv.DictReader(handle))
    registry = {row["curve_label"]: row for row in registry_rows}
    if len(registry_rows) != 222 or len(registry) != 222:
        raise ValueError("newform registry must contain exactly 222 unique curve labels")

    validation = json.loads(validation_report_path.read_text(encoding="utf-8"))
    if validation.get("status") != "FORM_LEVEL_MATCH_ONLY":
        raise ValueError("newform validation status is not FORM_LEVEL_MATCH_ONLY")
    if validation.get("matched_curve_count") != 222:
        raise ValueError("newform validation did not match 222 classes")
    if validation.get("unresolved_or_failed_curve_count") != 0 or validation.get("errors"):
        raise ValueError("newform validation contains unresolved rows or errors")

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("status") != "ACQUIRED_PENDING_VALIDATION":
        raise ValueError("source manifest acquisition-stage status is unexpected")
    if manifest.get("source", {}).get("database_timestamp") is None:
        raise ValueError("source manifest lacks the LMFDB SQL-mirror snapshot timestamp")

    minimality = read_csv_rows(minimality_path, ("label", "p"))
    expected_base = {
        (row["label"], row["p"])
        for row in inputs.values()
        if row["representative_id"] == "identity"
    }
    require_same_keys("identity p-minimality certificates", expected_base, set(minimality))
    failures = [
        key for key, row in minimality.items()
        if row.get("representative_id") != "identity"
        or row.get("p_minimality_certificate") != "PASS"
    ]
    if failures:
        raise ValueError(f"{len(failures)} identity p-minimality certificates failed")
    p2_certificates = sum(key[1] == "2" for key in minimality)
    if p2_certificates != 222:
        raise ValueError(f"expected 222 identity p=2 certificates, found {p2_certificates}")

    form_levels = {}
    for label, row in registry.items():
        if not row.get("newform_label") or not row.get("source_sha256"):
            raise ValueError(f"{label}: newform label or source-row hash is empty")
        form_levels[label] = integer(row, "level")

    mismatches: list[dict[str, str]] = []
    component_rows = 0
    for key in sorted(expected):
        source = inputs[key]
        py = python_rows[key]
        he = hecke_rows[key]
        sg = sage_rows[key]
        label = source["label"]
        form_level = form_levels.get(label)
        if form_level is None:
            raise ValueError(f"{label}: absent from newform registry")
        if form_level != integer(source, "reference_conductor"):
            raise ValueError(f"{label}: matched newform level differs from frozen conductor")
        p = int(source["p"])
        remaining = form_level
        total_f = 0
        while remaining % p == 0:
            remaining //= p
            total_f += 1

        pairs = [
            ("Sage generic local conductor vs source level", integer(sg, "sage_generic_conductor_exponent"), total_f),
            ("Sage generic source total f", integer(sg, "newform_total_conductor_exponent"), total_f),
            ("Python total f vs source level", integer(py, "conductor_exponent"), total_f),
            ("Hecke total f vs source level", integer(he, "conductor_exponent"), total_f),
            ("Sage generic vs Python Kodaira", sg.get("kodaira_symbol"), py.get("kodaira_symbol")),
            ("Sage generic vs Hecke Kodaira", sg.get("kodaira_symbol"), he.get("kodaira_symbol")),
            ("Sage generic vs Python reduction class", sg.get("reduction_class"), py.get("reduction_class")),
            ("Sage generic vs Hecke reduction class", sg.get("reduction_class"), he.get("reduction_class")),
            ("Sage generic vs Python minimal discriminant valuation", integer(sg, "minimal_discriminant_valuation"), integer(py, "minimal_discriminant_valuation")),
            ("Sage generic vs Hecke minimal discriminant valuation", integer(sg, "minimal_discriminant_valuation"), integer(he, "minimal_discriminant_valuation")),
            ("Sage generic vs Python Tamagawa", integer(sg, "tamagawa_number"), integer(py, "tamagawa_number")),
            ("Sage generic vs Hecke Tamagawa", integer(sg, "tamagawa_number"), integer(he, "tamagawa_number")),
            ("independent epsilon vs Python", integer(sg, "independent_tame_epsilon"), integer(py, "tame_epsilon_p")),
            ("independent epsilon vs Hecke", integer(sg, "independent_tame_epsilon"), integer(he, "tame_epsilon_p")),
            ("Route C delta vs Python", integer(sg, "independent_wild_delta_candidate"), integer(py, "wild_swan_exponent_candidate")),
            ("Route C delta vs Hecke", integer(sg, "independent_wild_delta_candidate"), integer(he, "wild_swan_exponent_candidate")),
        ]
        for field, left, right in pairs:
            if left != right:
                mismatches.append({
                    "model_index": key[0], "p": key[1], "label": label,
                    "field": field, "sage_or_source_value": str(left), "other_value": str(right),
                })

        source_tuple = (
            integer(sg, "independent_tame_epsilon"),
            integer(sg, "independent_wild_delta_candidate"),
            total_f,
        )
        for name, engine in (("Python", py), ("Hecke", he)):
            engine_tuple = (
                integer(engine, "tame_epsilon_p"),
                integer(engine, "wild_swan_exponent_candidate"),
                integer(engine, "conductor_exponent"),
            )
            if source_tuple != engine_tuple:
                mismatches.append({
                    "model_index": key[0], "p": key[1], "label": label,
                    "field": f"{name} ordered (epsilon,delta,f) tuple",
                    "sage_or_source_value": str(source_tuple),
                    "engine_value": str(engine_tuple),
                })
        if source_tuple[0] + source_tuple[1] != source_tuple[2] or source_tuple[1] < 0:
            mismatches.append({
                "model_index": key[0], "p": key[1], "label": label,
                "field": "epsilon plus delta equals total f",
                "sage_or_source_value": str(source_tuple),
                "other_value": "invalid decomposition",
            })
        if p >= 5 and source_tuple[1] != 0:
            mismatches.append({
                "model_index": key[0], "p": key[1], "label": label,
                "field": "wild residual must vanish for p>=5",
                "sage_or_source_value": str(source_tuple[1]),
                "other_value": "0",
            })
        for name, engine in (("Python", py), ("Hecke", he), ("Sage generic", sg)):
            if (
                engine.get("label") != label
                or engine.get("representative_id") != source["representative_id"]
            ):
                raise ValueError(f"{key}: {name} output identity differs from input")
        component_rows += 1

    summary = {
        "schema_version": "0.1",
        "protocol_id": "ACSC-INDEPENDENT-LOCAL-CERTIFICATION-001",
        "status": comparison_status(mismatches),
        "scope": {
            "rational_isomorphism_classes": 222,
            "model_prime_rows": len(expected),
            "python_rows": len(python_rows),
            "hecke_rows": len(hecke_rows),
            "sage_generic_rows": len(sage_rows),
            "identity_p_minimality_class_prime_certificates": len(minimality),
            "identity_p2_minimality_certificates": p2_certificates,
            "form_level_registry_rows": len(registry),
            "unique_newform_labels": len({row["newform_label"] for row in registry_rows}),
        },
        "componentwise_comparison": {
            "fields": [
                "Kodaira symbol",
                "reduction class",
                "minimal discriminant valuation",
                "Tamagawa number",
                "tame epsilon_p",
                "wild residual delta_p",
                "total conductor exponent f_p",
                "explicit ordered tuple (epsilon_p, delta_p, f_p)",
            ],
            "rows_compared": component_rows,
            "disagreement_count": len(mismatches),
        },
        "newform_anchor": {
            "status": validation["status"],
            "matched_curve_count": validation["matched_curve_count"],
            "unique_newform_labels": len({row["newform_label"] for row in registry_rows}),
            "database_snapshot_timestamp": manifest["source"].get("database_timestamp"),
        },
        "non_claims": [
            "The local algorithm is SageMath generic Tate, a separate algorithm in SageMath; it is not independent investigator replication or a fourth CAS.",
            "The LMFDB matched level anchors the total conductor exponent but does not provide a direct local inertia filtration.",
            "For p=2,3 the Route C wild residual is source-level f_p minus generic-Sage epsilon_p; it is not a direct Route D ramification-filtration calculation.",
            "The Python/Hecke input remains derived from the frozen cohort, not an independently acquired curve dataset.",
            "No ACSC signature update, global injectivity theorem, or physical correspondence follows.",
        ],
        "mismatches": mismatches,
    }
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("independent-inputs.csv"))
    parser.add_argument("--python", type=Path, default=Path("python-local-results.csv"))
    parser.add_argument("--hecke", type=Path, default=Path("hecke-local-results.csv"))
    parser.add_argument("--sage", type=Path, default=Path("sage-generic-local-certification.csv"))
    parser.add_argument("--minimality", type=Path, default=Path("p-minimality-certificates.csv"))
    parser.add_argument("--registry", type=Path, default=Path("newform-acquisition/newform_reference.csv"))
    parser.add_argument("--validation-report", type=Path, default=Path("newform-acquisition/newform-match-report.json"))
    parser.add_argument("--manifest", type=Path, default=Path("newform-acquisition/source_manifest.json"))
    parser.add_argument("--output", type=Path, default=Path("independent-local-certification-comparison.json"))
    args = parser.parse_args()
    summary = compare(
        args.input, args.python, args.hecke, args.sage,
        args.minimality, args.registry, args.validation_report, args.manifest,
    )
    args.output.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": summary["status"],
        "scope": summary["scope"],
        "disagreements": summary["componentwise_comparison"]["disagreement_count"],
    }, sort_keys=True))
    return 0 if summary["status"] == "AGREEMENT" else 1


if __name__ == "__main__":
    raise SystemExit(main())
