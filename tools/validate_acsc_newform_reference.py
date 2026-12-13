#!/usr/bin/env python3
"""Validate exact weight-two newform matches for the frozen ACSC cohort.

The tool validates source-pinned LMFDB mf_newforms records against exact
elliptic-curve coefficients through the weight-two Sturm bound. It does not
certify p-minimality or a Swan conductor; successful rows are deliberately
reported as FORM_LEVEL_MATCH_ONLY.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
from decimal import Decimal
from pathlib import Path
from typing import Any


EXPECTED_CURVES = 222
REGISTRY_COLUMNS = (
    "curve_label", "isogeny_class_label", "newform_label", "weight",
    "nebentypus_label", "level", "root_number",
    "good_prime_fingerprint_primes", "good_prime_fingerprint_values",
    "sturm_bound", "q_expansion_coefficient_range",
    "q_expansion_through_sturm_sha256", "level_source_id",
    "root_number_source_id", "coefficient_source_id", "linkage_method",
    "source_manifest_id", "source_url", "source_sha256", "record_status", "notes",
)


class ValidationError(ValueError):
    """Raised when pinned registry/source evidence fails a required check."""


def sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def git_blob_sha256(raw: bytes) -> str:
    """Return Git's SHA-256 blob object digest, including its object header."""
    header = b"blob " + str(len(raw)).encode("ascii") + b"\0"
    return sha256(header + raw)


def verify_pinned_inputs(
    manifest: dict[str, Any],
    *,
    cohort_path: str,
    cohort_raw: bytes,
    target_scope_path: str,
    target_scope_raw: bytes,
    registry_path: str,
    registry_raw: bytes,
) -> None:
    """Fail closed unless manifest containers and all pinned inputs are valid."""
    if not isinstance(manifest, dict):
        raise ValidationError("source manifest must be a JSON object")
    target = manifest.get("target")
    integrity = manifest.get("integrity")
    if not isinstance(target, dict):
        raise ValidationError("source manifest target must be a JSON object")
    if not isinstance(integrity, dict):
        raise ValidationError("source manifest integrity must be a JSON object")
    checks = (
        ("cohort_path", cohort_path, target.get("cohort_path")),
        ("target_scope_path", target_scope_path, target.get("target_scope_path")),
        ("normalized_registry_path", registry_path, integrity.get("normalized_registry_path")),
    )
    for name, supplied, pinned_path in checks:
        if not isinstance(pinned_path, str) or supplied != pinned_path:
            raise ValidationError(f"{name} differs from the source manifest")

    digest_checks = (
        ("cohort", cohort_raw, target.get("cohort_git_blob_sha256")),
        ("target scope", target_scope_raw, target.get("target_scope_git_blob_sha256")),
        ("registry Git blob", registry_raw, integrity.get("normalized_registry_git_blob_sha256")),
    )
    for name, raw, expected in digest_checks:
        if not isinstance(expected, str) or not re.fullmatch(r"[0-9a-f]{64}", expected):
            raise ValidationError(f"manifest has no valid {name} Git-blob SHA-256 pin")
        actual = git_blob_sha256(raw)
        if actual != expected:
            raise ValidationError(f"{name} Git-blob SHA-256 mismatch: expected {expected}, got {actual}")

    expected_registry_sha = integrity.get("normalized_registry_sha256")
    if not isinstance(expected_registry_sha, str) or not re.fullmatch(r"[0-9a-f]{64}", expected_registry_sha):
        raise ValidationError("manifest has no valid normalized registry SHA-256 pin")
    if sha256(registry_raw) != expected_registry_sha:
        raise ValidationError("normalized registry SHA-256 mismatch")


def read_csv_bytes(raw: bytes) -> list[dict[str, str]]:
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValidationError("registry is not valid UTF-8") from exc
    reader = csv.DictReader(io.StringIO(text, newline=""))
    if list(reader.fieldnames or []) != list(REGISTRY_COLUMNS):
        raise ValidationError("registry columns do not match newform_reference.template.csv")
    return list(reader)


