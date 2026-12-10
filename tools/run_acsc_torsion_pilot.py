#!/usr/bin/env python3
"""Run ACSC-TORSION-001 using PARI/GP and an independent exact certificate path."""
from __future__ import annotations
import argparse, hashlib, json, math, platform, re, shutil, subprocess
from fractions import Fraction
from pathlib import Path

PROTOCOL_ID = "ACSC-TORSION-001"
RUNNER_VERSION = "0.1"
MAX_TORSION_ORDER = 16
MAX_ELEMENT_ORDER = 12

class TorsionPilotError(RuntimeError):
    pass

def rational(value):
    if isinstance(value, bool):
        raise TorsionPilotError("boolean is not rational")
    try:
        return Fraction(value)
    except (TypeError, ValueError, ZeroDivisionError) as exc:
        raise TorsionPilotError(f"invalid rational {value!r}") from exc

def qtext(value):
    value = Fraction(value)
    return str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"

def coefficients(values):
    if not isinstance(values, list) or len(values) != 5:
        raise TorsionPilotError("Weierstrass model requires five a-invariants")
    return tuple(rational(x) for x in values)

def invariants(A):
    a1,a2,a3,a4,a6 = map(Fraction,A)
    b2=a1*a1+4*a2
    b4=a1*a3+2*a4
    b6=a3*a3+4*a6
    b8=a1*a1*a6+4*a2*a6-a1*a3*a4+a2*a3*a3-a4*a4
    c4=b2*b2-24*b4
    delta=-(b2*b2*b8+8*b4*b4*b4+27*b6*b6-9*b2*b4*b6)
    if delta == 0:
        raise TorsionPilotError("singular model")
    return {"c4":c4,"delta":delta,"j":c4**3/delta}

def transform(A, spec):
    a1,a2,a3,a4,a6=map(Fraction,A)
    u,r,s,t=(rational(spec[k]) for k in ("u","r","s","t"))
    if u == 0:
        raise TorsionPilotError("change-of-variables parameter u is zero")
    return (
      (a1+2*s)/u,
      (a2-s*a1+3*r-s*s)/u**2,
      (a3+r*a1+2*t)/u**3,
      (a4-s*a3+2*r*a2-(t+r*s)*a1+3*r*r-2*s*t)/u**4,
      (a6+r*a4+r*r*a2+r**3-t*a3-r*t*a1-t*t)/u**6,
    )

def on_curve(A,P):
    if P is None:
        return True
    x,y=map(Fraction,P)
    a1,a2,a3,a4,a6=map(Fraction,A)
    return y*y+a1*x*y+a3*y == x**3+a2*x*x+a4*x+a6

def add(A,P,Q):
    """Exact addition on a general Weierstrass model; None is the identity."""
    if P is None: return Q
    if Q is None: return P
    a1,a2,a3,a4,_=map(Fraction,A)
    x1,y1=map(Fraction,P); x2,y2=map(Fraction,Q)
    if x1 == x2 and y1+y2+a1*x1+a3 == 0:
        return None
    if P == Q:
        den=2*y1+a1*x1+a3
        if den == 0: return None
        slope=(3*x1*x1+2*a2*x1+a4-a1*y1)/den
        intercept=y1-slope*x1
    else:
        den=x2-x1
        if den == 0: return None
        slope=(y2-y1)/den
        intercept=(y1*x2-y2*x1)/den
    x3=slope*slope+a1*slope-a2-x1-x2
    y3=-(slope+a1)*x3-intercept-a3
    R=(x3,y3)
    if not on_curve(A,R):
        raise TorsionPilotError("exact addition returned a point off curve")
    return R

def order_of(A,P,limit=MAX_ELEMENT_ORDER):
    if P is None: return 1
    if not on_curve(A,P):
        raise TorsionPilotError("point is not on the curve")
    Q=None
    for n in range(1,limit+1):
        Q=add(A,Q,P)
        if Q is None: return n
    return None

def subgroup_generated(A,generators):
    G={None}
    for P in generators:
        n=order_of(A,P)
        if n is None: continue
        powers=[None]
        Q=None
        for _ in range(n-1):
            Q=add(A,Q,P)
            powers.append(Q)
        G={add(A,x,y) for x in G for y in powers}
        if len(G)>MAX_TORSION_ORDER:
            raise TorsionPilotError("candidate subgroup exceeds Mazur order bound")
    return G

