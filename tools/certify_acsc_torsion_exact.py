#!/usr/bin/env python3
"""Exact division-polynomial certification for the unresolved ACSC torsion cohort."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import platform
import stat
import subprocess
import sys
import tempfile
from fractions import Fraction
from pathlib import Path

import sympy
from sympy import Poly, Rational, cancel, expand, symbols
from sympy.polys.domains import QQ

# When invoked as `python tools/certify_acsc_torsion_exact.py`, Python puts
# tools/ rather than the repository root on sys.path. Add the root explicitly.
REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
if str(REPOSITORY_ROOT) not in sys.path:
    sys.path.insert(0, str(REPOSITORY_ROOT))

from tools.run_acsc_torsion_pilot import (
    TorsionPilotError,
    coefficients,
    invariants,
    on_curve,
    order_of,
    structure_of,
    subgroup_generated,
    verify_frozen_sources,
)

PROTOCOL_ID = "ACSC-TORSION-002"
RUNNER_VERSION = "0.1"
REQUIRED_SYMPY_VERSION = "1.14.0"
POSSIBLE_ELEMENT_ORDERS = (2, 3, 4, 5, 6, 7, 8, 9, 10, 12)
X = symbols("x")


def _sympy_rational(value: Fraction):
    value = Fraction(value)
    return Rational(value.numerator, value.denominator)


def _fraction(value) -> Fraction:
    if not getattr(value, "is_Rational", False):
        raise TorsionPilotError(f"expected an exact rational value, got {value!r}")
    return Fraction(int(value.p), int(value.q))


def _pair_mul(left, right, cubic):
    """Multiply p0(x)+y*p1(x), reducing y^2 by the short Weierstrass cubic."""
    return (
        expand(left[0] * right[0] + cubic * left[1] * right[1]),
        expand(left[0] * right[1] + left[1] * right[0]),
    )


def _pair_sub(left, right):
    return expand(left[0] - right[0]), expand(left[1] - right[1])


def _pair_pow(value, exponent, cubic):
    result = (Rational(1), Rational(0))
    base = value
    n = exponent
    while n:
        if n & 1:
            result = _pair_mul(result, base, cubic)
        base = _pair_mul(base, base, cubic)
        n >>= 1
    return result


def _divide_pair_by_2y(value, cubic):
    """Divide p0+y*p1 by 2y in Q[x,y]/(y^2-cubic), exactly."""
    y_coefficient = cancel(value[0] / (2 * cubic))
    if not y_coefficient.is_polynomial(X):
        raise TorsionPilotError("division-polynomial recurrence did not divide exactly by 2y")
    return expand(value[1] / 2), expand(y_coefficient)


def short_weierstrass_model(model):
    """Return A, B, and the rational x-shift for y^2=x^3+A*x+B."""
    a1, a2, a3, a4, a6 = map(Fraction, model)
    b2 = a1 * a1 + 4 * a2
    b4 = a1 * a3 + 2 * a4
    b6 = a3 * a3 + 4 * a6
    A2 = b2 / 4
    A4 = b4 / 2
    A6 = b6 / 4
    A = A4 - A2 * A2 / 3
    B = 2 * A2**3 / 27 - A2 * A4 / 3 + A6
    x_shift = A2 / 3
    if 4 * A**3 + 27 * B**2 == 0:
        raise TorsionPilotError("short Weierstrass model is singular")
    return A, B, x_shift


def division_polynomials(A, B, max_order=12):
    """Build classical division polynomials modulo y^2=x^3+A*x+B.

    Each polynomial is represented as a pair (p0(x),p1(x)) for p0+y*p1.
    """
    cubic = X**3 + A * X + B
    cache = {
        0: (Rational(0), Rational(0)),
        1: (Rational(1), Rational(0)),
        2: (Rational(0), Rational(2)),
        3: (
            3 * X**4 + 6 * A * X**2 + 12 * B * X - A**2,
            Rational(0),
        ),
        4: (
            Rational(0),
            4 * (
                X**6
                + 5 * A * X**4
                + 20 * B * X**3
                - 5 * A**2 * X**2
                - 4 * A * B * X
                - 8 * B**2
                - A**3
            ),
        ),
    }

    def psi(n):
        if n in cache:
            return cache[n]
        if n < 0:
            raise TorsionPilotError("negative division-polynomial index requested")
        if n % 2:
            m = (n - 1) // 2
            value = _pair_sub(
                _pair_mul(psi(m + 2), _pair_pow(psi(m), 3, cubic), cubic),
                _pair_mul(psi(m - 1), _pair_pow(psi(m + 1), 3, cubic), cubic),
            )
        else:
            m = n // 2
            bracket = _pair_sub(
                _pair_mul(psi(m + 2), _pair_pow(psi(m - 1), 2, cubic), cubic),
                _pair_mul(psi(m - 2), _pair_pow(psi(m + 1), 2, cubic), cubic),
            )
            value = _divide_pair_by_2y(_pair_mul(psi(m), bracket, cubic), cubic)
        cache[n] = tuple(map(expand, value))
        return cache[n]

    for n in range(5, max_order + 1):
        psi(n)
    return cache


def _rational_sqrt(value: Fraction):
    value = Fraction(value)
    if value < 0:
        return None
    numerator = math.isqrt(value.numerator)
    denominator = math.isqrt(value.denominator)
    if (
        numerator * numerator == value.numerator
        and denominator * denominator == value.denominator
    ):
        return Fraction(numerator, denominator)
    return None


def _polynomial_record(expression):
    polynomial = Poly(expand(expression), X, domain=QQ)
    if polynomial.is_zero:
        raise TorsionPilotError("division polynomial unexpectedly vanished")
    coefficients_text = [str(value) for value in polynomial.all_coeffs()]
    coefficient_payload = json.dumps(
        coefficients_text, ensure_ascii=True, separators=(",", ":")
    ).encode("utf-8")
    roots = polynomial.ground_roots()
    exact_roots = sorted(
        ((_fraction(root), int(multiplicity)) for root, multiplicity in roots.items()),
        key=lambda item: item[0],
    )
    return {
        "degree": int(polynomial.degree()),
        "coefficient_count": len(coefficients_text),
        "coefficient_sha256": hashlib.sha256(coefficient_payload).hexdigest(),
        "rational_roots": [
            {"x": str(root), "multiplicity": multiplicity}
            for root, multiplicity in exact_roots
        ],
    }, [root for root, _multiplicity in exact_roots]


def exact_rational_torsion(model):
    """Enumerate all Q-rational torsion points using exact division-polynomial roots."""
    model = tuple(map(Fraction, model))
    invariants(model)
    A, B, x_shift = short_weierstrass_model(model)
    A_sym = _sympy_rational(A)
    B_sym = _sympy_rational(B)
    cubic = X**3 + A_sym * X + B_sym
    division = division_polynomials(A_sym, B_sym, max(POSSIBLE_ELEMENT_ORDERS))
    roots_by_x = {}
    polynomial_records = []

    for n in POSSIBLE_ELEMENT_ORDERS:
        if n == 2:
            expression = cubic
            polynomial_form = "X^3 + A*X + B (2-division x-polynomial)"
            root_scope = "X-coordinates of nonidentity 2-torsion points with Y=0"
        elif n % 2:
            expression = division[n][0]
            polynomial_form = f"psi_{n}(X)"
            root_scope = f"rational X-roots of psi_{n}(X); rational Y is recovered and checked separately"
        else:
            # psi_n=2*Y*f_n(X); roots of f_n are recorded here,
            # while Y=0 2-torsion points are covered by the n=2 cubic.
            expression = expand(division[n][1] / 2)
            polynomial_form = f"psi_{n}(X,Y)/(2Y)"
            root_scope = (
                f"rational X-roots of the reduced quotient psi_{n}/(2Y); "
                "Y=0 2-torsion points are covered separately by n=2"
            )
        record, roots = _polynomial_record(expression)
        record["element_order_test"] = n
        record["polynomial_form"] = polynomial_form
        record["rational_root_scope"] = root_scope
        polynomial_records.append(record)
        for root in roots:
            roots_by_x.setdefault(root, set()).add(n)

    a1, _a2, a3, _a4, _a6 = model
    points = {}
    for x_short, possible_n in roots_by_x.items():
        rhs = Fraction(x_short**3 + A * x_short + B)
        y_short_abs = _rational_sqrt(rhs)
        if y_short_abs is None:
            continue
        x_original = Fraction(x_short) - x_shift
        for y_short in {y_short_abs, -y_short_abs}:
            y_original = y_short - (a1 * x_original + a3) / 2
            point = (x_original, y_original)
            if not on_curve(model, point):
                raise TorsionPilotError(
                    f"division-polynomial root mapped off the input model: {point!r}"
                )
            point_order = order_of(model, point)
            if point_order is None or point_order not in POSSIBLE_ELEMENT_ORDERS:
                raise TorsionPilotError(
                    f"division-polynomial root produced unsupported point order {point_order}"
                )
            if not any(n % point_order == 0 for n in possible_n):
                raise TorsionPilotError(
                    "point order does not divide a division-polynomial index for its x-coordinate"
                )
            points[point] = {
                "point": [str(point[0]), str(point[1])],
                "order": point_order,
                "division_polynomial_indices": sorted(possible_n),
            }

    ordered_points = sorted(
        points.values(),
        key=lambda item: (Fraction(item["point"][0]), Fraction(item["point"][1])),
    )
    affine_points = [
        (Fraction(item["point"][0]), Fraction(item["point"][1]))
        for item in ordered_points
    ]
    group = subgroup_generated(model, affine_points)
    structure = structure_of(model, group)
    group_order = len(group)
    if group_order > 16:
        raise TorsionPilotError("generated rational torsion group exceeds Mazur's order bound")

    return {
        "method": "exact rational roots of classical division polynomials over QQ",
        "completeness_basis": (
            "Mazur's theorem bounds the order of every nonidentity rational torsion element "
            "by the enumerated set. "
            "The recorded univariate root lists are for X^3+A*X+B when n=2, psi_n(X) "
            "when n is odd, and psi_n(X,Y)/(2Y) when n is even and at least 4. "
            "The Y=0 2-torsion points omitted from the even-order quotient are recovered "
            "separately from the n=2 cubic. Complete rational root sets of these reduced "
            "polynomials are computed exactly over QQ; rational Y-coordinates are recovered "
            "and checked on the original model."
        ),
        "short_model": {
            "equation": "Y^2 = X^3 + A*X + B",
            "A": str(A),
            "B": str(B),
            "x_shift": str(x_shift),
            "coordinate_map": (
                "X=x+A2/3; Y=y+(a1*x+a3)/2; "
                "A2=(a1^2+4*a2)/4; A4=(a1*a3+2*a4)/2; A6=(a3^2+4*a6)/4"
            ),
        },
        "possible_element_orders": list(POSSIBLE_ELEMENT_ORDERS),
        "division_polynomials": polynomial_records,
        "rational_torsion_points": ordered_points,
        "candidate_group_order": group_order,
        "candidate_invariant_factors": structure,
        "full_group_certified": True,
    }


def _read_json(path):
    try:
        raw = path.read_bytes()
        value = json.loads(raw.decode("utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise TorsionPilotError(f"cannot read JSON source {path}: {exc}") from exc
    return raw, value


def validate_output_destination(target_scope_path, output_path, repo_root=Path(".")):
    """Reject outputs that resolve to any frozen input consumed by this experiment."""
    repo_root = Path(repo_root).expanduser().resolve()
    target_scope_path = Path(target_scope_path).expanduser().resolve(strict=False)
    _, target_scope = _read_json(target_scope_path)
    source = target_scope.get("source", {})

    protected_paths = {target_scope_path}
    for key in ("report_path", "cohort_path"):
        value = source.get(key)
        if not isinstance(value, str) or not value:
            raise TorsionPilotError(f"target scope is missing its frozen source {key}")
        protected_paths.add((repo_root / value).resolve(strict=False))

    cohort_path = (repo_root / source["cohort_path"]).resolve(strict=False)
    _, cohort = _read_json(cohort_path)
    provenance = cohort.get("provenance", {})
    for key in ("snapshot_path", "fiber_report_path"):
        value = provenance.get(key)
        if not isinstance(value, str) or not value:
            raise TorsionPilotError(f"frozen cohort is missing its {key}")
        protected_paths.add((repo_root / value).resolve(strict=False))

    resolved_output = Path(output_path).expanduser().resolve(strict=False)
    if resolved_output in protected_paths:
        raise TorsionPilotError(
            f"--output resolves to a frozen input and cannot be overwritten: {resolved_output}"
        )
    return resolved_output


def _git_blob_oid(raw: bytes) -> str:
    """Return the repository's SHA-256 Git blob object ID for captured bytes."""
    header = f"blob {len(raw)}\0".encode("ascii")
    return hashlib.sha256(header + raw).hexdigest()


