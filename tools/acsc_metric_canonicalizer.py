#!/usr/bin/env python3
"""Canonicalize frozen rational elliptic curves and audit a source metric."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
from typing import Any
from sage.all import EllipticCurve, QQ, RealField
from sage.env import SAGE_VERSION
from tools.validate_acsc_newform_reference import git_blob_sha256

def transform_ainvs(ainvs: list[Any], spec: dict[str, str]) -> tuple[Any, ...]:
    a1,a2,a3,a4,a6=(QQ(v) for v in ainvs)
    u,r,s,t=(QQ(spec[k]) for k in ("u","r","s","t"))
    if u==0: raise ValueError("Weierstrass transformation has u=0")
    return ((a1+2*s)/u,(a2-s*a1+3*r-s*s)/(u**2),(a3+r*a1+2*t)/(u**3),
            (a4-s*a3+2*r*a2-(t+r*s)*a1+3*r*r-2*s*t)/(u**4),
            (a6+r*a4+r*r*a2+r**3-t*a3-r*t*a1-t*t)/(u**6))

def canonical_minimal_coefficients(ainvs: list[Any]) -> tuple[int,int,int,int,int]:
    """Return Sage's reduced minimal integral Weierstrass tuple over QQ."""
    curve=EllipticCurve(QQ,[QQ(v) for v in ainvs])
    minimal=curve.minimal_model()
    if not minimal.is_minimal(): raise ValueError("Sage minimal_model() did not return a minimal model")
    result=[]
    for value in minimal.a_invariants():
        rational=QQ(value)
        if rational.denominator()!=1: raise ValueError("reduced minimal model is not integral")
        result.append(int(rational))
    if len(result)!=5: raise ValueError("Sage returned an unexpected coefficient count")
    return tuple(result)

def signed_log(value: int, real_field):
    if value==0: return real_field(0)
    return real_field(1 if value>0 else -1)*real_field(1+abs(value)).log()

def metric_distance(left: tuple[int,...],right: tuple[int,...],real_field):
    if len(left)!=5 or len(right)!=5: raise ValueError("metric points must each have five coefficients")
    coords=[signed_log(x,real_field)-signed_log(y,real_field) for x,y in zip(left,right)]
    return real_field(sum(v*v for v in coords)).sqrt()

