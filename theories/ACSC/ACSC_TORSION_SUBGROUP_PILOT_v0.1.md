# ACSC torsion-subgroup pilot v0.1

**Protocol ID:** ACSC-TORSION-001  
**Status:** Prospective, frozen cohort and transformation set; execution is delegated to the reproducible CI workflow.  
**Domain:** Rational elliptic curves over $\mathbb Q$, considered up to $\mathbb Q$-isomorphism.

## 1. Aim

Test the abstract group structure of $E(\mathbb Q)_{\mathrm{tors}}$ as the first candidate refinement in the ordered ACSC invariant-screening program.

The pilot has three separate questions:

1. Does the torsion subgroup structure remain constant across explicitly constructed rationally isomorphic Weierstrass representatives?
2. Can two different computational paths certify the torsion subgroup structure for the fixed candidate curves?
3. Does the abstract torsion structure distinguish any of the 111 observed v0.1 core-signature collision pairs?

No separation outcome is presupposed. Torsion is not appended to $\mathcal A_0$ in this pilot.

## 2. Invariance lemma

**Lemma (rational-isomorphism invariance of rational torsion).**  
Let $E$ and $E'$ be elliptic curves over $\mathbb Q$, and let
$\varphi:E\to E'$ be an isomorphism defined over $\mathbb Q$ that preserves the identity section. Then
$$
\varphi\bigl(E(\mathbb Q)_{\mathrm{tors}}\bigr)
=E'(\mathbb Q)_{\mathrm{tors}}.
$$
Consequently, the abstract finite abelian group $E(\mathbb Q)_{\mathrm{tors}}$ and its canonical invariant-factor sequence are invariants of the $\mathbb Q$-isomorphism class.

**Proof.** Since $\varphi$ is an isomorphism of elliptic curves preserving the identity, it is an isomorphism of algebraic groups. Being defined over $\mathbb Q$, it induces a group isomorphism $E(\mathbb Q)\to E'(\mathbb Q)$. A group isomorphism preserves element orders, hence maps the finite-order elements bijectively onto the finite-order elements. Its restriction is therefore an isomorphism of the two rational torsion subgroups. The invariant-factor sequence of a finite abelian group is unique. This proves the claim. $\square$

The candidate coordinate is the abstract group structure, encoded by invariant factors
$$
(d_1,\ldots,d_k),\qquad 1<d_1\mid d_2\mid\cdots\mid d_k.
$$
For elliptic curves over $\mathbb Q$, Mazur's theorem restricts the possibilities to cyclic groups of order $1$ through $10$ or $12$, and groups
$\mathbb Z/2\mathbb Z\times\mathbb Z/(2n)\mathbb Z$ for $1\le n\le4$.
Thus the canonical record is the empty sequence for the trivial group, a one-entry sequence for a cyclic group, or [2,2n] for the noncyclic cases.

Generator coordinates, a chosen basis, and coordinates of points on a particular Weierstrass equation are not invariant signature values.

## 3. Frozen cohort and representative set

The cohort is frozen in data/ACSC-TORSION-001/representative_cohort.json. It is derived from the hash-identified PR #7 fiber artifact and contains exactly:
- 111 collision pairs;
- 222 distinct rational-isomorphism labels, two per pair;
- exact integral Weierstrass a-invariants for each label; and
- the v0.1 core-signature witness attached to each pair.

The source provenance is recorded in the cohort file: the 5,113-record snapshot SHA-256 and fiber-report SHA-256. The cohort is not reacquired from a live database during the experiment.

Each of the 222 input models receives the following fixed representatives:

| Representative | $u$ | $r$ | $s$ | $t$ |
|---|---:|---:|---:|---:|
| Identity | $1$ | $0$ | $0$ | $0$ |
| Integral translation | $1$ | $1$ | $0$ | $0$ |
| Rational affine change | $2$ | $1/3$ | $-1/2$ | $2/5$ |

They use
$$
x=u^2x'+r,\qquad y=u^3y'+su^2x'+t,\qquad u\in\mathbb Q^\times.
$$
The transformed a-invariants are calculated exactly in $\mathbb Q$. Before any torsion computation, the runner verifies that $j$ is unchanged and that $\Delta'=\Delta/u^{12}$. These identities check the implemented model transformation; the group-theoretic invariance itself is supplied by the lemma above.

The fixed computation set therefore contains 666 model representatives. The input snapshot and PR #7 collision artifact are not modified.

## 4. Two computational paths

### 4.1 Primary full computation: PARI/GP

For every one of the 666 models, the workflow calls PARI/GP directly using elltors(ellinit([a1,a2,a3,a4,a6])).

The result records the group order, invariant factors, and rational generator coordinates. The runner independently checks that the listed generators lie on the exact input model, have the claimed orders, and generate a subgroup whose cardinality equals PARI's reported group order.

PARI's reference manual documents elltors as returning the torsion group order, cyclic structure, and generators.

### 4.2 Independent exact path: bounded rational-point search and reduction certificate

A separate Python implementation searches rational points on each original integral model using the fixed search box
$$
x=a/d^2,\qquad |a|\le200,\quad 1\le d\le20,\quad \gcd(a,d)=1.
$$
It does not call PARI, Sage, or a curve database. For every candidate it checks the Weierstrass equation in exact rational arithmetic and tests point order by an independently implemented general-Weierstrass group law. It then constructs the subgroup generated by the discovered torsion points and derives its canonical invariant factors.