def verify_target_scope(target_scope_path, repo_root):
    target_raw, target = _read_json(target_scope_path)
    if target.get("protocol_id") != PROTOCOL_ID:
        raise TorsionPilotError("target-scope protocol ID mismatch")
    if target.get("possible_element_orders") != list(POSSIBLE_ELEMENT_ORDERS):
        raise TorsionPilotError("target-scope possible element orders differ from the runner")
    source = target.get("source", {})
    report_path = repo_root / source.get("report_path", "")
    cohort_path = repo_root / source.get("cohort_path", "")
    report_raw, source_report = _read_json(report_path)
    cohort_raw, cohort = _read_json(cohort_path)

    report_relative = Path(source.get("report_path", ""))
    working_blob = _git_blob_oid(report_raw)
    try:
        committed_blob = subprocess.run(
            ["git", "rev-parse", f"HEAD:{report_relative.as_posix()}"],
            cwd=repo_root, check=True, capture_output=True, text=True,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError) as exc:
        raise TorsionPilotError(f"cannot verify PR #10 report Git blob object: {exc}") from exc
    expected_blob = source.get("report_git_blob_oid")
    if working_blob != expected_blob or committed_blob != expected_blob:
        raise TorsionPilotError(
            "PR #10 report Git blob object differs from frozen target scope "
            f"(working={working_blob}, committed={committed_blob}, expected={expected_blob})"
        )
    cohort_sha = hashlib.sha256(cohort_raw).hexdigest()
    if cohort_sha != source.get("cohort_sha256"):
        raise TorsionPilotError("PR #10 cohort raw SHA-256 differs from the frozen target scope")
    if cohort_sha != source_report.get("provenance", {}).get("cohort_sha256"):
        raise TorsionPilotError("PR #10 report does not identify the checked cohort bytes")
    for key in ("snapshot_sha256", "fiber_report_sha256"):
        if source.get(key) != source_report.get("provenance", {}).get(key):
            raise TorsionPilotError(f"target-scope {key} differs from PR #10 report provenance")
        if source.get(key) != cohort.get("provenance", {}).get(key):
            raise TorsionPilotError(f"target-scope {key} differs from frozen cohort provenance")

    source_verification = verify_frozen_sources(cohort, repo_root)
    unresolved_curves = sorted(
        curve["label"]
        for curve in source_report["curves"]
        if curve["independent_python"]["status"] != "CERTIFIED"
    )
    unresolved_pairs = [
        pair for pair in source_report["collision_pair_results"]
        if pair["status"] == "UNRESOLVED"
    ]
    unresolved_pair_ids = [pair["pair_id"] for pair in unresolved_pairs]
    endpoint_labels = sorted({
        label for pair in unresolved_pairs
        for label in (pair["left_label"], pair["right_label"])
    })
    counterpart_labels = sorted(set(endpoint_labels) - set(unresolved_curves))

    if unresolved_curves != target.get("unresolved_curve_labels"):
        raise TorsionPilotError("unresolved curve labels drifted from the frozen target scope")
    if unresolved_pair_ids != target.get("unresolved_pair_ids"):
        raise TorsionPilotError("unresolved pair IDs drifted from the frozen target scope")
    if endpoint_labels != target.get("collision_endpoint_labels"):
        raise TorsionPilotError("unresolved collision endpoints drifted from the frozen target scope")
    if counterpart_labels != target.get("previously_certified_collision_counterpart_labels"):
        raise TorsionPilotError("previously certified counterpart labels drifted from the frozen target scope")

    observed_counts = {
        "unresolved_curve_count": len(unresolved_curves),
        "unresolved_collision_pair_count": len(unresolved_pairs),
        "unresolved_collision_endpoint_count": len(endpoint_labels),
        "previously_certified_collision_counterpart_count": len(counterpart_labels),
    }
    if observed_counts != target.get("counts"):
        raise TorsionPilotError("unresolved scope counts differ from the frozen target scope")
    if observed_counts != {
        "unresolved_curve_count": 78,
        "unresolved_collision_pair_count": 49,
        "unresolved_collision_endpoint_count": 98,
        "previously_certified_collision_counterpart_count": 20,
    }:
        raise TorsionPilotError("target scope does not match the unresolved PR #10 cohort")

    curve_by_label = {curve["label"]: curve for curve in source_report["curves"]}
    for label in counterpart_labels:
        curve = curve_by_label[label]
        if (
            curve["independent_python"]["status"] != "CERTIFIED"
            or curve["cross_method_status"] != "AGREED"
        ):
            raise TorsionPilotError(
                f"{label}: collision counterpart is not previously independently certified"
            )

    return {
        "target_scope": target,
        "target_scope_raw": target_raw,
        "source_report": source_report,
        "source_report_raw": report_raw,
        "source_cohort": cohort,
        "source_cohort_raw": cohort_raw,
        "source_verification": source_verification,
        "curve_by_label": curve_by_label,
        "unresolved_pairs": unresolved_pairs,
    }


