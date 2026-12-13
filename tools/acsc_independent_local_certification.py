#!/usr/bin/env python3
"""Certify p-minimality and local data via SageMath's generic Tate algorithm."""
from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
from typing import Any

from sage.all import EllipticCurve, QQ, ZZ
from sage.env import SAGE_VERSION

from tools.validate_acsc_newform_reference import (
    git_blob_sha256,
    sha256,
    verify_pinned_inputs,
)

EXPECTED_CURVES = 222
EXPECTED_MODELS = 666
EXPECTED_LOCAL_ROWS = 1560


def rational(value: Any) -> Fraction:
    return value if isinstance(value, Fraction) else Fraction(str(value))


def valuation_integer(value: int, p: int) -> int:
    value = abs(int(value))
    if value == 0:
        raise ValueError("valuation of zero is infinite")
    exponent = 0
    while value % p == 0:
        value //= p
        exponent += 1
    return exponent


def valuation_q(value: Any, p: int) -> int | None:
    value = rational(value)
    if value == 0:
        return None
    return valuation_integer(value.numerator, p) - valuation_integer(value.denominator, p)


def is_p_integral(values: list[Any] | tuple[Any, ...], p: int) -> bool:
    for value in values:
        v = valuation_q(value, p)
        if v is not None and v < 0:
            return False
    return True


def discriminant_from_ainvs(ainvs: list[Any] | tuple[Any, ...]) -> Fraction:
    a1, a2, a3, a4, a6 = map(rational, ainvs)
    b2 = a1*a1 + 4*a2
    b4 = a1*a3 + 2*a4
    b6 = a3*a3 + 4*a6
    b8 = a1*a1*a6 + 4*a2*a6 - a1*a3*a4 + a2*a3*a3 - a4*a4
    return -(b2*b2*b8 + 8*b4*b4*b4 + 27*b6*b6 - 9*b2*b4*b6)


def tame_epsilon(reduction_class: str) -> int:
    values = {
        "good": 0,
        "split_multiplicative": 1,
        "nonsplit_multiplicative": 1,
        "additive": 2,
    }
    if reduction_class not in values:
        raise ValueError(f"unsupported reduction class: {reduction_class}")
    return values[reduction_class]


def sage_reduction_class(value: Any) -> str:
    if value is None:
        return "good"
    code = int(value)
    values = {
        1: "split_multiplicative",
        -1: "nonsplit_multiplicative",
        0: "additive",
    }
    if code not in values:
        raise ValueError(f"unexpected Sage bad_reduction_type value: {value}")
    return values[code]


