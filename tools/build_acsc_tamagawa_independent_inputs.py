#!/usr/bin/env python3
"""Build the frozen 1,560-row input matrix for the Python/Hecke comparison.

Only Python's standard library is used.  This script derives representative
models from the pinned PR #14 cohort; it does not compute local arithmetic.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
from fractions import Fraction
from pathlib import Path

EXPECTED_CURVES = 222
EXPECTED_PAIRS = 111
EXPECTED_MODELS = 666
EXPECTED_ROWS = 1560
EXPECTED_TARGET_SCOPE_GIT_BLOB_OID = "63356dc558a73370c7a264aecd01e109acba02f436c6f44a1e57159a6c582a24"
EXPECTED_COHORT_SHA256 = "526682b83d5613504c0d671dfe0cebe819ff203e82f986e564a9cfa57c247dcd"
EXPECTED_COHORT_GIT_BLOB_OID = "54e8521060596613b45831a70f1c31e708dbbbeabcd88edd8537c7dfecf84f49"


def q(value: object) -> Fraction:
    return value if isinstance(value, Fraction) else Fraction(str(value))


def qtext(value: Fraction) -> str:
    value = q(value)
    return str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"


def transform_ainvs(ainvs, spec):
    a1, a2, a3, a4, a6 = map(q, ainvs)
    u, r, s, t = (q(spec[name]) for name in ("u", "r", "s", "t"))
    if u == 0:
        raise ValueError("frozen Weierstrass transformation has u=0")
    return (
        (a1 + 2*s) / u,
        (a2 - s*a1 + 3*r - s*s) / (u**2),
        (a3 + r*a1 + 2*t) / (u**3),
        (a4 - s*a3 + 2*r*a2 - (t + r*s)*a1 + 3*r*r - 2*s*t) / (u**4),
        (a6 + r*a4 + r*r*a2 + r**3 - t*a3 - r*t*a1 - t*t) / (u**6),
    )


def invariants(ainvs):
    a1, a2, a3, a4, a6 = map(q, ainvs)
    b2 = a1*a1 + 4*a2
    b4 = a1*a3 + 2*a4
    b6 = a3*a3 + 4*a6
    b8 = a1*a1*a6 + 4*a2*a6 - a1*a3*a4 + a2*a3*a3 - a4*a4
    c4 = b2*b2 - 24*b4
    delta = -(b2*b2*b8 + 8*b4*b4*b4 + 27*b6*b6 - 9*b2*b4*b6)
    if delta == 0:
        raise ValueError("singular curve in frozen cohort")
    return c4, delta


def valuation_integer(n: int, p: int) -> int:
    if n == 0:
        raise ValueError("zero has no finite p-adic valuation")
    n = abs(n)
    v = 0
    while n % p == 0:
        n //= p
        v += 1
    return v


def valuation_q(value: Fraction, p: int) -> int | float:
    value = q(value)
    if value == 0:
        return math.inf
    return valuation_integer(abs(value.numerator), p) - valuation_integer(value.denominator, p)


def factor_support(n: int) -> list[int]:
    n = abs(int(n))
    if n <= 0:
        raise ValueError("conductor and minimal discriminant must be positive")
    out = []
    d = 2
    while d*d <= n:
        if n % d == 0:
            out.append(d)
            while n % d == 0:
                n //= d
        d = 3 if d == 2 else d + 2
    if n > 1:
        out.append(n)
    return out


def sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def git_blob_sha256(raw: bytes) -> str:
    """Return the Git repository SHA-256 blob object ID."""
    header = b"blob " + str(len(raw)).encode("ascii") + b"\0"
    return hashlib.sha256(header + raw).hexdigest()


def safe_csv_text(value: object, field: str) -> str:
    """Reject spreadsheet formula and CSV control characters in metadata."""
    text = str(value)
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", text):
        raise SystemExit(f"unsafe {field} value in frozen cohort: {text!r}")
    return text

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target-scope", type=Path, default=Path("data/ACSC-TAMAGAWA-001/target_scope.json"))
    parser.add_argument("--cohort", type=Path, default=Path("data/ACSC-TORSION-001/representative_cohort.json"))
    parser.add_argument("--output-csv", type=Path, default=Path("independent-inputs.csv"))
    parser.add_argument("--output-metadata", type=Path, default=Path("independent-inputs-metadata.json"))
    args = parser.parse_args()

    target_raw = args.target_scope.read_bytes()
    cohort_raw = args.cohort.read_bytes()
    target = json.loads(target_raw)
    cohort = json.loads(cohort_raw)
    target_git_blob = git_blob_sha256(target_raw)
    if target_git_blob != EXPECTED_TARGET_SCOPE_GIT_BLOB_OID:
        raise SystemExit("target_scope.json differs from the independently pinned PR #14 file")
    actual_cohort_sha = sha256(cohort_raw)
    if actual_cohort_sha != EXPECTED_COHORT_SHA256:
        raise SystemExit("cohort SHA-256 differs from the independently pinned PR #14 cohort")
    git_blob = git_blob_sha256(cohort_raw)
    if git_blob != EXPECTED_COHORT_GIT_BLOB_OID:
        raise SystemExit("cohort Git blob SHA-256 differs from the independently pinned PR #14 cohort")
    if target["source"]["cohort_sha256"] != EXPECTED_COHORT_SHA256:
        raise SystemExit("target scope cohort digest does not match the independent implementation pin")
    if target["source"]["cohort_git_blob_oid"] != EXPECTED_COHORT_GIT_BLOB_OID:
        raise SystemExit("target scope Git blob digest does not match the independent implementation pin")
    expected = target.get("expected_counts", {})
    locked_counts = {
        "source_snapshot_records": 5113,
        "collision_pairs": EXPECTED_PAIRS,
        "rational_isomorphism_classes": EXPECTED_CURVES,
        "representative_models_per_class": 3,
        "expected_representative_models": EXPECTED_MODELS,
    }
    if expected != locked_counts:
        raise SystemExit(f"PR #14 expected cohort counts differ from the implementation lock: {expected}")
    if target.get("protocol_id") != "ACSC-TAMAGAWA-001":
        raise SystemExit("target scope protocol ID is not ACSC-TAMAGAWA-001")
    if len(cohort.get("curves", [])) != EXPECTED_CURVES:
        raise SystemExit("frozen cohort curve count is not 222")
    if len(cohort.get("pairs", [])) != EXPECTED_PAIRS:
        raise SystemExit("frozen cohort pair count is not 111")
    if len(cohort.get("transformations", [])) != 3:
        raise SystemExit("frozen cohort must carry exactly three representative transformations")
    if target.get("curve_labels") != [curve["label"] for curve in cohort["curves"]]:
        raise SystemExit("target-scope labels differ from the source cohort order")
    if target.get("pair_ids") != [pair["pair_id"] for pair in cohort["pairs"]]:
        raise SystemExit("target-scope pair IDs differ from the source cohort order")
    if target.get("representative_transformations") != cohort["transformations"]:
        raise SystemExit("target-scope transformations differ from the source cohort")

    fields = ["model_index", "label", "representative_id", "p",
              "a1", "a2", "a3", "a4", "a6",
              "expected_conductor_exponent", "expected_minimal_discriminant_valuation",
              "reference_conductor", "reference_abs_minimal_discriminant"]
    rows = []
    model_count = 0
    additive_at_2 = []
    additive_at_3 = []
    for curve in cohort["curves"]:
        label = safe_csv_text(curve["label"], "curve label")
        core = curve["core_signature"]
        conductor = int(core["conductor"])
        abs_disc = int(core["abs_minimal_discriminant"])
        conductor_support = factor_support(conductor)
        discriminant_support = factor_support(abs_disc)
        if conductor_support != discriminant_support:
            raise SystemExit(f"{label}: conductor/discriminant support mismatch")
        base = tuple(map(q, curve["ainvs"]))
        c4, delta = invariants(base)
        if valuation_q(delta, 2) > 0 and valuation_q(c4, 2) > 0:
            additive_at_2.append(label)
        if valuation_q(delta, 3) > 0 and valuation_q(c4, 3) > 0:
            additive_at_3.append(label)
        if abs(delta) != abs_disc:
            raise SystemExit(f"{label}: base-model discriminant differs from frozen minimal discriminant")
        if c4**3 / delta != q(core["j_invariant"]):
            raise SystemExit(f"{label}: exact model j-invariant differs from frozen source")
        for spec in cohort["transformations"]:
            representative_id = safe_csv_text(spec["id"], "representative ID")
            model_count += 1
            model = transform_ainvs(base, spec)
            c4t, deltat = invariants(model)
            u = q(spec["u"])
            if c4t != c4 / u**4 or deltat != delta / u**12:
                raise SystemExit(f"{label}/{spec['id']}: exact change-of-variables identity failed")
            for p in conductor_support:
                rows.append({
                    "model_index": model_count,
                    "label": label,
                    "representative_id": representative_id,
                    "p": p,
                    "a1": qtext(model[0]), "a2": qtext(model[1]),
                    "a3": qtext(model[2]), "a4": qtext(model[3]),
                    "a6": qtext(model[4]),
                    "expected_conductor_exponent": valuation_integer(conductor, p),
                    "expected_minimal_discriminant_valuation": valuation_integer(abs_disc, p),
                    "reference_conductor": conductor,
                    "reference_abs_minimal_discriminant": abs_disc,
                })
    if len(additive_at_2) != 222 or len(additive_at_3) != 16:
        raise SystemExit(f"frozen wild-prime cohort counts changed: p2={len(additive_at_2)}, p3={len(additive_at_3)}")
    if not set(additive_at_3).issubset(set(additive_at_2)):
        raise SystemExit("p=3 additive classes are not a subset of p=2 additive classes")
    if model_count != EXPECTED_MODELS or len(rows) != EXPECTED_ROWS:
        raise SystemExit(f"frozen matrix size mismatch: models={model_count}, rows={len(rows)}")
    args.output_csv.parent.mkdir(parents=True, exist_ok=True)
    with args.output_csv.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    csv_raw = args.output_csv.read_bytes()
    metadata = {
        "schema_version": "0.1",
        "protocol_id": "ACSC-TAMAGAWA-001",
        "implementation_track": "python_hecke_independent_verification",
        "input_scope_status": "derived_from_frozen_pr14_scope",
        "target_scope_sha256": sha256(target_raw),
        "target_scope_git_blob_oid": target_git_blob,
        "cohort_sha256": actual_cohort_sha,
        "cohort_git_blob_oid": git_blob,
        "cohort_git_blob_oid_expected": target["source"]["cohort_git_blob_oid"],
        "curve_count": EXPECTED_CURVES,
        "collision_pair_count": EXPECTED_PAIRS,
        "model_count": model_count,
        "model_prime_row_count": len(rows),
        "additive_class_count_p2": len(additive_at_2),
        "additive_class_count_p3": len(additive_at_3),
        "additive_labels_p2": additive_at_2,
        "additive_labels_p3": additive_at_3,
        "bad_prime_incidence_count_per_representative_set": len(rows) // len(cohort['transformations']),
        "representative_transformations": cohort["transformations"],
        "input_csv_path": args.output_csv.as_posix(),
        "input_csv_sha256": sha256(csv_raw),
        "non_claims": [
            "This derived input matrix is not an independent source dataset.",
            "The frozen LMFDB local-data snapshot has not been acquired by this script.",
            "The input builder does not compute Tate local data.",
            "No ACSC signature update is authorized.",
        ],
    }
    args.output_metadata.parent.mkdir(parents=True, exist_ok=True)
    args.output_metadata.write_text(json.dumps(metadata, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"models": model_count, "model_prime_rows": len(rows),
                      "csv_sha256": metadata["input_csv_sha256"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
