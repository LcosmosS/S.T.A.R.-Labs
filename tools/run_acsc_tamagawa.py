#!/usr/bin/env python3
"""Fail-closed dual-algorithm Sage runner for ACSC-TAMAGAWA-001."""
from __future__ import annotations

import argparse
import fcntl
import csv
import hashlib
import json
import os
import platform
import shutil
import stat
import subprocess
import tempfile
from fractions import Fraction
from pathlib import Path

PROTOCOL_ID = "ACSC-TAMAGAWA-001"
RUNNER_VERSION = "0.2.0"
MAGMA_TEMPLATE = Path("tools/acsc_tamagawa_magma.template.m")
OUTPUT_DEFAULT = Path("reports/ACSC-TAMAGAWA-001/acsc-tamagawa-generated-report.json")
IMPLEMENTATION_FILES = (
    "tools/run_acsc_tamagawa.py",
    "theories/ACSC/ACSC_TAMAGAWA_LOCAL_REDUCTION_PROTOCOL_v0.2.md",
)
PAIR_STATUSES = ("SEPARATED", "NOT_SEPARATED", "UNRESOLVED")
JOINT_STATUSES = ("SEPARATED_BY_TORSION", "SEPARATED_BY_LOCAL_AFTER_TORSION",
                  "NOT_SEPARATED_BY_EITHER", "UNRESOLVED")
# SHA-256 Git blob object ID of the frozen protocol target_scope.json.
TARGET_SCOPE_GIT_BLOB_OID = "63356dc558a73370c7a264aecd01e109acba02f436c6f44a1e57159a6c582a24"


class TamagawaError(RuntimeError):
    """Frozen-input, local-computation, or report-contract failure."""


def read_json(path: Path):
    raw = path.read_bytes()
    try:
        return raw, json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise TamagawaError(f"cannot parse JSON {path}: {exc}") from exc