def verify_artifact_inputs(
    *,
    cohort_path: Path,
    target_scope_path: Path,
    registry_path: Path,
    manifest_path: Path,
    validation_report_path: Path,
    source_records_dir: Path,
    input_csv_path: Path,
    input_metadata_path: Path,
) -> tuple[dict[str, Any], dict[str, Any], list[dict[str, str]], list[dict[str, str]], dict[str, Any]]:
    cohort_raw = cohort_path.read_bytes()
    target_raw = target_scope_path.read_bytes()
    registry_raw = registry_path.read_bytes()
    manifest_raw = manifest_path.read_bytes()
    manifest = json.loads(manifest_raw.decode("utf-8"))
    verify_pinned_inputs(
        manifest,
        cohort_path=cohort_path.as_posix(),
        cohort_raw=cohort_raw,
        target_scope_path=target_scope_path.as_posix(),
        target_scope_raw=target_raw,
        registry_path=registry_path.as_posix(),
        registry_raw=registry_raw,
    )

    cohort = json.loads(cohort_raw.decode("utf-8"))
    target = json.loads(target_raw.decode("utf-8"))
    if not isinstance(cohort, dict) or not isinstance(target, dict):
        raise ValueError("frozen cohort and target scope must be JSON objects")
    curves = cohort.get("curves", [])
    if len(curves) != EXPECTED_CURVES:
        raise ValueError("frozen cohort must contain exactly 222 curve classes")
    transformations = cohort.get("transformations", [])
    if len(transformations) != 3:
        raise ValueError("frozen cohort must contain exactly three representative transformations")
    if target.get("expected_counts", {}).get("rational_isomorphism_classes") != EXPECTED_CURVES:
        raise ValueError("target-scope class count differs from the frozen cohort")
    if target.get("representative_transformations") != transformations:
        raise ValueError("target-scope transformations differ from the frozen cohort")

    validation = json.loads(validation_report_path.read_text(encoding="utf-8"))
    if validation.get("status") != "FORM_LEVEL_MATCH_ONLY":
        raise ValueError("newform validator status is not FORM_LEVEL_MATCH_ONLY")
    if validation.get("matched_curve_count") != EXPECTED_CURVES:
        raise ValueError("newform validator did not match all 222 curve classes")
    if validation.get("unresolved_or_failed_curve_count") != 0 or validation.get("errors"):
        raise ValueError("newform validator contains unresolved rows or errors")

    with registry_path.open(newline="", encoding="utf-8") as handle:
        registry_rows = list(csv.DictReader(handle))
    registry_by_label = {row["curve_label"]: row for row in registry_rows}
    if len(registry_rows) != EXPECTED_CURVES or len(registry_by_label) != EXPECTED_CURVES:
        raise ValueError("newform registry must contain exactly 222 unique curve labels")

    source_records_seen = 0
    for curve in curves:
        curve_label = str(curve["label"])
        registry_row = registry_by_label.get(curve_label)
        if registry_row is None:
            raise ValueError(f"{curve_label}: absent from the form-level registry")
        if not registry_row.get("newform_label") or not registry_row.get("nebentypus_label"):
            raise ValueError(f"{curve_label}: newform or nebentypus label is empty")
        source_path = source_records_dir / f"{curve_label}.json"
        source_raw = source_path.read_bytes()
        source_records_seen += 1
        if sha256(source_raw) != registry_row["source_sha256"]:
            raise ValueError(f"{curve_label}: source-row SHA-256 mismatch")
        source_record = json.loads(source_raw.decode("utf-8"))
        if str(source_record.get("label")) != registry_row["newform_label"]:
            raise ValueError(f"{curve_label}: newform label differs from its source row")
        if int(source_record.get("level")) != int(registry_row["level"]):
            raise ValueError(f"{curve_label}: source level differs from the normalized registry")
        if int(registry_row["level"]) != int(curve["core_signature"]["conductor"]):
            raise ValueError(f"{curve_label}: matched newform level differs from frozen curve conductor")

    input_metadata = json.loads(input_metadata_path.read_text(encoding="utf-8"))
    input_raw = input_csv_path.read_bytes()
    if sha256(input_raw) != input_metadata.get("input_csv_sha256"):
        raise ValueError("independent input matrix SHA-256 differs from builder metadata")
    if input_metadata.get("cohort_git_blob_oid") != manifest["target"]["cohort_git_blob_sha256"]:
        raise ValueError("independent input cohort pin differs from the newform manifest")
    if input_metadata.get("target_scope_git_blob_oid") != manifest["target"]["target_scope_git_blob_sha256"]:
        raise ValueError("independent input target-scope pin differs from the newform manifest")

    with input_csv_path.open(newline="", encoding="utf-8") as handle:
        input_rows = list(csv.DictReader(handle))
    if len(input_rows) != EXPECTED_LOCAL_ROWS:
        raise ValueError(f"independent input matrix must contain 1,560 rows, found {len(input_rows)}")
    keys = [(row["model_index"], row["p"]) for row in input_rows]
    if len(set(keys)) != EXPECTED_LOCAL_ROWS:
        raise ValueError("independent input matrix has duplicate model/prime keys")

    provenance = {
        "cohort_git_blob_sha256": git_blob_sha256(cohort_raw),
        "target_scope_git_blob_sha256": git_blob_sha256(target_raw),
        "registry_sha256": sha256(registry_raw),
        "registry_git_blob_sha256": git_blob_sha256(registry_raw),
        "source_manifest_sha256": sha256(manifest_raw),
        "input_csv_sha256": sha256(input_raw),
        "validation_report_sha256": sha256(validation_report_path.read_bytes()),
        "source_record_count": source_records_seen,
        "database_snapshot_timestamp": manifest.get("source", {}).get("database_timestamp"),
        "retrieval_timestamp_utc": manifest.get("source", {}).get("retrieval_timestamp_utc"),
        "newform_match_status": validation["status"],
        "matched_curve_count": int(validation["matched_curve_count"]),
        "unique_newform_labels": len({row["newform_label"] for row in registry_rows}),
    }
    return cohort, target, registry_rows, input_rows, provenance


