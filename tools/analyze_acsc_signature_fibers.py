#!/usr/bin/env python3
"""Reconstruct exact observed fibers of the ACSC v0.1 core signature."""
from __future__ import annotations
import argparse, hashlib, json
from collections import defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path

PROTOCOL_ID = "ACSC-EXP-COLLISION-001"


class FiberAnalysisError(ValueError):
    pass


def _integer(value, field, minimum=0):
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise FiberAnalysisError(f"{field} must be an integer >= {minimum}")
    return value


def _parse_records(raw):
    try:
        lines = raw.decode("utf-8").splitlines()
    except UnicodeDecodeError as exc:
        raise FiberAnalysisError("snapshot must be UTF-8") from exc
    records, seen = [], set()
    for number, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            item = json.loads(line)
        except json.JSONDecodeError as exc:
            raise FiberAnalysisError(f"line {number}: invalid JSON") from exc
        if not isinstance(item, dict):
            raise FiberAnalysisError(f"line {number}: expected object")
        label = item.get("label")
        if not isinstance(label, str) or not label.strip() or label in seen:
            raise FiberAnalysisError(f"line {number}: invalid or duplicate label")
        seen.add(label)
        conductor = _integer(item.get("conductor"), f"{label} conductor", 1)
        disc = _integer(item.get("abs_minimal_discriminant"), f"{label} absD", 1)
        j_text = item.get("j_invariant")
        if not isinstance(j_text, str) or not j_text.strip():
            raise FiberAnalysisError(f"{label}: j-invariant must be rational text")
        try:
            j = Fraction(j_text)
        except (ValueError, ZeroDivisionError) as exc:
            raise FiberAnalysisError(f"{label}: invalid rational j-invariant") from exc
        iso = item.get("isogeny_class")
        if not isinstance(iso, str) or not iso.strip():
            raise FiberAnalysisError(f"{label}: missing isogeny class")
        status, rank = item.get("rank_status"), item.get("rank")
        if status == "certified":
            rank = _integer(rank, f"{label} rank")
        elif status == "unresolved":
            if rank is not None:
                raise FiberAnalysisError(f"{label}: unresolved rank must be null")
        else:
            raise FiberAnalysisError(f"{label}: invalid rank status")
        records.append({
            "label": label, "isogeny_class": iso, "conductor": conductor,
            "abs_minimal_discriminant": disc, "j": j, "rank": rank,
            "rank_status": status, "rank_method": item.get("rank_method"),
            "rank_evidence": item.get("rank_evidence"),
        })
    return records


def _key_text(key):
    return {
        "conductor": key[0],
        "abs_minimal_discriminant": key[1],
        "j_invariant": str(key[2]),
    }