def classify_target_pairs(scope, exact_curve_results):
    curve_by_label = scope["curve_by_label"]
    exact_by_label = {item["label"]: item for item in exact_curve_results}
    results = []
    for pair in scope["unresolved_pairs"]:
        endpoints = []
        eligible = True
        for label in (pair["left_label"], pair["right_label"]):
            if label in exact_by_label:
                exact = exact_by_label[label]
                certified = exact["status"] == "CERTIFIED_AGREED"
                if not certified:
                    eligible = False
                endpoints.append({
                    "label": label,
                    "status": exact["status"],
                    "torsion_structure": exact["exact_invariant_factors"],
                    "certification_source": "ACSC-TORSION-002",
                })
            else:
                prior = curve_by_label[label]
                certified = (
                    prior["independent_python"]["status"] == "CERTIFIED"
                    and prior["cross_method_status"] == "AGREED"
                )
                if not certified:
                    eligible = False
                endpoints.append({
                    "label": label,
                    "status": "PREVIOUSLY_CERTIFIED" if certified else "UNRESOLVED",
                    "torsion_structure": prior["pari_base_structure"],
                    "certification_source": "ACSC-TORSION-001",
                })
        if not eligible:
            status = "UNRESOLVED"
        elif endpoints[0]["torsion_structure"] != endpoints[1]["torsion_structure"]:
            status = "SEPARATED"
        else:
            status = "NOT_SEPARATED"
        results.append({
            "pair_id": pair["pair_id"],
            "left_label": pair["left_label"],
            "right_label": pair["right_label"],
            "prior_status": "UNRESOLVED",
            "left": endpoints[0],
            "right": endpoints[1],
            "status": status,
        })
    return results