def analyze_local_row(
    model_row: dict[str, str],
    newform_row: dict[str, str],
) -> tuple[dict[str, str], dict[str, str]]:
    p = int(model_row["p"])
    ainvs = [QQ(model_row[f"a{i}"]) for i in (1, 2, 3, 4, 6)]
    curve = EllipticCurve(QQ, ainvs)

    input_ainvs = [rational(value) for value in ainvs]
    input_integral = is_p_integral(input_ainvs, p)
    input_delta_valuation = valuation_q(discriminant_from_ainvs(input_ainvs), p)
    if input_delta_valuation is None:
        raise ValueError("singular input Weierstrass equation")

    local = curve.local_data(ZZ(p), algorithm="generic", proof=True, globally=True)
    reduction = sage_reduction_class(local.bad_reduction_type())
    kodaira = str(local.kodaira_symbol())
    tamagawa = int(local.tamagawa_number())
    local_f = int(local.conductor_valuation())
    local_v_delta = int(local.discriminant_valuation())

    minimal_model = local.minimal_model()
    minimal_ainvs = [QQ(value) for value in minimal_model.ainvs()]
    if not is_p_integral([rational(value) for value in minimal_ainvs], p):
        raise ValueError("generic local minimal model is not p-integral")
    returned_minimal_delta_v = valuation_q(discriminant_from_ainvs(minimal_ainvs), p)
    if returned_minimal_delta_v != local_v_delta:
        raise ValueError("returned minimal-model discriminant valuation differs from local_data")

    if local_v_delta != int(model_row["expected_minimal_discriminant_valuation"]):
        raise ValueError("generic minimum discriminant valuation differs from frozen expected value")

    newform_level = int(newform_row["level"])
    if newform_level != int(model_row["reference_conductor"]):
        raise ValueError("matched newform level differs from frozen input conductor")
    source_total_f = valuation_integer(newform_level, p)
    if local_f != source_total_f:
        raise ValueError("generic local conductor exponent differs from newform level exponent")

    epsilon = tame_epsilon(reduction)
    delta_candidate = source_total_f - epsilon
    if delta_candidate < 0:
        raise ValueError("newform level exponent is smaller than the local tame exponent")
    if p >= 5 and delta_candidate != 0:
        raise ValueError("wild residual must vanish for p>=5")

    is_identity = model_row["representative_id"] == "identity"
    is_p_minimal = input_integral and input_delta_valuation == local_v_delta
    if is_identity and not is_p_minimal:
        raise ValueError("frozen identity representative failed its p-minimality criterion")

    output = {
        "model_index": model_row["model_index"],
        "label": model_row["label"],
        "representative_id": model_row["representative_id"],
        "p": str(p),
        "status": "OK",
        "kodaira_symbol": kodaira,
        "reduction_class": reduction,
        "tamagawa_number": str(tamagawa),
        "sage_generic_conductor_exponent": str(local_f),
        "minimal_discriminant_valuation": str(local_v_delta),
        "input_discriminant_valuation": str(input_delta_valuation),
        "input_model_p_integral": str(input_integral).lower(),
        "input_model_p_minimal": str(is_p_minimal).lower(),
        "local_minimal_model_p_integral": "true",
        "local_minimal_model_ainvs": "|".join(str(value) for value in minimal_ainvs),
        "newform_label": newform_row["newform_label"],
        "newform_level": str(newform_level),
        "newform_total_conductor_exponent": str(source_total_f),
        "independent_tame_epsilon": str(epsilon),
        "independent_wild_delta_candidate": str(delta_candidate),
        "conductor_derivation": "newform-level valuation plus Sage generic local reduction class",
    }
    certificate = {
        "label": model_row["label"],
        "representative_id": model_row["representative_id"],
        "p": str(p),
        "is_base_minimal_model": str(is_identity).lower(),
        "input_model_p_integral": str(input_integral).lower(),
        "input_discriminant_valuation": str(input_delta_valuation),
        "generic_minimal_discriminant_valuation": str(local_v_delta),
        "local_minimal_model_p_integral": "true",
        "p_minimality_certificate": (
            "PASS" if is_identity and is_p_minimal
            else ("NOT_BASE_REPRESENTATIVE" if not is_identity else "FAIL")
        ),
    }
    return output, certificate