The point search is bounded and is not, by itself, a proof that no further torsion points exist. It is therefore coupled to an independent upper-bound certificate. For each input curve, the Python path counts $\#E(\mathbb F_p)$ by the exact quadratic-character formula at good primes $p>16$ and takes their gcd. By Mazur's theorem, $|E(\mathbb Q)_{\mathrm{tors}}|\le16$; hence none of these primes divides the torsion order. At good reduction and when $p$ does not divide the torsion order, reduction is injective on rational torsion, so
$$
|E(\mathbb Q)_{\mathrm{tors}}|\mid \#E(\mathbb F_p).
$$
The gcd is therefore an upper bound for the torsion order. If and only if it equals the order of the subgroup independently found by the Python search, that subgroup is certified to be the full rational torsion subgroup. If equality is not reached within the fixed number of good primes, the result is UNRESOLVED, not a torsion-free conclusion.

This second path is an independent discovery-and-certificate computation, but it is deliberately fail-closed outside the stated rational-point search box. A certified disagreement with PARI is retained as a discrepancy; it is never silently reconciled.

**Independence caveat.** SageMath is not treated as a second engine alongside PARI for this task: Sage's documented Q implementation of torsion_subgroup() delegates directly to the PARI elltors() routine. The protocol instead uses the separately implemented Python search, group law, and reduction certificate. A further independent system-level replication (for example, a separate Magma implementation) can be added later, but is not claimed by this PR.

## 5. Outputs and classification

The workflow creates reports/ACSC-TORSION-001/torsion_pilot_report.json. For each curve and representative it records:
- exact model coefficients and transformation ID;
- PARI order, invariant factors, and generators;
- exact generator-membership and generated-subgroup checks;
- the independent Python search box and points found;
- Python subgroup structure;
- every good prime and #E(F_p) used in the reduction gcd; and
- representative-invariance and cross-method status.

For each fixed collision pair, torsion is classified as:
- SEPARATED if both curves are certified by both paths and have different invariant-factor sequences;
- NOT_SEPARATED if both curves are certified by both paths and have equal sequences; or
- UNRESOLVED if either curve lacks a complete independent certificate, the representative tests fail, or the methods disagree.

The summary reports all three counts over the fixed 111 pairs. The separation fraction is computed only over certified pairs; unresolved pairs are excluded from that denominator and separately counted.

## 6. Reproducibility

From the repository root:

~~~bash
python -m unittest tests.test_acsc_torsion_pilot -v
python tools/run_acsc_torsion_pilot.py \
  --cohort data/ACSC-TORSION-001/representative_cohort.json \
  --output reports/ACSC-TORSION-001/torsion_pilot_report.json
~~~

The workflow installs the pari-gp system package, runs the exact arithmetic tests, computes all 666 PARI results, runs the independent Python search and reduction certificates for the 222 base curves, validates the 111-pair output accounting, commits the JSON report to the PR branch, and uploads it as a 90-day Actions artifact.

## 7. Decision boundary and non-claims

A result is eligible for later consideration as an ACSC signature refinement only after the invariance lemma and independent computations are reviewed. This pilot does not itself authorize changing the signature.

This pilot does not claim:
- that torsion distinguishes any of the 111 collision pairs;
- that unresolved Python searches imply trivial torsion;
- global injectivity of an augmented signature;
- any conclusion beyond the 222 labels in this frozen finite cohort;
- independent Magma replication; or
- any physical, cosmological, or geometric correspondence.

Negative and unresolved results are first-class outputs. The PR #10 torsion pilot and PR #11 exact follow-up are now complete. PR #10 independently certified 144 of the 222 classes and left 49 pairs unresolved; PR #11 exactly certified the remaining 78 curves, agreeing with all 78 prior PARI results and leaving no method disagreements. Across all 111 original pairs, 22 are SEPARATED, 89 are NOT_SEPARATED, and zero are UNRESOLVED. This is a finite-cohort result only. The next candidate family is the prospective Tamagawa/local-reduction screen defined in theories/ACSC/ACSC_TAMAGAWA_LOCAL_REDUCTION_PROTOCOL_v0.1.md.

## 8. References

1. [PARI/GP elliptic-curve function reference: elltors](https://pari.math.u-bordeaux.fr/dochtml/html/Elliptic_curves.html) — output contract for group order, structure, and generators.
2. [SageMath torsion-subgroup reference](https://doc.sagemath.org/html/en/reference/arithmetic_curves/sage/schemes/elliptic_curves/ell_torsion.html) — documented torsion routines and good-reduction torsion bounds.
3. [SageMath implementation source](https://github.com/sagemath/sage/blob/develop/src/sage/schemes/elliptic_curves/ell_torsion.py) — the Q branch delegates to pari_curve().elltors(), explaining why Sage and PARI are not counted as independent computations.
4. [LMFDB reliability notes for elliptic curves over Q](https://www.lmfdb.org/knowledge/show/rcs.rigor.ec.q) — reports that torsion computations use rigorous algorithms based on Mazur's classification.
