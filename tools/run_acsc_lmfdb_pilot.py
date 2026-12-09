#!/usr/bin/env python3
"""Verify and run ACSC-EXP-COLLISION-001 against the frozen LMFDB SQL snapshot."""
from __future__ import annotations
import argparse, hashlib, json, sys
from fractions import Fraction
from pathlib import Path
from typing import Any

ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
from tools.acsc_collision_audit import AuditInputError, audit_bytes, load_manifest
from tools.freeze_lmfdb_pilot import (
    SQL, EC_REPO, EC_COMMIT, EC_FILES, FreezeError, normalize, compare_ecdata,
    sha256, git_blob_sha1
)

class SnapshotVerificationError(ValueError):
    pass

def weierstrass_invariants(ainvs):
    if not isinstance(ainvs,list) or len(ainvs)!=5 or any(isinstance(x,bool) or not isinstance(x,int) for x in ainvs):
        raise SnapshotVerificationError("ainvs must be five exact integers")
    a1,a2,a3,a4,a6=ainvs
    b2=a1*a1+4*a2
    b4=a1*a3+2*a4
    b6=a3*a3+4*a6
    b8=a1*a1*a6+4*a2*a6-a1*a3*a4+a2*a3*a3-a4*a4
    c4=b2*b2-24*b4
    delta=-(b2*b2*b8+8*b4**3+27*b6*b6-9*b2*b4*b6)
    if delta==0: raise SnapshotVerificationError("singular Weierstrass model")
    return {"b2":b2,"b4":b4,"b6":b6,"b8":b8,"c4":c4,
            "discriminant":delta,"abs_discriminant":abs(delta),
            "j_invariant":str(Fraction(c4**3,delta))}

def _read_jsonl(path):
    try:
        lines=path.read_text(encoding="utf-8").splitlines()
        return [json.loads(line) for line in lines if line.strip()]
    except (OSError,UnicodeDecodeError,json.JSONDecodeError) as e:
        raise SnapshotVerificationError(f"cannot parse {path}: {e}") from e

def verify_ecdata(snapshot_dir, manifest, normalized):
    meta_path=snapshot_dir/"ecdata/ecdata_manifest.json"
    comp_path=snapshot_dir/"ecdata_comparison.json"
    try:
        meta_bytes=meta_path.read_bytes()
        meta=json.loads(meta_bytes.decode("utf-8"))
    except (OSError,UnicodeDecodeError,json.JSONDecodeError) as e:
        raise SnapshotVerificationError(f"cannot read pinned ecdata manifest: {e}") from e
    expected=manifest.get("ecdata")
    if not isinstance(expected,dict) or sha256(meta_bytes)!=expected.get("manifest_sha256"):
        raise SnapshotVerificationError("ecdata manifest SHA-256 mismatch")
    if meta.get("repository")!=EC_REPO or meta.get("commit")!=EC_COMMIT:
        raise SnapshotVerificationError("ecdata repository or commit is not the pinned upstream revision")
    if meta.get("files")!=expected.get("files"):
        raise SnapshotVerificationError("ecdata file provenance differs between manifests")
    for rel,spec in EC_FILES.items():
        entry=meta["files"].get(rel)
        if not isinstance(entry,dict): raise SnapshotVerificationError(f"ecdata file absent from manifest: {rel}")
        path=snapshot_dir/"ecdata"/rel
        try: raw=path.read_bytes()
        except OSError as e: raise SnapshotVerificationError(f"cannot read ecdata file {rel}: {e}") from e
        if sha256(raw)!=entry.get("sha256") or git_blob_sha1(raw)!=spec[0] or git_blob_sha1(raw)!=entry.get("git_blob_sha1"):
            raise SnapshotVerificationError(f"ecdata file hash mismatch: {rel}")
        if len(raw)!=entry.get("bytes"): raise SnapshotVerificationError(f"ecdata byte count mismatch: {rel}")
    try:
        comp_bytes=comp_path.read_bytes()
        comp=json.loads(comp_bytes.decode("utf-8"))
    except (OSError,UnicodeDecodeError,json.JSONDecodeError) as e:
        raise SnapshotVerificationError(f"cannot read ecdata comparison: {e}") from e
    if sha256(comp_bytes)!=expected.get("comparison_sha256"):
        raise SnapshotVerificationError("ecdata comparison SHA-256 mismatch")
    recomputed=compare_ecdata(normalized,snapshot_dir/"ecdata")
    if comp!=recomputed or comp.get("status")!=expected.get("comparison_status"):
        raise SnapshotVerificationError("ecdata label/model comparison does not reconstruct")
    return {"repository":EC_REPO,"commit":EC_COMMIT,"files_verified":len(EC_FILES),
            "comparison_status":comp["status"],"labels_compared":comp["labels_compared"],
            "model_or_conductor_mismatches":len(comp["model_or_conductor_mismatches"])}

