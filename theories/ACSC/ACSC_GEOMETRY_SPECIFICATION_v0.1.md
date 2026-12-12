# ACSC Geometry Specification v0.1
**Version:** 0.1  
**Status:** Formal representation geometry; no intrinsic geometry on the arithmetic domain is claimed  
**Research track:** Arithmetic–Cosmic Structure Conjecture (ACSC)  
**Depends on:** \`ACSC_MATHEMATICAL_SPECIFICATION_v0.1.md\`

## 1. Research question and scope

This document determines exactly what topology and metric follow from the existing v0.1 arithmetic signature, and what does not follow. It does not introduce a new arithmetic invariant, modify the signature, or define a cosmological target.

The distinction is between:

1. the arithmetic domain of rational-isomorphism classes;
2. the image of the selected feature map in an ambient Euclidean space;
3. the quotient that identifies classes with identical selected features; and
4. any additional geometry one might later seek on the original arithmetic domain.

Only the first three objects are defined here. The fourth remains an open research problem.

## 2. Fixed arithmetic domain and feature map

Let
\[
X=\mathscr E_{\mathbb Q}^{\mathrm{iso}}
\]
be the set of elliptic curves over \(\mathbb Q\) modulo \(\mathbb Q\)-isomorphism preserving the identity point. The admissible change of Weierstrass coordinates is
\[
x=u^2x'+r,\qquad y=u^3y'+su^2x'+t,
\]
where \(u\in\mathbb Q^\times\) and \(r,s,t\in\mathbb Q\).

For \(x=[E]\in X\), retain exactly the existing v0.1 map
\[
\mathcal A_0:X\longrightarrow\mathbb R^4,\qquad
\mathcal A_0([E])=
\left(\log N_E,\log D_E,\arctan(j_E),r_E\right),
\]
where \(N_E\) is the conductor, \(D_E=|\Delta_E^{\min}|\) is the absolute minimal discriminant, \(j_E\) is the rational \(j\)-invariant, and \(r_E\) is the algebraic Mordell–Weil rank.

The algebraic rank is part of the mathematical definition even when a particular computation has not proved its value. A record with unknown or bounded rank is not assigned a fabricated fourth coordinate; it is marked computationally unresolved.

Write
\[
S=\mathcal A_0(X)\subseteq\mathbb R^4
\]
for the image. \(S\) is the feature image, not the original curve space.

No regulator, period, Tamagawa, torsion, or local-reduction coordinate is added. Such extensions require separate versioned specifications and invariance proofs.

## 3. Three distinct spaces

### 3.1 Original arithmetic domain

The original domain is \(X\), with rational isomorphism as its equivalence relation. No topology or metric on \(X\) is assumed in this document.

### 3.2 Feature image

The set \(S\) inherits the subspace topology from the usual Euclidean topology on \(\mathbb R^4\). It inherits the restriction of the Euclidean metric:
\[
d_S(a,b)=\|a-b\|_2,\qquad a,b\in S.
\]

This is a fully defined metric on the image set because \(S\) is a subset of \(\mathbb R^4\). Its construction depends on the chosen feature map and on the ambient Euclidean metric. It is not a metric on \(X\) unless the feature map is injective.

### 3.3 Signature quotient

Define
\[
x\sim_{\mathcal A_0}y
\quad\Longleftrightarrow\quad
\mathcal A_0(x)=\mathcal A_0(y).
\]
Let
\[
Q=X/\!\sim_{\mathcal A_0}.
\]
The induced map
\[
\overline{\mathcal A}_0:Q\longrightarrow S,\qquad
[x]_{\mathcal A_0}\longmapsto\mathcal A_0(x)
\]
is a bijection by construction.

This quotient identifies exactly the information that the selected four coordinates fail to distinguish. It is not the rational-isomorphism domain, and it must not be described as a classification of elliptic curves.

## 4. Metric induced by the representation

For a fixed vector of positive, dimensionless weights
\[
\boldsymbol\lambda=(\lambda_1,\lambda_2,\lambda_3,\lambda_4),
\qquad \lambda_i>0,
\]
write \(D_{\boldsymbol\lambda}=\operatorname{diag}(\lambda_1,\ldots,\lambda_4)\) and define
\[
\Phi_{\boldsymbol\lambda}=D_{\boldsymbol\lambda}\circ\mathcal A_0.
\]
For \(x,y\in X\), set
\[
d_{\boldsymbol\lambda}(x,y)
=\|\Phi_{\boldsymbol\lambda}(x)-\Phi_{\boldsymbol\lambda}(y)\|_2.
\]

### Proposition 4.1 — Pseudometric on the original domain

For every fixed \(\boldsymbol\lambda\in(0,\infty)^4\), \(d_{\boldsymbol\lambda}\) is a pseudometric on \(X\).

**Proof.** Non-negativity and symmetry follow from the Euclidean norm. The triangle inequality follows by applying the Euclidean triangle inequality to the three image points. Finally,
\(d_{\boldsymbol\lambda}(x,y)=0\) exactly when
\(\mathcal A_0(x)=\mathcal A_0(y)\), because \(D_{\boldsymbol\lambda}\) is invertible. Distinct rational-isomorphism classes with equal v0.1 signature therefore have zero distance. The recorded finite-cohort witnesses refute injectivity under their stated premises, so identity of indiscernibles fails on \(X\). \(\square\)

### Proposition 4.2 — Metric on the signature quotient

The formula
\[
\bar d_{\boldsymbol\lambda}([x]_{\mathcal A_0},[y]_{\mathcal A_0})
=d_{\boldsymbol\lambda}(x,y)
\]
is well-defined and is a metric on \(Q\).

**Proof.** Replacing either representative by another element of its signature fiber does not change \(\Phi_{\boldsymbol\lambda}\), so the formula is well-defined. The pseudometric axioms descend to the quotient. Zero distance is equivalent to equality of the two signature fibers, which is equality in \(Q\). \(\square\)

### Corollary 4.3 — Isometry with the weighted image

Let \(S_{\boldsymbol\lambda}=D_{\boldsymbol\lambda}S\subseteq\mathbb R^4\), with its restricted Euclidean metric. Then
\[
\overline{\Phi}_{\boldsymbol\lambda}:Q\longrightarrow S_{\boldsymbol\lambda}
\]
is an isometry.

This is the strongest geometric statement established in v0.1: the signature quotient is isometric to its explicitly chosen weighted feature image. It does not give a metric separating all elements of \(X\).

### Proposition 4.4 — Dependence on positive weights

For any \(z,z'\in\mathbb R^4\),
\[
\lambda_{\min}\|z-z'\|_2
\leq
\|D_{\boldsymbol\lambda}(z-z')\|_2
\leq
\lambda_{\max}\|z-z'\|_2,
\]
where \(\lambda_{\min}=\min_i\lambda_i>0\) and
\(\lambda_{\max}=\max_i\lambda_i\).

Consequently, every strictly positive diagonal weighting gives a metric on \(Q\) that is bi-Lipschitz equivalent to the unweighted quotient metric. Since \(D_{\boldsymbol\lambda}\) is a homeomorphism of \(\mathbb R^4\), positive coordinate weights do not change the subspace topology of the image. They do change numerical distances, angles, and geometric appearance. No preferred numerical weight vector is derived here.

## 5. Topology: what is and is not induced

The feature map induces a pseudometric topology on \(X\): a set \(U\subseteq X\) is open precisely when for every \(x\in U\), some \(r>0\) satisfies
\[
\{y\in X:d_{\boldsymbol\lambda}(x,y)<r\}\subseteq U.
\]
This topology cannot distinguish points in the same signature fiber. Its Kolmogorov/Hausdorff separation failure is exactly the non-injectivity of \(\mathcal A_0\).

After passing to \(Q\), the metric topology is Hausdorff and is identified by the isometry above with the subspace topology on \(S_{\boldsymbol\lambda}\). This is a representation-induced topology. It is not a topology independently established on elliptic curves by arithmetic geometry.

### Proposition 5.1 — Countability obstruction to positive-dimensional image manifolds

The set \(X\), and hence \(S\) and \(Q\), is at most countable.

**Reason.** A rational Weierstrass model is specified by a finite tuple of rational coefficients. The set of such tuples is countable; taking the subset of nonsingular models and then quotienting by rational isomorphism preserves countability.

It follows that \(S\), with its subspace topology from \(\mathbb R^4\), cannot be a nonempty positive-dimensional topological manifold: every nonempty chart in a positive-dimensional manifold contains an open subset of \(\mathbb R^n\), which is uncountable. A zero-dimensional manifold would have to be discrete. Whether this particular image is discrete, dense in parts of its closure, or has other accumulation behavior is not asserted and requires proof.

Thus a smooth, positive-dimensional four-dimensional manifold interpretation of the raw rational-curve image is incompatible with the induced subspace topology. A different uncountable completion or parameter space could be studied, but it would be a new object with a new construction and must not be silently identified with \(S\).

## 6. Rational-isomorphism invariance

The map is defined on rational-isomorphism classes, not on raw Weierstrass equations. Conductor, absolute minimal discriminant, \(j\)-invariant, and algebraic rank are invariant under the admissible coordinate changes in Section 2. Therefore \(\mathcal A_0\), its fibers, its image, and the induced quotient metric are well-defined on \(X\).

Numerical values calculated from a chosen equation remain implementation records. They are not additional geometric coordinates. A representative-invariance test is a check of an implementation, not a replacement for the invariant-theoretic argument.

## 7. Fibers, degeneracies, and isogenies

For \(x\in X\), its signature fiber is
\[
\mathcal F_x=\mathcal A_0^{-1}(\mathcal A_0(x))
=\{y\in X:\mathcal A_0(y)=\mathcal A_0(x)\}.
\]
The v0.1 injectivity claim is refuted by the exact witness pairs retained in the finite-cohort counterexample record. The frozen pilot identifies 111 collision pairs among the observed cohort. That finite list is not a classification of every fiber over all rational-isomorphism classes. No global fiber cardinality or completeness statement is made.

The domain is not the set of rational isogeny classes. Rationally isogenous curves share conductor and Mordell–Weil rank, but may differ in \(j\)-invariant and minimal discriminant. Accordingly, \(\mathcal A_0\) is not asserted to descend to the isogeny-class quotient. An isogeny-invariant representation would be a separate mapping family.

## 8. Mapping families must remain distinct

Historical constructions such as the original S.T.A.R. projection, EXP-MAP-A01, and EXP-MAP-A03 are different mapping families. They have different coordinate definitions and must not be combined into one canonical map by retrospective interpretation. Each requires its own domain, codomain, normalizations, invariance proof, degeneracy analysis, and preregistered test.

This v0.1 document formalizes only \(\mathcal A_0\) and its weighted image. It does not validate another historical coordinate map.

## 9. Metric distortion and intrinsic geometry: unresolved

Metric distortion is not defined until a metric \(d_X\) on the original domain is independently specified. The feature map alone cannot provide a distortion ratio against an unspecified source metric. In particular, the pseudometric \(d_{\boldsymbol\lambda}\) must not be used as both the target distance and an allegedly independent source distance.

The following are not established:

- a canonical metric or topology on \(X\);
- injectivity of \(\mathcal A_0\) on \(X\);
- a smooth or positive-dimensional manifold structure on \(S\);
- local compactness, completeness, geodesic structure, or a preferred completion of \(S\);
- preservation of a natural arithmetic operation, morphism, or isogeny by \(\mathcal A_0\);
- a canonical weighting vector;
- any map to an independently defined physical or cosmological space.

Persistent homology applied to a finite sample from \(S\) describes that sample under its declared point-cloud metric and preprocessing choices. It does not prove that the arithmetic domain is a smooth manifold or that the observed persistence features are physical topology.

## 10. Required next mathematical tests

The following tests can advance the representation geometry without changing the signature:

1. **Exact fiber audit:** establish the exact signature key using exact integer/rational inputs before floating-point transformations; verify all currently known collisions and test whether any other collisions occur in a larger, versioned cohort.
2. **Image topology:** determine accumulation points and discreteness for explicitly bounded subfamilies (for example, bounded conductor and a declared rank-certification policy). State the bounds before querying.
3. **Weight stability:** prove and numerically check the bi-Lipschitz bounds in Proposition 4.4; report how selected distance-based summaries change under a preregistered range of positive weights.
4. **Source-metric proposal:** if metric distortion is a target, propose a metric on arithmetic objects independently of \(\mathcal A_0\), prove its invariance and non-degeneracy, and only then compare it with the representation metric.
5. **Alternative map comparison:** assess A01, A03, or later mappings as separate maps and never pool their outputs with \(\mathcal A_0\).

## 11. Claim and evidence boundaries

This document supports a representation-level mathematical result: the quotient by equal v0.1 signatures is isometric to the selected weighted feature image. It does not repair the refuted injectivity claim, and it does not establish intrinsic geometry on the original arithmetic domain.

The existing claim-register items ACSC-C005, C008, and C009 retain their statuses. This document does not authorize a signature update, physical interpretation, or unified S.T.A.R. theory.

## 12. References and repository dependencies

- \`theories/ACSC/ACSC_MATHEMATICAL_SPECIFICATION_v0.1.md\`
- \`theories/ACSC/ACSC_V0.1_FINITE_COHORT_COUNTEREXAMPLE_LEMMA.md\`
- \`reports/ACSC-COLLISION-001/signature_fiber_analysis.json\`
- [LMFDB conductor definition](https://www.lmfdb.org/knowledge/show/ec.conductor), for the existing arithmetic meaning of the conductor.