def canonical_coefficients(coefficients: list[int]) -> bytes:
    """Comma-separated base-10 integers followed by one LF."""
    return (",".join(str(value) for value in coefficients) + "\n").encode("ascii")


def exact_integer(value: Any, field: str) -> int:
    if isinstance(value, bool):
        raise ValidationError(f"{field} must be an exact integer, not boolean")
    if isinstance(value, int):
        return value
    if isinstance(value, Decimal) and value == value.to_integral_value():
        return int(value)
    if isinstance(value, str) and re.fullmatch(r"-?\d+", value):
        return int(value)
    raise ValidationError(f"{field} is not an exact integer: {value!r}")


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    d = 3
    while d * d <= n:
        if n % d == 0:
            return False
        d += 2
    return True


def prime_factors(n: int) -> list[tuple[int, int]]:
    if n < 1:
        raise ValidationError("level/conductor must be a positive integer")
    factors: list[tuple[int, int]] = []
    d = 2
    while d * d <= n:
        if n % d == 0:
            exponent = 0
            while n % d == 0:
                n //= d
                exponent += 1
            factors.append((d, exponent))
        d = 3 if d == 2 else d + 2
    if n > 1:
        factors.append((n, 1))
    return factors


def sturm_bound_weight_two(level: int) -> int:
    """Return floor([SL2(Z):Gamma0(N)]/6), using exact integer arithmetic."""
    index = 1
    for p, exponent in prime_factors(level):
        index *= p ** (exponent - 1) * (p + 1)
    return index // 6


def weierstrass_invariants(ainvs: list[int]) -> tuple[int, int, int]:
    if len(ainvs) != 5:
        raise ValidationError("a Weierstrass model must have five a-invariants")
    a1, a2, a3, a4, a6 = (exact_integer(v, "a-invariant") for v in ainvs)
    b2 = a1 * a1 + 4 * a2
    b4 = a1 * a3 + 2 * a4
    b6 = a3 * a3 + 4 * a6
    b8 = a1*a1*a6 + 4*a2*a6 - a1*a3*a4 + a2*a3*a3 - a4*a4
    c4 = b2*b2 - 24*b4
    c6 = -b2**3 + 36*b2*b4 - 216*b6
    delta = -(b2*b2*b8 + 8*b4**3 + 27*b6*b6 - 9*b2*b4*b6)
    if delta == 0:
        raise ValidationError("singular Weierstrass model")
    return c4, c6, delta


def valuation(n: int, p: int) -> int | float:
    if n == 0:
        return float("inf")
    n = abs(n)
    exponent = 0
    while n % p == 0:
        n //= p
        exponent += 1
    return exponent


def point_count(ainvs: list[int], p: int) -> int:
    """Count points on a nonsingular Weierstrass reduction over F_p."""
    a1, a2, a3, a4, a6 = ainvs
    affine = 0
    for x in range(p):
        rhs = (x**3 + a2*x*x + a4*x + a6) % p
        linear = (a1*x + a3) % p
        for y in range(p):
            if (y*y + linear*y - rhs) % p == 0:
                affine += 1
    return affine + 1  # the point at infinity