def validate_structure(S):
    if not S: return
    if len(S)==1 and S[0] in {2,3,4,5,6,7,8,9,10,12}: return
    if len(S)==2 and S[0]==2 and S[1] in {2,4,6,8}: return
    raise TorsionPilotError(f"structure not on Mazur's list: {S}")

def structure_of(A,G):
    n=len(G)
    if n==1: return []
    exponent=max(order_of(A,P) for P in G)
    if exponent is None or exponent<2 or n%exponent:
        raise TorsionPilotError("cannot derive invariant factors")
    d1=n//exponent
    out=[exponent] if d1==1 else [d1,exponent]
    validate_structure(out)
    return out

def sqrt_fraction(x):
    x=Fraction(x)
    if x<0: return None
    a=math.isqrt(x.numerator); b=math.isqrt(x.denominator)
    return Fraction(a,b) if a*a==x.numerator and b*b==x.denominator else None

def bounded_point_search(A,max_num=200,max_den=20):
    """Exact x=a/d^2 search; output only points whose order is at most 12."""
    a1,a2,a3,a4,a6=map(Fraction,A)
    found=set()
    for d in range(1,max_den+1):
        d2=d*d
        for n in range(-max_num,max_num+1):
            if math.gcd(abs(n),d)!=1: continue
            x=Fraction(n,d2)
            b=a1*x+a3
            rhs=x**3+a2*x*x+a4*x+a6
            z=sqrt_fraction(b*b+4*rhs)
            if z is None: continue
            for y in {(-b+z)/2,(-b-z)/2}:
                P=(x,y)
                if on_curve(A,P) and order_of(A,P) not in (None,1):
                    found.add(P)
    return sorted(found,key=lambda P:(P[0],P[1]))

def prime(n):
    if n<2:return False
    if n%2==0:return n==2
    d=3
    while d*d<=n:
        if n%d==0:return False
        d+=2
    return True

def good_at(A,p):
    D=invariants(A)["delta"]
    return all(Fraction(x).denominator%p for x in A) and D.numerator%p!=0 and D.denominator%p!=0

def modq(x,p):
    x=Fraction(x)
    return (x.numerator%p)*pow(x.denominator%p,-1,p)%p