def validate_cohort_declaration(manifest: dict[str, Any]) -> bool:
    """Validate the declared cohort scope while preserving incomplete-cohort outcomes."""

    if manifest.get("conductor_min") != 1 or manifest.get("conductor_max") != 1000:
        raise SnapshotVerificationError(
            "snapshot bounds do not match the preregistered 1..1000 cohort"
        )
    cohort_complete = manifest.get("cohort_complete")
    if not isinstance(cohort_complete, bool):
        raise SnapshotVerificationError("manifest cohort_complete must be a boolean")
    return cohort_complete


def verify_snapshot(snapshot_dir):
    snap=snapshot_dir/"curves.jsonl"
    manifest_path=snapshot_dir/"manifest.json"
    source_path=snapshot_dir/"source_rows.jsonl"
    query_path=snapshot_dir/"query.sql"
    for p in (snap,manifest_path,source_path,query_path):
        if not p.is_file(): raise FileNotFoundError(f"missing required SQL snapshot input: {p}")
    snapshot_bytes=snap.read_bytes()
    manifest=load_manifest(manifest_path,snapshot_bytes)
    validate_cohort_declaration(manifest)
    query_bytes=query_path.read_bytes()
    expected_query=(SQL.strip()+"\n").encode()
    if query_bytes!=expected_query or sha256(query_bytes)!=manifest.get("query_sha256"):
        raise SnapshotVerificationError("query.sql differs from the fixed parameterized SQL protocol")
    if manifest.get("query_parameters")!={"conductor_min":1,"conductor_max":1000}:
        raise SnapshotVerificationError("query parameters differ from fixed conductor bounds")
    transaction=manifest.get("transaction",{})
    if transaction.get("isolation_level","").lower()!="repeatable read" or transaction.get("read_only") is not True or transaction.get("count_and_export_same_transaction") is not True:
        raise SnapshotVerificationError("manifest does not prove read-only REPEATABLE READ count/export transaction")
    db=manifest.get("database",{})
    if db.get("transaction_isolation","").lower()!="repeatable read" or str(db.get("transaction_read_only","")).lower() not in ("on","true"):
        raise SnapshotVerificationError("database transaction metadata is not read-only REPEATABLE READ")
    try: source_bytes=source_path.read_bytes()
    except OSError as e: raise SnapshotVerificationError(f"cannot read source row export: {e}") from e
    if sha256(source_bytes)!=manifest.get("source_export_sha256"):
        raise SnapshotVerificationError("raw SQL row export SHA-256 mismatch")
    source_rows=_read_jsonl(source_path)
    if len(source_rows)!=manifest.get("source_export_record_count") or len(source_rows)!=manifest.get("record_count"):
        raise SnapshotVerificationError("SQL row export count differs from manifest")
    if db.get("count_query_result")!=len(source_rows) or db.get("returned_row_count")!=len(source_rows):
        raise SnapshotVerificationError("SQL COUNT(*) and returned row counts do not agree")
    normalized_source=[normalize(row) for row in source_rows]
    normalized=_read_jsonl(snap)
    if normalized!=normalized_source:
        raise SnapshotVerificationError("curves.jsonl does not reconstruct from source_rows.jsonl")
    labels=[r.get("label") for r in normalized]
    if len(labels)!=len(set(labels)): raise SnapshotVerificationError("duplicate rational-isomorphism labels")
    keys=[(r["conductor"],r["label"]) for r in normalized]
    if keys!=sorted(keys) or len(keys)!=len(set(keys)):
        raise SnapshotVerificationError("normalized source rows are not strictly ordered")
    invariants=[]
    for r in normalized:
        inv=weierstrass_invariants(r["ainvs"])
        if inv["abs_discriminant"]!=r["abs_minimal_discriminant"]:
            raise SnapshotVerificationError(f"{r['label']}: exact discriminant disagrees with SQL absD")
        if inv["j_invariant"]!=r["j_invariant"]:
            raise SnapshotVerificationError(f"{r['label']}: exact j-invariant disagrees with SQL jinv")
        invariants.append({"label":r["label"],"discriminant":inv["discriminant"],"j_invariant":inv["j_invariant"],"status":"PASS_EXACT"})
    ec=verify_ecdata(snapshot_dir,manifest,normalized)
    return snapshot_bytes,manifest,{"sql_row_export":{"records":len(source_rows),"sha256":sha256(source_bytes),
        "count_query_result":db["count_query_result"],"transaction_isolation":db["transaction_isolation"],
        "read_only":True},"query_sha256":sha256(query_bytes),"weierstrass_invariants_verified":len(invariants),
        "ecdata_cross_check":ec,"weierstrass_invariants":invariants}

def ensure_output_is_distinct(snapshot_dir: Path, output_path: Path) -> None:
    """Reject report paths that alias any preserved SQL or pinned reference input."""

    protected = [
        snapshot_dir / name
        for name in (
            "curves.jsonl",
            "manifest.json",
            "source_rows.jsonl",
            "query.sql",
            "ecdata_comparison.json",
            "ecdata/ecdata_manifest.json",
            "ecdata/README.md",
        )
    ]
    protected.extend(snapshot_dir / "ecdata" / rel for rel in EC_FILES)
    try:
        output_resolved = output_path.resolve(strict=False)
        for source_path in protected:
            source_resolved = source_path.resolve(strict=False)
            if output_resolved == source_resolved:
                raise SnapshotVerificationError(
                    f"report output must not identify protected snapshot input: {source_path}"
                )
            if output_path.exists() and source_path.exists() and output_path.samefile(source_path):
                raise SnapshotVerificationError(
                    f"report output must not alias protected snapshot input: {source_path}"
                )
    except SnapshotVerificationError:
        raise
    except (OSError, RuntimeError) as exc:
        raise SnapshotVerificationError(
            f"cannot safely compare report output with snapshot inputs: {exc}"
        ) from exc


