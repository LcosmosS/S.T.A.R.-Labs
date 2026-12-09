# ACSC arithmetic invariant-refinement protocol v0.1

**Status:** Proposed research protocol; no candidate refinement has yet been validated or added to the ACSC signature.  
**Date:** 2026-12-09  
**Domain:** Elliptic curves over $\mathbb Q$, represented by rational-isomorphism classes.

## 1. Research question

The next ACSC question is not whether an arbitrary extra coordinate can split the 111 observed four-coordinate collisions. It is:

> Which additional arithmetic invariant can distinguish rational-isomorphism classes while remaining mathematically well-defined and independently verifiable?

Let the existing v0.1 core map be denoted by

$$
\mathcal A_0(E)=\left(N_E,\lvert\Delta_E^{\min}\rvert,j(E),r(E)\right).
$$

A candidate refinement is a map $I$ on rational-isomorphism classes. It is eligible for a future signature only after two separate requirements have been met:

1. **Invariance:** $E\simeq_{\mathbb Q}E'$ implies $I(E)=I(E')$, with every normalization and encoding specified.
2. **Verifiability:** the value can be reproduced from identified inputs by a documented computation and an independent check.

Only after those gates pass should the candidate be tested for discriminatory power on non-isomorphic curves with equal $\mathcal A_0$ values. Passing an invariance test does not imply that the invariant separates any pair, let alone that the augmented signature is globally injective.