def analyze_records(records, source_sha256=None):
    if len({r["label"] for r in records}) != len(records):
        raise FiberAnalysisError("duplicate labels")
    triples, core = defaultdict(list), defaultdict(list)
    for r in records:
        key = (r["conductor"], r["abs_minimal_discriminant"], r["j"])
        triples[key].append(r)
        if r["rank_status"] == "certified":
            core[(*key, r["rank"])].append(r)

    fibers, pairs = [], []
    collision_fibers = rank_separated = unresolved_fibers = 0
    same_iso = cross_iso = 0
    split_counts = defaultdict(int)

    for key, members in sorted(
        triples.items(),
        key=lambda x: (x[0][0], x[0][1], x[0][2].numerator, x[0][2].denominator),
    ):
        if len(members) < 2:
            continue
        members = sorted(members, key=lambda r: r["label"])
        by_rank, unresolved = defaultdict(list), []
        for r in members:
            (by_rank[r["rank"]] if r["rank_status"] == "certified" else unresolved).append(r)
        group_pairs = []
        for rank, ranked_members in sorted(by_rank.items()):
            for left, right in combinations(ranked_members, 2):
                relation = "same_isogeny_class" if left["isogeny_class"] == right["isogeny_class"] else "different_isogeny_classes"
                pair = {
                    "left_label": left["label"], "right_label": right["label"],
                    "signature": {**_key_text(key), "rank": rank},
                    "isogeny_relation": relation,
                }
                pairs.append(pair)
                group_pairs.append(pair)
                if relation == "same_isogeny_class":
                    same_iso += 1
                else:
                    cross_iso += 1
        ranks = sorted(by_rank)
        if group_pairs and unresolved:
            classification = "COLLISION_WITH_UNRESOLVED_MEMBERS"
            collision_fibers += 1
            unresolved_fibers += 1
        elif group_pairs:
            classification = "COLLISION"
            collision_fibers += 1
        elif unresolved:
            classification = "UNRESOLVED"
            unresolved_fibers += 1
        else:
            classification = "RANK_SEPARATED"
            rank_separated += 1
            split_counts[":".join(map(str, ranks))] += 1

        fibers.append({
            "key_first_three": _key_text(key),
            "classification": classification,
            "members": [{
                "label": r["label"], "isogeny_class": r["isogeny_class"],
                "rank": r["rank"], "rank_status": r["rank_status"],
                "rank_method": r["rank_method"], "rank_evidence": r["rank_evidence"],
            } for r in members],
            "certified_rank_values": ranks,
            "unresolved_labels": [r["label"] for r in unresolved],
            "collision_pairs": group_pairs,
        })

    size_dist = defaultdict(int)
    for members in triples.values():
        size_dist[str(len(members))] += 1
    core_size_dist = defaultdict(int)
    for members in core.values():
        core_size_dist[str(len(members))] += 1

    certified_rank_records = sum(r["rank_status"] == "certified" for r in records)
    unresolved_rank_records = sum(r["rank_status"] == "unresolved" for r in records)
    unresolved_singleton_first_three = sum(
        len(members) == 1 and members[0]["rank_status"] == "unresolved"
        for members in triples.values()
    )
    unresolved_non_singleton_first_three = sum(
        len(members) > 1 and sum(r["rank_status"] == "unresolved" for r in members)
        for members in triples.values()
    )
    certified_core_distribution_records = sum(
        int(size) * group_count for size, group_count in core_size_dist.items()
    )

    summary = {
        "records": len(records),
        "distinct_first_three_coordinate_groups": len(triples),
        "singleton_first_three_coordinate_groups": sum(len(m) == 1 for m in triples.values()),
        "candidate_fibers": len(fibers),
        "collision_fibers": collision_fibers,
        "rank_separated_fibers": rank_separated,
        "unresolved_fibers": unresolved_fibers,
        "collision_pairs": len(pairs),
        "same_isogeny_class_collision_pairs": same_iso,
        "different_isogeny_class_collision_pairs": cross_iso,
        "maximum_first_three_fiber_size": max((len(m) for m in triples.values()), default=0),
        "maximum_core_signature_fiber_size": max((len(m) for m in core.values()), default=0),
        "maximum_core_signature_fiber_size_scope": "certified_rank_records_only",
        "first_three_fiber_size_distribution": dict(sorted(size_dist.items())),
        "core_signature_fiber_size_distribution": dict(sorted(core_size_dist.items())),
        "core_signature_fiber_size_distribution_scope": "certified_rank_records_only",
        "certified_rank_records": certified_rank_records,
        "unresolved_rank_records": unresolved_rank_records,
        "certified_core_signature_groups": len(core),
        "certified_core_distribution_records_accounted_for": certified_core_distribution_records,
        "core_signature_distribution_excluded_unresolved_rank_records": unresolved_rank_records,
        "unresolved_rank_records_in_singleton_first_three_groups": unresolved_singleton_first_three,
        "unresolved_rank_records_in_non_singleton_first_three_groups": unresolved_non_singleton_first_three,
        "rank_separated_split_distribution": dict(sorted(split_counts.items())),
    }
    return {
        "analysis_version": "0.1",
        "protocol_id": "ACSC-EXP-COLLISION-001",
        "scope": "Observed LMFDB rational elliptic-curve snapshot, conductor 1 through 1000",
        "source_snapshot_sha256": source_sha256,
        "summary": summary,
        "local_refinement": {
            "definition": "p -> (v_p(N_E), v_p(D_E))",
            "candidate_fibers_with_identical_local_refinement": len(fibers),
            "separates_any_observed_candidate_fiber": False,
            "reason": "Each candidate fiber fixes N_E and D_E; the local refinement is determined by their prime valuations.",
        },
        "candidate_fibers": fibers,
        "collision_pairs": pairs,
        "limitations": [
            "The analysis classifies the supplied observed snapshot only; it does not prove catalog completeness or global fiber cardinalities.",
            "Rank status is inherited from the pilot snapshot and stated LMFDB reliability policy; this analysis performs no independent descent computation.",
            "The existing local refinement is determined by conductor and absolute minimal discriminant, so it cannot separate members already sharing those two coordinates.",
            "No augmented signature using regulators, periods, Tamagawa numbers, torsion, or other additional invariants is tested.",
            "No physical or cosmological correspondence is asserted or tested.",
        ],
    }