def write_csv(path: Path, rows: list[dict[str, str]]) -> None:
    if not rows:
        raise ValueError(f"refusing to write an empty CSV: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def build_report(
    input_rows: list[dict[str, str]],
    registry_rows: list[dict[str, str]],
    provenance: dict[str, Any],
) -> tuple[list[dict[str, str]], list[dict[str, str]], dict[str, Any]]:
    registry_by_label = {row["curve_label"]: row for row in registry_rows}
    if len(registry_by_label) != EXPECTED_CURVES:
        raise ValueError("registry does not contain 222 unique curve labels")

    local_rows: list[dict[str, str]] = []
    minimality_rows: list[dict[str, str]] = []
    by_class_prime: dict[tuple[str, str], list[dict[str, str]]] = defaultdict(list)

    for model_row in input_rows:
        form_row = registry_by_label.get(model_row["label"])
        if form_row is None:
            raise ValueError(f"{model_row['label']}: no matched newform level")
        result, certificate = analyze_local_row(model_row, form_row)
        local_rows.append(result)
        by_class_prime[(model_row["label"], model_row["p"])].append(result)
        if model_row["representative_id"] == "identity":
            minimality_rows.append(certificate)

    for key, group in by_class_prime.items():
        if len(group) != 3:
            raise ValueError(f"{key}: expected three fixed representatives, found {len(group)}")
        signatures = {
            (
                row["kodaira_symbol"],
                row["reduction_class"],
                row["tamagawa_number"],
                row["sage_generic_conductor_exponent"],
                row["minimal_discriminant_valuation"],
                row["newform_total_conductor_exponent"],
                row["independent_tame_epsilon"],
                row["independent_wild_delta_candidate"],
            )
            for row in group
        }
        if len(signatures) != 1:
            raise ValueError(f"{key}: local classification/conductor tuple is not representative-invariant")

    expected_certificates = len({(row["label"], row["p"]) for row in input_rows})
    if len(minimality_rows) != expected_certificates:
        raise ValueError("base-model p-minimality certificate coverage is incomplete")
    failures = [row for row in minimality_rows if row["p_minimality_certificate"] != "PASS"]
    if failures:
        raise ValueError(f"{len(failures)} base-model p-minimality certificates failed")
    p2_count = sum(row["p"] == "2" for row in minimality_rows)
    if p2_count != EXPECTED_CURVES:
        raise ValueError(f"expected 222 p=2 base-model certificates, found {p2_count}")

    epsilon_histogram: dict[str, int] = defaultdict(int)
    delta_histogram: dict[str, int] = defaultdict(int)
    local_rows_by_prime: dict[str, int] = defaultdict(int)
    for row in local_rows:
        prime = row["p"]
        local_rows_by_prime[prime] += 1
        epsilon_histogram[f"{prime}:{row['independent_tame_epsilon']}"] += 1
        delta_histogram[f"{prime}:{row['independent_wild_delta_candidate']}"] += 1

    summary = {
        "schema_version": "0.1",
        "protocol_id": "ACSC-INDEPENDENT-LOCAL-CERTIFICATION-001",
        "status": "PASS_SAGE_GENERIC_LOCAL_CERTIFICATION",
        "scope": {
            "rational_isomorphism_classes": EXPECTED_CURVES,
            "representative_models": EXPECTED_MODELS,
            "model_prime_rows": len(local_rows),
            "base_model_class_prime_p_minimality_certificates": len(minimality_rows),
            "representative_invariant_class_prime_groups": len(by_class_prime),
            "base_model_p2_minimality_certificates": p2_count,
        },
        "source_anchor": {
            "status": provenance["newform_match_status"],
            "matched_curve_count": provenance["matched_curve_count"],
            "unique_newform_labels": provenance["unique_newform_labels"],
            "source_record_count": provenance["source_record_count"],
            "database_snapshot_timestamp": provenance["database_snapshot_timestamp"],
            "retrieval_timestamp_utc": provenance["retrieval_timestamp_utc"],
            "registry_sha256": provenance["registry_sha256"],
            "source_manifest_sha256": provenance["source_manifest_sha256"],
        },
        "engine": {
            "implementation": "SageMath EllipticCurve.local_data generic Tate algorithm",
            "sage_version": str(SAGE_VERSION),
            "minimality_test": "identity input p-integrality and input v_p(Delta) equal generic local minimal discriminant valuation; returned minimal model p-integral",
        },
        "component_counts": {
            "tame_epsilon_histogram": dict(sorted(epsilon_histogram.items())),
            "wild_delta_candidate_histogram": dict(sorted(delta_histogram.items())),
            "local_row_counts_by_prime": dict(sorted(local_rows_by_prime.items())),
        },
        "provenance": provenance,
        "non_claims": [
            "This is a distinct generic Sage algorithm within SageMath, not independent investigator replication or a fourth CAS.",
            "The matched newform level provides a source-channel total conductor exponent, not direct local inertia-filtration evidence.",
            "The p=2,3 wild residual is Route C f_p minus epsilon_p and is not a direct Route D Swan calculation.",
            "The frozen cohort and Python/Hecke matrix remain derived from the existing pilot, not independent curve datasets.",
            "No ACSC signature update, global injectivity theorem, or physical correspondence follows.",
        ],
    }
    return local_rows, minimality_rows, summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cohort", type=Path, default=Path("data/ACSC-TORSION-001/representative_cohort.json"))
    parser.add_argument("--target-scope", type=Path, default=Path("data/ACSC-TAMAGAWA-001/target_scope.json"))
    parser.add_argument("--registry", type=Path, default=Path("newform-acquisition/newform_reference.csv"))
    parser.add_argument("--manifest", type=Path, default=Path("newform-acquisition/source_manifest.json"))
    parser.add_argument("--validation-report", type=Path, default=Path("newform-acquisition/newform-match-report.json"))
    parser.add_argument("--source-records-dir", type=Path, default=Path("newform-acquisition/newform_source_records"))
    parser.add_argument("--input-csv", type=Path, default=Path("independent-inputs.csv"))
    parser.add_argument("--input-metadata", type=Path, default=Path("independent-inputs-metadata.json"))
    parser.add_argument("--output-csv", type=Path, default=Path("sage-generic-local-certification.csv"))
    parser.add_argument("--p-minimality-csv", type=Path, default=Path("p-minimality-certificates.csv"))
    parser.add_argument("--summary", type=Path, default=Path("sage-generic-local-certification-summary.json"))
    args = parser.parse_args()

    _, _, registry_rows, input_rows, provenance = verify_artifact_inputs(
        cohort_path=args.cohort,
        target_scope_path=args.target_scope,
        registry_path=args.registry,
        manifest_path=args.manifest,
        validation_report_path=args.validation_report,
        source_records_dir=args.source_records_dir,
        input_csv_path=args.input_csv,
        input_metadata_path=args.input_metadata,
    )
    local_rows, minimality_rows, summary = build_report(input_rows, registry_rows, provenance)
    write_csv(args.output_csv, local_rows)
    write_csv(args.p_minimality_csv, minimality_rows)
    args.summary.parent.mkdir(parents=True, exist_ok=True)
    args.summary.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": summary["status"], "scope": summary["scope"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