def sha256_bytes(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def git_blob_oid(raw: bytes) -> str:
    # This repository uses SHA-256 Git object IDs, as do the pinned OIDs.
    return hashlib.sha256(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


def checked_source(repo_root: Path, relative_path: str, expected_oid: str,
                   expected_sha256: str | None = None):
    """Verify exact source bytes against a pinned Git blob OID.

    Some Sage container images lack Git; checkout then materializes the exact
    commit archive without a .git directory. Recomputing the Git blob object
    hash from the bytes preserves the content-integrity check in either mode.
    """
    path = repo_root / relative_path
    try:
        raw = path.read_bytes()
    except OSError as exc:
        raise TamagawaError(f"missing frozen input {relative_path}: {exc}") from exc
    actual_oid = git_blob_oid(raw)
    if actual_oid != expected_oid:
        raise TamagawaError(
            f"{relative_path}: Git blob mismatch (actual={actual_oid}, expected={expected_oid})"
        )
    digest = sha256_bytes(raw)
    if expected_sha256 is not None and digest != expected_sha256:
        raise TamagawaError(f"{relative_path}: SHA-256 mismatch (actual={digest}, expected={expected_sha256})")
    return raw, {
        "path": relative_path,
        "sha256": digest,
        "git_blob_oid": actual_oid,
        "matches_pinned_git_blob": True,
    }


def implementation_fingerprint(repo_root: Path):
    """Hash the source files that determine the local-data computation."""
    file_hashes = {}
    for relative_path in IMPLEMENTATION_FILES:
        path = repo_root / relative_path
        try:
            file_hashes[relative_path] = sha256_bytes(path.read_bytes())
        except OSError as exc:
            raise TamagawaError(f"cannot fingerprint implementation input {relative_path}: {exc}") from exc
    canonical = json.dumps(file_hashes, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return {"algorithm": "sha256", "files": file_hashes, "sha256": sha256_bytes(canonical)}


def select_magma_command(explicit_command, environment_command):
    """Prefer explicit CLI input; an empty environment value falls back to PATH."""
    if explicit_command is not None:
        return explicit_command
    return environment_command or "magma"


def rational(value) -> Fraction:
    return value if isinstance(value, Fraction) else Fraction(str(value))


def rational_string(value) -> str:
    value = rational(value)
    return str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"


def transform_ainvs(ainvs, spec):
    """Use the fixed variable-change formula inherited from ACSC-TORSION-001."""
    if not isinstance(ainvs, (list, tuple)) or len(ainvs) != 5:
        raise TamagawaError("an elliptic-curve Weierstrass model needs five a-invariants")
    a1, a2, a3, a4, a6 = map(rational, ainvs)
    u, r, s, t = (rational(spec[key]) for key in ("u", "r", "s", "t"))
    if u == 0:
        raise TamagawaError("Weierstrass transformation has u=0")
    return (
        (a1 + 2*s) / u,
        (a2 - s*a1 + 3*r - s*s) / (u**2),
        (a3 + r*a1 + 2*t) / (u**3),
        (a4 - s*a3 + 2*r*a2 - (t + r*s)*a1 + 3*r*r - 2*s*t) / (u**4),
        (a6 + r*a4 + r*r*a2 + r**3 - t*a3 - r*t*a1 - t*t) / (u**6),
    )


def weierstrass_invariants(ainvs):
    a1, a2, a3, a4, a6 = map(rational, ainvs)
    b2 = a1*a1 + 4*a2
    b4 = a1*a3 + 2*a4
    b6 = a3*a3 + 4*a6
    b8 = a1*a1*a6 + 4*a2*a6 - a1*a3*a4 + a2*a3*a3 - a4*a4
    c4 = b2*b2 - 24*b4
    delta = -(b2*b2*b8 + 8*b4*b4*b4 + 27*b6*b6 - 9*b2*b4*b6)
    if delta == 0:
        raise TamagawaError("singular Weierstrass model in frozen cohort")
    return {"c4": c4, "delta": delta, "j": c4**3 / delta}


def verify_transform_invariants(base_ainvs, transformed_ainvs, spec):
    base = weierstrass_invariants(base_ainvs)
    transformed = weierstrass_invariants(transformed_ainvs)
    u = rational(spec["u"])
    if transformed["j"] != base["j"]:
        raise TamagawaError("frozen Weierstrass transform changed j-invariant")
    if transformed["c4"] != base["c4"] / u**4:
        raise TamagawaError("frozen Weierstrass transform violated c4 scaling")
    if transformed["delta"] != base["delta"] / u**12:
        raise TamagawaError("frozen Weierstrass transform violated discriminant scaling")


def valuation_integer(n: int, p: int) -> int:
    n = abs(int(n))
    if n == 0:
        raise TamagawaError("valuation of zero is undefined")
    value = 0
    while n % p == 0:
        n //= p
        value += 1
    return value


def prime_support_sage(n: int):
    from sage.all import ZZ
    n = ZZ(n)
    if n <= 0:
        raise TamagawaError("conductor and absolute minimal discriminant must be positive")
    return [int(p) for p, _ in n.factor()]


def build_models(cohort, expected_counts):
    transformations = cohort.get("transformations")
    curves = cohort.get("curves")
    pairs = cohort.get("pairs")
    if len(curves) != expected_counts["rational_isomorphism_classes"]:
        raise TamagawaError("frozen cohort curve count differs from target scope")
    if len(pairs) != expected_counts["collision_pairs"]:
        raise TamagawaError("frozen cohort pair count differs from target scope")
    if len(transformations) != expected_counts["representative_models_per_class"]:
        raise TamagawaError("frozen transformation count differs from target scope")
    models, curve_meta = [], {}
    model_index = 0
    for curve in curves:
        label = curve["label"]
        if label in curve_meta:
            raise TamagawaError(f"duplicate frozen curve label: {label}")
        core = curve["core_signature"]
        conductor, abs_disc = int(core["conductor"]), int(core["abs_minimal_discriminant"])
        conductor_primes = prime_support_sage(conductor)
        discriminant_primes = prime_support_sage(abs_disc)
        if conductor_primes != discriminant_primes:
            raise TamagawaError(f"{label}: conductor and minimal-discriminant prime supports differ")
        expected_local = {
            str(p): {
                "conductor_exponent": valuation_integer(conductor, p),
                "minimal_discriminant_valuation": valuation_integer(abs_disc, p),
            } for p in conductor_primes
        }
        base = tuple(map(rational, curve["ainvs"]))
        if rational(core["j_invariant"]) != weierstrass_invariants(base)["j"]:
            raise TamagawaError(f"{label}: cohort j-invariant does not match exact model")
        representatives = []
        for spec in transformations:
            transformed = transform_ainvs(base, spec)
            verify_transform_invariants(base, transformed, spec)
            model_index += 1
            model = {
                "model_index": model_index,
                "label": label,
                "isogeny_class": curve["isogeny_class"],
                "representative_id": spec["id"],
                "ainvs": [rational_string(x) for x in transformed],
                "ainvs_fraction": transformed,
                "bad_primes": conductor_primes,
                "expected_local": expected_local,
            }
            models.append(model)
            representatives.append(model)
        curve_meta[label] = {
            "label": label, "isogeny_class": curve["isogeny_class"],
            "core_signature": core, "base_ainvs": [rational_string(x) for x in base],
            "bad_primes": conductor_primes, "expected_local": expected_local,
            "representatives": representatives,
        }
    if model_index != expected_counts["expected_representative_models"]:
        raise TamagawaError("constructed representative count differs from frozen target")
    return models, curve_meta


def verify_torsion_baseline(target, cohort, source_reports):
    report1, report2 = source_reports
    if report1.get("protocol_id") != "ACSC-TORSION-001":
        raise TamagawaError("PR #10 torsion report protocol ID mismatch")
    if report2.get("protocol_id") != "ACSC-TORSION-002":
        raise TamagawaError("PR #11 exact torsion report protocol ID mismatch")
    pair1_rows = report1.get("collision_pair_results", [])
    pair2_rows = report2.get("collision_pair_results", [])
    pair1 = {item["pair_id"]: item for item in pair1_rows}
    pair2 = {item["pair_id"]: item for item in pair2_rows}
    if len(pair1) != len(pair1_rows) or len(pair2) != len(pair2_rows):
        raise TamagawaError("torsion reports contain duplicate collision-pair IDs")
    expected_ids = list(target["pair_ids"])
    if len(pair1) != len(expected_ids) or set(pair1) != set(expected_ids):
        raise TamagawaError("PR #10 does not contain exactly the 111 frozen pair IDs")
    unresolved_ids = {key for key, item in pair1.items() if item.get("status") == "UNRESOLVED"}
    if set(pair2) != unresolved_ids:
        raise TamagawaError("PR #11 pair records do not exactly cover PR #10 unresolved pairs")

    curves1_rows = report1.get("curves", [])
    curves2_rows = report2.get("curves", [])
    curves1 = {item["label"]: item for item in curves1_rows}
    curves2 = {item["label"]: item for item in curves2_rows}
    if len(curves1) != len(curves1_rows) or len(curves2) != len(curves2_rows):
        raise TamagawaError("torsion reports contain duplicate curve labels")
    labels = set(target["curve_labels"])
    if set(curves1) != labels:
        raise TamagawaError("PR #10 torsion curve labels differ from frozen target scope")
    unresolved_labels = {
        label for label, item in curves1.items()
        if item.get("independent_python", {}).get("status") != "CERTIFIED"
    }
    if set(curves2) != unresolved_labels:
        raise TamagawaError("PR #11 exact certificates do not cover PR #10 unresolved curves")

    torsion_by_label = {}
    for label, item in curves1.items():
        if label in unresolved_labels:
            exact_item = curves2[label]
            exact = exact_item.get("exact_certificate", {})
            structure = exact.get("candidate_invariant_factors")
            if (exact_item.get("status") != "CERTIFIED_AGREED"
                    or exact.get("full_group_certified") is not True
                    or structure != exact_item.get("pari_primary_structure")
                    or structure != item.get("pari_base_structure")):
                raise TamagawaError(f"{label}: PR #11 exact torsion certificate incomplete or disagrees")
            torsion_by_label[label] = {
                "structure": structure, "status": "CERTIFIED_AGREED", "source": "ACSC-TORSION-002"
            }
        else:
            py = item.get("independent_python", {})
            structure = py.get("candidate_structure")
            if (py.get("status") != "CERTIFIED"
                    or structure != item.get("pari_base_structure")
                    or py.get("candidate_order") != item.get("pari_base_order")):
                raise TamagawaError(f"{label}: PR #10 independent torsion certificate incomplete")
            torsion_by_label[label] = {
                "structure": structure, "status": "CERTIFIED_AGREED", "source": "ACSC-TORSION-001"
            }

    final_pairs = {}
    for pair in cohort["pairs"]:
        pair_id, left, right = pair["pair_id"], pair["left_label"], pair["right_label"]
        left_s, right_s = torsion_by_label[left]["structure"], torsion_by_label[right]["structure"]
        calculated = "SEPARATED" if left_s != right_s else "NOT_SEPARATED"
        if pair_id in pair2:
            updated = pair2[pair_id]
            if updated.get("left_label") != left or updated.get("right_label") != right:
                raise TamagawaError(f"{pair_id}: PR #11 endpoints differ from frozen cohort")
            source_status = updated.get("status")
        else:
            source_status = pair1[pair_id].get("status")
        if source_status != calculated:
            raise TamagawaError(f"{pair_id}: combined torsion status contradicts endpoint certificates")
        final_pairs[pair_id] = {
            "status": calculated, "left_structure": left_s, "right_structure": right_s,
            "left_label": left, "right_label": right,
        }
    counts = {s: sum(v["status"] == s for v in final_pairs.values()) for s in PAIR_STATUSES}
    declared = target["torsion_baseline"]["collision_pair_status_counts"]
    if counts != declared:
        raise TamagawaError(f"torsion baseline counts do not reconcile with target scope: {counts}")

    return torsion_by_label, final_pairs, counts


def verify_target_scope(target_scope_path: Path, repo_root: Path):
    raw, target = read_json(target_scope_path)
    if target.get("protocol_id") != PROTOCOL_ID:
        raise TamagawaError("target-scope protocol ID mismatch")
    source = target.get("source", {})
    scope_relative = target_scope_path.resolve().relative_to(repo_root.resolve()).as_posix()
    scope_oid = git_blob_oid(raw)
    if scope_oid != TARGET_SCOPE_GIT_BLOB_OID:
        raise TamagawaError(
            "target-scope Git blob differs from the protocol-pinned object "
            f"(actual={scope_oid}, expected={TARGET_SCOPE_GIT_BLOB_OID})"
        )
    source_specs = [
        ("cohort_path", "cohort_git_blob_oid", "cohort_sha256"),
        ("snapshot_path", "snapshot_git_blob_oid", "snapshot_sha256"),
        ("snapshot_manifest_path", "snapshot_manifest_git_blob_oid", None),
        ("fiber_report_path", "fiber_report_git_blob_oid", "fiber_report_sha256"),
        ("torsion_001_report_path", "torsion_001_report_git_blob_oid", None),
        ("torsion_002_report_path", "torsion_002_report_git_blob_oid", None),
    ]
    raw_inputs, source_verification = {}, {}
    for path_key, oid_key, sha_key in source_specs:
        raw_data, proof = checked_source(
            repo_root, source[path_key], source[oid_key], source.get(sha_key) if sha_key else None
        )
        raw_inputs[path_key] = raw_data
        source_verification[path_key] = proof

    cohort = json.loads(raw_inputs["cohort_path"].decode("utf-8"))
    snapshot_raw = raw_inputs["snapshot_path"]
    manifest = json.loads(raw_inputs["snapshot_manifest_path"].decode("utf-8"))
    fiber = json.loads(raw_inputs["fiber_report_path"].decode("utf-8"))
    report1 = json.loads(raw_inputs["torsion_001_report_path"].decode("utf-8"))
    report2 = json.loads(raw_inputs["torsion_002_report_path"].decode("utf-8"))
    provenance = cohort.get("provenance", {})
    if manifest.get("sha256") != source["snapshot_sha256"]:
        raise TamagawaError("snapshot manifest SHA-256 does not identify the frozen snapshot")
    if manifest.get("record_count") != target["expected_counts"]["source_snapshot_records"]:
        raise TamagawaError("snapshot manifest record count differs from target scope")
    for report_name, report in (("PR #10", report1), ("PR #11", report2)):
        report_provenance = report.get("provenance", {})
        for key in ("cohort_sha256", "snapshot_sha256", "fiber_report_sha256"):
            if report_provenance.get(key) != source[key]:
                raise TamagawaError(f"{report_name} provenance {key} differs from target scope")
    if report2.get("provenance", {}).get("report_git_blob_oid") != source["torsion_001_report_git_blob_oid"]:
        raise TamagawaError("PR #11 does not pin the exact committed PR #10 torsion report")
    if report2.get("provenance", {}).get("source_verification", {}).get("snapshot_sha256_verified") is not True:
        raise TamagawaError("PR #11 source verification did not confirm the frozen snapshot")
    if report2.get("provenance", {}).get("source_verification", {}).get("fiber_report_sha256_verified") is not True:
        raise TamagawaError("PR #11 source verification did not confirm the frozen fiber report")
    if sha256_bytes(snapshot_raw) != provenance.get("snapshot_sha256"):
        raise TamagawaError("cohort provenance does not match frozen snapshot bytes")
    if sha256_bytes(raw_inputs["fiber_report_path"]) != provenance.get("fiber_report_sha256"):
        raise TamagawaError("cohort provenance does not match frozen fiber-report bytes")
    if fiber.get("source_snapshot_sha256") != source["snapshot_sha256"]:
        raise TamagawaError("fiber report does not identify the frozen snapshot")
    if provenance.get("snapshot_sha256") != source["snapshot_sha256"]:
        raise TamagawaError("target scope and cohort snapshot hashes differ")
    if provenance.get("fiber_report_sha256") != source["fiber_report_sha256"]:
        raise TamagawaError("target scope and cohort fiber hashes differ")

    expected = target["expected_counts"]
    required_torsion_baseline = {
        "SEPARATED": 22,
        "NOT_SEPARATED": 89,
        "UNRESOLVED": 0,
    }
    if target.get("torsion_baseline", {}).get("collision_pair_status_counts") != required_torsion_baseline:
        raise TamagawaError("frozen target scope torsion baseline is not the completed 22/89/0 PR #10/#11 result")
    if len(cohort.get("curves", [])) != expected["rational_isomorphism_classes"]:
        raise TamagawaError("frozen cohort curve count mismatch")
    if len(cohort.get("pairs", [])) != expected["collision_pairs"]:
        raise TamagawaError("frozen cohort collision-pair count mismatch")
    if len(target.get("pair_ids", [])) != expected["collision_pairs"]:
        raise TamagawaError("target-scope pair ID count mismatch")
    if len(target.get("curve_labels", [])) != expected["rational_isomorphism_classes"]:
        raise TamagawaError("target-scope curve-label count mismatch")
    if target["pair_ids"] != [p["pair_id"] for p in cohort["pairs"]]:
        raise TamagawaError("target-scope pair IDs differ from frozen cohort")
    if target["curve_labels"] != [c["label"] for c in cohort["curves"]]:
        raise TamagawaError("target-scope curve labels differ from frozen cohort")
    if target.get("representative_transformations") != cohort.get("transformations"):
        raise TamagawaError("target-scope transformations differ from frozen cohort")

    snapshot_rows = [json.loads(line) for line in snapshot_raw.decode("utf-8").splitlines() if line.strip()]
    if len(snapshot_rows) != expected["source_snapshot_records"]:
        raise TamagawaError("frozen source snapshot record count mismatch")
    row_by_label = {row.get("label"): row for row in snapshot_rows}
    if len(row_by_label) != len(snapshot_rows):
        raise TamagawaError("frozen source snapshot contains duplicate labels")
    for curve in cohort["curves"]:
        label, row = curve["label"], row_by_label.get(curve["label"])
        if row is None:
            raise TamagawaError(f"{label}: absent from source snapshot")
        expected_core = {
            "conductor": row["conductor"],
            "abs_minimal_discriminant": row["abs_minimal_discriminant"],
            "j_invariant": row["j_invariant"],
            "rank": row["rank"],
        }
        if curve["ainvs"] != row["ainvs"] or curve["isogeny_class"] != row["isogeny_class"]:
            raise TamagawaError(f"{label}: source model/isogeny class differs from snapshot")
        if curve["core_signature"] != expected_core:
            raise TamagawaError(f"{label}: core signature differs from source snapshot")
    expected_pairs = [{
        "pair_id": f"ACSC-COLLISION-{i:03d}",
        "left_label": p["left_label"], "right_label": p["right_label"],
        "core_signature": p["signature"], "isogeny_relation": p["isogeny_relation"],
    } for i, p in enumerate(fiber.get("collision_pairs", []), 1)]
    if len(expected_pairs) != expected["collision_pairs"] or cohort["pairs"] != expected_pairs:
        raise TamagawaError("cohort collision pairs do not reconstruct from fiber report")
    endpoints = {label for pair in cohort["pairs"] for label in (pair["left_label"], pair["right_label"])}
    if len(endpoints) != expected["rational_isomorphism_classes"]:
        raise TamagawaError("frozen collision cohort has repeated or missing endpoints")

    torsion_by_label, torsion_pairs, torsion_counts = verify_torsion_baseline(
        target, cohort, (report1, report2)
    )
    source_verification["target_scope"] = {
        "path": scope_relative, "sha256": sha256_bytes(raw),
        "git_blob_oid": scope_oid, "matches_pinned_git_blob": True,
    }
    source_verification["snapshot_record_count"] = len(snapshot_rows)
    source_verification["fiber_pair_count"] = len(expected_pairs)
    source_verification["torsion_pair_status_counts"] = torsion_counts
    source_verification["verified"] = True
    return {
        "target_scope": target, "target_scope_raw": raw, "target_scope_git_blob_oid": scope_oid,
        "cohort": cohort, "source_verification": source_verification,
        "torsion_by_label": torsion_by_label, "torsion_pairs": torsion_pairs,
    }


def validate_output_destination(scope: dict, target_scope_path: Path,
                                output_path: Path, repo_root: Path):
    """Resolve the output against the already-verified scope, not a second file read."""
    source = scope["target_scope"]["source"]
    protected = {target_scope_path.resolve(strict=False)}
    for key in (
        "cohort_path", "snapshot_path", "snapshot_manifest_path", "fiber_report_path",
        "torsion_001_report_path", "torsion_002_report_path",
    ):
        protected.add((repo_root / source[key]).resolve(strict=False))
    candidate = Path(output_path)
    if not candidate.is_absolute():
        candidate = repo_root / candidate
    destination = candidate.resolve(strict=False)
    if destination in protected:
        raise TamagawaError("output destination resolves to a frozen input")
    if destination == repo_root.resolve():
        raise TamagawaError("output destination cannot be the repository root")
    return destination


def atomic_write_json(destination: Path, report):
    """Atomically publish one deterministic report while serializing concurrent writers."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    lock_path = destination.with_name(destination.name + ".lock")
    raw = (json.dumps(report, indent=2, sort_keys=True, ensure_ascii=False) + "\n").encode("utf-8")
    with lock_path.open("a+b") as lock_handle:
        fcntl.flock(lock_handle.fileno(), fcntl.LOCK_EX)
        mode = stat.S_IMODE(destination.stat().st_mode) if destination.exists() else None
        if destination.exists():
            try:
                previous = json.loads(destination.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                previous = {}
            previous_status = previous.get("protocol", {}).get("status")
            next_status = report.get("protocol", {}).get("status")
            verification_strength = {
                # Legacy v0.1 report statuses remain readable during the transition.
                "SAGE_COMPUTATION_INCOMPLETE": 1,
                "PARTIAL_SAGE_ONLY_MAGMA_UNAVAILABLE": 1,
                "SAGE_PARI_COMPUTATION_INCOMPLETE": 1,
                "PARTIAL_SAGE_PARI_ONLY_GENERIC_UNAVAILABLE": 1,
                "TWO_ENGINE_INCOMPLETE": 2,
                "DUAL_ALGORITHM_INCOMPLETE": 2,
                "TWO_ENGINE_DISAGREEMENT": 3,
                "COMPUTED_WITH_INVARIANCE_FAILURES": 3,
                "DUAL_ALGORITHM_DISAGREEMENT": 3,
                "DUAL_ALGORITHM_INVARIANCE_INCOMPLETE": 3,
                "COMPLETE": 4,
                "DUAL_ALGORITHM_AGREEMENT": 4,
            }
            if verification_strength.get(previous_status, 0) > verification_strength.get(next_status, 0):
                raise TamagawaError(
                    f"refusing to replace stronger report status {previous_status} "
                    f"with weaker status {next_status}"
                )
        fd, tmp_name = tempfile.mkstemp(prefix=".acsc-tam-", suffix=".tmp", dir=destination.parent)
        tmp_path = Path(tmp_name)
        try:
            with os.fdopen(fd, "wb") as handle:
                if mode is not None:
                    os.fchmod(handle.fileno(), mode)
                handle.write(raw)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(tmp_path, destination)
            try:
                directory_fd = os.open(destination.parent, os.O_RDONLY)
                try:
                    os.fsync(directory_fd)
                finally:
                    os.close(directory_fd)
            except OSError:
                # File replacement is already atomic; directory fsync is best effort.
                pass
        except BaseException as exc:
            try:
                if tmp_path.exists():
                    tmp_path.unlink()
            except OSError as cleanup:
                raise OSError(f"{exc}; temporary report cleanup failed: {cleanup}") from exc
            raise
        finally:
            fcntl.flock(lock_handle.fileno(), fcntl.LOCK_UN)
    return sha256_bytes(raw)


def make_model_cases(scope):
    models, curve_meta = build_models(scope["cohort"], scope["target_scope"]["expected_counts"])
    for curve in curve_meta.values():
        curve["torsion"] = scope["torsion_by_label"][curve["label"]]
    return models, curve_meta


def canonical_reduction_class(value):
    text = str(value).strip().strip('"').strip("'").lower().replace("_", " ")
    normalized = " ".join(text.split())
    if normalized in ("additive", "bad additive"):
        return "additive"
    if normalized in ("split multiplicative", "bad split multiplicative"):
        return "split_multiplicative"
    if normalized in ("nonsplit multiplicative", "non-split multiplicative",
                      "bad nonsplit multiplicative", "bad non-split multiplicative"):
        return "nonsplit_multiplicative"
    if normalized == "good":
        return "good"
    raise TamagawaError(f"unknown local reduction class: {value!r}")


def sage_reduction_class(value):
    values = {1: "split_multiplicative", -1: "nonsplit_multiplicative", 0: "additive"}
    if value not in values:
        raise TamagawaError(f"unexpected Sage bad_reduction_type: {value!r}")
    return values[value]


def compute_sage(models):
    try:
        from sage.all import EllipticCurve, QQ
    except ImportError as exc:
        raise TamagawaError("run this command with SageMath (sage -python)") from exc
    try:
        from sage.env import SAGE_VERSION
        version = str(SAGE_VERSION)
    except Exception:
        version = "unknown"
    records = {}
    for model in models:
        try:
            curve = EllipticCurve([QQ(x) for x in model["ainvs"]])
            for p in model["bad_primes"]:
                try:
                    # SageMath 10.10's generic Tate path over QQ attempts to call
                    # QQ.uniformizer(). Use the explicit rational-field PARI path.
                    # Sage first converts the rational input to an integral model,
                    # then obtains local data from PARI elllocalred; this supports
                    # the nonintegral rational-affine representatives in the cohort.
                    data = curve.local_data(p, algorithm="pari", proof=True)
                    reduction = data.bad_reduction_type()
                    if reduction is None:
                        raise TamagawaError("Sage/PARI returned good reduction at a pinned bad prime")
                    minimal = data.minimal_model()
                    records[(model["model_index"], p)] = {
                        "status": "OK",
                        "kodaira_symbol": str(data.kodaira_symbol()),
                        "reduction_class": sage_reduction_class(int(reduction)),
                        "tamagawa_number": int(data.tamagawa_number()),
                        "conductor_exponent": int(data.conductor_valuation()),
                        "minimal_discriminant_valuation": int(data.discriminant_valuation()),
                        "minimal_model_ainvs": [rational_string(QQ(x)) for x in minimal.ainvs()],
                        "algorithm": "SageMath local_data pari (PARI elllocalred; Sage global minimal model separately)",
                    }
                except Exception as exc:
                    records[(model["model_index"], p)] = {
                        "status": "ERROR", "error_type": type(exc).__name__, "error": str(exc)[:1200],
                    }
        except Exception as exc:
            for p in model["bad_primes"]:
                records[(model["model_index"], p)] = {
                    "status": "ERROR", "error_type": type(exc).__name__, "error": str(exc)[:1200],
                }
    return records, {"status": "AVAILABLE", "version": version, "algorithm": "pari (PARI elllocalred; Sage global minimal-model step separately)"}



def compute_sage_generic(models):
    """Run Sage's own Tate implementation, not PARI, on every frozen model/prime row.

    globally=True requests a generator for the principal prime ideal when
    available. This avoids the prior uniformizer-lookup failure mode while
    retaining the exact same local field and model. This is a separate
    implementation from the PARI-backed local_data path, but not a separate
    CAS or an independent software-stack replication.
    """
    try:
        from sage.all import EllipticCurve, QQ, ZZ
    except ImportError as exc:
        raise TamagawaError("run this command with SageMath (sage -python)") from exc
    try:
        from sage.env import SAGE_VERSION
        version = str(SAGE_VERSION)
    except Exception:
        version = "unknown"

    records = {}
    for model in models:
        try:
            curve = EllipticCurve([QQ(x) for x in model["ainvs"]])
            for p in model["bad_primes"]:
                try:
                    data = curve.local_data(
                        ZZ(p), algorithm="generic", proof=True, globally=True
                    )
                    reduction = data.bad_reduction_type()
                    if reduction is None:
                        raise TamagawaError(
                            "Sage generic Tate algorithm returned good reduction at a pinned bad prime"
                        )
                    minimal = data.minimal_model()
                    reduction_value = int(reduction)
                    records[(model["model_index"], p)] = {
                        "status": "OK",
                        "kodaira_symbol": str(data.kodaira_symbol()),
                        "reduction_class": sage_reduction_class(reduction_value),
                        "tamagawa_number": int(data.tamagawa_number()),
                        "conductor_exponent": int(data.conductor_valuation()),
                        "minimal_discriminant_valuation": int(data.discriminant_valuation()),
                        "minimal_model_ainvs": [rational_string(QQ(x)) for x in minimal.ainvs()],
                        "split_flag": (reduction_value == 1) if reduction_value in (-1, 1) else None,
                        "algorithm": "SageMath local_data generic (Sage-native Tate algorithm; globally=True)",
                    }
                except Exception as exc:
                    records[(model["model_index"], p)] = {
                        "status": "ERROR",
                        "error_type": type(exc).__name__,
                        "error": str(exc)[:1200],
                    }
        except Exception as exc:
            for p in model["bad_primes"]:
                records[(model["model_index"], p)] = {
                    "status": "ERROR",
                    "error_type": type(exc).__name__,
                    "error": str(exc)[:1200],
                }
    return records, {
        "status": "AVAILABLE",
        "version": version,
        "algorithm": "generic (Sage-native Tate implementation)",
        "uniformizer_strategy": "globally=True; principal ideal generator where available",
    }


def magma_rational(value):
    value = rational(value)
    if value.denominator == 1:
        return f"Q!({value.numerator})"
    return f"(Q!({value.numerator}) / Q!({value.denominator}))"


def magma_string(value):
    return '"' + str(value).replace("\\", "\\\\").replace('"', '\\"') + '"'


def render_magma_script(models, output_path, template_path):
    template = template_path.read_text(encoding="utf-8")
    cases = []
    for model in models:
        coeffs = ", ".join(magma_rational(x) for x in model["ainvs_fraction"])
        primes = ", ".join(str(p) for p in model["bad_primes"])
        cases.append(
            f"<{model['model_index']}, {magma_string(model['label'])}, "
            f"{magma_string(model['representative_id'])}, [{coeffs}], [{primes}]>"
        )
    case_block = "[\n" + ",\n".join(cases) + "\n]"
    output_literal = magma_string(output_path.as_posix())
    if template.count("@@CASES@@") != 1 or template.count("@@OUTPUT@@") != 1:
        raise TamagawaError("Magma template placeholders are invalid")
    return template.replace("@@CASES@@", case_block).replace("@@OUTPUT@@", output_literal)


def parse_magma_tsv(path: Path, models):
    expected = {(m["model_index"], p) for m in models for p in m["bad_primes"]}
    records = {}
    with path.open("r", encoding="utf-8", newline="") as handle:
        for line_number, row in enumerate(csv.reader(handle, delimiter="\t"), 1):
            if not row:
                continue
            if len(row) != 9:
                raise TamagawaError(f"Magma TSV line {line_number}: expected 9 fields, found {len(row)}")
            try:
                index, p, delta_v, conductor_v, cp = map(int, row[:5])
            except ValueError as exc:
                raise TamagawaError(f"Magma TSV line {line_number}: invalid integer field") from exc
            key = (index, p)
            if key not in expected:
                raise TamagawaError(f"Magma TSV line {line_number}: unexpected model/prime {key}")
            if key in records:
                raise TamagawaError(f"Magma TSV line {line_number}: duplicate model/prime {key}")
            reduction = canonical_reduction_class(row[6])
            if reduction == "good":
                raise TamagawaError(f"Magma reported good reduction at pinned bad prime {p}")
            split_text = row[7].strip().strip('"').lower()
            if split_text not in ("true", "false"):
                raise TamagawaError(f"Magma TSV line {line_number}: invalid split flag {row[7]!r}")
            records[key] = {
                "status": "OK",
                "minimal_discriminant_valuation": delta_v,
                "conductor_exponent": conductor_v,
                "tamagawa_number": cp,
                "kodaira_symbol": row[5].strip().strip('"').strip("'"),
                "reduction_class": reduction,
                "split_flag": split_text == "true",
                "minimal_model": row[8],
                "algorithm": "Magma LocalInformation + ReductionType",
            }
    missing = expected - set(records)
    if missing:
        raise TamagawaError(f"Magma output omitted {len(missing)} model/prime rows")
    return records


def resolve_magma_executable(command):
    """Resolve exactly one executable path; arguments are never accepted."""
    if not command or not isinstance(command, str) or command.strip() != command:
        return None
    candidate = shutil.which(command)
    if candidate is not None:
        return str(Path(candidate).resolve())
    explicit = Path(command).expanduser()
    if explicit.is_file() and os.access(explicit, os.X_OK):
        return str(explicit.resolve())
    return None


def _stable_process_text(value, tempdir):
    return str(value or "").replace(str(tempdir), "<MAGMA_TEMP_DIR>")[-3000:]


def run_magma(models, command, template_path, allow_missing):
    executable = resolve_magma_executable(command)
    if executable is None:
        status = {
            "status": "UNAVAILABLE",
            "reason": "No licensed Magma executable was found. Configure MAGMA_EXECUTABLE as one executable path.",
            "command": command or None,
        }
        if not allow_missing:
            raise TamagawaError(status["reason"])
        return {}, status

    # Once an executable is found, every invocation or parser failure is fatal.
    # --allow-missing-magma only permits an absent executable; it never masks a broken run.
    with tempfile.TemporaryDirectory(prefix="acsc-tam-magma-") as temp:
        tempdir = Path(temp)
        output_path = tempdir / "magma_local.tsv"
        script_path = tempdir / "acsc_tamagawa_run.m"
        script_path.write_text(render_magma_script(models, output_path, template_path), encoding="utf-8")
        try:
            completed = subprocess.run(
                [executable, "-b", str(script_path)],
                shell=False, check=False, capture_output=True, text=True, timeout=3600,
            )
        except subprocess.TimeoutExpired as exc:
            raise TamagawaError("Magma execution timed out after 3600 seconds") from exc
        except OSError as exc:
            raise TamagawaError(f"Magma execution could not start: {type(exc).__name__}: {exc}") from exc
        if completed.returncode != 0 or not output_path.is_file():
            raise TamagawaError(
                "Magma execution failed "
                f"(exit={completed.returncode}; stderr={_stable_process_text(completed.stderr, tempdir)}; "
                f"stdout={_stable_process_text(completed.stdout, tempdir)})"
            )
        records = parse_magma_tsv(output_path, models)
        version = "not reported"
        try:
            version_run = subprocess.run(
                [executable, "-v"], shell=False, check=False, capture_output=True,
                text=True, timeout=30,
            )
            version = ((version_run.stdout or version_run.stderr).strip()[:500]
                       or f"version probe exit={version_run.returncode}")
        except (OSError, subprocess.SubprocessError):
            version = "version probe unavailable; calculation succeeded"
        return records, {
            "status": "AVAILABLE", "version": version, "executable": executable,
            "api": ["LocalInformation(E,p)", "ReductionType(E,p)"],
        }


def record_consistency(record, model, p):
    if record.get("status") != "OK":
        return "UNRESOLVED", ["local computation unavailable"]
    expected = model["expected_local"][str(p)]
    differences = []
    if record.get("conductor_exponent") != expected["conductor_exponent"]:
        differences.append("conductor_exponent")
    if record.get("minimal_discriminant_valuation") != expected["minimal_discriminant_valuation"]:
        differences.append("minimal_discriminant_valuation")
    return ("PASS", []) if not differences else ("FAIL", differences)



def compare_engines(sage_record, generic_record, model, p):
    """Compare Sage/PARI and Sage-native Tate results field by field."""
    if sage_record is None or sage_record.get("status") != "OK":
        return {"status": "SAGE_PARI_UNAVAILABLE", "differences": ["Sage/PARI local result unavailable"]}
    if generic_record is None or generic_record.get("status") != "OK":
        return {"status": "GENERIC_UNAVAILABLE", "differences": ["Sage generic Tate result unavailable"]}
    differences = []
    for field in ("kodaira_symbol", "reduction_class", "tamagawa_number"):
        if sage_record.get(field) != generic_record.get(field):
            differences.append(field)
    sage_consistency, sage_differences = record_consistency(sage_record, model, p)
    generic_consistency, generic_differences = record_consistency(generic_record, model, p)
    if sage_consistency != "PASS":
        differences.extend("sage_pari_" + item for item in sage_differences)
    if generic_consistency != "PASS":
        differences.extend("sage_generic_" + item for item in generic_differences)
    reduction = generic_record.get("reduction_class")
    if reduction == "split_multiplicative" and generic_record.get("split_flag") is not True:
        differences.append("sage_generic_split_flag")
    if reduction == "nonsplit_multiplicative" and generic_record.get("split_flag") is not False:
        differences.append("sage_generic_split_flag")
    return ({"status": "DISAGREEMENT", "differences": sorted(set(differences))}
            if differences else {"status": "AGREED", "differences": []})


def _engine_signature(curve, records_by_key):
    signatures = []
    for model in curve["representatives"]:
        signature = []
        for p in curve["bad_primes"]:
            record = records_by_key.get((model["model_index"], p))
            if not record or record.get("status") != "OK":
                return None, "UNRESOLVED"
            consistency, _ = record_consistency(record, model, p)
            if consistency != "PASS":
                return None, "FAIL"
            signature.append({
                "prime": p, "kodaira_symbol": record["kodaira_symbol"],
                "reduction_class": record["reduction_class"],
                "tamagawa_number": int(record["tamagawa_number"]),
            })
        signatures.append(signature)
    if not signatures or any(item != signatures[0] for item in signatures[1:]):
        return None, "FAIL"
    return signatures[0], "PASS"



def make_curve_results(curve_meta, sage_records, generic_records, comparisons):
    results = {}
    for label, curve in curve_meta.items():
        sage_signature, sage_invariance = _engine_signature(curve, sage_records)
        generic_signature, generic_invariance = _engine_signature(curve, generic_records)
        comparison_rows = [
            comparisons.get((m["model_index"], p), {}).get("status")
            for m in curve["representatives"] for p in curve["bad_primes"]
        ]
        all_agreed = bool(comparison_rows) and all(status == "AGREED" for status in comparison_rows)
        has_disagreement = any(status == "DISAGREEMENT" for status in comparison_rows)
        if (sage_invariance == "PASS" and generic_invariance == "PASS"
                and all_agreed and sage_signature == generic_signature):
            certified_signature, overall = sage_signature, "PASS"
        elif sage_invariance == "FAIL" or generic_invariance == "FAIL" or has_disagreement:
            certified_signature, overall = None, "FAIL"
        else:
            certified_signature, overall = None, "UNRESOLVED"

        representatives = []
        for model in curve["representatives"]:
            per_prime = []
            for p in curve["bad_primes"]:
                per_prime.append({
                    "prime": p,
                    "sage_pari": sage_records.get((model["model_index"], p), {"status": "UNAVAILABLE"}),
                    "sage_generic": generic_records.get((model["model_index"], p), {"status": "UNAVAILABLE"}),
                    "algorithm_comparison": comparisons.get((model["model_index"], p), {
                        "status": "GENERIC_UNAVAILABLE",
                        "differences": ["Sage generic Tate result unavailable"],
                    }),
                })
            representatives.append({
                "representative_id": model["representative_id"],
                "model_index": model["model_index"],
                "ainvs": model["ainvs"],
                "per_prime": per_prime,
            })
        results[label] = {
            "label": label,
            "isogeny_class": curve["isogeny_class"],
            "core_signature": curve["core_signature"],
            "torsion": curve["torsion"],
            "bad_primes": curve["bad_primes"],
            "expected_local_consistency": curve["expected_local"],
            "representative_invariance": {
                "sage_pari": sage_invariance,
                "sage_generic": generic_invariance,
                "algorithm_agreement": "PASS" if all_agreed else ("FAIL" if has_disagreement else "UNRESOLVED"),
                "overall": overall,
            },
            "sage_pari_diagnostic_signature": sage_signature,
            "sage_generic_diagnostic_signature": generic_signature,
            "certified_local_signature": certified_signature,
            "representatives": representatives,
        }
    return results


def compare_signatures(left, right):
    if left is None or right is None:
        return "UNRESOLVED", []
    left_map, right_map = {x["prime"]: x for x in left}, {x["prime"]: x for x in right}
    if left_map == right_map:
        return "NOT_SEPARATED", []
    differences = []
    for p in sorted(set(left_map) | set(right_map)):
        a, b = left_map.get(p), right_map.get(p)
        if a != b:
            fields = (["prime_support"] if a is None or b is None else [
                field for field in ("kodaira_symbol", "reduction_class", "tamagawa_number")
                if a.get(field) != b.get(field)
            ])
            differences.append({"prime": p, "fields": fields})
    return "SEPARATED", differences



def classify_pairs(cohort, torsion_pairs, curve_results):
    results = []
    for pair in cohort["pairs"]:
        pair_id, left_label, right_label = pair["pair_id"], pair["left_label"], pair["right_label"]
        left, right = curve_results[left_label], curve_results[right_label]
        local_status, local_differences = compare_signatures(
            left["certified_local_signature"], right["certified_local_signature"]
        )
        sage_status, sage_differences = compare_signatures(
            left["sage_pari_diagnostic_signature"], right["sage_pari_diagnostic_signature"]
        )
        generic_status, generic_differences = compare_signatures(
            left["sage_generic_diagnostic_signature"], right["sage_generic_diagnostic_signature"]
        )
        torsion_status = torsion_pairs[pair_id]["status"]
        if torsion_status == "SEPARATED":
            incremental, joint = "ALREADY_SEPARATED_BY_TORSION", "SEPARATED_BY_TORSION"
        elif local_status == "SEPARATED":
            incremental, joint = "SEPARATED_BY_LOCAL_AFTER_TORSION", "SEPARATED_BY_LOCAL_AFTER_TORSION"
        elif local_status == "NOT_SEPARATED":
            incremental, joint = "NOT_SEPARATED_AFTER_TORSION", "NOT_SEPARATED_BY_EITHER"
        else:
            incremental, joint = "UNRESOLVED", "UNRESOLVED"
        results.append({
            "pair_id": pair_id,
            "left_label": left_label,
            "right_label": right_label,
            "torsion_status": torsion_status,
            "sage_pari_diagnostic_local_status": sage_status,
            "sage_pari_diagnostic_differences": sage_differences,
            "sage_generic_diagnostic_local_status": generic_status,
            "sage_generic_diagnostic_differences": generic_differences,
            "local_only_status": local_status,
            "local_only_differences": local_differences,
            "incremental_after_torsion_status": incremental,
            "joint_status": joint,
        })
    return results


def counts_for(items, field, statuses):
    return {status: sum(item[field] == status for item in items) for status in statuses}



def choose_report_status(generic_engine, sage_engine, comparison_counts, invariance_by_engine,
                         sage_row_status_counts, generic_row_status_counts):
    """Report algorithm agreement honestly; software-stack independence is not implied."""
    sage_complete = (
        sage_engine.get("status") == "AVAILABLE"
        and sage_row_status_counts.get("ERROR", 0) == 0
        and sage_row_status_counts.get("UNAVAILABLE", 0) == 0
        and invariance_by_engine["sage_pari"] == {"PASS": 222, "FAIL": 0, "UNRESOLVED": 0}
    )
    if not sage_complete:
        return "SAGE_PARI_COMPUTATION_INCOMPLETE"
    if generic_engine.get("status") != "AVAILABLE":
        return "PARTIAL_SAGE_PARI_ONLY_GENERIC_UNAVAILABLE"
    if generic_row_status_counts.get("ERROR", 0) or generic_row_status_counts.get("UNAVAILABLE", 0):
        return "DUAL_ALGORITHM_INCOMPLETE"
    if comparison_counts.get("SAGE_PARI_UNAVAILABLE", 0) or comparison_counts.get("GENERIC_UNAVAILABLE", 0):
        return "DUAL_ALGORITHM_INCOMPLETE"
    if comparison_counts.get("DISAGREEMENT", 0):
        return "DUAL_ALGORITHM_DISAGREEMENT"
    if (invariance_by_engine["sage_generic"] != {"PASS": 222, "FAIL": 0, "UNRESOLVED": 0}
            or invariance_by_engine["algorithm_agreement"] != {"PASS": 222, "FAIL": 0, "UNRESOLVED": 0}
            or invariance_by_engine["overall"] != {"PASS": 222, "FAIL": 0, "UNRESOLVED": 0}):
        return "DUAL_ALGORITHM_INVARIANCE_INCOMPLETE"
    return "DUAL_ALGORITHM_AGREEMENT"



def make_report(scope, models, curve_meta, sage_records, sage_engine,
                generic_records, generic_engine, implementation_fingerprint_data):
    comparisons = {}
    for model in models:
        for p in model["bad_primes"]:
            comparisons[(model["model_index"], p)] = compare_engines(
                sage_records.get((model["model_index"], p)),
                generic_records.get((model["model_index"], p)),
                model, p,
            )
    curve_results = make_curve_results(curve_meta, sage_records, generic_records, comparisons)
    pair_results = classify_pairs(scope["cohort"], scope["torsion_pairs"], curve_results)
    local_counts = counts_for(pair_results, "local_only_status", PAIR_STATUSES)
    sage_counts = counts_for(pair_results, "sage_pari_diagnostic_local_status", PAIR_STATUSES)
    generic_counts = counts_for(pair_results, "sage_generic_diagnostic_local_status", PAIR_STATUSES)
    joint_counts = counts_for(pair_results, "joint_status", JOINT_STATUSES)
    torsion_not_separated = [x for x in pair_results if x["torsion_status"] == "NOT_SEPARATED"]
    additional = counts_for(torsion_not_separated, "local_only_status", PAIR_STATUSES)
    sage_additional = counts_for(torsion_not_separated, "sage_pari_diagnostic_local_status", PAIR_STATUSES)
    generic_additional = counts_for(torsion_not_separated, "sage_generic_diagnostic_local_status", PAIR_STATUSES)
    comparison_values = list(comparisons.values())
    expected_local_rows = len(comparisons)
    sage_row_status_counts = {
        "OK": sum(record.get("status") == "OK" for record in sage_records.values()),
        "ERROR": sum(record.get("status") == "ERROR" for record in sage_records.values()),
        "UNAVAILABLE": max(0, expected_local_rows - len(sage_records)),
    }
    generic_row_status_counts = {
        "OK": sum(record.get("status") == "OK" for record in generic_records.values()),
        "ERROR": sum(record.get("status") == "ERROR" for record in generic_records.values()),
        "UNAVAILABLE": max(0, expected_local_rows - len(generic_records)),
    }
    comparison_counts = {
        status: sum(x["status"] == status for x in comparison_values)
        for status in ("AGREED", "DISAGREEMENT", "SAGE_PARI_UNAVAILABLE", "GENERIC_UNAVAILABLE")
    }
    curve_values = list(curve_results.values())
    invariance_counts = {
        status: sum(x["representative_invariance"]["overall"] == status for x in curve_values)
        for status in ("PASS", "FAIL", "UNRESOLVED")
    }
    invariance_by_engine = {
        engine: {
            status: sum(x["representative_invariance"][field] == status for x in curve_values)
            for status in ("PASS", "FAIL", "UNRESOLVED")
        }
        for engine, field in (
            ("sage_pari", "sage_pari"),
            ("sage_generic", "sage_generic"),
            ("algorithm_agreement", "algorithm_agreement"),
            ("overall", "overall"),
        )
    }
    report_status = choose_report_status(
        generic_engine, sage_engine, comparison_counts, invariance_by_engine,
        sage_row_status_counts, generic_row_status_counts,
    )
    source = scope["target_scope"]["source"]
    return {
        "protocol": {
            "protocol_id": PROTOCOL_ID,
            "version": "0.2",
            "runner_version": RUNNER_VERSION,
            "status": report_status,
            "signature_update_authorized": False,
        },
        "provenance": {
            "target_scope_path": scope["source_verification"]["target_scope"]["path"],
            "target_scope_sha256": sha256_bytes(scope["target_scope_raw"]),
            "target_scope_git_blob_oid": scope["target_scope_git_blob_oid"],
            "source": source,
            "source_verification": scope["source_verification"],
        },
        "environment": {
            "python_version": platform.python_version(),
            "platform": platform.system(),
            "sage_pari": sage_engine,
            "sage_generic": generic_engine,
            "implementation_fingerprint": implementation_fingerprint_data,
            "independence_note": (
                "PARI elllocalred supplies the local conductor exponent, Kodaira symbol, and Tamagawa number; Sage computes the global minimal-model discriminant valuation separately. Sage's generic Tate implementation is a distinct algorithm "
                "and code paths within SageMath. Agreement is dual-algorithm computational "
                "cross-checking, not independent replication by a separate software stack."
            ),
        },
        "scope": {
            **scope["target_scope"]["expected_counts"],
            "bad_prime_count_across_222_classes": sum(len(c["bad_primes"]) for c in curve_meta.values()),
            "model_prime_rows_expected": len(comparisons),
            "model_prime_rows_recorded": len(comparisons),
        },
        "curves": [curve_results[label] for label in scope["target_scope"]["curve_labels"]],
        "collision_pair_results": pair_results,
        "summary": {
            "representative_invariance_status_counts": invariance_counts,
            "representative_invariance_by_algorithm": invariance_by_engine,
            "sage_pari_local_row_status_counts": sage_row_status_counts,
            "sage_generic_local_row_status_counts": generic_row_status_counts,
            "algorithm_comparison_status_counts": comparison_counts,
            "local_only_pair_status_counts": local_counts,
            "sage_pari_diagnostic_pair_status_counts": sage_counts,
            "sage_generic_diagnostic_pair_status_counts": generic_counts,
            "incremental_after_torsion_pair_status_counts": {
                "ALREADY_SEPARATED_BY_TORSION": joint_counts["SEPARATED_BY_TORSION"],
                "SEPARATED_BY_LOCAL_AFTER_TORSION": joint_counts["SEPARATED_BY_LOCAL_AFTER_TORSION"],
                "NOT_SEPARATED_BY_EITHER": joint_counts["NOT_SEPARATED_BY_EITHER"],
                "UNRESOLVED": joint_counts["UNRESOLVED"],
            },
            "joint_pair_status_counts": joint_counts,
            "additional_local_separation_beyond_torsion": {
                "verification_level": (
                    "Sage/PARI and Sage generic Tate algorithm agreement with "
                    "representative invariance; same SageMath software stack"
                ),
                "torsion_not_separated_pairs": len(torsion_not_separated),
                "status_counts": additional,
                "confirmed_additional_separations": additional["SEPARATED"],
            },
            "additional_sage_pari_diagnostic_separation_beyond_torsion": {
                "verification_level": "Sage/PARI-only diagnostic; not dual-algorithm verified",
                "torsion_not_separated_pairs": len(torsion_not_separated),
                "status_counts": sage_additional,
                "diagnostic_only_separations": sage_additional["SEPARATED"],
            },
            "additional_sage_generic_diagnostic_separation_beyond_torsion": {
                "verification_level": "Sage generic-only diagnostic; not dual-algorithm verified",
                "torsion_not_separated_pairs": len(torsion_not_separated),
                "status_counts": generic_additional,
                "diagnostic_only_separations": generic_additional["SEPARATED"],
            },
        },
        "non_claims": [
            "Two-algorithm agreement is not independent replication by a separate software stack or investigator.",
            "The generic Tate path is Sage's own implementation and is not a wrapper around PARI elllocalred.",
            "This finite cohort does not establish global injectivity or global fiber cardinalities.",
            "No Tamagawa or local-reduction coordinate is added to the ACSC v0.1 signature.",
            "No geometric, cosmological, physical, GLMPCT, ECC, RTCH, or unified S.T.A.R. correspondence is established.",
            "Completeness is limited to the pinned source snapshot and its documented mirror-fidelity qualifications.",
        ],
    }



def run(target_scope_path=Path("data/ACSC-TAMAGAWA-001/target_scope.json"),
        output_path=OUTPUT_DEFAULT, repo_root=Path(".")):
    target_scope_path, repo_root = Path(target_scope_path), Path(repo_root).resolve()
    if not target_scope_path.is_absolute():
        target_scope_path = (repo_root / target_scope_path).resolve()
    scope = verify_target_scope(target_scope_path, repo_root)
    destination = validate_output_destination(scope, target_scope_path, Path(output_path), repo_root)
    models, curve_meta = make_model_cases(scope)
    sage_records, sage_engine = compute_sage(models)
    generic_records, generic_engine = compute_sage_generic(models)
    fingerprint = implementation_fingerprint(repo_root)
    report = make_report(
        scope, models, curve_meta, sage_records, sage_engine,
        generic_records, generic_engine, fingerprint,
    )
    atomic_write_json(destination, report)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target-scope", type=Path, default=Path("data/ACSC-TAMAGAWA-001/target_scope.json"))
    parser.add_argument("--output", type=Path, default=OUTPUT_DEFAULT)
    parser.add_argument("--repo-root", type=Path, default=Path("."))
    args = parser.parse_args(argv)
    try:
        report = run(args.target_scope, args.output, args.repo_root)
    except (TamagawaError, OSError, ValueError, subprocess.SubprocessError) as exc:
        parser.error(str(exc))
    print(json.dumps({"protocol": report["protocol"], "summary": report["summary"]},
                     indent=2, sort_keys=True))
    return 0




if __name__ == "__main__":
    raise SystemExit(main())