def split_multiplicative(ainvs: list[int], p: int, c6: int) -> bool:
    """Return whether the nodal tangent cone splits over F_p."""
    if p != 2:
        value = (-c6) % p
        if value == 0:
            raise ValidationError("multiplicative reduction has zero -c6 modulo an odd prime")
        return pow(value, (p - 1) // 2, p) == 1

    a1, a2, a3, a4, a6 = ainvs
    singular_points = []
    for x in range(p):
        for y in range(p):
            f = (y*y + a1*x*y + a3*y - x**3 - a2*x*x - a4*x - a6) % p
            fx = (a1*y - 3*x*x - 2*a2*x - a4) % p
            fy = (2*y + a1*x + a3) % p
            if f == 0 and fx == 0 and fy == 0:
                singular_points.append((x, y))
    if len(singular_points) != 1:
        raise ValidationError("could not certify a unique nodal singular point at p=2")
    x0, _ = singular_points[0]
    # Tangent cone: Y^2 + a1*X*Y - (3*x0+a2)*X^2.
    roots = [
        z for z in range(p)
        if (z*z + a1*z - (3*x0 + a2)) % p == 0
    ]
    if len(roots) == 2:
        return True
    if len(roots) == 0:
        return False
    raise ValidationError("multiplicative tangent cone is not an ordinary node")


def local_reduction_data(ainvs: list[int], p: int) -> tuple[str, int, int]:
    """Return diagnostic reduction class, tame exponent, and a_p.

    The supplied equation's p-minimality is not certified here. This is why
    successful newform matches are never promoted beyond FORM_LEVEL_MATCH_ONLY.
    """
    c4, c6, delta = weierstrass_invariants(ainvs)
    vd, vc4 = valuation(delta, p), valuation(c4, p)
    if vd == 0:
        return "good", 0, p + 1 - point_count(ainvs, p)
    if vc4 == 0:
        split = split_multiplicative(ainvs, p, c6)
        return ("split_multiplicative" if split else "nonsplit_multiplicative"), 1, (1 if split else -1)
    return "additive", 2, 0


def prime_power_coefficients(ap: int, p: int, exponent: int, bad_prime: bool) -> int:
    if exponent == 0:
        return 1
    if bad_prime:
        return ap ** exponent
    if exponent == 1:
        return ap
    previous_previous, previous = 1, ap
    for _ in range(2, exponent + 1):
        current = ap * previous - p * previous_previous
        previous_previous, previous = previous, current
    return previous


def curve_coefficients(ainvs: list[int], conductor: int, bound: int) -> tuple[list[int], dict[int, dict[str, Any]]]:
    """Compute a_n(E) for 1 <= n <= bound from exact local Euler factors."""
    bad_primes = {p for p, _ in prime_factors(conductor)}
    local: dict[int, dict[str, Any]] = {}
    prime_values: dict[int, int] = {}
    for p in range(2, bound + 1):
        if not is_prime(p):
            continue
        reduction, epsilon, ap = local_reduction_data(ainvs, p)
        bad = p in bad_primes
        if bad and reduction == "good":
            raise ValidationError(f"conductor is divisible by {p}, but the model has good reduction")
        if not bad and reduction != "good":
            raise ValidationError(f"conductor omits bad-reduction prime {p}")
        prime_values[p] = ap
        local[p] = {
            "reduction_class_from_supplied_model": reduction,
            "tame_epsilon_candidate": epsilon,
            "a_p": ap,
            "p_minimality": "NOT_CERTIFIED_BY_THIS_TOOL",
        }

    coefficients = [0] * (bound + 1)
    coefficients[1] = 1
    for n in range(2, bound + 1):
        remaining, value, d = n, 1, 2
        while d*d <= remaining:
            if remaining % d == 0:
                exponent = 0
                while remaining % d == 0:
                    remaining //= d
                    exponent += 1
                if d not in prime_values:
                    raise ValidationError(f"missing local coefficient for prime {d}")
                value *= prime_power_coefficients(prime_values[d], d, exponent, d in bad_primes)
            d = 3 if d == 2 else d + 2
        if remaining > 1:
            p = remaining
            if p not in prime_values:
                raise ValidationError(f"missing local coefficient for prime {p}")
            value *= prime_power_coefficients(prime_values[p], p, 1, p in bad_primes)
        coefficients[n] = value
    return coefficients[1:], local


def parse_semicolon_integers(value: str, field: str) -> list[int]:
    if not value.strip():
        return []
    pieces = value.split(";")
    if any(not re.fullmatch(r"-?\d+", piece.strip()) for piece in pieces):
        raise ValidationError(f"{field} must be semicolon-separated base-10 integers")
    return [int(piece.strip()) for piece in pieces]


def extract_newform_record(payload: Any, label: str) -> dict[str, Any]:
    """Find exactly one labelled newform record in a raw API response envelope."""
    matches: list[dict[str, Any]] = []

    def visit(value: Any) -> None:
        if isinstance(value, dict):
            if value.get("label") == label:
                matches.append(value)
                return
            for child in value.values():
                visit(child)
        elif isinstance(value, list):
            for child in value:
                visit(child)

    visit(payload)
    if len(matches) == 1:
        return matches[0]
    if len(matches) > 1:
        raise ValidationError(f"raw source response contains multiple records labelled {label}")
    raise ValidationError(f"raw source response does not contain one record labelled {label}")


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if list(reader.fieldnames or []) != list(REGISTRY_COLUMNS):
            raise ValidationError("registry columns do not match newform_reference.template.csv")
        return list(reader)


def validate_reference(
    cohort: dict[str, Any],
    registry_rows: list[dict[str, str]],
    source_records_dir: Path,
    expected_count: int = EXPECTED_CURVES,
) -> dict[str, Any]:
    curves = cohort.get("curves", [])
    expected_labels = [str(curve["label"]) for curve in curves]
    if len(curves) != expected_count or len(set(expected_labels)) != expected_count:
        raise ValidationError(f"cohort must contain {expected_count} unique curve labels")
    if len(registry_rows) != expected_count:
        raise ValidationError(f"registry must contain exactly {expected_count} rows")

    by_label: dict[str, dict[str, str]] = {}
    for row in registry_rows:
        label = row.get("curve_label", "")
        if label in by_label:
            raise ValidationError(f"duplicate registry curve label: {label}")
        by_label[label] = row
    if set(by_label) != set(expected_labels):
        missing = sorted(set(expected_labels) - set(by_label))
        extra = sorted(set(by_label) - set(expected_labels))
        raise ValidationError(f"registry/cohort label mismatch: missing={missing}, extra={extra}")

    results, errors = [], []
    for curve in curves:
        label = str(curve["label"])
        row = by_label[label]
        try:
            level = exact_integer(row["level"], f"{label}.level")
            conductor = exact_integer(curve["core_signature"]["conductor"], f"{label}.conductor")
            if level != conductor:
                raise ValidationError(f"newform level {level} differs from frozen conductor {conductor}")
            if exact_integer(row["weight"], f"{label}.weight") != 2:
                raise ValidationError("newform weight is not 2")
            if row["root_number"] not in {"-1", "1"}:
                raise ValidationError("root_number must be exactly -1 or 1")
            for field in ("level_source_id", "root_number_source_id", "coefficient_source_id",
                          "linkage_method", "source_manifest_id"):
                if not row.get(field, "").strip():
                    raise ValidationError(f"missing {field}")
            if not row["source_url"].startswith("https://"):
                raise ValidationError("source_url must use HTTPS")
            if not re.fullmatch(r"[0-9a-f]{64}", row["source_sha256"]):
                raise ValidationError("malformed source_sha256")
            if not re.fullmatch(r"[A-Za-z0-9._-]+", label):
                raise ValidationError("unsafe curve label for raw-source filename")

            source_path = source_records_dir / f"{label}.json"
            if not source_path.is_file():
                raise ValidationError(f"missing raw source response: {source_path}")
            raw = source_path.read_bytes()
            if sha256(raw) != row["source_sha256"]:
                raise ValidationError("raw source response SHA-256 mismatch")
            payload = json.loads(raw.decode("utf-8"), parse_float=Decimal)
            record = extract_newform_record(payload, row["newform_label"])
            if exact_integer(record.get("level"), "source.level") != level:
                raise ValidationError("source record level mismatch")
            if exact_integer(record.get("weight"), "source.weight") != 2:
                raise ValidationError("source record weight mismatch")
            if exact_integer(record.get("dim"), "source.dim") != 1:
                raise ValidationError("newform orbit is not Q-rational (dim != 1)")
            if exact_integer(record.get("char_order"), "source.char_order") != 1:
                raise ValidationError("source nebentypus is not trivial")
            if exact_integer(record.get("char_degree"), "source.char_degree") != 1:
                raise ValidationError("source character degree is not one")
            fricke_eigenvalue = exact_integer(record.get("fricke_eigenval"), "source.fricke_eigenval")
            if fricke_eigenvalue not in {-1, 1}:
                raise ValidationError("source Fricke eigenvalue is not exactly -1 or 1")
            # For weight k and trivial character, the functional-equation sign is
            # (-1)^(k/2) times the Fricke eigenvalue; here k=2.
            source_root_number = -fricke_eigenvalue
            if exact_integer(row["root_number"], f"{label}.root_number") != source_root_number:
                raise ValidationError("registry root number differs from the source Fricke eigenvalue")

            bound = sturm_bound_weight_two(level)
            if exact_integer(row["sturm_bound"], f"{label}.sturm_bound") != bound:
                raise ValidationError("incorrect weight-two Sturm bound")
            if row["q_expansion_coefficient_range"] != f"1..{bound}":
                raise ValidationError(f"q_expansion_coefficient_range must be 1..{bound}")

            traces = record.get("traces")
            if not isinstance(traces, list) or len(traces) < bound:
                raise ValidationError("source traces vector is shorter than the Sturm bound")
            form_coefficients = [
                exact_integer(value, f"source.traces[{i+1}]")
                for i, value in enumerate(traces[:bound])
            ]
            form_hash = sha256(canonical_coefficients(form_coefficients))
            if form_hash != row["q_expansion_through_sturm_sha256"]:
                raise ValidationError("q-expansion coefficient SHA-256 mismatch")

            ainvs = [exact_integer(value, f"{label}.ainvs") for value in curve["ainvs"]]
            _, _, delta = weierstrass_invariants(ainvs)
            frozen_disc = exact_integer(
                curve["core_signature"]["abs_minimal_discriminant"],
                f"{label}.abs_minimal_discriminant",
            )
            if abs(delta) != frozen_disc:
                raise ValidationError("model discriminant differs from frozen minimal-discriminant value")
            curve_coeffs, local_data = curve_coefficients(ainvs, conductor, bound)
            if curve_coeffs != form_coefficients:
                first = next(
                    i + 1 for i, (a, b) in enumerate(zip(curve_coeffs, form_coefficients)) if a != b
                )
                raise ValidationError(
                    f"q-expansions disagree at n={first}: curve={curve_coeffs[first-1]}, "
                    f"newform={form_coefficients[first-1]}"
                )

            fingerprint_primes = parse_semicolon_integers(
                row["good_prime_fingerprint_primes"], "good_prime_fingerprint_primes"
            )
            fingerprint_values = parse_semicolon_integers(
                row["good_prime_fingerprint_values"], "good_prime_fingerprint_values"
            )
            if len(fingerprint_primes) != len(fingerprint_values):
                raise ValidationError("good-prime fingerprint prime/value lengths differ")
            if len(set(fingerprint_primes)) != len(fingerprint_primes):
                raise ValidationError("good-prime fingerprint contains duplicate primes")
            bad_primes = {q for q, _ in prime_factors(level)}
            for p, value in zip(fingerprint_primes, fingerprint_values):
                if not is_prime(p) or p > 31 or p in bad_primes:
                    raise ValidationError(
                        f"fingerprint prime {p} must be prime, at most 31, and not divide the level"
                    )
                reduction, _, model_ap = local_reduction_data(ainvs, p)
                if reduction != "good":
                    raise ValidationError(f"fingerprint prime {p} is not good for the supplied model")
                if model_ap != value:
                    raise ValidationError(f"good-prime fingerprint mismatch at p={p}")
            source_nebentypus_label = record.get("char_orbit_label", "")
            registry_nebentypus_label = row.get("nebentypus_label", "")
            if not source_nebentypus_label or not registry_nebentypus_label:
                raise ValidationError(f"{label}: nebentypus labels must be nonempty")
            if registry_nebentypus_label != source_nebentypus_label:
                raise ValidationError(f"{label}: nebentypus label differs from the source record")

            results.append({
                "curve_label": label,
                "newform_label": row["newform_label"],
                "level": level,
                "sturm_bound": bound,
                "coefficients_compared": bound,
                "q_expansion_sha256": form_hash,
                "source_sha256": row["source_sha256"],
                "local_reduction_diagnostics": local_data,
                "status": "FORM_LEVEL_MATCH_ONLY",
                "non_claims": [
                    "This tool does not independently certify global or p-minimality.",
                    "A q-expansion match does not by itself certify a local Swan conductor.",
                    "Local reduction diagnostics are not promoted without a separate minimality certificate.",
                ],
            })
        except (ValidationError, KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
            errors.append({"curve_label": label, "error": str(exc)})

    matched = len(results)
    return {
        "schema_version": "0.1",
        "protocol_id": "ACSC-TAMAGAWA-001",
        "test": "exact_weight_two_newform_sturm_match",
        "expected_curve_count": expected_count,
        "matched_curve_count": matched,
        "unresolved_or_failed_curve_count": len(errors),
        "status": "FORM_LEVEL_MATCH_ONLY" if matched == expected_count and not errors else "UNRESOLVED",
        "rows": results,
        "errors": errors,
        "non_claims": [
            "No independently certified Swan exponent at p=2 or p=3 is established by this report.",
            "No p-minimality certificate is produced by this tool.",
            "No ACSC signature change, injectivity theorem, or physical correspondence follows.",
        ],
    }


def unresolved_report(error: Exception) -> dict[str, Any]:
    """Build a fresh fail-closed report for CLI-level input/structure failures."""
    return {
        "schema_version": "0.1",
        "protocol_id": "ACSC-TAMAGAWA-001",
        "test": "exact_weight_two_newform_sturm_match",
        "expected_curve_count": EXPECTED_CURVES,
        "matched_curve_count": 0,
        "unresolved_or_failed_curve_count": EXPECTED_CURVES,
        "status": "UNRESOLVED",
        "rows": [],
        "errors": [{"curve_label": None, "error": str(error)}],
        "non_claims": [
            "CLI input-integrity or structural validation failed; no newform match is accepted.",
            "No independently certified Swan exponent at p=2 or p=3 is established.",
            "No ACSC signature change, injectivity theorem, or physical correspondence follows.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cohort", type=Path, default=Path("data/ACSC-TORSION-001/representative_cohort.json"))
    parser.add_argument("--target-scope", type=Path, default=Path("data/ACSC-TAMAGAWA-001/target_scope.json"))
    parser.add_argument("--registry", type=Path, default=Path("data/ACSC-TAMAGAWA-001/newform_reference.template.csv"))
    parser.add_argument("--manifest", type=Path, default=Path("data/ACSC-TAMAGAWA-001/newform_source_manifest.template.json"))
    parser.add_argument("--source-records-dir", type=Path, default=Path("data/ACSC-TAMAGAWA-001/newform_source_records"))
    parser.add_argument("--output", type=Path, default=Path("newform-match-report.json"))
    args = parser.parse_args()

    try:
        manifest_raw = args.manifest.read_bytes()
        manifest = json.loads(manifest_raw.decode("utf-8"))
        cohort_raw = args.cohort.read_bytes()
        target_scope_raw = args.target_scope.read_bytes()
        registry_raw = args.registry.read_bytes()
        verify_pinned_inputs(
            manifest,
            cohort_path=args.cohort.as_posix(),
            cohort_raw=cohort_raw,
            target_scope_path=args.target_scope.as_posix(),
            target_scope_raw=target_scope_raw,
            registry_path=args.registry.as_posix(),
            registry_raw=registry_raw,
        )
        # Parse the cohort and registry only after every identity pin has passed.
        cohort = json.loads(cohort_raw.decode("utf-8"))
        registry_rows = read_csv_bytes(registry_raw)
        report = validate_reference(cohort, registry_rows, args.source_records_dir)
    except (ValidationError, OSError, UnicodeDecodeError, json.JSONDecodeError, KeyError, TypeError, csv.Error) as exc:
        report = unresolved_report(exc)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "expected_curve_count": report["expected_curve_count"],
        "matched_curve_count": report["matched_curve_count"],
        "unresolved_or_failed_curve_count": report["unresolved_or_failed_curve_count"],
        "status": report["status"],
    }, sort_keys=True))
    return 0 if report["status"] == "FORM_LEVEL_MATCH_ONLY" else 1

if __name__ == "__main__":
    raise SystemExit(main())
