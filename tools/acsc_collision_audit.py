#!/usr/bin/env python3
"""Exact, fail-closed collision audit for the ACSC v0.1 arithmetic signature.

This program does not download catalog data, certify ranks, or prove source
completeness. It validates a frozen JSONL snapshot and manifest, groups by
exact (conductor, absolute minimal discriminant, rational j-invariant), and
compares certified algebraic ranks only within candidate groups.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
from typing import Any


PROTOCOL_ID = "ACSC-EXP-COLLISION-001"
AUDIT_VERSION = "0.1"


class AuditInputError(ValueError):
    """Raised when an input snapshot or record violates the audit contract."""


def _require_int(value: Any, field: str, *, minimum: int = 0) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise AuditInputError(f"{field} must be an integer >= {minimum}")
    return value


def _require_text(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise AuditInputError(f"{field} must be a non-empty string")
    return value.strip()


def _parse_record(raw: Any, line_number: int, conductor_min: int,
                  conductor_max: int) -> dict[str, Any]:
    if not isinstance(raw, dict):
        raise AuditInputError(f"line {line_number}: record must be a JSON object")

    label = _require_text(raw.get("label"), f"line {line_number} label")
    isogeny_class = _require_text(
        raw.get("isogeny_class"), f"line {line_number} isogeny_class"
    )
    conductor = _require_int(
        raw.get("conductor"), f"line {line_number} conductor", minimum=1
    )
    if not conductor_min <= conductor <= conductor_max:
        raise AuditInputError(
            f"line {line_number}: conductor {conductor} outside manifest bounds "
            f"[{conductor_min}, {conductor_max}]"
        )

    abs_disc = _require_int(
        raw.get("abs_minimal_discriminant"),
        f"line {line_number} abs_minimal_discriminant",
        minimum=1,
    )

    j_text = raw.get("j_invariant")
    if not isinstance(j_text, str) or not j_text.strip():
        raise AuditInputError(
            f"line {line_number} j_invariant must be an exact rational string"
        )
    try:
        j_value = Fraction(j_text.strip())
    except (ValueError, ZeroDivisionError) as exc:
        raise AuditInputError(
            f"line {line_number}: invalid rational j_invariant {j_text!r}"
        ) from exc

    rank_status = raw.get("rank_status")
    rank_method = _require_text(
        raw.get("rank_method"), f"line {line_number} rank_method"
    )
    rank = raw.get("rank")
    rank_evidence = raw.get("rank_evidence")

    if rank_status == "certified":
        rank = _require_int(rank, f"line {line_number} certified rank")
        rank_evidence = _require_text(
            rank_evidence, f"line {line_number} rank_evidence"
        )
    elif rank_status == "unresolved":
        if rank is not None:
            raise AuditInputError(
                f"line {line_number}: unresolved rank must be JSON null"
            )
        if rank_evidence is not None and not isinstance(rank_evidence, str):
            raise AuditInputError(
                f"line {line_number}: rank_evidence must be a string or null"
            )
    else:
        raise AuditInputError(
            f"line {line_number}: rank_status must be 'certified' or 'unresolved'"
        )

    return {
        "label": label,
        "isogeny_class": isogeny_class,
        "conductor": conductor,
        "abs_minimal_discriminant": abs_disc,
        "j": j_value,
        "rank": rank,
        "rank_status": rank_status,
        "rank_method": rank_method,
        "rank_evidence": rank_evidence,
    }


def load_manifest(manifest_path: Path, snapshot_bytes: bytes) -> dict[str, Any]:
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise AuditInputError(f"cannot read manifest: {exc}") from exc

    if not isinstance(manifest, dict):
        raise AuditInputError("manifest must be a JSON object")

    for field in ("dataset_name", "source_url", "retrieved_utc", "completeness_basis"):
        _require_text(manifest.get(field), f"manifest {field}")

    conductor_min = _require_int(
        manifest.get("conductor_min"), "manifest conductor_min", minimum=1
    )
    conductor_max = _require_int(
        manifest.get("conductor_max"), "manifest conductor_max", minimum=1
    )
    if conductor_min > conductor_max:
        raise AuditInputError("manifest conductor_min exceeds conductor_max")

    if not isinstance(manifest.get("cohort_complete"), bool):
        raise AuditInputError("manifest cohort_complete must be a boolean")

    expected_count = _require_int(
        manifest.get("record_count"), "manifest record_count", minimum=0
    )
    actual_hash = hashlib.sha256(snapshot_bytes).hexdigest()
    expected_hash = _require_text(manifest.get("sha256"), "manifest sha256").lower()
    if actual_hash != expected_hash:
        raise AuditInputError(
            f"snapshot SHA-256 mismatch: expected {expected_hash}, got {actual_hash}"
        )

    return {
        **manifest,
        "conductor_min": conductor_min,
        "conductor_max": conductor_max,
        "record_count": expected_count,
        "sha256": actual_hash,
    }


def audit_bytes(snapshot_bytes: bytes, manifest: dict[str, Any]) -> dict[str, Any]:
    try:
        text = snapshot_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise AuditInputError("snapshot must be UTF-8") from exc

    records: list[dict[str, Any]] = []
    seen_labels: set[str] = set()
    for line_number, line in enumerate(text.splitlines(), start=1):
        if not line.strip():
            continue
        try:
            raw = json.loads(line)
        except json.JSONDecodeError as exc:
            raise AuditInputError(
                f"line {line_number}: invalid JSON: {exc.msg}"
            ) from exc
        record = _parse_record(
            raw, line_number, manifest["conductor_min"], manifest["conductor_max"]
        )
        if record["label"] in seen_labels:
            raise AuditInputError(
                f"duplicate rational-isomorphism label: {record['label']}"
            )
        seen_labels.add(record["label"])
        records.append(record)

    if len(records) != manifest["record_count"]:
        raise AuditInputError(
            f"record count mismatch: manifest says {manifest['record_count']}, "
            f"snapshot contains {len(records)}"
        )

    groups: dict[tuple[int, int, Fraction], list[dict[str, Any]]] = defaultdict(list)
    for record in records:
        key = (
            record["conductor"],
            record["abs_minimal_discriminant"],
            record["j"],
        )
        groups[key].append(record)

    candidate_groups = []
    collision_pairs = []
    unresolved_groups = []
    candidate_rank_certified = 0
    candidate_rank_unresolved = 0

    for (conductor, abs_disc, j_value), members in sorted(
        groups.items(), key=lambda item: (
            item[0][0], item[0][1], item[0][2].numerator, item[0][2].denominator
        )
    ):
        if len(members) < 2:
            continue

        certified_by_rank: dict[int, list[dict[str, Any]]] = defaultdict(list)
        unresolved_members = []
        for member in members:
            if member["rank_status"] == "certified":
                candidate_rank_certified += 1
                certified_by_rank[member["rank"]].append(member)
            else:
                candidate_rank_unresolved += 1
                unresolved_members.append(member)

        group_collisions = []
        for rank, same_rank_members in sorted(certified_by_rank.items()):
            if len(same_rank_members) > 1:
                for i, left in enumerate(same_rank_members):
                    for right in same_rank_members[i + 1:]:
                        pair = {
                            "left_label": left["label"],
                            "right_label": right["label"],
                            "signature": {
                                "conductor": conductor,
                                "abs_minimal_discriminant": abs_disc,
                                "j_invariant": str(j_value),
                                "rank": rank,
                            },
                            "rank_evidence": {
                                left["label"]: {
                                    "method": left["rank_method"],
                                    "evidence": left["rank_evidence"],
                                },
                                right["label"]: {
                                    "method": right["rank_method"],
                                    "evidence": right["rank_evidence"],
                                },
                            },
                        }
                        collision_pairs.append(pair)
                        group_collisions.append(pair)

        group_report = {
            "key_first_three": {
                "conductor": conductor,
                "abs_minimal_discriminant": abs_disc,
                "j_invariant": str(j_value),
            },
            "members": [
                {
                    "label": member["label"],
                    "isogeny_class": member["isogeny_class"],
                    "rank": member["rank"],
                    "rank_status": member["rank_status"],
                    "rank_method": member["rank_method"],
                    "rank_evidence": member["rank_evidence"],
                }
                for member in members
            ],
            "collision_pairs": group_collisions,
            "unresolved_labels": [m["label"] for m in unresolved_members],
        }
        candidate_groups.append(group_report)
        if unresolved_members and not group_collisions:
            unresolved_groups.append(group_report)
        elif unresolved_members and group_collisions:
            # A witnessed collision is conclusive for existence, but preserve
            # remaining uncertainty in the full fiber report.
            unresolved_groups.append(group_report)

    if collision_pairs:
        conclusion = "COLLISION_FOUND_IN_OBSERVED_COHORT"
    elif unresolved_groups or not manifest["cohort_complete"]:
        conclusion = "INCONCLUSIVE"
    else:
        conclusion = "NO_COLLISION_IN_DECLARED_COMPLETE_COHORT"

    return {
        "protocol_id": PROTOCOL_ID,
        "audit_version": AUDIT_VERSION,
        "dataset": {
            "dataset_name": manifest["dataset_name"],
            "source_url": manifest["source_url"],
            "retrieved_utc": manifest["retrieved_utc"],
            "conductor_min": manifest["conductor_min"],
            "conductor_max": manifest["conductor_max"],
            "cohort_complete_declared": manifest["cohort_complete"],
            "completeness_basis": manifest["completeness_basis"],
            "record_count": manifest["record_count"],
            "sha256": manifest["sha256"],
        },
        "summary": {
            "records": len(records),
            "unique_isomorphism_classes": len(seen_labels),
            "distinct_first_three_coordinate_groups": len(groups),
            "candidate_groups": len(candidate_groups),
            "candidate_rank_certified_records": candidate_rank_certified,
            "candidate_rank_unresolved_records": candidate_rank_unresolved,
            "collision_pairs": len(collision_pairs),
            "unresolved_candidate_groups": len(unresolved_groups),
        },
        "candidate_groups": candidate_groups,
        "collision_pairs": collision_pairs,
        "unresolved_candidate_groups": unresolved_groups,
        "conclusion": conclusion,
        "limitations": [
            "The program does not establish catalog completeness.",
            "The program does not certify algebraic ranks or verify source invariants.",
            "A no-collision conclusion applies only to the declared complete finite cohort.",
            "A collision conclusion requires independent validation of the two labels and all signature coordinates.",
        ],
    }



def _ensure_output_is_distinct(
    input_path: Path, manifest_path: Path, output_path: Path
) -> None:
    """Prevent the report from replacing either input, including path aliases."""

    try:
        output_resolved = output_path.resolve(strict=False)
        for input_name, source_path in (
            ("snapshot", input_path),
            ("manifest", manifest_path),
        ):
            if output_resolved == source_path.resolve(strict=False):
                raise AuditInputError(
                    f"report output path must not identify the {input_name} file"
                )
            # resolve() catches symlink aliases; samefile() also catches hard links.
            if output_path.exists() and source_path.exists() and output_path.samefile(source_path):
                raise AuditInputError(
                    f"report output path must not identify the {input_name} file"
                )
    except AuditInputError:
        raise
    except (OSError, RuntimeError) as exc:
        raise AuditInputError(f"cannot safely compare input and output paths: {exc}") from exc

def run_audit(input_path: Path, manifest_path: Path, output_path: Path) -> dict[str, Any]:
    _ensure_output_is_distinct(input_path, manifest_path, output_path)
    try:
        snapshot_bytes = input_path.read_bytes()
    except OSError as exc:
        raise AuditInputError(f"cannot read snapshot: {exc}") from exc

    manifest = load_manifest(manifest_path, snapshot_bytes)
    report = audit_bytes(snapshot_bytes, manifest)
    try:
        output_path.write_text(
            json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
    except OSError as exc:
        raise AuditInputError(f"cannot write report: {exc}") from exc
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path, help="normalized JSONL snapshot")
    parser.add_argument("--manifest", required=True, type=Path, help="snapshot JSON manifest")
    parser.add_argument("--output", required=True, type=Path, help="JSON report destination")
    args = parser.parse_args(argv)

    try:
        report = run_audit(args.input, args.manifest, args.output)
    except AuditInputError as exc:
        print(f"ACSC audit input error: {exc}", file=sys.stderr)
        return 3

    print(json.dumps({
        "conclusion": report["conclusion"],
        "summary": report["summary"],
        "report": str(args.output),
    }, indent=2))
    return 0 if report["conclusion"] != "INCONCLUSIVE" else 2


if __name__ == "__main__":
    raise SystemExit(main())