def cardinality_mod_p(A,p):
    a1,a2,a3,a4,a6=(modq(x,p) for x in A)
    total=1
    for x in range(p):
        b=(a1*x+a3)%p
        rhs=(x*x*x+a2*x*x+a4*x+a6)%p
        disc=(b*b+4*rhs)%p
        roots=1 if disc==0 else (2 if pow(disc,(p-1)//2,p)==1 else 0)
        total+=roots
    return total

def reduction_certificate(A,candidate_order,max_primes=32):
    """Gcd of #E(F_p) for good p>16 bounds rational torsion order."""
    g=0; rows=[]; p=17
    while len(rows)<max_primes:
        if prime(p) and good_at(A,p):
            n=cardinality_mod_p(A,p)
            g=math.gcd(g,n)
            rows.append({"p":p,"cardinality":n,"gcd":g})
            if g%candidate_order:
                return {"status":"CONTRADICTED","gcd_upper_bound":g,"reductions":rows}
            if g==candidate_order:
                return {"status":"CERTIFIED","gcd_upper_bound":g,"reductions":rows}
        p+=1
    return {"status":"UNRESOLVED_BOUND","gcd_upper_bound":g,"reductions":rows}

def independent_python(A,max_num=200,max_den=20):
    points=bounded_point_search(A,max_num,max_den)
    group=subgroup_generated(A,points)
    S=structure_of(A,group)
    bound=reduction_certificate(A,len(group))
    return {
      "engine":"STAR exact rational point search + exact group law + finite-field reduction certificate",
      "search":{"x_form":"x=a/d^2, gcd(a,d)=1","max_abs_numerator":max_num,"max_denominator":max_den,"torsion_points_found":len(points)},
      "candidate_order":len(group),"candidate_structure":S,
      "reduction_certificate":bound,
      "status":"CERTIFIED" if bound["status"]=="CERTIFIED" else bound["status"]
    }

def parse_gp_value(text):
    """Parse nested GP vectors with rational integer leaves."""
    tokens=re.findall(r"\s*(\[|\]|,|[+-]?\d+(?:/\d+)?)",text)
    if re.sub(r"\s+","",text)!="".join(tokens):
        raise TorsionPilotError(f"unexpected PARI value: {text!r}")
    i=0
    def one():
        nonlocal i
        if i>=len(tokens): raise TorsionPilotError("truncated PARI vector")
        t=tokens[i]; i+=1
        if t=="[":
            out=[]
            if i<len(tokens) and tokens[i]=="]":
                i+=1
                return out
            while True:
                out.append(one())
                if i>=len(tokens): raise TorsionPilotError("unterminated PARI vector")
                sep=tokens[i]; i+=1
                if sep=="]": return out
                if sep!=",": raise TorsionPilotError("invalid PARI vector separator")
        if t in {"]",","}: raise TorsionPilotError("unexpected PARI token")
        return Fraction(t)
    result=one()
    if i!=len(tokens): raise TorsionPilotError("trailing PARI output")
    return result

def parse_pari(stdout,ids):
    out={}
    for line in stdout.splitlines():
        if not line.startswith("TORSION_BEGIN|"): continue
        parts=line.split("|",4)
        if len(parts)!=5: raise TorsionPilotError(f"bad PARI line: {line!r}")
        mid=parts[1].strip()
        order=int(parts[2].strip())
        rawS=parse_gp_value(parts[3].strip())
        rawP=parse_gp_value(parts[4].strip())
        if not isinstance(rawS,list) or not isinstance(rawP,list) or len(rawS)!=len(rawP):
            raise TorsionPilotError(f"invalid PARI structure/generators for {mid}")
        paired=sorted(zip([int(x) for x in rawS],rawP),key=lambda x:x[0])
        S=[x[0] for x in paired]
        P=[(Fraction(x[1][0]),Fraction(x[1][1])) for x in paired]
        if math.prod(S)!=order and not (not S and order==1):
            raise TorsionPilotError(f"PARI order and structure differ for {mid}")
        validate_structure(S)
        if mid in out: raise TorsionPilotError(f"duplicate PARI model result {mid}")
        out[mid]={"order":order,"structure":S,"generators":P}
    if set(out)!=set(ids):
        raise TorsionPilotError(f"PARI model coverage mismatch; missing={sorted(set(ids)-set(out))[:4]}")
    return out

def run_pari(models,gp="gp"):
    executable=shutil.which(gp)
    if not executable: raise TorsionPilotError(f"PARI/GP executable not found: {gp}")
    commands=["\\w 100000;"]
    for m in models:
        aa=",".join(qtext(x) for x in m["ainvs"])
        commands.append(f'E=ellinit([{aa}]);T=elltors(E);print("TORSION_BEGIN|{m["model_id"]}|",T[1],"|",T[2],"|",T[3]);')
    try:
        proc=subprocess.run([executable,"-q","-f"],input="\n".join(commands)+"\n",capture_output=True,text=True,timeout=600)
    except subprocess.TimeoutExpired as exc:
        raise TorsionPilotError("PARI/GP timed out after 600 seconds") from exc
    if proc.returncode:
        raise TorsionPilotError("PARI/GP failed: "+(proc.stderr or proc.stdout)[-3000:])
    return parse_pari(proc.stdout,[m["model_id"] for m in models])

def model_id(label,tid):
    return re.sub(r"[^A-Za-z0-9_]","_",label)+"__"+tid


def verify_generator_orders(A, structure, generators, model_id="PARI model"):
    """Check that each PARI generator has the order of its paired invariant factor."""
    if len(structure) != len(generators):
        raise TorsionPilotError(
            f"{model_id}: structure/generator count mismatch "
            f"({len(structure)} factors, {len(generators)} generators)"
        )
    actual_orders = []
    for index, (factor, point) in enumerate(zip(structure, generators), start=1):
        if not on_curve(A, point):
            raise TorsionPilotError(f"{model_id}: generator {index} is not on the curve")
        actual_order = order_of(A, point)
        actual_orders.append(actual_order)
        if actual_order != factor:
            raise TorsionPilotError(
                f"{model_id}: generator {index} has order {actual_order}, "
                f"expected paired invariant factor {factor}"
            )
    return actual_orders

def make_models(cohort):
    models=[]; by_label={}
    for curve in cohort["curves"]:
        A=coefficients(curve["ainvs"]); I=invariants(A); ids=[]
        for transform_spec in cohort["transformations"]:
            B=transform(A,transform_spec); J=invariants(B); u=rational(transform_spec["u"])
            if I["j"]!=J["j"] or J["delta"]!=I["delta"]/u**12:
                raise TorsionPilotError(f"{curve['label']}/{transform_spec['id']}: rational model transformation identity failed")
            mid=model_id(curve["label"],transform_spec["id"])
            models.append({"model_id":mid,"label":curve["label"],"transform_id":transform_spec["id"],"ainvs":B,"ainvs_text":[qtext(x) for x in B]})
            ids.append(mid)
        by_label[curve["label"]]=ids
    return models,by_label

def verify_frozen_sources(cohort, repo_root):
    """Prove that the 222 pilot records reconstruct from the pinned source files."""
    provenance = cohort.get("provenance")
    if not isinstance(provenance, dict):
        raise TorsionPilotError("cohort provenance block is missing")
    try:
        snapshot_raw = (repo_root / provenance["snapshot_path"]).read_bytes()
        fiber_raw = (repo_root / provenance["fiber_report_path"]).read_bytes()
        fiber = json.loads(fiber_raw.decode("utf-8"))
    except (KeyError, OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise TorsionPilotError(f"cannot verify frozen source inputs: {exc}") from exc
    snapshot_hash = hashlib.sha256(snapshot_raw).hexdigest()
    fiber_hash = hashlib.sha256(fiber_raw).hexdigest()
    if snapshot_hash != provenance.get("snapshot_sha256"):
        raise TorsionPilotError("frozen snapshot SHA-256 differs from cohort provenance")
    if fiber_hash != provenance.get("fiber_report_sha256"):
        raise TorsionPilotError("fiber report SHA-256 differs from cohort provenance")
    if fiber.get("source_snapshot_sha256") != snapshot_hash:
        raise TorsionPilotError("fiber report does not identify the frozen source snapshot")
    try:
        source_rows = [json.loads(line) for line in snapshot_raw.decode("utf-8").splitlines() if line.strip()]
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise TorsionPilotError(f"cannot parse frozen snapshot rows: {exc}") from exc
    if len(source_rows) != provenance.get("source_record_count"):
        raise TorsionPilotError("snapshot row count differs from cohort provenance")
    source_by_label = {row.get("label"): row for row in source_rows}
    if len(source_by_label) != len(source_rows):
        raise TorsionPilotError("frozen snapshot contains duplicate labels")
    curves = cohort.get("curves")
    if not isinstance(curves, list) or len(curves) != provenance.get("unique_curve_count"):
        raise TorsionPilotError("cohort curve count differs from frozen provenance")
    cohort_labels = set()
    for curve in curves:
        label = curve.get("label")
        if not isinstance(label, str) or label in cohort_labels:
            raise TorsionPilotError("cohort contains an invalid or duplicate curve label")
        cohort_labels.add(label)
        row = source_by_label.get(label)
        if row is None:
            raise TorsionPilotError(f"cohort label is absent from frozen snapshot: {label}")
        expected_core = {
            "conductor": row["conductor"],
            "abs_minimal_discriminant": row["abs_minimal_discriminant"],
            "j_invariant": row["j_invariant"],
            "rank": row["rank"],
        }
        if curve.get("isogeny_class") != row["isogeny_class"] or curve.get("ainvs") != row["ainvs"]:
            raise TorsionPilotError(f"{label}: source model differs from frozen snapshot")
        if curve.get("core_signature") != expected_core:
            raise TorsionPilotError(f"{label}: core signature differs from frozen snapshot")
    collision_pairs = fiber.get("collision_pairs")
    if not isinstance(collision_pairs, list) or len(collision_pairs) != provenance.get("collision_pair_count"):
        raise TorsionPilotError("fiber report collision-pair count differs from cohort provenance")
    expected_pairs = []
    expected_labels = set()
    for index, pair in enumerate(collision_pairs, 1):
        left, right = pair["left_label"], pair["right_label"]
        expected_labels.update((left, right))
        expected_pairs.append({
            "pair_id": f"ACSC-COLLISION-{index:03d}",
            "left_label": left,
            "right_label": right,
            "core_signature": pair["signature"],
            "isogeny_relation": pair["isogeny_relation"],
        })
    if cohort.get("pairs") != expected_pairs:
        raise TorsionPilotError("cohort collision pairs do not reconstruct from fiber report")
    if cohort_labels != expected_labels:
        raise TorsionPilotError("cohort labels do not match fiber report collision labels")
    return {
        "snapshot_sha256_verified": True,
        "fiber_report_sha256_verified": True,
        "snapshot_records_verified": len(source_rows),
        "collision_pairs_verified": len(expected_pairs),
        "unique_curve_records_verified": len(curves),
    }

def run(cohort_path,output_path,gp="gp",search_num=200,search_den=20):
    try:
        cohort_raw=cohort_path.read_bytes()
        cohort=json.loads(cohort_raw.decode("utf-8"))
    except (OSError,UnicodeDecodeError,json.JSONDecodeError) as exc:
        raise TorsionPilotError(f"cannot read cohort: {exc}") from exc
    if cohort.get("protocol_id")!=PROTOCOL_ID: raise TorsionPilotError("cohort protocol mismatch")
    source_verification=verify_frozen_sources(cohort,Path.cwd())
    cohort_sha256=hashlib.sha256(cohort_raw).hexdigest()
    pairs,curves=cohort.get("pairs"),cohort.get("curves")
    if not isinstance(pairs,list) or len(pairs)!=111: raise TorsionPilotError("cohort must have 111 collision pairs")
    if not isinstance(curves,list) or len(curves)!=222: raise TorsionPilotError("cohort must have 222 curves")
    labels=[c["label"] for c in curves]
    pair_labels={p[k] for p in pairs for k in ("left_label","right_label")}
    if len(set(labels))!=222 or set(labels)!=pair_labels: raise TorsionPilotError("cohort labels do not match fixed collision pairs")

    models,by_label=make_models(cohort)
    pari=run_pari(models,gp)
    model_by_id={m["model_id"]:m for m in models}
    curve_results={}

    for curve in curves:
        label=curve["label"]; reps=[]
        for mid in by_label[label]:
            m=model_by_id[mid]; r=pari[mid]
            actual_generator_orders=verify_generator_orders(
                m["ainvs"],r["structure"],r["generators"],model_id=mid
            )
            G=subgroup_generated(m["ainvs"],r["generators"])
            if len(G)!=r["order"]: raise TorsionPilotError(f"{mid}: PARI generators do not generate reported order")
            reps.append({
                "representative_id":m["transform_id"],"model_id":mid,"ainvs":m["ainvs_text"],
                "pari_order":r["order"],"pari_structure":r["structure"],
                "pari_generators":[[qtext(x),qtext(y)] for x,y in r["generators"]],
                "generator_certificate":{"claimed_orders_match_structure":True,"generator_orders":actual_generator_orders,"generated_subgroup_order":len(G),"matches_pari_order":True}
            })
        base=next(x for x in reps if x["representative_id"]=="identity")
        inv_status="PASS" if all(x["pari_structure"]==base["pari_structure"] for x in reps) else "MISMATCH"
        py=independent_python(coefficients(curve["ainvs"]),search_num,search_den)
        cross=("AGREED" if py["candidate_structure"]==base["pari_structure"] else "DISAGREEMENT") if py["status"]=="CERTIFIED" else "UNRESOLVED"
        curve_results[label]={
            "label":label,"isogeny_class":curve["isogeny_class"],"core_signature":curve["core_signature"],
            "representative_invariance_status":inv_status,"representative_structures":[x["pari_structure"] for x in reps],
            "pari_base_structure":base["pari_structure"],"pari_base_order":base["pari_order"],
            "independent_python":py,"cross_method_status":cross,"representatives":reps
        }

    pair_results=[]
    for pair in pairs:
        L=curve_results[pair["left_label"]]; R=curve_results[pair["right_label"]]
        eligible=(L["representative_invariance_status"]=="PASS" and R["representative_invariance_status"]=="PASS" and L["cross_method_status"]=="AGREED" and R["cross_method_status"]=="AGREED")
        status="UNRESOLVED" if not eligible else ("SEPARATED" if L["pari_base_structure"]!=R["pari_base_structure"] else "NOT_SEPARATED")
        pair_results.append({
            "pair_id":pair["pair_id"],"left_label":pair["left_label"],"right_label":pair["right_label"],
            "left_torsion_structure":L["pari_base_structure"],"right_torsion_structure":R["pari_base_structure"],
            "status":status,"isogeny_relation":pair["isogeny_relation"]
        })

    counts={s:sum(x["status"]==s for x in pair_results) for s in ("SEPARATED","NOT_SEPARATED","UNRESOLVED")}
    denom=counts["SEPARATED"]+counts["NOT_SEPARATED"]
    summary={
        "collision_pairs_tested":len(pair_results),"unique_curves_tested":len(curve_results),
        "representative_models_computed":len(models),
        "representative_invariance_passed":sum(x["representative_invariance_status"]=="PASS" for x in curve_results.values()),
        "independent_python_certified":sum(x["independent_python"]["status"]=="CERTIFIED" for x in curve_results.values()),
        "cross_method_agreements":sum(x["cross_method_status"]=="AGREED" for x in curve_results.values()),
        "cross_method_disagreements":sum(x["cross_method_status"]=="DISAGREEMENT" for x in curve_results.values()),
        "pair_status_counts":counts,
        "torsion_separated_fraction_of_certified_pairs":counts["SEPARATED"]/denom if denom else None
    }
    report={
        "protocol_id":PROTOCOL_ID,"runner_version":RUNNER_VERSION,"scope":cohort["scope"],"provenance":{**cohort["provenance"],"cohort_sha256":cohort_sha256},"source_verification":source_verification,
        "computation":{
            "primary":"PARI/GP elltors(E), called directly from gp",
            "independent_method":"Exact bounded rational-point search, independent general-Weierstrass group law, subgroup reconstruction and good-reduction upper-bound certificate; no PARI/Sage/database call.",
            "independence_note":"The Python path independently discovers torsion points in its declared height box and certifies completeness only when the reduction gcd equals its discovered subgroup order. It is fail-closed outside that box. Sage's QQ torsion_subgroup delegates to PARI elltors, so Sage and PARI are not presented as independent engines.",
            "python_version":platform.python_version(),"gp_executable":gp,
            "point_search":{"x_form":"x=a/d^2, gcd(a,d)=1","max_abs_numerator":search_num,"max_denominator":search_den},
            "reduction_bound":"For good primes p>16, Mazur gives |E(Q)_tors|<=16, hence p does not divide the torsion order and reduction is injective. The gcd of #E(F_p) values is an upper bound; equality with the independently generated subgroup order certifies completeness."
        },
        "mathematical_invariance_lemma":"A Q-isomorphism is an isomorphism of algebraic groups preserving the identity. It induces a group isomorphism on Q-rational points, hence on their torsion subgroups. The abstract finite abelian group and invariant-factor sequence are constant on each Q-isomorphism class; generator coordinates are not invariant.",
        "summary":summary,"curves":list(curve_results.values()),"collision_pair_results":pair_results,
        "non_claims":[
            "The pilot does not add torsion to the ACSC v0.1 signature.",
            "A bounded Python search that fails to meet its reduction bound is unresolved, not a torsion-free result.",
            "The result concerns only the 222 fixed curves in the 111 observed collision pairs.",
            "Separation in this finite cohort would not prove global injectivity.",
            "No arithmetic-to-physical or cosmological correspondence is tested."
        ]
    }
    output_path.parent.mkdir(parents=True,exist_ok=True)
    output_path.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    return report

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cohort",type=Path,default=Path("data/ACSC-TORSION-001/representative_cohort.json"))
    p.add_argument("--output",type=Path,default=Path("reports/ACSC-TORSION-001/torsion_pilot_report.json"))
    p.add_argument("--gp-command",default="gp")
    p.add_argument("--search-numerator",type=int,default=200)
    p.add_argument("--search-denominator",type=int,default=20)
    a=p.parse_args(argv)
    try:
        result=run(a.cohort,a.output,a.gp_command,a.search_numerator,a.search_denominator)
    except (TorsionPilotError,OSError,ValueError,subprocess.SubprocessError) as exc:
        p.error(str(exc))
    print(json.dumps({"summary":result["summary"],"output":str(a.output)},indent=2))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
