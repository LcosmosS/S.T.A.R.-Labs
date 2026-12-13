# ACSC Reduced Minimal-Model Coefficient Metric v0.2

**Research track:** Arithmetic–Cosmic Structure Conjecture (ACSC)  
**Status:** Computational specification; cohort execution is gated by ACSC-METRIC-REDUCED-MINIMAL-001  
**This is a second source-metric construction. It is not a silent replacement for the minimum-height proposal in ACSC_INDEPENDENT_METRIC_PROPOSAL_v0.1.md.**

## 1. Construction

Let \(X\) be the rational-isomorphism classes of elliptic curves over \(\mathbb Q\). For \(E\in X\), let
\[
c_{\mathrm{red}}(E)=(a_1^{\min},a_2^{\min},a_3^{\min},a_4^{\min},a_6^{\min})\in\mathbb Z^5
\]
be the coefficient tuple of the reduced minimal Weierstrass equation over \(\mathbb Q\). The implementation uses SageMath's minimal_model method, which returns a reduced global minimal equation with the normalized first three coefficients.

Define
\[
\eta(n)=
\begin{cases}
\operatorname{sgn}(n)\log(1+|n|),&n\ne0,\\
0,&n=0,
\end{cases}
\qquad
\Psi_{\mathrm{red}}(E)=
\bigl(\eta(a_1^{\min}),\ldots,\eta(a_6^{\min})\bigr).
\]
Then
\[
d_{\mathrm{red}}(E,F)=
\|\Psi_{\mathrm{red}}(E)-\Psi_{\mathrm{red}}(F)\|_2.
\]

The selected reduced model is a normal form for the rational-isomorphism class, and the coefficient tuple determines its equation. Since \(\eta\) is injective on \(\mathbb Z\), \(\Psi_{\mathrm{red}}\) is injective and \(d_{\mathrm{red}}\) is a metric on \(X\), subject to the documented uniqueness convention of the Sage reduced minimal model.

## 2. Relationship to the earlier minimum-height proposal

The v0.1 proposal \(d_W\) selected, among all global minimal integral equations, one with minimum \(L^\infty\) coefficient height and then used a lexicographic tie-break. This v0.2 construction does not assert that Sage's reduced minimal model minimizes that height. It is a distinct canonicalization and metric. The v0.1 \(d_W\) remains an unimplemented separate proposal; results for \(d_{\mathrm{red}}\) must not be reported as verification of \(d_W\).

## 3. Reproducible cohort test

The SageMath implementation checks the 222 pinned rational-isomorphism classes under all three transformations frozen in the target-scope file: identity, integral translation, and rational affine transformation.

It requires all 666 transformed models to canonicalize to one tuple per class, verifies the selected minimal discriminant and conductor against the frozen arithmetic record, requires 222 distinct canonical tuples, and computes all \(222\cdot221/2=24{,}531\) nonzero pairwise distances at 128-bit precision. The invariant checks are validation gates only; conductor and discriminant are not metric coordinates.

The machine-readable artifact, named acsc-independent-metric-canonicalization, contains the 222 tuples, three transformation IDs, implementation SHA-256, canonical-tuple serialization hash, and pairwise distance summary.

## 4. Topology and limits

The signed-log image \(\eta(\mathbb Z)^5\) is locally finite in \(\mathbb R^5\): every bounded interval contains only finitely many values of \(\eta(\mathbb Z)\). Thus \(d_{\mathrm{red}}\) induces the discrete topology on \(X\). This is a property of the selected integer encoding and metric, not evidence that elliptic-curve moduli carries this topology intrinsically.

The metric is independent of the four coordinates of \(\mathcal A_0\), but it remains a selected representation-based source metric. It is not uniquely natural, not a canonical metric on moduli in an invariant geometric sense, and not a physical metric. Any distortion study must report the discrete-topology consequence and the known zero-distance fibers of the \(\mathcal A_0\) pullback pseudometric. A positive global lower Lipschitz bound from \(d_{\mathrm{red}}\) to that pseudometric is impossible while nontrivial signature fibers remain.

## 5. Non-claims

This construction does not verify the v0.1 minimum-\(L^\infty\)-height metric \(d_W\), remove known \(\mathcal A_0\) collisions, establish a positive-dimensional moduli manifold, or provide a physical/cosmological correspondence.

## 6. Reference

SageMath, Elliptic curves over the rational numbers, minimal_model documentation:
https://doc.sagemath.org/html/en/reference/arithmetic_curves/sage/schemes/elliptic_curves/ell_rational_field.html


## 7. Verified cohort result

The SageMath 10.10 workflow passed on the frozen cohort. The machine-readable summary is `reports/ACSC-METRIC-REDUCED-MINIMAL-001/verification-summary.json`; the complete 222-row certificate was uploaded by [workflow run 49061770289](https://github.com/LcosmosS/S.T.A.R.-Labs/actions/runs/49061770289). This result verifies only the reduced-minimal-model construction in this document, not the distinct minimum-height proposal d_W.
