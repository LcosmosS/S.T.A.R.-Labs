#!/usr/bin/env python3
"""Exact Swan-only Route D pilot; full conductor rows remain UNRESOLVED."""
from __future__ import annotations
import argparse, hashlib, itertools, json, os, sys
from fractions import Fraction
from pathlib import Path

PROTOCOL_ID = "ACSC-ROUTE-D-SWAN-PILOT-001"
ELL_BY_P = {2: 3, 3: 2}


class RouteDError(RuntimeError):
    pass


def is_prime_integer(n):
    n = int(n)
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


def validate_auxiliary_prime(p, ell):
    if not is_prime_integer(p) or not is_prime_integer(ell) or p == ell:
        raise ValueError("p and ell must be distinct rational primes")


def _rank_mod_prime(rows, ell):
    a = [[int(x) % ell for x in row] for row in rows]
    if not a:
        return 0
    width = len(a[0])
    if any(len(row) != width for row in a):
        raise ValueError("ragged matrix")
    rank = 0
    for col in range(width):
        pivot = next((r for r in range(rank, len(a)) if a[r][col]), None)
        if pivot is None:
            continue
        a[rank], a[pivot] = a[pivot], a[rank]
        inv = pow(a[rank][col], -1, ell)
        a[rank] = [(x * inv) % ell for x in a[rank]]
        for r in range(len(a)):
            if r != rank and a[r][col]:
                factor = a[r][col]
                a[r] = [(a[r][c] - factor * a[rank][c]) % ell for c in range(width)]
        rank += 1
        if rank == len(a):
            break
    return rank


def fixed_dimension_mod_prime(action_matrices, ell):
    if not is_prime_integer(ell):
        raise ValueError("ell must be prime")
    rows = []
    for m in action_matrices:
        if len(m) != 2 or any(len(r) != 2 for r in m):
            raise ValueError("each action matrix must be 2x2")
        rows.extend([
            [(int(m[0][0]) - 1) % ell, int(m[0][1]) % ell],
            [int(m[1][0]) % ell, (int(m[1][1]) - 1) % ell],
        ])
    return 2 - _rank_mod_prime(rows, ell)


def _is_p_power(n, p):
    n = int(n)
    if n < 1:
        return False
    while n % p == 0:
        n //= p
    return n == 1


def swan_sum_from_lower_groups(inertia_order, groups, p):
    inertia_order = int(inertia_order)
    if inertia_order < 1 or not is_prime_integer(p):
        raise ValueError("inertia order must be positive and p must be prime")
    total, previous = Fraction(0), inertia_order
    for item in groups:
        order, codim = int(item["order"]), int(item["codimension"])
        if order <= 1 or order > previous or not _is_p_power(order, p):
            raise ValueError("lower wild groups must be nested nontrivial p-groups")
        if codim not in (0, 1, 2):
            raise ValueError("codimension must be 0, 1, or 2")
        total += Fraction(order, inertia_order) * codim
        previous = order
    return total


def _coords_in_basis(point, basis, ell):
    for a, b in itertools.product(range(ell), repeat=2):
        if point == a * basis[0] + b * basis[1]:
            return [int(a), int(b)]
    raise RouteDError("Galois image is outside enumerated E[ell] basis")


def _uniformizer(K, P, O):
    for candidate in P.gens_reduced():
        candidate = K(candidate)
        try:
            if int(candidate.valuation(P)) == 1:
                return candidate
        except Exception:
            pass
    basis = list(O.basis())
    for width in range(1, min(5, len(basis)) + 1):
        for coeffs in itertools.product((-1, 0, 1), repeat=width):
            if not any(coeffs):
                continue
            candidate = sum((O(basis[j]) * coeffs[j] for j in range(width)), O(0))
            try:
                if int(K(candidate).valuation(P)) == 1:
                    return K(candidate)
            except Exception:
                pass
    raise RouteDError("no exact uniformizer of prime-ideal valuation one was found")