def run(target_scope_path, output_path, repo_root=Path(".")):
    # Retain the validated resolved path. Re-resolving the caller's alias later
    # would allow a concurrently retargeted symlink to bypass this check.
    output_path = validate_output_destination(target_scope_path, output_path, repo_root)
    if sympy.__version__ != REQUIRED_SYMPY_VERSION:
        raise TorsionPilotError(
            f"SymPy {REQUIRED_SYMPY_VERSION} is required, found {sympy.__version__}"
        )
    scope = verify_target_scope(target_scope_path, repo_root)
    source_report = scope["source_report"]
    exact_results = []
    for label in scope["target_scope"]["unresolved_curve_labels"]:
        source_curve = scope["curve_by_label"][label]
        model = coefficients(source_curve["representatives"][0]["ainvs"])
        exact = exact_rational_torsion(model)
        pari_structure = source_curve["pari_base_structure"]
        pari_order = source_curve["pari_base_order"]
        agrees = (
            exact["candidate_invariant_factors"] == pari_structure
            and exact["candidate_group_order"] == pari_order
        )
        exact_results.append({
            "label": label,
            "isogeny_class": source_curve["isogeny_class"],
            "pari_primary_structure": pari_structure,
            "pari_primary_order": pari_order,
            "exact_invariant_factors": exact["candidate_invariant_factors"],
            "exact_group_order": exact["candidate_group_order"],
            "status": "CERTIFIED_AGREED" if agrees else "DISAGREEMENT",
            "exact_certificate": exact,
        })

    pair_results = classify_target_pairs(scope, exact_results)
    curve_status_counts = {
        status: sum(item["status"] == status for item in exact_results)
        for status in ("CERTIFIED_AGREED", "DISAGREEMENT")
    }
    pair_status_counts = {
        status: sum(item["status"] == status for item in pair_results)
        for status in ("SEPARATED", "NOT_SEPARATED", "UNRESOLVED")
    }
    certified_pairs = pair_status_counts["SEPARATED"] + pair_status_counts["NOT_SEPARATED"]
    report = {
        "protocol_id": PROTOCOL_ID,
        "runner_version": RUNNER_VERSION,
        "environment": {
            "python_version": platform.python_version(),
            "sympy_version": sympy.__version__,
        },
        "scope": scope["target_scope"]["counts"],
        "provenance": {
            **scope["target_scope"]["source"],
            "target_scope_sha256": hashlib.sha256(scope["target_scope_raw"]).hexdigest(),
            "source_verification": scope["source_verification"],
        },
        "mathematical_completeness_argument": (
            "The short-Weierstrass model is Q-isomorphic to the frozen input model. "
            "The runner records exact rational roots of the univariate X-only reductions: "
            "X^3+A*X+B for n=2, psi_n(X) for odd n, and psi_n(X,Y)/(2Y) for even n>=4. "
            "The Y=0 2-torsion points omitted from the even-order quotient are covered "
            "separately by the n=2 cubic. Mazur's theorem places the order of every "
            "nonidentity rational torsion point in the enumerated set. Complete rational "
            "root sets of each "
            "recorded reduction are obtained by exact factorization over QQ; rational "
            "Y-coordinates are recovered by exact square-root tests and checked on the "
            "original model. The exact input-model group law then generates the subgroup, "
            "without a height cutoff or finite-prime search bound."
        ),
        "independent_method": {
            "name": "Exact rational division-polynomial root enumeration over QQ",
            "does_not_call": ["PARI/GP", "SageMath", "LMFDB", "Cremona ecdata"],
            "polynomial_engine": "SymPy Poly over QQ with exact ground_roots factorization",
            "group_law": "Exact rational general-Weierstrass group law from the torsion pilot",
            "possible_element_orders": list(POSSIBLE_ELEMENT_ORDERS),
        },
        "summary": {
            "unresolved_curves_targeted": len(exact_results),
            "exact_certified_agreements": curve_status_counts["CERTIFIED_AGREED"],
            "exact_vs_pari_disagreements": curve_status_counts["DISAGREEMENT"],
            "previously_unresolved_collision_pairs_targeted": len(pair_results),
            "pair_status_counts": pair_status_counts,
            "separated_fraction_of_certified_pairs": (
                pair_status_counts["SEPARATED"] / certified_pairs if certified_pairs else None
            ),
        },
        "curves": exact_results,
        "collision_pair_results": pair_results,
        "non_claims": [
            "This report concerns only the 78 curves and 49 unresolved collision pairs frozen from ACSC-TORSION-001.",
            "A disagreement with PARI is recorded and prevents pair classification; it is not silently reconciled.",
            "Pairs with an incomplete endpoint certification remain UNRESOLVED.",
            "The torsion invariant is not added to the ACSC v0.1 signature by this experiment.",
            "No Tamagawa-number or local-reduction invariant is evaluated here.",
            "No arithmetic-to-physical or cosmological correspondence is tested.",
        ],
    }
    _write_json_atomically(output_path, report)
    return report