def _pair_key(pair):
    s = pair["signature"]
    return (
        pair["left_label"], pair["right_label"], int(s["conductor"]),
        int(s["abs_minimal_discriminant"]), Fraction(str(s["j_invariant"])),
        int(s["rank"]),
    )


def analyze_snapshot(snapshot_path, manifest_path, audit_report_path):
    try:
        raw = snapshot_path.read_bytes()
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        audit = json.loads(audit_report_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise FiberAnalysisError(f"cannot read analysis input: {exc}") from exc

    digest = hashlib.sha256(raw).hexdigest()
    if manifest.get("sha256") != digest:
        raise FiberAnalysisError("normalized snapshot SHA-256 differs from manifest")
    count = manifest.get("record_count")
    if isinstance(count, bool) or not isinstance(count, int):
        raise FiberAnalysisError("manifest record_count must be an integer")
    dataset = audit.get("dataset")
    if not isinstance(dataset, dict) or dataset.get("sha256") != digest:
        raise FiberAnalysisError("audit report snapshot SHA-256 differs from input snapshot")
    if dataset.get("record_count") != count:
        raise FiberAnalysisError("audit report and manifest record counts differ")
    if audit.get("experiment_status") != "COMPLETED" or audit.get("protocol_id") != PROTOCOL_ID:
        raise FiberAnalysisError("source pilot report is not a completed matching protocol")
    if audit.get("conclusion") not in (
        "COLLISION_FOUND_IN_OBSERVED_COHORT",
        "NO_COLLISION_IN_DECLARED_COMPLETE_COHORT",
    ):
        raise FiberAnalysisError("audit report conclusion is not a completed classification")

    records = _parse_records(raw)
    if len(records) != count:
        raise FiberAnalysisError("normalized snapshot record count differs from manifest")
    result = analyze_records(records, source_sha256=digest)
    summary = result["summary"]
    expected = {
        "records": summary["records"],
        "distinct_first_three_coordinate_groups": summary["distinct_first_three_coordinate_groups"],
        "candidate_groups": summary["candidate_fibers"],
        "collision_pairs": summary["collision_pairs"],
        "unresolved_candidate_groups": summary["unresolved_fibers"],
    }
    for name, value in expected.items():
        if audit.get("summary", {}).get(name) != value:
            raise FiberAnalysisError(f"derived {name}={value} differs from audit report")

    source_pairs = {_pair_key(p) for p in audit.get("collision_pairs", [])}
    derived_pairs = {_pair_key(p) for p in result["collision_pairs"]}
    if source_pairs != derived_pairs:
        raise FiberAnalysisError("reconstructed collision pairs differ from pilot audit report")

    expected_conclusion = (
        "COLLISION_FOUND_IN_OBSERVED_COHORT"
        if derived_pairs
        else "NO_COLLISION_IN_DECLARED_COMPLETE_COHORT"
    )
    if audit.get("conclusion") != expected_conclusion:
        raise FiberAnalysisError(
            f"audit conclusion {audit.get('conclusion')!r} contradicts "
            f"the reconstructed collision set; expected {expected_conclusion!r}"
        )
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, default=Path("data/ACSC-COLLISION-001/curves.jsonl"))
    parser.add_argument("--manifest", type=Path, default=Path("data/ACSC-COLLISION-001/manifest.json"))
    parser.add_argument("--audit-report", type=Path, default=Path("reports/ACSC-COLLISION-001/audit_report.json"))
    parser.add_argument("--output", type=Path, default=Path("reports/ACSC-COLLISION-001/signature_fiber_analysis.json"))
    args = parser.parse_args(argv)
    try:
        report = analyze_snapshot(args.snapshot, args.manifest, args.audit_report)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    except (FiberAnalysisError, OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps({"summary": report["summary"], "output": str(args.output)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
