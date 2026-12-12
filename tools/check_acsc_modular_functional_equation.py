#!/usr/bin/env python3
"""Numerical central functional-equation check against an external newform registry.

This is a global level/root-number check, not a prime-by-prime Swan computation.
It requires a separately sourced, SHA-256-pinned newform reference CSV.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
import re
from fractions import Fraction
from pathlib import Path

try:
    import mpmath as mp
except ImportError:  # Pure validation helpers remain importable without the optional numerical dependency.
    mp = None


def _require_mpmath():
    if mp is None:
        raise RuntimeError(
            "mpmath is required for the numerical functional-equation check; "
            "install requirements-functional-equation.txt"
        )
    return mp


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def read_csv_bytes(raw: bytes) -> list[dict[str, str]]:
    """Parse a CSV from the exact bytes already read and digest-verified."""
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8"))))


def require_ok_local_results(rows: list[dict[str, str]]) -> None:
    bad_rows = [index for index, row in enumerate(rows, start=1)
                if row.get("status") != "OK"]
    if bad_rows:
        raise ValueError(
            f"local results contain non-OK rows at CSV data rows: {bad_rows[:10]}"
        )


def count_pass_rows(rows: list[dict]) -> int:
    """Count only rows with both explicit positive verdicts; ERROR rows are non-passes."""
    return sum(
        1 for row in rows
        if row.get("level_matches_local_product") is True
        and row.get("functional_equation_numerical_check_passes") is True
    )


def validate_cohort_labels(curves: list[dict], references: list[dict[str, str]]) -> list[str]:
    labels = [curve["label"] for curve in curves]
    if len(labels) != 222 or len(set(labels)) != 222:
        raise ValueError("frozen cohort must contain exactly 222 unique curve labels")
    reference_labels = {row["curve_label"] for row in references}
    if set(labels) != reference_labels:
        raise ValueError("newform reference labels do not exactly match the frozen 222-class cohort")
    return labels


def max_prime_power_exponent(p: int, bound: int) -> int:
    """Return the largest k with p**k <= bound using integer arithmetic."""
    exponent = 0
    power = 1
    while power <= bound // p:
        power *= p
        exponent += 1
    return exponent


def q(value: object) -> Fraction:
    return value if isinstance(value, Fraction) else Fraction(str(value))


def valuation_int(n: int, p: int) -> int:
    n = abs(n)
    if n == 0:
        raise ValueError("zero has infinite p-adic valuation")
    v = 0
    while n % p == 0:
        n //= p
        v += 1
    return v


def residue(x: Fraction, p: int) -> int:
    if x.denominator % p == 0:
        raise ValueError(f"coefficient denominator is not a p-unit at p={p}")
    return (x.numerator % p) * pow(x.denominator % p, -1, p) % p


def legendre(a: int, p: int) -> int:
    a %= p
    if a == 0:
        return 0
    value = pow(a, (p - 1) // 2, p)
    return 1 if value == 1 else -1


def point_count(ainvs: list[object], p: int) -> int:
    """Count E(F_p) exactly for an integral-at-p Weierstrass model."""
    a1, a2, a3, a4, a6 = [residue(q(x), p) for x in ainvs]
    if p == 2:
        affine = 0
        for x in range(p):
            for y in range(p):
                lhs = (y*y + a1*x*y + a3*y) % p
                rhs = (x*x*x + a2*x*x + a4*x + a6) % p
                affine += lhs == rhs
        return affine + 1

    b2 = (a1*a1 + 4*a2) % p
    b4 = (a1*a3 + 2*a4) % p
    b6 = (a3*a3 + 4*a6) % p
    character_sum = 0
    for x in range(p):
        rhs = (4*pow(x, 3, p) + b2*x*x + 2*b4*x + b6) % p
        character_sum += legendre(rhs, p)
    return p + 1 + character_sum


def primes_up_to(n: int) -> list[int]:
    sieve = bytearray(b"\x01") * (n + 1)
    sieve[:2] = b"\x00\x00"
    for p in range(2, math.isqrt(n) + 1):
        if sieve[p]:
            sieve[p*p:n+1:p] = b"\x00" * (((n - p*p) // p) + 1)
    return [p for p in range(2, n + 1) if sieve[p]]


def factor_support(n: int) -> list[int]:
    out = []
    for p in primes_up_to(math.isqrt(n) + 1):
        if n % p == 0:
            out.append(p)
            while n % p == 0:
                n //= p
    if n > 1:
        out.append(n)
    return out


def local_ap(reduction: str) -> int:
    if reduction == "split_multiplicative":
        return 1
    if reduction == "nonsplit_multiplicative":
        return -1
    if reduction == "additive":
        return 0
    raise ValueError(f"unknown bad-prime reduction class: {reduction}")


def build_coefficients(ainvs: list[object], level: int,
                       local_rows: list[dict[str, str]], bound: int,
                       expected_representative_ids: set[str]) -> tuple[list[int], list[dict]]:
    local_by_prime: dict[int, list[dict[str, str]]] = {}
    for row in local_rows:
        local_by_prime.setdefault(int(row["p"]), []).append(row)
    support = factor_support(level)
    if set(local_by_prime) != set(support):
        raise ValueError(
            f"local result support does not match newform level: "
            f"local={sorted(local_by_prime)}, level={support}"
        )

    bad_ap = {}
    for p, group in local_by_prime.items():
        if len(group) != 3:
            raise ValueError(f"expected three representative rows at bad prime {p}")
        representative_ids = {row.get("representative_id", "") for row in group}
        if representative_ids != expected_representative_ids:
            raise ValueError(
                f"bad-prime representatives at p={p} do not match the frozen set: "
                f"actual={sorted(representative_ids)}, expected={sorted(expected_representative_ids)}"
            )
        identities = {
            (row["reduction_class"], row["conductor_exponent"],
             row["kodaira_symbol"], row["tamagawa_number"])
            for row in group
        }
        if len(identities) != 1:
            raise ValueError(f"representatives disagree at bad prime {p}")
        bad_ap[p] = local_ap(group[0]["reduction_class"])

    prime_list = primes_up_to(bound)
    ap_map = {}
    for p in prime_list:
        ap_map[p] = bad_ap[p] if p in bad_ap else p + 1 - point_count(ainvs, p)

    prime_power: dict[tuple[int, int], int] = {}
    for p in prime_list:
        ap = ap_map[p]
        prime_power[(p, 0)] = 1
        prime_power[(p, 1)] = ap
        for exponent in range(2, max_prime_power_exponent(p, bound) + 1):
            if p in bad_ap:
                reduction = next(iter(local_by_prime[p]))["reduction_class"]
                value = 0 if reduction == "additive" else ap**exponent
            else:
                value = ap * prime_power[(p, exponent - 1)] - p * prime_power[(p, exponent - 2)]
            prime_power[(p, exponent)] = value

    spf = list(range(bound + 1))
    for p in prime_list:
        for n in range(p*p, bound + 1, p):
            if spf[n] == n:
                spf[n] = p
    coefficients = [0] * (bound + 1)
    coefficients[1] = 1
    for n in range(2, bound + 1):
        p = spf[n]
        m, exponent = n, 0
        while m % p == 0:
            m //= p
            exponent += 1
        coefficients[n] = prime_power[(p, exponent)] * coefficients[m]
    return coefficients, [
        {"prime": p, "a_p": ap_map[p], "source": "bad_local_reduction" if p in bad_ap else "finite_field_point_count"}
        for p in prime_list
    ]


def geometric_tail_bound(c: mp.mpf, t: mp.mpf, truncation: int, mp_module=None) -> mp.mpf:
    """Conservative AFE tail bound from |a_n| <= d(n)*sqrt(n) <= 2*n."""
    mp_module = _require_mpmath() if mp_module is None else mp_module
    q1 = mp_module.exp(-c * t)
    q2 = mp_module.exp(-c / t)
    first = q1 ** (truncation + 1) / (1 - q1)
    second = q2 ** (truncation + 1) / (1 - q2)
    return (mp_module.mpf(2) / c) * (first + second)


def choose_truncation(level: int, tail_tolerance: mp.mpf, max_bound: int,
                      dps: int) -> int:
    """Choose the smallest geometric AFE truncation meeting both t-tail targets."""
    if level <= 0 or max_bound < 1 or tail_tolerance <= 0:
        raise ValueError("level, maximum truncation and tail tolerance must be positive")
    mp_module = _require_mpmath()
    with mp_module.workdps(dps):
        c = 2 * mp_module.pi / mp_module.sqrt(level)
        candidate = min(64, max_bound)
        while True:
            tail1 = geometric_tail_bound(c, mp_module.mpf(1), candidate, mp_module)
            tail12 = geometric_tail_bound(c, mp_module.mpf("1.2"), candidate, mp_module)
            if max(tail1, tail12) <= tail_tolerance:
                return candidate
            if candidate == max_bound:
                break
            candidate = min(max_bound, candidate * 2)
    raise ValueError(
        f"AFE tail tolerance {tail_tolerance} not reached by M={max_bound}"
    )


def central_value(coefficients: list[int], level: int, root_number: int,
                  t: mp.mpf, dps: int) -> tuple[mp.mpf, mp.mpf]:
    mp_module = _require_mpmath()
    with mp_module.workdps(dps):
        c = 2 * mp_module.pi / mp_module.sqrt(level)
        total = mp_module.mpf("0")
        for n in range(1, len(coefficients)):
            an = coefficients[n]
            if an:
                x1 = c * n * t
                x2 = c * n / t
                total += mp_module.mpf(an) / (c*n) * (mp_module.exp(-x1) + root_number*mp_module.exp(-x2))
        tail = geometric_tail_bound(c, t, len(coefficients) - 1, mp_module)
        return +total, +tail


def verify_curve(label: str, ainvs: list[object], reference: dict[str, str],
                 local_rows: list[dict[str, str]], expected_representative_ids: set[str],
                 max_bound: int, dps: int, tail_tolerance: str) -> dict:
    mp_module = _require_mpmath()
    level = int(reference["level"])
    root = int(reference["root_number"])
    if root not in (-1, 1):
        raise ValueError(f"{label}: root_number must be -1 or +1")
    with mp_module.workdps(2*dps):
        tolerance = mp_module.mpf(tail_tolerance)
        bound = choose_truncation(level, tolerance, max_bound, dps)
        coeffs, ap_rows = build_coefficients(
            ainvs, level, local_rows, bound, expected_representative_ids
        )
        t1, tail1 = central_value(coeffs, level, root, mp_module.mpf(1), dps)
        t2, tail2 = central_value(coeffs, level, root, mp_module.mpf("1.2"), dps)
        t1_hi, _ = central_value(coeffs, level, root, mp_module.mpf(1), 2*dps)
        t2_hi, _ = central_value(coeffs, level, root, mp_module.mpf("1.2"), 2*dps)
        precision_guard = max(abs(t1-t1_hi), abs(t2-t2_hi))
        discrepancy = abs(t1-t2)
        allowed = tail1 + tail2 + 10*precision_guard
        local_product = math.prod(
            int(p) ** int(group[0]["conductor_exponent"])
            for p, group in _group_by_prime(local_rows).items()
        )
        passed = (
            tail1 <= tolerance and tail2 <= tolerance
            and discrepancy <= allowed
        )
        return {
            "curve_label": label,
            "newform_label": reference["newform_label"],
            "independent_newform_level": level,
            "local_conductor_product": local_product,
            "root_number": root,
            "source_url": reference["source_url"],
            "source_file_sha256": reference["source_sha256"],
            "bound_M": bound,
            "requested_tail_tolerance": mp.nstr(tolerance, dps),
            "precision_dps": dps,
            "lambda_t1": mp.nstr(t1, dps),
            "lambda_t1_2": mp.nstr(t2, dps),
            "parameter_discrepancy": mp.nstr(discrepancy, dps),
            "tail_bound_t1": mp.nstr(tail1, dps),
            "tail_bound_t1_2": mp.nstr(tail2, dps),
            "precision_guard": mp.nstr(precision_guard, dps),
            "allowed_discrepancy": mp.nstr(allowed, dps),
            "level_matches_local_product": level == local_product,
            "functional_equation_numerical_check_passes": passed,
            "a_p_sources": ap_rows,
            "non_claim": "This global numerical test does not identify an individual local Swan exponent.",
        }


def _group_by_prime(rows):
    grouped = {}
    for row in rows:
        grouped.setdefault(int(row["p"]), []).append(row)
    return grouped


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cohort", type=Path, required=True)
    parser.add_argument("--local-results", type=Path, required=True)
    parser.add_argument("--newform-reference", type=Path, required=True)
    parser.add_argument("--expected-reference-sha256", required=True)
    parser.add_argument("--output", type=Path, default=Path("functional-equation-report.json"))
    parser.add_argument("--bound", type=int, default=10000, help="maximum AFE truncation; the actual bound is chosen from the tail target")
    parser.add_argument("--dps", type=int, default=60)
    parser.add_argument("--tail-tolerance", default="1e-30")
    args = parser.parse_args()
    _require_mpmath()

    reference_raw = args.newform_reference.read_bytes()
    reference_sha = hashlib.sha256(reference_raw).hexdigest()
    if reference_sha != args.expected_reference_sha256:
        raise SystemExit("newform reference registry does not match the independently pinned SHA-256")
    references = read_csv_bytes(reference_raw)
    required = {"curve_label", "newform_label", "level", "root_number", "source_url", "source_sha256"}
    if not references or not required.issubset(references[0]):
        raise SystemExit("newform reference registry is empty or has an incomplete schema")
    if len(references) != 222 or len({r["curve_label"] for r in references}) != 222:
        raise SystemExit("newform reference registry must cover 222 unique curve labels")
    for row in references:
        if not row["source_url"].startswith("https://") or not re.fullmatch(r"[0-9a-f]{64}", row["source_sha256"]):
            raise SystemExit("newform source provenance must contain HTTPS URL and SHA-256")

    cohort = json.loads(args.cohort.read_text(encoding="utf-8"))
    curves = cohort.get("curves", [])
    transformations = cohort.get("transformations", [])
    expected_representative_ids = {str(spec["id"]) for spec in transformations}
    if len(transformations) != 3 or len(expected_representative_ids) != 3:
        raise SystemExit("frozen cohort must define exactly three distinct representative IDs")

    local_rows = read_csv(args.local_results)
    try:
        require_ok_local_results(local_rows)
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc

    by_label = {}
    for row in local_rows:
        by_label.setdefault(row["label"], []).append(row)
    try:
        labels = validate_cohort_labels(curves, references)
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc
    report_rows = []
    failures = []
    by_reference = {row["curve_label"]: row for row in references}
    for curve in curves:
        label = curve["label"]
        try:
            result = verify_curve(
                label, curve["ainvs"], by_reference[label], by_label.get(label, []),
                expected_representative_ids, args.bound, args.dps, args.tail_tolerance
            )
            report_rows.append(result)
            if not result["level_matches_local_product"] or not result["functional_equation_numerical_check_passes"]:
                failures.append(label)
        except Exception as exc:
            report_rows.append({"curve_label": label, "status": "ERROR", "error": f"{type(exc).__name__}: {exc}"})
            failures.append(label)

    output = {
        "protocol_id": "ACSC-TAMAGAWA-001",
        "test": "external_newform_level_and_central_functional_equation",
        "reference_registry_sha256": reference_sha,
        "curve_count": len(report_rows),
        "pass_count": count_pass_rows(report_rows),
        "failure_count": len(failures),
        "failures": failures,
        "rows": report_rows,
        "non_claims": [
            "This numerical check is not a proof of modularity or a proof of the functional equation.",
            "It validates the global level/root number, not an individual Swan exponent if multiple local exponents are suspect.",
            "The root number and newform level must come from the independently sourced registry.",
            "No local Swan term is certified by Ogg's identity.",
        ],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({k: output[k] for k in ("curve_count", "pass_count", "failure_count", "reference_registry_sha256")}, sort_keys=True))
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