The motivating finite-cohort result is recorded in [PR #7](https://github.com/LcosmosS/S.T.A.R.-Labs/pull/7): the observed 5,113-class pilot has 111 exact four-coordinate collision pairs. This is a finite-snapshot result, not a statement about global fiber cardinalities or catalog completeness. The protocol below does not expand that evidentiary scope.

## 2. Governing rules

1. Keep the v0.1 signature, its weights, the frozen pilot data, and the original collision audit unchanged.
2. Evaluate candidates in the order specified in Section 3. Do not run a broad coordinate search or tune a candidate against the 111 pairs.
3. Specify a candidate as a mathematical object before computing it. Record its codomain, canonical encoding, domain, conventions, and missing-value policy.
4. Do not use model-dependent quantities as signature coordinates unless the coordinate is normalized to a rational-isomorphism invariant.
5. Treat unavailable, uncertified, or numerically uncontrolled values as unresolved. Never substitute zero, an inferred value, or a convenient default.
6. Preserve negative outcomes. A candidate that fails invariance or cannot be independently reproduced is not eligible for signature inclusion.
7. Keep mathematical proof, implementation tests, author-executed computation, independent verification, and finite-cohort separation as distinct evidence statuses.

## 3. Ordered candidate queue

### 3.1 First: rational torsion subgroup structure

For an elliptic curve $E/\mathbb Q$, define

$$
T(E)=E(\mathbb Q)_{\mathrm{tors}}.
$$

The candidate coordinate is the **abstract finite abelian group structure**, encoded canonically by its invariant factors, not a list of point coordinates. For a rational elliptic curve the structure can be recorded as the trivial group, one cyclic factor, or two cyclic factors with the first dividing the second. Trivial factors are omitted.

A $\mathbb Q$-isomorphism induces a group isomorphism on rational points and therefore an isomorphism on the torsion subgroups. Consequently, the abstract group structure is the natural invariant to test. A torsion generator's coordinates are representative-dependent and must not be used as the coordinate.

**Required verification:**
- Compute the torsion subgroup and canonical invariant-factor structure from the curve, not merely by copying a database field.
- Cross-check the result with a second implementation or an independent exact algorithm.
- Apply rational Weierstrass changes of variables to the same curve and confirm that the encoded abstract group is unchanged.
- Record whether the verifier proves the complete torsion subgroup, rather than only finding some torsion points.

The LMFDB inventory documents the rational-curve fields for torsion order, torsion structure, and torsion generators. Its data-reliability notes describe the use of rigorous algorithms for torsion computations. These are useful implementation references, not substitutes for the invariance argument or an independent verifier.

### 3.2 Second: Tamagawa numbers and local reduction information

For each prime $p$, let $E/\mathbb Q_p$ denote the local curve and let $\Phi_{E,p}$ be the component group of its Néron model. The local Tamagawa number is

$$
c_p(E)=\lvert\Phi_{E,p}(\mathbb F_p)\rvert
      =[E(\mathbb Q_p):E^0(\mathbb Q_p)],
$$

where $E^0(\mathbb Q_p)$ is the subgroup with nonsingular reduction.

The candidate should be a finite prime-indexed local-data map over the bad-reduction primes, for example

$$
p\longmapsto
\bigl(\text{reduction type}_p,\text{Kodaira symbol}_p,c_p(E),f_p\bigr),
$$

where $f_p$ is the local conductor exponent. The exact tuple must be fixed before acquisition. Its prime support and ordering must be canonical; do not truncate the prime list or encode the local data as an arbitrary unlabelled vector. A separately defined product $\prod_p c_p(E)$ may be reported, but it must not replace the prime-indexed data in the first screening.

A $\mathbb Q$-isomorphism induces an isomorphism over every completion $\mathbb Q_p$. The corresponding local Néron models and component groups are therefore the objects whose invariance must be made explicit in the proof. Local reduction information must be computed after local minimalization; raw coefficients from an arbitrary Weierstrass equation are not invariant data.

**Required verification:**
- Identify every bad prime from the frozen curve and verify the prime support.
- Compute the reduction type, Kodaira symbol, conductor exponent, and Tamagawa number using a documented local algorithm such as Tate's algorithm.
- Cross-check the local data independently, including at $p=2$ and $p=3$.
- Transform to rationally isomorphic models and verify that the canonical prime-indexed data agree.
- Keep local minimal-model coefficients as provenance, not as signature values.

The Sage local-data reference documents the reduction type, local minimal model, Tamagawa number, Kodaira symbol, and conductor exponent returned by its elliptic-curve local-data routines.

### 3.3 Third: Néron–Tate regulator

Let $r=\operatorname{rank}E(\mathbb Q)$, and let $P_1,\ldots,P_r$ be a $\mathbb Z$-basis of the free group $E(\mathbb Q)/E(\mathbb Q)_{\mathrm{tors}}$. Define the Néron–Tate pairing by

$$
\langle P,Q\rangle
=\frac12\left(
\widehat h(P+Q)-\widehat h(P)-\widehat h(Q)
\right),
$$

and the regulator by

$$
\operatorname{Reg}(E/\mathbb Q)
=\left|\det\bigl(\langle P_i,P_j\rangle\bigr)_{1\leq i,j\leq r}\right|.
$$

The determinant is independent of the chosen $\mathbb Z$-basis: a basis change by $U\in\operatorname{GL}_r(\mathbb Z)$ changes the Gram determinant by $\det(U)^2=1$.

**Zero-rank convention:** when $r=0$, define the regulator to be $1$, the determinant of the empty matrix. This convention must be stated in the stored record and used consistently. If the rank is unresolved, or a full basis of the free Mordell–Weil group has not been certified, the regulator is unresolved; it must not be assigned the zero-rank value.

A rational isomorphism transports rational points and the canonical height pairing. The proof record must make this functoriality and the basis-independence argument explicit for the implementation's chosen conventions.

**Required verification:**
- Establish the rank and a complete Mordell–Weil basis, or mark the regulator unresolved.
- Store the basis certificate, height-pairing method, precision, and numerical error bound.
- Recompute the pairing and determinant independently where feasible.
- Test rationally isomorphic models, including a basis change that is not the identity.
- Do not treat an unqualified floating-point database value as a certified regulator.

The LMFDB regulator reference states the determinant definition, its basis independence, and the rank-zero value $1$. The LMFDB reliability notes warn that stored regulator approximations may not have guaranteed precision. The pilot's existing rank policy is not a substitute for independent Mordell–Weil basis certification.

### 3.4 Fourth: real and complex periods

Period data must be normalized by the Néron differential, not by an arbitrary differential attached to an arbitrary model. For a Weierstrass equation

$$
y^2+a_1xy+a_3y=x^3+a_2x^2+a_4x+a_6,
$$

the associated invariant differential is

$$
\omega=\frac{dx}{2y+a_1x+a_3}.
$$

For a global minimal model over $\mathbb Q$, use its minimal Néron differential, which is unique up to sign under the permitted change between global minimal models. The period lattice is

$$
\Lambda_E=
\left\{
\int_\gamma\omega_E:
\gamma\in H_1(E(\mathbb C),\mathbb Z)
\right\}.
$$

The lattice itself is the candidate complex-period object. An ordered pair of complex periods is basis-dependent; if a basis is stored, its change-of-basis equivalence must be explicit. Do not treat an arbitrary basis pair as a canonical coordinate.

For the positive real period, fix the convention

$$
\Omega_E=
\#\pi_0(E(\mathbb R))
\cdot
(\text{smallest positive real period}),
$$

so that the number of real connected components is included. Store the component count and the differential convention with the value. This agrees with the reviewed LMFDB description of the real period of the Néron lattice.

**Required verification:**
- Reduce each representative to a global minimal model and record its minimal differential.
- Confirm that rationally isomorphic representatives yield the same Néron lattice, allowing the sign change of the differential and changes of integral homology basis.
- Confirm that the real-period convention includes the correct real-component factor.
- Recompute the periods independently with precision and error bounds; do not mix periods for arbitrary nonminimal models with Néron periods.
- Keep the real scalar $\Omega_E$ and the complex lattice $\Lambda_E$ as distinct candidate objects until their separate encodings are fixed.

The LMFDB period-lattice reference explicitly notes the model dependence of a general Weierstrass period lattice and defines the Néron lattice using a global minimal model. This normalization is essential to the proposed invariance test.

## 4. Invariance gate: required protocol for every candidate

Every candidate follows the same sequence. No candidate advances directly from a database field to a signature coordinate.

### Gate I — mathematical definition

Publish:
- The exact domain and codomain.
- The mathematical definition, including prime support, basis conventions, differential normalization, and exceptional cases.
- The canonical encoding used for equality comparisons.
- The expected transformation law under a rational change of Weierstrass variables.
- A proof that the encoded value is constant on each $\mathbb Q$-isomorphism class.

A numerical equality on a sample is not a proof of invariance.

### Gate II — representative-invariance tests

For each selected curve, construct multiple rationally isomorphic Weierstrass representatives using admissible changes of variables

$$
x=u^2x'+r,\qquad
y=u^3y'+su^2x'+t,
\qquad u\in\mathbb Q^\times,\quad r,s,t\in\mathbb Q.
$$

Include transformations with nonintegral rational parameters, transitions to and from nonminimal models, and representative cases with extra automorphisms. Canonicalize the output before comparing it. A mismatch is a failed invariance test until explained by a corrected definition; it must not be hidden by rounding or by silently changing the coordinate.

### Gate III — independent computation

For every value, record:
- Source and source-version identifiers.
- Exact input model and rational-isomorphism witness.
- Primary computation method and software version.
- Independent verifier and method.
- Exactness status or numerical precision and certified error interval.
- Missing, unresolved, or failed status and its reason.

A second read of the same precomputed database field is not independent verification.

### Gate IV — finite-cohort discrimination

Only candidates that pass Gates I–III are tested against the 111 exact collision pairs recorded in PR #7.

For each candidate report:
- Number of pairs with equal candidate values.
- Number separated by the candidate.
- Number unresolved because of missing or uncertified data.
- Any disagreement between independent verifiers.
- Whether a separation is caused by the candidate itself or by an encoding/normalization defect.

This is a finite-cohort diagnostic only. Separating all 111 pairs would not prove global injectivity. Failing to separate a pair would be retained as a negative result, not used as a reason to invent a different coordinate after inspecting that pair.

## 5. Machine-readable candidate record

Each candidate should have a versioned record with at least these fields:

| Field | Required content |
|---|---|
| Candidate ID | Stable identifier and definition version |
| Mathematical object | Exact definition and domain |
| Canonical encoding | Equality-comparison representation |
| Invariance argument | Proof reference and transformation law |
| Proof status | Proved, incomplete, refuted, or unresolved |
| Primary computation | Algorithm, software/version, and inputs |
| Independent verification | Separate method and result |
| Precision/certificate | Exact certificate or rigorous numerical interval |
| Missingness | Count and reason for unresolved values |
| Representative tests | Number of transformed representatives and mismatches |
| Collision-pair result | Separated, equal, and unresolved counts out of 111 |
| Disposition | Eligible for future signature, revise, or reject |

The machine-readable record should not collapse these statuses into one Boolean pass flag. In particular, a candidate can be mathematically invariant but computationally unresolved, or independently reproducible but non-discriminating on the observed collision set.

## 6. Decision rule and immediate next deliverable

A candidate may be considered for a future augmented signature only when:
1. Its mathematical definition is fixed.
2. Rational-isomorphism invariance is proved for the encoded object.
3. Representative-invariance tests pass.
4. Independent computation agrees under the declared exactness or precision standard.

Discriminatory performance is then reported separately. A candidate that passes invariance but separates none of the 111 observed pairs remains a valid invariant but is not a successful discriminator for this finite-cohort problem.

**The next executable milestone is the torsion-subgroup pilot.** Its deliverables should be:
- A short invariance lemma for the abstract group $E(\mathbb Q)_{\mathrm{tors}}$ and its canonical invariant-factor encoding.
- A fixed test set of rationally isomorphic Weierstrass representatives.
- Two independently obtained torsion-structure computations for each test class.
- A machine-readable result file with source hashes, model transformations, verifier outcomes, and unresolved cases.
- A separate table showing how many of the 111 existing collision pairs are separated, equal, or unresolved.

Do not append torsion to $\mathcal A_0$ in this milestone. The milestone is complete when the candidate has an auditable invariance and verification record, whether or not it separates any collision pair. Tamagawa/local data, regulator, and periods remain queued in that order.

## 7. Non-claims

This protocol does not:
- Add any coordinate to the ACSC v0.1 signature.
- Claim that the four candidate families are already implemented or independently verified.
- Claim that the candidates separate the 111 observed collision pairs.
- Establish global injectivity, global fiber cardinalities, or catalog completeness.
- Promote database fields, numerical approximations, or internal test results to mathematical proofs.
- Establish an ACSC geometric, cosmological, or physical correspondence.

## 8. References and implementation documentation

The following references provide reviewed definitions, database field descriptions, or computational documentation. They do not replace the protocol's proof and independent-verification requirements.

1. [LMFDB elliptic-curve database inventory](https://github.com/LMFDB/lmfdb-inventory/blob/master/db-elliptic_curves.md) — torsion order, torsion structure, and torsion generators fields.
2. [LMFDB reliability of elliptic-curve data over $\mathbb Q$](https://www.lmfdb.org/knowledge/show/rcs.rigor.ec.q) — rank, torsion, generator, and precision qualifications.
3. [Sage reference: local data for elliptic curves](https://sporadic.stanford.edu/reference/arithmetic_curves/sage/schemes/elliptic_curves/ell_local_data.html) — reduction type, local minimal model, Tamagawa number, Kodaira symbol, and conductor exponent.
4. [LMFDB regulator of an elliptic curve](https://www.lmfdb.org/knowledge/show/ec.q.regulator) — Néron–Tate pairing, regulator determinant, basis independence, and rank-zero convention.
5. [LMFDB period lattice of an elliptic curve](https://www.lmfdb.org/knowledge/show/ec.q.period_lattice) — invariant differential, model dependence, Néron lattice, and real-period normalization.
