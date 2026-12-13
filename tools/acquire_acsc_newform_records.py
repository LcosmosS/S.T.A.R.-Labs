#!/usr/bin/env python3
"""Acquire source-pinned rational weight-two newform records from the LMFDB.

The collector queries all rational, trivial-character, weight-two newform
orbits at each conductor and selects the unique orbit whose exact coefficient
sequence agrees through the weight-two Sturm bound. Validation is a separate,
fail-closed second pass.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

from tools.validate_acsc_newform_reference import (
    REGISTRY_COLUMNS,
    canonical_coefficients,
    curve_coefficients,
    exact_integer,
    git_blob_sha256,
    is_prime,
    local_reduction_data,
    sha256,
    sturm_bound_weight_two,
)

API = "https://www.lmfdb.org/api/mf_newforms/"
PAGE_SIZE = 100
USER_AGENT = "STAR-Labs-ACSC-Newform-Acquisition/0.1 (reproducible research)"


def records_from_payload(payload: Any) -> list[dict[str, Any]]:
    """Extract record dictionaries from documented API response envelopes."""
    found: list[dict[str, Any]] = []

    def visit(value: Any) -> None:
        if isinstance(value, dict):
            if "label" in value and "level" in value and "traces" in value:
                found.append(value)
                return
            for child in value.values():
                visit(child)
        elif isinstance(value, list):
            for child in value:
                visit(child)

    visit(payload)
    unique: dict[str, dict[str, Any]] = {}
    for record in found:
        label = str(record["label"])
        if label in unique and unique[label] != record:
            raise ValueError(f"conflicting duplicate API records for {label}")
        unique[label] = record
    return [unique[key] for key in sorted(unique)]


def query_url(level: int, offset: int) -> str:
    # LMFDB legacy API integer values use the prefix form i128, not i:128.
    query = urllib.parse.urlencode([
        ("level", f"i{level}"),
        ("weight", "i2"),
        ("char_order", "i1"),
        ("char_degree", "i1"),
        ("dim", "i1"),
        ("_format", "json"),
        ("_offset", str(offset)),
    ])
    return API + "?" + query


def fetch_page(url: str) -> bytes:
    last_error: Exception | None = None
    for attempt in range(4):
        request = urllib.request.Request(
            url,
            headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
        )
        try:
            with urllib.request.urlopen(request, timeout=45) as response:
                raw = response.read()
            if not raw:
                raise ValueError("LMFDB returned an empty response body")
            return raw
        except (urllib.error.URLError, TimeoutError, ValueError) as exc:
            last_error = exc
            if attempt < 3:
                time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"LMFDB request failed after four attempts: {url}: {last_error}")


def fetch_level(level: int) -> list[tuple[dict[str, Any], bytes, str]]:
    candidates: list[tuple[dict[str, Any], bytes, str]] = []
    offset = 0
    while offset < 10000:
        url = query_url(level, offset)
        raw = fetch_page(url)
        try:
            payload = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            preview = raw[:240].decode("utf-8", errors="replace").replace("\\n", " ")
            raise RuntimeError(
                f"LMFDB returned a non-JSON response for conductor {level} "
                f"(HTTP body {len(raw)} bytes; preview={preview!r}; url={url})"
            ) from exc
        if isinstance(payload, dict) and payload.get("type") == "API_ERROR":
            raise RuntimeError(f"LMFDB API error for conductor {level}: {payload}")
        records = records_from_payload(payload)
        if not records:
            break
        candidates.extend((record, raw, url) for record in records)
        if len(records) < PAGE_SIZE:
            break
        offset += PAGE_SIZE
        time.sleep(0.2)
    else:
        raise RuntimeError(f"LMFDB query for conductor {level} reached the 10,000-record API ceiling")
    return candidates


def row_template(curve: dict[str, Any], level: int) -> dict[str, str]:
    return {
        "curve_label": str(curve["label"]),
        "isogeny_class_label": str(curve["isogeny_class"]),
        "newform_label": "",
        "weight": "2",
        "nebentypus_label": "",
        "level": str(level),
        "root_number": "",
        "good_prime_fingerprint_primes": "",
        "good_prime_fingerprint_values": "",
        "sturm_bound": "",
        "q_expansion_coefficient_range": "",
        "q_expansion_through_sturm_sha256": "",
        "level_source_id": "",
        "root_number_source_id": "",
        "coefficient_source_id": "",
        "linkage_method": "exact-weight-two-q-expansion-through-Sturm-bound",
        "source_manifest_id": "ACSC-TAMAGAWA-NEWFORM-MATCH-001",
        "source_url": "",
        "source_sha256": "",
        "record_status": "ACQUISITION_UNRESOLVED",
        "notes": "",
    }


def select_exact_match(
    curve: dict[str, Any],
    candidates: list[tuple[dict[str, Any], bytes, str]],
) -> tuple[dict[str, Any], bytes, str, int, list[int]] | None:
    level = exact_integer(curve["core_signature"]["conductor"], "curve.conductor")
    ainvs = [exact_integer(x, "curve.ainvs") for x in curve["ainvs"]]
    bound = sturm_bound_weight_two(level)
    curve_coeffs, _ = curve_coefficients(ainvs, level, bound)
    matches = []
    for record, raw, url in candidates:
        try:
            if exact_integer(record.get("level"), "source.level") != level:
                continue
            if exact_integer(record.get("weight"), "source.weight") != 2:
                continue
            if exact_integer(record.get("dim"), "source.dim") != 1:
                continue
            if exact_integer(record.get("char_order"), "source.char_order") != 1:
                continue
            if exact_integer(record.get("char_degree"), "source.char_degree") != 1:
                continue
            traces = record.get("traces")
            if not isinstance(traces, list) or len(traces) < bound:
                continue
            coefficients = [exact_integer(v, f"traces[{i + 1}]") for i, v in enumerate(traces[:bound])]
            if coefficients == curve_coeffs:
                matches.append((record, raw, url, bound, coefficients))
        except (TypeError, ValueError, KeyError):
            continue
    if len(matches) > 1:
        labels = [str(item[0].get("label")) for item in matches]
        raise ValueError(f"{curve['label']}: multiple exact newform matches: {labels}")
    return matches[0] if matches else None


def make_registry_row(
    curve: dict[str, Any],
    match: tuple[dict[str, Any], bytes, str, int, list[int]],
) -> tuple[dict[str, str], bytes]:
    record, raw, url, bound, coefficients = match
    level = exact_integer(curve["core_signature"]["conductor"], "curve.conductor")
    fricke = exact_integer(record.get("fricke_eigenval"), "source.fricke_eigenval")
    if fricke not in {-1, 1}:
        raise ValueError(f"{curve['label']}: source Fricke eigenvalue is not +/-1")
    char_label = str(record.get("char_orbit_label", "")).strip()
    if not char_label:
        raise ValueError(f"{curve['label']}: LMFDB char_orbit_label is empty")
    ainvs = [exact_integer(x, "curve.ainvs") for x in curve["ainvs"]]
    fingerprint_primes = [p for p in range(2, 32) if is_prime(p) and level % p != 0]
    fingerprint_values = [local_reduction_data(ainvs, p)[2] for p in fingerprint_primes]
    row = row_template(curve, level)
    row.update({
        "newform_label": str(record["label"]),
        "nebentypus_label": char_label,
        "root_number": str(-fricke),
        "good_prime_fingerprint_primes": ";".join(map(str, fingerprint_primes)),
        "good_prime_fingerprint_values": ";".join(map(str, fingerprint_values)),
        "sturm_bound": str(bound),
        "q_expansion_coefficient_range": f"1..{bound}",
        "q_expansion_through_sturm_sha256": sha256(canonical_coefficients(coefficients)),
        "level_source_id": url,
        "root_number_source_id": url + "#fricke_eigenval",
        "coefficient_source_id": url,
        "source_url": url,
        "source_sha256": sha256(raw),
        "record_status": "ACQUIRED_PENDING_VALIDATION",
        "notes": "Weight-two trivial-character root number derived from the source Fricke eigenvalue.",
    })
    return row, raw


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cohort", type=Path, default=Path("data/ACSC-TORSION-001/representative_cohort.json"))
    parser.add_argument("--target-scope", type=Path, default=Path("data/ACSC-TAMAGAWA-001/target_scope.json"))
    parser.add_argument("--manifest-template", type=Path, default=Path("data/ACSC-TAMAGAWA-001/newform_source_manifest.template.json"))
    parser.add_argument("--output-dir", type=Path, default=Path("newform-acquisition"))
    args = parser.parse_args()

    cohort_raw = args.cohort.read_bytes()
    scope_raw = args.target_scope.read_bytes()
    cohort = json.loads(cohort_raw.decode("utf-8"))
    scope = json.loads(scope_raw.decode("utf-8"))
    manifest = json.loads(args.manifest_template.read_text(encoding="utf-8"))
    curves = cohort.get("curves", [])
    expected = int(manifest["target"]["expected_curve_rows"])
    if len(curves) != expected or len({str(c["label"]) for c in curves}) != expected:
        raise SystemExit(f"frozen cohort must contain exactly {expected} unique curve labels")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    records_dir = args.output_dir / "newform_source_records"
    records_dir.mkdir(parents=True, exist_ok=True)
    levels = sorted({int(c["core_signature"]["conductor"]) for c in curves})
    candidates_by_level: dict[int, list[tuple[dict[str, Any], bytes, str]]] = {}
    level_errors: dict[int, str] = {}
    for level in levels:
        try:
            candidates_by_level[level] = fetch_level(level)
        except Exception as exc:
            candidates_by_level[level] = []
            level_errors[level] = str(exc)
        time.sleep(0.2)

    registry_rows: list[dict[str, str]] = []
    unresolved: list[dict[str, str]] = []
    acquired_forms: set[str] = set()
    acquired_curves = 0
    for curve in curves:
        label = str(curve["label"])
        level = int(curve["core_signature"]["conductor"])
        row = row_template(curve, level)
        try:
            match = select_exact_match(curve, candidates_by_level.get(level, []))
            if match is None:
                reason = level_errors.get(level, "no unique exact Sturm-bound match among queried rational newforms")
                unresolved.append({"curve_label": label, "reason": reason})
                row["notes"] = reason
            else:
                row, raw = make_registry_row(curve, match)
                (records_dir / f"{label}.json").write_bytes(raw)
                acquired_curves += 1
                acquired_forms.add(row["newform_label"])
        except Exception as exc:
            row["notes"] = str(exc)
            unresolved.append({"curve_label": label, "reason": str(exc)})
        registry_rows.append(row)

    registry_path = args.output_dir / "newform_reference.csv"
    with registry_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=REGISTRY_COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(registry_rows)
    registry_raw = registry_path.read_bytes()

    manifest["status"] = "ACQUIRED_PENDING_VALIDATION" if acquired_curves == expected else "ACQUISITION_INCOMPLETE"
    manifest["source"]["retrieval_timestamp_utc"] = dt.datetime.now(dt.timezone.utc).isoformat().replace("+00:00", "Z")
    manifest["source"]["database_timestamp"] = None
    manifest["source"]["software_or_data_release"] = None
    manifest["source"]["query_scope"] = "weight=2, char_order=1, char_degree=1, dim=1, filtered by exact level; exact q-expansion through Sturm bound selects a form"
    manifest["source"]["root_number_derivation"] = "weight 2, trivial character: root_number = -fricke_eigenval"
    manifest["target"]["cohort_path"] = args.cohort.as_posix()
    manifest["target"]["cohort_git_blob_sha256"] = git_blob_sha256(cohort_raw)
    manifest["target"]["target_scope_path"] = args.target_scope.as_posix()
    manifest["target"]["target_scope_git_blob_sha256"] = git_blob_sha256(scope_raw)
    manifest["target"]["raw_source_record_path_pattern"] = records_dir.as_posix() + "/<curve_label>.json"
    manifest["integrity"]["normalized_registry_path"] = registry_path.as_posix()
    manifest["integrity"]["normalized_registry_sha256"] = sha256(registry_raw)
    manifest["integrity"]["normalized_registry_git_blob_sha256"] = git_blob_sha256(registry_raw)
    manifest_path = args.output_dir / "source_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    report = {
        "schema_version": "0.1",
        "protocol_id": "ACSC-TAMAGAWA-NEWFORM-MATCH-001",
        "status": "ACQUIRED_PENDING_VALIDATION" if acquired_curves == expected else "ACQUISITION_INCOMPLETE",
        "expected_curve_count": expected,
        "acquired_curve_record_count": acquired_curves,
        "unique_newform_count": len(acquired_forms),
        "level_query_count": len(levels),
        "levels": levels,
        "level_query_errors": {str(k): v for k, v in sorted(level_errors.items())},
        "unresolved": unresolved,
        "registry_path": registry_path.as_posix(),
        "manifest_path": manifest_path.as_posix(),
        "source_records_dir": records_dir.as_posix(),
        "source": "LMFDB mf_newforms API; exact API response pages preserved per curve label",
        "non_claims": [
            "Acquisition is not validation; run the exact Sturm-bound validator separately.",
            "LMFDB is a distinct data channel, not independent investigator replication.",
            "No p-minimality or Swan-conductor certification is produced by acquisition.",
        ],
    }
    (args.output_dir / "acquisition-report.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(json.dumps({k: report[k] for k in ("status", "expected_curve_count", "acquired_curve_record_count", "unique_newform_count", "level_query_count")}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