def _write_json_atomically(output_path, report):
    """Atomically publish JSON, following output symlinks and preserving existing modes."""
    output_path = Path(output_path).expanduser()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    # Resolve before staging so a symlink destination updates its target rather
    # than replacing the link itself. The temporary file stays beside that target.
    output_path = output_path.resolve(strict=False)
    try:
        existing_stat = output_path.stat()
    except FileNotFoundError:
        existing_mode = None
    else:
        existing_mode = (
            stat.S_IMODE(existing_stat.st_mode)
            if stat.S_ISREG(existing_stat.st_mode)
            else None
        )

    payload = json.dumps(report, indent=2, sort_keys=True) + "\n"
    temporary_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=output_path.parent,
            prefix=".acsc-torsion-",
            suffix=".tmp",
            delete=False,
        ) as stream:
            temporary_path = Path(stream.name)
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        if existing_mode is not None:
            os.chmod(temporary_path, existing_mode)
        os.replace(temporary_path, output_path)
        temporary_path = None
    except BaseException as publication_error:
        if temporary_path is not None:
            try:
                temporary_path.unlink()
            except FileNotFoundError:
                pass
            except OSError as cleanup_error:
                raise OSError(
                    f"{publication_error}; additionally, cleanup failed for temporary "
                    f"file {temporary_path}: {cleanup_error}"
                ) from publication_error
        raise


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--target-scope",
        type=Path,
        default=Path("data/ACSC-TORSION-002/target_scope.json"),
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("reports/ACSC-TORSION-002/independent_torsion_certification.json"),
    )
    parser.add_argument("--repo-root", type=Path, default=Path("."))
    args = parser.parse_args(argv)
    try:
        report = run(args.target_scope, args.output, args.repo_root)
    except (TorsionPilotError, OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps({"summary": report["summary"], "output": str(args.output)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
