# ACSC-TAMAGAWA-001 — Route D Swan finite-torsion pilot v0.1

**Protocol ID:** ACSC-ROUTE-D-SWAN-PILOT-001  
**Status:** Executable pilot specification; no full-cohort Route D conductor tuple is claimed  
**Parent:** \`ACSC_TAMAGAWA_WILD_CONDUCTOR_EVIDENCE_PROTOCOL_v0.2.md\`  
**Frozen target:** 222 curve labels in the existing ACSC-TAMAGAWA-001 scope; this pilot attempts a predeclared subset only.

## 1. Objective and evidence boundary

The pilot directly attempts
\[
\operatorname{Swan}_p(V_\ell(E))
=\sum_{i\geq 1}\frac{|G_i|}{|G_0|}
 \operatorname{codim}V_\ell(E)^{G_i}
\]
using the exact division field \(L=\mathbb Q(E[\ell])\), the full Galois action on \(E[\ell]\), and the lower ramification groups at a selected prime \(P\mid p\).

It fixes \((p,\ell)=(2,3)\) and \((3,2)\). The three pilot labels are fixed in \`route_d_pilot_scope.json\` before the run. This is a computational feasibility pilot, not a statistical sample or full 222-curve execution.

A successful Swan result is labelled \`SWAN_TERM_CERTIFIED_TAME_UNRESOLVED\`. The complete conductor row remains \`UNRESOLVED\`: this pilot does not certify the tame inertia invariant dimension \(\epsilon_p\), hence does not certify \(f_p=\epsilon_p+\delta_p\).

## 2. Finite-level capture argument

For \(\ell\ne p\), the kernel of
\[
\operatorname{GL}_2(\mathbb Z_\ell)\longrightarrow
\operatorname{GL}_2(\mathbb F_\ell)
\]
is pro-\(\ell\), whereas the image of wild inertia is pro-\(p\). Their intersection is trivial. Reduction modulo \(\ell\) is therefore injective on the wild inertia image: \(E[\ell]\) captures the full wild action on \(T_\ell(E)\), not merely an empirically stabilized approximation.

Each lower ramification group \(G_i\), \(i\geq1\), is a finite \(p\)-group. Because \(\ell\ne p\), \(|G_i|\) is a unit in \(\mathbb Z_\ell\). The averaging idempotent
\[
e_{G_i}=\frac{1}{|G_i|}\sum_{g\in G_i}g
\]
has the same invariant rank on the Tate-module lattice and after reduction to \(E[\ell]\). Thus
\[
\dim_{\mathbb Q_\ell}V_\ell(E)^{G_i}
=\dim_{\mathbb F_\ell}E[\ell]^{G_i}.
\]
The pilot evaluates the right-hand side from exact \(2\times2\) matrices for every element of every nontrivial \(G_i\). The Swan sum is exact and lower-numbered; no floating-point integration or unproved stabilization step is used.

## 3. Construction and certificate contract

For each selected curve and \(p\):

1. Construct the exact curve from the frozen rational Weierstrass coefficients.
2. Construct the full division field \(L=\mathbb Q(E[\ell])\), require it to be Galois, and determine the exact Galois action on a basis of \(E[\ell]\).
3. Select a prime ideal \(P\mid p\) to identify the local place/completion \(L_P/\mathbb Q_p\).
4. Record the defining polynomial, coefficient field, generator/root, prime ideal, ring of integers, uniformizer, ramification index, residue degree, valuation normalization, exact residue field, prime-subfield embedding, reduction map, and Frobenius conventions.
5. Record the decomposition and inertia groups, all nontrivial lower ramification groups \(G_i\), subgroup orders, all matrices needed to reproduce fixed subspaces, invariant dimensions, and exact rational Swan contributions.
6. Require the lower filtration to reach the trivial group. Reject missing action matrices, non-\(p\)-groups, non-nested orders, missing residue maps, or a missing uniformizer.

Arithmetic Frobenius is \(x\mapsto x^p\) on the residue field; geometric Frobenius is its inverse. The computation uses lower numbering directly and does not mix upper and lower numbering.

## 4. Tame term deliberately not certified

The auxiliary prime makes the wild image faithfully visible; it does not guarantee visibility of the entire tame inertia action modulo \(\ell\). This pilot records no \(\epsilon_p^{\mathrm{local}}\), no \(f_p^{\mathrm{ram}}\), and no full-inertia invariant dimension.

Potentially multiplicative reduction and its tame unipotent component are not treated as potentially good. A full Route D extension must separately certify tame inertia, potentially multiplicative unipotent action, and any quadratic twist character, then reconcile the complete tuple with the independent local implementations.

A Swan-only certificate does not satisfy \`VERIFIED_RAMIFICATION\`. It is reported as a direct Swan term with the full row still \`UNRESOLVED\`.

## 5. Scope and outputs

- Pilot labels: \`data/ACSC-TAMAGAWA-001/route_d_pilot_scope.json\`.
- Primes: \(p=2,3\); auxiliary primes: \(\ell=3\) at \(p=2\), \(\ell=2\) at \(p=3\).
- Aggregate: \`reports/ACSC-TAMAGAWA-001/wild-conductor-evidence.json\`.
- Per-attempt certificates/diagnostics: \`data/ACSC-TAMAGAWA-001/wild_ramification_certificates/\`.
- The aggregate contains exactly one row for every frozen curve and each \(p\in\{2,3\}\) (444 rows). Unattempted and failed rows remain \`UNRESOLVED\`; missing data are never zero.

## 6. Non-claims

This pilot does not claim a full-cohort Route D execution, a certified tame term, a complete Artin conductor tuple, \`VERIFIED_RAMIFICATION\`, \`VERIFIED_CROSSCHECK\`, a change to the PR #20 Route C residual, global injectivity, an ACSC signature update, or an arithmetic-to-physical correspondence.
