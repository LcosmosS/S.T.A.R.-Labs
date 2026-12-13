#!/usr/bin/env python3
"""Reproduce conductor-bounded counts for the frozen ACSC collision cohort."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
from typing import Any

DEFAULT_THRESHOLDS=(128,192,256,384,512,640,768,960,1024)

def git_blob_sha256(raw:bytes)->str:
    return hashlib.sha256(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest()

def build_report(cohort:dict[str,Any],cohort_git_sha:str,thresholds=DEFAULT_THRESHOLDS,expected_count:int=222)->dict[str,Any]:
    curves=cohort.get("curves",[])
    labels=[str(c["label"]) for c in curves]
    if len(curves)!=expected_count or len(set(labels))!=expected_count:
        raise ValueError(f"cohort must contain exactly {expected_count} unique curve labels")
    rows=[(int(c["core_signature"]["conductor"]),str(c["isogeny_class"])) for c in curves]
    threshold_rows=[]
    for bound in thresholds:
        selected=[r for r in rows if r[0]<=int(bound)]
        threshold_rows.append({"conductor_le":int(bound),"rational_isomorphism_classes":len(selected),"isogeny_classes":len({r[1] for r in selected}),"distinct_conductors":len({r[0] for r in selected})})
    counts={}
    for n,_ in rows: counts[n]=counts.get(n,0)+1
    distribution=[{"conductor":n,"rational_isomorphism_classes":counts[n]} for n in sorted(counts)]
    return {
      "schema_version":"0.1","protocol_id":"ACSC-IMAGE-TOPOLOGY-BOUNDED-CONDUCTOR-001","status":"FROZEN_COHORT_SUBFAMILY_COUNTS",
      "source":{"path":"data/ACSC-TORSION-001/representative_cohort.json","git_blob_sha256":cohort_git_sha,"scope":"222 distinct rational-isomorphism classes in the frozen 111-collision-pair cohort; not a complete enumeration by conductor"},
      "overall":{"rational_isomorphism_classes":len(rows),"isogeny_classes":len({r[1] for r in rows}),"distinct_conductors":len(distribution),"min_conductor":distribution[0]["conductor"],"max_conductor":distribution[-1]["conductor"]},
      "thresholds":threshold_rows,"conductor_distribution":distribution,
      "non_claims":["Counts describe only the frozen pilot cohort; they are not global elliptic-curve counts up to the stated conductors.","Global finiteness of the full bounded-conductor subfamily follows separately from Shafarevich finiteness.","No ACSC signature update or physical correspondence is authorized."]}

def main()->int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cohort",type=Path,default=Path("data/ACSC-TORSION-001/representative_cohort.json"))
    parser.add_argument("--manifest",type=Path,default=Path("data/ACSC-TAMAGAWA-001/newform_source_manifest.template.json"))
    parser.add_argument("--output",type=Path,default=Path("bounded-conductor-cohort-audit.json"))
    args=parser.parse_args()
    raw=args.cohort.read_bytes()
    manifest=json.loads(args.manifest.read_text(encoding="utf-8"))
    digest=git_blob_sha256(raw); expected=manifest["target"]["cohort_git_blob_sha256"]
    if digest!=expected: raise SystemExit(f"cohort Git-blob SHA-256 mismatch: expected {expected}, got {digest}")
    report=build_report(json.loads(raw.decode("utf-8")),digest)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    print(json.dumps({"status":report["status"],"overall":report["overall"]},sort_keys=True))
    return 0
if __name__=="__main__": raise SystemExit(main())