def _write_report(output_path: Path, report: dict[str, Any]) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def execute(snapshot_dir: Path, output_path: Path) -> dict[str, Any]:
    # Run this before reading/verifying inputs or creating the output directory.
    ensure_output_is_distinct(snapshot_dir, output_path)

    required = [
        snapshot_dir / "curves.jsonl",
        snapshot_dir / "manifest.json",
        snapshot_dir / "source_rows.jsonl",
        snapshot_dir / "query.sql",
        snapshot_dir / "ecdata/ecdata_manifest.json",
    ]
    if not all(path.is_file() for path in required):
        report = {
            "protocol_id": "ACSC-EXP-COLLISION-001",
            "experiment_status": "BLOCKED_MISSING_SNAPSHOT",
            "conclusion": "NOT_RUN",
            "reason": (
                "The verified SQL snapshot inputs are incomplete. "
                "The collision experiment was not run."
            ),
            "required_inputs": [str(path) for path in required],
        }
    else:
        try:
            raw, manifest, verification = verify_snapshot(snapshot_dir)
            result = audit_bytes(raw, manifest)
            report = {
                **result,
                "experiment_status": "COMPLETED",
                "verification": verification,
                "scope": "LMFDB rational elliptic curves over Q with conductor 1 through 1000",
                "non_claims": [
                    "A no-collision result applies only to the declared complete finite cohort.",
                    "The mirror may lag production; synchronization state is not measured.",
                    "ecdata is a source-data cross-check, not independent rank certification.",
                    "Unresolved candidate ranks cannot support a no-collision conclusion.",
                    "The audit does not establish global injectivity or physical correspondence.",
                ],
            }
            report["limitations"] = [
                (
                    "The runner verifies snapshot hashes, exact source-row reconstruction, "
                    "the pinned ecdata inputs, and the recomputed Weierstrass discriminant "
                    "and j-invariant against catalog fields. These are reproducibility and "
                    "internal-consistency checks; they do not independently establish "
                    "catalog truth or the global minimality of catalog-supplied models."
                ),
                (
                    "The runner does not independently compute algebraic ranks by descent. "
                    "It accepts analytic rank 0 or 1 with displayed-rank agreement under "
                    "the cited LMFDB reliability conditions; other candidate ranks remain "
                    "unresolved."
                ),
                (
                    "Catalog completeness remains conditional on the cited LMFDB "
                    "completeness statement and mirror fidelity. Production synchronization "
                    "and replication lag are not measured."
                ),
                (
                    "A positive collision establishes exact equality of the declared "
                    "signature coordinates for the witnessed labels in the verified "
                    "observed snapshot; it does not independently prove that the source "
                    "catalog is exhaustive."
                ),
                (
                    "The absence of collisions, if ever reported, is limited to the "
                    "declared complete finite cohort and cannot by itself establish global "
                    "injectivity."
                ),
                (
                    "The pinned ecdata comparison is a shared-source label/model ingestion "
                    "cross-check, not independent catalog or rank validation."
                ),
            ]
        except (
            AuditInputError,
            SnapshotVerificationError,
            FreezeError,
            OSError,
            ValueError,
        ) as exc:
            # Replace any prior successful report with a failure state. Do not
            # carry forward an earlier run's counts, witnesses, or conclusion.
            report = {
                "protocol_id": "ACSC-EXP-COLLISION-001",
                "experiment_status": "INCONCLUSIVE",
                "conclusion": "INCONCLUSIVE",
                "reason": f"Snapshot verification or normalization failed: {exc}",
                "non_claims": [
                    "No collision classification was accepted for this run.",
                    "No counts or witnesses from a prior report are carried forward.",
                    "The failure state is not evidence for or against signature injectivity.",
                ],
            }

    _write_report(output_path, report)
    return report

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--snapshot-dir",type=Path,default=Path("data/ACSC-COLLISION-001"))
    p.add_argument("--output",type=Path,default=Path("reports/ACSC-COLLISION-001/audit_report.json"))
    a=p.parse_args(argv)
    try: report=execute(a.snapshot_dir,a.output)
    except (AuditInputError,SnapshotVerificationError,FreezeError,OSError,ValueError) as e:
        print(f"ACSC SQL pilot verification failed: {e}",file=sys.stderr); return 3
    print(json.dumps({"experiment_status":report["experiment_status"],"conclusion":report["conclusion"],
        "report":str(a.output)},indent=2))
    return 3 if report["experiment_status"] == "INCONCLUSIVE" else 0

if __name__=="__main__": raise SystemExit(main())