def build_report(cohort:dict[str,Any],target_scope:dict[str,Any],cohort_git_sha:str,scope_git_sha:str,implementation_sha:str)->dict[str,Any]:
    curves=cohort.get("curves",[])
    expected=int(target_scope.get("expected_counts",{}).get("rational_isomorphism_classes",222))
    transformations=target_scope.get("representative_transformations",[])
    if len(curves)!=expected or len({str(c["label"]) for c in curves})!=expected:
        raise ValueError(f"frozen cohort must contain exactly {expected} unique curve labels")
    if len(transformations)!=3: raise ValueError("target scope must define exactly three frozen representative transformations")
    canonical_rows=[]; total=0
    for curve in curves:
        label=str(curve["label"]); results=[]
        for spec in transformations:
            results.append(canonical_minimal_coefficients(list(transform_ainvs(curve["ainvs"],spec))))
            total+=1
        if len(set(results))!=1: raise ValueError(f"{label}: the three frozen representatives canonicalize differently")
        canonical=results[0]
        # These invariant checks validate the result but are not metric coordinates.
        canonical_curve=EllipticCurve(QQ,list(canonical))
        if abs(int(canonical_curve.discriminant()))!=int(QQ(curve["core_signature"]["abs_minimal_discriminant"])):
            raise ValueError(f"{label}: canonical discriminant differs from frozen invariant")
        if int(canonical_curve.conductor())!=int(curve["core_signature"]["conductor"]):
            raise ValueError(f"{label}: canonical conductor differs from frozen invariant")
        canonical_rows.append({"curve_label":label,"isogeny_class":str(curve["isogeny_class"]),"canonical_ainvs":list(canonical)})
    tuples=[tuple(row["canonical_ainvs"]) for row in canonical_rows]
    unique_count=len(set(tuples))
    if unique_count!=expected: raise ValueError(f"expected {expected} unique canonical tuples, found {unique_count}")
    R=RealField(128); dmin=None; dmax=R(0); dsum=R(0); pairs=0
    for i in range(len(tuples)):
        for j in range(i):
            distance=metric_distance(tuples[i],tuples[j],R)
            if distance<=0: raise ValueError("distinct canonical tuples have zero source-metric distance")
            dmin=distance if dmin is None else min(dmin,distance)
            dmax=max(dmax,distance); dsum+=distance; pairs+=1
    serial=json.dumps(canonical_rows,sort_keys=True,separators=(",",":")).encode("utf-8")
    return {
      "schema_version":"0.2","protocol_id":"ACSC-METRIC-REDUCED-MINIMAL-001","status":"PASS_CANONICALIZATION_COHORT",
      "scope":{"rational_isomorphism_classes":expected,"representative_transformations_per_class":len(transformations),"representative_models_checked":total,"unique_canonical_coefficient_tuples":unique_count,"distinct_class_pairs_with_positive_distance":pairs},
      "transformation_ids":[str(x["id"]) for x in transformations],
      "metric":{"name":"reduced-minimal-model signed-log coefficient metric","formula":"d(E,F)=||eta(a_min(E))-eta(a_min(F))||_2","eta":"eta(n)=sgn(n)*log(1+|n|), eta(0)=0","precision_bits":128,"pairwise_distance_minimum":str(dmin),"pairwise_distance_maximum":str(dmax),"pairwise_distance_mean":str(dsum/pairs) if pairs else "0"},
      "provenance":{"cohort_git_blob_sha256":cohort_git_sha,"target_scope_git_blob_sha256":scope_git_sha,"implementation_sha256":implementation_sha,"canonical_tuple_serialization_sha256":hashlib.sha256(serial).hexdigest(),"sage_version":str(SAGE_VERSION)},
      "rows":canonical_rows,
      "non_claims":["This is a separate reduced-minimal-model metric proposal; it is not the minimum-L-infinity-height metric d_W from v0.1.","The metric depends on the selected minimal-model normal form, signed-log transform, and Euclidean norm; it is not a uniquely natural intrinsic metric on elliptic-curve moduli.","Cohort agreement does not establish a physical or cosmological correspondence.","No ACSC signature change or injectivity theorem follows."]}

def main()->int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cohort",type=Path,default=Path("data/ACSC-TORSION-001/representative_cohort.json"))
    parser.add_argument("--target-scope",type=Path,default=Path("data/ACSC-TAMAGAWA-001/target_scope.json"))
    parser.add_argument("--manifest",type=Path,default=Path("data/ACSC-TAMAGAWA-001/newform_source_manifest.template.json"))
    parser.add_argument("--output",type=Path,default=Path("metric-canonicalization-report.json"))
    args=parser.parse_args()
    cohort_raw=args.cohort.read_bytes(); scope_raw=args.target_scope.read_bytes()
    manifest=json.loads(args.manifest.read_text(encoding="utf-8"))
    cohort_sha=git_blob_sha256(cohort_raw); scope_sha=git_blob_sha256(scope_raw)
    if cohort_sha!=manifest["target"]["cohort_git_blob_sha256"]: raise SystemExit("cohort Git-blob SHA-256 does not match manifest")
    if scope_sha!=manifest["target"]["target_scope_git_blob_sha256"]: raise SystemExit("target-scope Git-blob SHA-256 does not match manifest")
    cohort=json.loads(cohort_raw.decode("utf-8")); scope=json.loads(scope_raw.decode("utf-8"))
    impl_sha=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    report=build_report(cohort,scope,cohort_sha,scope_sha,impl_sha)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    print(json.dumps({"status":report["status"],"scope":report["scope"],"provenance":report["provenance"]},sort_keys=True))
    return 0
if __name__=="__main__": raise SystemExit(main())