def _compute_swan(curve, p, ell):
    from sage.all import EllipticCurve, GF, QQ, matrix
    from sage.env import SAGE_VERSION
    validate_auxiliary_prime(p, ell)
    E = EllipticCurve(QQ, [QQ(str(a)) for a in curve["ainvs"]])
    K = E.division_field(ell, names="z", simplify_all=True)
    if not K.is_galois():
        raise RouteDError("full E[ell] division field did not certify as Galois")
    G = K.galois_group()
    places = list(K.primes_above(p))
    if not places:
        raise RouteDError("no prime above p in the division field")
    places.sort(key=repr)
    P = places[0]

    E_K = E.change_ring(K)
    basis = tuple(E_K.torsion_basis(ell))
    if len(basis) != 2:
        raise RouteDError("Sage did not return a two-point E[ell] basis")
    P1, P2 = basis
    if not (ell * P1).is_zero() or not (ell * P2).is_zero() or P1 == P2 or P1 == -P2:
        raise RouteDError("returned points are not a full E[ell] basis")
    all_points = [a * P1 + b * P2 for a, b in itertools.product(range(ell), repeat=2)]
    if any(all_points[i] == all_points[j] for i in range(len(all_points)) for j in range(i)):
        raise RouteDError("E[ell] basis enumeration is not injective")

    F = GF(ell)
    actions = {}
    for g in G:
        key = repr(g)
        if key in actions:
            raise RouteDError("non-unique Galois-element representation")
        sigma = g.as_hom()
        q1 = E_K([sigma(P1[0]), sigma(P1[1])])
        q2 = E_K([sigma(P2[0]), sigma(P2[1])])
        c1, c2 = _coords_in_basis(q1, basis, ell), _coords_in_basis(q2, basis, ell)
        M = matrix(F, [[c1[0], c2[0]], [c1[1], c2[1]]])
        actions[key] = [[int(M[0, 0]), int(M[0, 1])], [int(M[1, 0]), int(M[1, 1])]]
    if len(actions) != int(G.order()):
        raise RouteDError("representation action does not cover the full Galois group")

    G0 = G.ramification_group(P, 0)
    D = G.decomposition_group(P)
    I = G.inertia_group(P)
    inertia_order = int(G0.order())
    if {repr(g) for g in I} != {repr(g) for g in G0}:
        raise RouteDError("G_0 differs from Sage's inertia_group(P)")
    if inertia_order < 1:
        raise RouteDError("invalid inertia order")
    lower, prev, terminal = [], inertia_order, None
    for i in range(1, 2049):
        Gi = G.ramification_group(P, i)
        order = int(Gi.order())
        if order == 1:
            terminal = i
            break
        if order > prev or not _is_p_power(order, p):
            raise RouteDError(f"G_{i} is not a nested p-group")
        matrices, element_actions = [], []
        for g in Gi:
            key = repr(g)
            if key not in actions:
                raise RouteDError(f"no matrix recorded for G_{i} element {key}")
            M = actions[key]
            matrices.append(M)
            element_actions.append({"element": key, "matrix_mod_ell": M})
        fixed = fixed_dimension_mod_prime(matrices, ell)
        lower.append({
            "lower_index_i": i, "order": order,
            "invariant_dimension_over_F_ell": fixed,
            "codimension": 2 - fixed,
            "elements_and_actions": element_actions,
        })
        prev = order
    if terminal is None:
        raise RouteDError("ramification filtration did not become trivial by lower index 2048")
    swan = swan_sum_from_lower_groups(
        inertia_order,
        [{"order": x["order"], "codimension": x["codimension"]} for x in lower],
        p,
    )
    if swan.denominator != 1:
        raise RouteDError(f"non-integral Swan exponent returned: {swan}")
    contributions = [{
        "lower_index_i": x["lower_index_i"], "order_G_i": x["order"],
        "order_G_0": inertia_order, "codimension": x["codimension"],
        "exact_contribution": str(Fraction(x["order"], inertia_order) * x["codimension"]),
    } for x in lower]

    O = K.maximal_order()
    k = K.residue_field(P)
    reduction = k.coerce_map_from(O)
    prime_embedding = k.coerce_map_from(GF(p))
    if reduction is None or prime_embedding is None:
        raise RouteDError("exact residue or prime-subfield map unavailable")
    pi = _uniformizer(K, P, O)
    if int(pi.valuation(P)) != 1:
        raise RouteDError("uniformizer valuation did not equal one")
    try:
        modulus = str(k.modulus())
    except Exception:
        modulus = "not exposed separately; exact residue field and maps are recorded"
    breaks = sorted(int(x) for x in G.ramification_breaks(P))

    return {
        "schema_version": "0.1", "protocol_id": PROTOCOL_ID,
        "curve_label": curve["label"], "isogeny_class": curve["isogeny_class"],
        "rational_prime_p": p, "auxiliary_prime_ell": ell,
        "status": "SWAN_TERM_CERTIFIED_TAME_UNRESOLVED",
        "full_route_d_row_status": "UNRESOLVED",
        "curve_input": {"ainvs_QQ": [str(a) for a in E.ainvs()],
                        "source": "frozen representative_cohort.json identity model"},
        "local_field": {
            "base_field": f"Q_{p}", "global_galois_extension": f"Q(E[{ell}])",
            "local_extension": "completion at the selected prime P above p",
            "defining_polynomial_over_Q": str(K.defining_polynomial()),
            "defining_polynomial_coefficients_low_to_high": [str(a) for a in K.defining_polynomial().list()],
            "coefficient_field": "Q", "chosen_root": str(K.gen()),
            "embedding_choice": "place/local embedding represented by the exact selected prime ideal P",
            "selected_prime_ideal": repr(P),
            "selected_prime_generators": [str(a) for a in P.gens_reduced()],
            "ring_of_integers": str(O), "uniformizer": str(pi),
            "ramification_index_e": int(P.ramification_index()),
            "residue_degree_f": int(P.residue_class_degree()),
            "valuation_normalization": {
                "v_K(p)": "1", "v_L(uniformizer)": "1",
                "restriction": f"v_L|Q_{p} = e*v_p, e={int(P.ramification_index())}",
            },
        },
        "residue_conventions": {
            "residue_field": str(k), "order": int(k.order()),
            "characteristic": int(k.characteristic()), "degree": int(k.degree()),
            "modulus": modulus, "prime_subfield": str(GF(p)),
            "prime_subfield_embedding": str(prime_embedding),
            "ring_of_integers_reduction_map": str(reduction),
            "frobenius": {
                "arithmetic": "x -> x^p on residue field",
                "geometric": "inverse of arithmetic Frobenius",
                "decomposition_group": "G.decomposition_group(P)",
                "inertia_group": "G.inertia_group(P)=G_0",
                "wild_inertia": "G_1 in lower numbering",
            },
        },
        "representation": {
            "object": f"E[{ell}] = T_{ell}(E)/ell*T_{ell}(E)",
            "coefficient_field": f"F_{ell}", "dimension": 2,
            "basis_points": [str(P1), str(P2)],
            "global_galois_group_order": int(G.order()),
            "decomposition_group_order": int(D.order()),
            "decomposition_group_elements": [repr(g) for g in D],
            "inertia_group_order": inertia_order,
            "inertia_group_elements": [repr(g) for g in I],
            "action_construction": "Apply each exact number-field Galois homomorphism to basis-point coordinates; solve uniquely in the enumerated E[ell] basis.",
            "wild_capture_argument": "The kernel of GL_2(Z_ell)->GL_2(F_ell) is pro-ell; the wild inertia image is pro-p; p!=ell makes their intersection trivial.",
            "invariant_transfer_argument": "Each G_i (i>=1) is a finite p-group and ell is invertible on its order; the averaging idempotent has equal invariant rank before and after reduction.",
        },
        "ramification_filtration": {
            "numbering": "lower", "break_indices": breaks,
            "terminal_trivial_group_index": terminal, "order_G0": inertia_order,
            "groups_i_ge_1": lower,
            "herbrand_conversion": "Not used; the exact Swan sum is evaluated directly in lower numbering.",
        },
        "swan_calculation": {
            "formula": "sum_{i>=1} (|G_i|/|G_0|) * codim(V^{G_i})",
            "exact_contributions": contributions,
            "swan_exponent_exact": str(swan), "swan_exponent_integer": int(swan),
        },
        "tame_and_full_conductor": {
            "epsilon_p_local": None, "epsilon_status": "NOT_CERTIFIED_BY_THIS_PILOT",
            "f_p_ram": None, "full_artin_conductor_status": "UNRESOLVED",
            "reason": "This auxiliary mod-ell quotient does not certify the full tame inertia invariant dimension.",
        },
        "software": {
            "system": "SageMath", "version": str(SAGE_VERSION),
            "expected_version": "10.10", "code_path": "tools/run_acsc_route_d_swan.py",
            "implementation_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        },
        "non_claims": [
            "Not a full VERIFIED_RAMIFICATION conductor-tuple certificate.",
            "No tame epsilon_p or total f_p is inferred from Route C.",
            "No empirical finite-level stabilization is used.",
            "No ACSC signature or physical correspondence claim is authorized.",
        ],
    }


def _write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def run(args):
    target = json.loads(Path(args.target_scope).read_text(encoding="utf-8"))
    cohort_path = Path(args.cohort)
    cohort = json.loads(cohort_path.read_text(encoding="utf-8"))
    pilot = json.loads(Path(args.pilot_scope).read_text(encoding="utf-8"))
    cohort_hash = hashlib.sha256(cohort_path.read_bytes()).hexdigest()
    if cohort_hash != target.get("source", {}).get("cohort_sha256"):
        raise RouteDError("frozen cohort SHA-256 mismatch")
    curves = cohort.get("curves", [])
    labels = [c.get("label") for c in curves]
    expected = int(target.get("expected_counts", {}).get("rational_isomorphism_classes", -1))
    if len(curves) != expected or len(set(labels)) != expected:
        raise RouteDError("frozen cohort count/uniqueness check failed")
    if sorted(labels) != sorted(target.get("curve_labels", [])):
        raise RouteDError("cohort labels differ from target-scope lock")
    selected = set(pilot.get("curve_labels", []))
    if not selected or not selected.issubset(set(labels)):
        raise RouteDError("pilot subset is empty or outside the frozen cohort")
    if {int(k): int(v) for k, v in pilot.get("auxiliary_prime_by_p", {}).items()} != ELL_BY_P:
        raise RouteDError("auxiliary prime assignment changed from the predeclared protocol")

    by_label = {c["label"]: c for c in curves}
    cert_dir = Path(args.certificate_dir)
    cert_dir.mkdir(parents=True, exist_ok=True)
    rows, attempts, success, failures = [], 0, 0, 0
    for label in sorted(labels):
        for p in (2, 3):
            attempted = label in selected
            row = {
                "curve_label": label, "isogeny_class": by_label[label]["isogeny_class"],
                "p": p, "route": "D", "attempted": attempted,
                "auxiliary_prime_ell": ELL_BY_P[p] if attempted else None,
                "swan_status": "UNRESOLVED", "swan_exponent": None,
                "full_route_d_row_status": "UNRESOLVED", "certificate_path": None,
                "reason": "OUTSIDE_PREDECLARED_PILOT_SCOPE" if not attempted else "NOT_YET_COMPUTED",
            }
            if attempted:
                attempts += 1
                path = cert_dir / f"{label.replace('.', '_')}-p{p}.json"
                try:
                    cert = _compute_swan(by_label[label], p, ELL_BY_P[p])
                    cert["source_cohort_sha256"] = cohort_hash
                    row.update({"swan_status": cert["status"],
                                "swan_exponent": cert["swan_calculation"]["swan_exponent_exact"],
                                "certificate_path": str(path),
                                "reason": "SWAN_TERM_CERTIFIED; TAME_AND_FULL_CONDUCTOR_UNRESOLVED"})
                    success += 1
                except Exception as exc:
                    cert = {
                        "schema_version": "0.1", "protocol_id": PROTOCOL_ID,
                        "curve_label": label, "rational_prime_p": p,
                        "auxiliary_prime_ell": ELL_BY_P[p], "status": "UNRESOLVED",
                        "error_type": type(exc).__name__, "error": str(exc)[:2000],
                        "source_cohort_sha256": cohort_hash,
                        "non_claim": "A failed calculation is not a zero Swan exponent.",
                    }
                    row.update({"certificate_path": str(path),
                                "reason": f"COMPUTATION_UNRESOLVED: {type(exc).__name__}: {str(exc)[:300]}"})
                    failures += 1
                _write_json(path, cert)
            rows.append(row)

    report = {
        "schema_version": "0.1", "protocol_id": PROTOCOL_ID,
        "status": "PILOT_ATTEMPTED_FULL_ROUTE_D_UNRESOLVED",
        "execution": {
            "code_commit_sha": os.environ.get("ACSC_CODE_COMMIT_SHA", os.environ.get("GITHUB_SHA", "LOCAL_OR_UNSPECIFIED")),
            "github_run_id": os.environ.get("GITHUB_RUN_ID"),
            "python_version": sys.version.split()[0], "sage_version": "10.10 (workflow pinned)",
        },
        "scope": {
            "source_cohort": args.cohort, "source_cohort_sha256": cohort_hash,
            "curve_count": len(curves), "primes": [2, 3],
            "aggregate_row_count": len(rows), "pilot_curve_labels": sorted(selected),
            "pilot_rows_expected": 2 * len(selected),
            "auxiliary_prime_by_p": {"2": 3, "3": 2},
        },
        "summary": {
            "attempted_rows": attempts, "swan_term_certified_rows": success,
            "unresolved_attempted_rows": failures, "not_attempted_rows": len(rows) - attempts,
            "full_route_d_rows_verified": 0, "full_route_d_rows_unresolved": len(rows),
        },
        "rows": rows,
        "decision_rule": {
            "swan_term_status": "SWAN_TERM_CERTIFIED_TAME_UNRESOLVED",
            "full_route_d_status": "UNRESOLVED until epsilon_p and (epsilon_p,delta_p,f_p) are independently certified and reconciled",
            "missing_value_rule": "Missing or failed computations remain null/UNRESOLVED, never zero.",
        },
        "non_claims": [
            "Not a full-cohort Route D execution.",
            "A Swan-only result does not certify the tame term or total conductor exponent.",
            "No row is promoted to VERIFIED_RAMIFICATION or VERIFIED_CROSSCHECK.",
            "The Route C residual is neither an input nor a substitute for this calculation.",
            "No ACSC signature or arithmetic-to-physical correspondence is authorized.",
        ],
    }
    _write_json(args.output, report)
    print(json.dumps(report["summary"], sort_keys=True))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cohort", default="data/ACSC-TORSION-001/representative_cohort.json")
    parser.add_argument("--target-scope", default="data/ACSC-TAMAGAWA-001/target_scope.json")
    parser.add_argument("--pilot-scope", default="data/ACSC-TAMAGAWA-001/route_d_pilot_scope.json")
    parser.add_argument("--output", default="reports/ACSC-TAMAGAWA-001/wild-conductor-evidence.json")
    parser.add_argument("--certificate-dir", default="data/ACSC-TAMAGAWA-001/wild_ramification_certificates")
    run(parser.parse_args())


if __name__ == "__main__":
    main()
