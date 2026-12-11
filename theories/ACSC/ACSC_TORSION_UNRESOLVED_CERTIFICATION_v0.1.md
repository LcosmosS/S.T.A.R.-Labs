# ACSC exact rational torsion certification for unresolved curves v0.1

**Protocol ID:** `ACSC-TORSION-002`  
**Parent experiment:** `ACSC-TORSION-001` (PR #10, merged)  
**Status:** Frozen target cohort; exact certification run is produced by the PR workflow.  
**Domain:** The 78 curves left unresolved by the independent bounded-search/reduction-certificate path in ACSC-TORSION-001.

## 1. Objective and fixed scope

This experiment applies a different exact algorithm to the 78 curves whose prior Python computation did not prove that its discovered subgroup was the full rational torsion subgroup. Those 78 curves occur in the 49 unresolved collision pairs. The 49 pairs have 98 distinct endpoints; 20 endpoints already have a prior independent certificate and are carried forward with their original evidence.

The target is frozen in `data/ACSC-TORSION-002/target_scope.json`. It pins the SHA-256 Git blob object ID of the PR #10 result report, the raw SHA-256 of its cohort, and the originating snapshot and PR #7 fiber report. Before calculation, the runner:
- checks the report's Git blob object against both the working file and checked-out tree, checks the cohort's raw SHA-256 against the recorded PR #10 provenance, and verifies the upstream snapshot/fiber hashes;
- reruns the PR #10 frozen-cohort source verification;
- reconstructs the 78 unresolved curve labels and 49 pair IDs from the committed result report; and
- verifies the 20 reused counterpart certificates.

No live LMFDB query is made.

## 2. Mathematical basis

### 2.1 Reduction to short Weierstrass form

For the source model
$$
 y^2+a_1xy+a_3y=x^3+a_2x^2+a_4x+a_6,
$$
set
$$
 Y=y+\frac{a_1x+a_3}{2}, \qquad
 A_2=\frac{a_1^2+4a_2}{4},\quad
 A_4=\frac{a_1a_3+2a_4}{2},\quad
 A_6=\frac{a_3^2+4a_6}{4}.
$$
Then set $X=x+A_2/3$. The result is
$$
 Y^2=X^3+AX+B,
\quad
 A=A_4-\frac{A_2^2}{3},\quad
 B=\frac{2A_2^3}{27}-\frac{A_2A_4}{3}+A_6.
$$
All changes are defined over $\mathbb Q$, and all coefficients are represented exactly as rational numbers.

### 2.2 Division-polynomial enumeration

On $E:Y^2=X^3+AX+B$, the classical division polynomials satisfy:
$$
\begin{aligned}
\psi_0&=0,\qquad \psi_1=1,\qquad \psi_2=2Y,\\
\psi_3&=3X^4+6AX^2+12BX-A^2,\\
\psi_4&=4Y(X^6+5AX^4+20BX^3-5A^2X^2-4ABX-8B^2-A^3),
\end{aligned}
$$
and
$$
\psi_{2m+1}=\psi_{m+2}\psi_m^3-\psi_{m-1}\psi_{m+1}^3,
$$
$$
\psi_{2m}=
\frac{\psi_m(\psi_{m+2}\psi_{m-1}^2-\psi_{m-2}\psi_{m+1}^2)}{2Y}.
$$
Products are reduced using $Y^2=X^3+AX+B$. The implementation stores each expression as $p_0(X)+Yp_1(X)$, so each recurrence is performed in the exact quotient ring $\mathbb Q[X,Y]/(Y^2-X^3-AX-B)$.

The runner records rational roots of the following univariate, $X$-only reductions: for $n=2$, the cubic $X^3+AX+B$, whose roots give the $X$-coordinates of the nonidentity 2-torsion points with $Y=0$; for odd $n$, $\psi_n(X)$; and for even $n\ge4$, $\psi_n(X,Y)/(2Y)$, after removing the factor $Y$. For even $n\ge4$, the root list is therefore for the reduced polynomial, not the unreduced $\psi_n$; the omitted $Y=0$ points are covered separately by the $n=2$ cubic.

The roots of $\psi_n$ on the elliptic curve are precisely the nonidentity points annihilated by multiplication by $n$. Thus every affine rational point of order $n$ gives a rational root of the corresponding univariate polynomial. The reverse direction is checked by recovering $Y$ from
$$
Y^2=X^3+AX+B
$$
with an exact rational-square test, mapping the point back to the original model, and verifying the original Weierstrass equation and exact point order.

Mazur's theorem restricts the order of every nonidentity element of $E(\mathbb Q)_{\rm tors}$ to
$$
\{2,3,4,5,6,7,8,9,10,12\}.
$$
For each permitted order, the experiment computes *all* rational roots over $\mathbb Q$ of the corresponding univariate, $X$-only reduction using exact factorization over SymPy's `QQ` domain. The recorded polynomials are $X^3+AX+B$ for $n=2$, $\psi_n(X)$ for odd $n$, and $\psi_n(X,Y)/(2Y)$ for even $n\ge4$. The $Y=0$ 2-torsion points omitted from the even-order quotient are captured separately by the $n=2$ cubic. The reported root list for an even $n\ge4$ is the root list of the reduced quotient, not of unreduced $\psi_n$. The method has no numerator/denominator height box and no finite-prime search cutoff. Every reconstructed rational point is checked using the exact rational group law from the torsion pilot.

### 2.3 What is independently implemented

The new method does not call PARI/GP, SageMath, LMFDB, or the Cremona `ecdata` files. SymPy is used only for exact symbolic polynomial operations and rational-root factorization; the short-model conversion, division-polynomial recurrence, point recovery, general-Weierstrass group law, subgroup generation, and invariant-factor calculation are explicit in the repository code.

The final exact invariant-factor sequence and group order are compared to the PARI result already recorded in PR #10. A difference is retained as a method discrepancy and prevents the affected collision pair from being classified. It is never silently reconciled.

## 3. Frozen computation inputs and outputs

For each of the 78 target curves the machine-readable report records:
- original curve label, isogeny class, and PR #10 PARI structure/order;
- short-model coefficients and exact coordinate transformation;
- for each allowed element order: division-polynomial degree, coefficient count, SHA-256 of the exact coefficient sequence, and every rational root with multiplicity;
- every recovered rational torsion point and its exact order;
- generated subgroup order and invariant factors;
- exact agreement/disagreement with the PR #10 PARI result.

The report then revisits all 49 previously unresolved collision pairs. For a target curve it uses the new exact certificate; for one of the 20 already-certified counterparts it reuses the PR #10 independent certificate. The pair status is:
- `SEPARATED`: both endpoints are independently certified and their invariant-factor sequences differ;
- `NOT_SEPARATED`: both endpoints are independently certified and their invariant-factor sequences agree; or
- `UNRESOLVED`: either endpoint lacks a complete matching certificate, including any exact-vs-PARI discrepancy.

No separation outcome is assumed.

## 4. Reproducibility

From the repository root:
~~~bash
python -m pip install -r requirements/acsc_torsion_certification.txt
python -m unittest discover -s tests -p 'test_acsc_torsion_exact.py' -v
python tools/certify_acsc_torsion_exact.py \
  --target-scope data/ACSC-TORSION-002/target_scope.json \
  --output reports/ACSC-TORSION-002/independent_torsion_certification.json
~~~

SymPy is pinned to 1.14.0. The workflow is defined in `.github/workflows/acsc-torsion-exact.yml`. It verifies the target hashes and prior frozen cohort, runs the exact arithmetic regression tests, computes all 78 exact subgroups, classifies the 49 target pairs, validates output counts, and uploads the JSON report. A successful manual `workflow_dispatch` run uploads the report artifact but does not commit it. An eligible same-repository pull-request run commits the regenerated report to the PR branch only when the report differs from the tracked file; an unchanged report is left untouched.

## 5. Decision boundary and non-claims

This experiment is limited to the 78 PR #10 unresolved curves and the 49 PR #10 unresolved collision pairs. It does not:
- alter the ACSC v0.1 signature;
- presume any collision pair is separated;
- infer global injectivity from a finite cohort;
- recalculate or replace the source LMFDB snapshot or PR #7 collision report;
- evaluate Tamagawa numbers, local reduction data, regulators, or periods; or
- establish a physical, cosmological, or geometric correspondence.

This exact certification run is complete: all 78 target curves agree with the prior PARI results, with zero exact-versus-PARI disagreements. The 49 formerly unresolved pairs are classified as 22 SEPARATED and 27 NOT_SEPARATED, with zero unresolved. Combined with the 62 pairs already classified by PR #10, the full 111-pair torsion baseline is 22 separated, 89 not separated, and zero unresolved. The next prospective candidate is specified in theories/ACSC/ACSC_TAMAGAWA_LOCAL_REDUCTION_PROTOCOL_v0.1.md; this document's target cohort and report remain unchanged.

## 6. References

1. D. Husemöller, *Elliptic Curves*, section on division polynomials (short-Weierstrass initial values, recurrences, and multiplication maps): https://www.sas.rochester.edu/mth/sites/doug-ravenel/otherpapers/Husemoller.pdf
2. J. H. Silverman, *The Arithmetic of Elliptic Curves*, Chapter III, §3 (divisors and roots of division polynomials): https://www.pdmi.ras.ru/~lowdimma/BSD/Silverman-Arithmetic_of_EC.pdf
3. SymPy 1.14 documentation, polynomial domains over $\mathbb Q$: https://docs.sympy.org/latest/modules/polys/domainsref.html
4. Mazur's theorem on rational torsion, as summarized in the LMFDB reliability notes for elliptic curves over $\mathbb Q$: https://www.lmfdb.org/knowledge/show/rcs.rigor.ec.q
