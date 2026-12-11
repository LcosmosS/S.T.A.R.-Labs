# ACSC-TAMAGAWA-001 — Exact local reduction and Tamagawa invariant screen

**Protocol ID:** ACSC-TAMAGAWA-001  
**Version:** 0.1  
**Status:** Proposed prospective protocol; target scope pinned; no local computation run  
**Research track:** Arithmetic–Cosmic Structure Conjecture (ACSC)  
**Domain:** Elliptic curves over \(\mathbb Q\), represented by rational-isomorphism classes

## 1. Research question

Does the prime-indexed local reduction package consisting of Kodaira symbol, reduction class (including split or nonsplit multiplicative reduction), and Tamagawa number distinguish any of the 111 exact four-coordinate collision pairs from the frozen ACSC-EXP-COLLISION-001 cohort, beyond the separations already supplied by the rational torsion subgroup?

This is a finite-cohort invariant screen. It is not a search for a coordinate that makes a desired pair separate, and it does not authorize changing the ACSC v0.1 signature.

The completed torsion screen provides the fixed baseline:

- 111 original core-signature collision pairs;
- 22 pairs separated by rational torsion structure;
- 89 pairs with equal certified rational torsion structures;
- zero unresolved torsion pairs after ACSC-TORSION-002.

The local candidate will be reported both on the full set of 111 original pairs and incrementally on the 89 pairs not separated by torsion.

## 2. Mathematical definitions

Let \(E/\mathbb Q\) be an elliptic curve and let \(p\) be a rational prime of bad reduction. Let \(\mathcal E_p\) be the Néron model over \(\mathbb Z_p\), and let \(\Phi_{E,p}\) be its component group over \(\mathbb F_p\).

The local Tamagawa number is

\[
c_p(E)=\#\Phi_{E,p}(\mathbb F_p)
      =[E(\mathbb Q_p):E^0(\mathbb Q_p)],
\]

where \(E^0(\mathbb Q_p)\) is the subgroup of points with nonsingular reduction.

Let:

- \(\kappa_p(E)\) be the Kodaira symbol of the locally minimal model;
- \(\rho_p(E)\) be the reduction class, encoded as exactly one of **additive**, **split_multiplicative**, or **nonsplit_multiplicative**;
- \(c_p(E)\) be the Tamagawa number above.

For the bad-prime set

\[
B(E)=\{p:p\mid N_E\},
\]

define the candidate local invariant map

\[
\mathcal L(E)=
\left(
  \bigl(p,\kappa_p(E),\rho_p(E),c_p(E)\bigr)
\right)_{p\in B(E)},
\]

with primes in strictly increasing order. The prime label is part of every tuple. No truncation, prime-free positional vector, or lossy aggregation is permitted.

The primary candidate is the full prime-indexed tuple. The product \(\prod_{p\in B(E)}c_p(E)\) may be reported as a descriptive secondary statistic, but it is not the primary candidate and cannot replace the tuple.

### 2.1 Redundant quantities retained as consistency checks

The local conductor exponent and minimal-discriminant valuation are

\[
f_p(E)=v_p(N_E),\qquad
\delta_p(E)=v_p(|\Delta_E^{\min}|).
\]

They must be recorded and checked against the frozen core data and both computational implementations. They are **not** treated as new signature coordinates: they are exactly the prime valuations of conductor and absolute minimal discriminant already present in the v0.1 core signature.

This distinction prevents the experiment from repeating the earlier valuation-only local refinement, which cannot distinguish two members of an existing collision pair because those members already have the same \(N_E\) and \(|\Delta_E^{\min}|\).

### 2.2 Rational-isomorphism invariance

**Lemma (invariance of the prime-indexed local reduction package).**  
Suppose \(E,E'/\mathbb Q\) are rationally isomorphic elliptic curves. The isomorphism extends by base change to an isomorphism over every \(\mathbb Q_p\). It therefore identifies their local elliptic curves, locally minimal reduction data, Néron models, and component groups. Consequently, for every prime \(p\), the Kodaira symbol, reduction class (including split/nonsplit multiplicative status), and Tamagawa number agree. The bad-prime support also agrees.

Thus \(\mathcal L(E)=\mathcal L(E')\). The model coefficients of a particular local minimal equation are provenance, not invariant signature coordinates.

The computational representative tests below check the implementation of this invariant package; they do not replace the mathematical invariance argument.

## 3. Frozen cohort and provenance

The target is pinned in data/ACSC-TAMAGAWA-001/target_scope.json. It reuses the exact cohort from data/ACSC-TORSION-001/representative_cohort.json; it does not reacquire or expand the database snapshot.

The frozen scope is:

| Item | Count |
|---|---:|
| Source LMFDB snapshot records | 5,113 |
| Original exact core-collision pairs | 111 |
| Distinct rational-isomorphism classes in those pairs | 222 |
| Fixed Weierstrass representatives per class | 3 |
| Total representative models | 666 |

The cohort file and its SHA-256, Git blob object ID, source snapshot hash, source snapshot blob object ID, fiber-report hash, fiber-report blob object ID, and completed torsion-report blob object IDs are pinned in target_scope.json. The target scope also enumerates the exact 111 pair IDs and 222 curve labels.

Each class uses the transformation set already fixed by ACSC-TORSION-001:

| Representative | \(u\) | \(r\) | \(s\) | \(t\) |
|---|---:|---:|---:|---:|
| identity | \(1\) | \(0\) | \(0\) | \(0\) |
| integral translation | \(1\) | \(1\) | \(0\) | \(0\) |
| rational affine | \(2\) | \(1/3\) | \(-1/2\) | \(2/5\) |

using

\[
x=u^2x'+r,\qquad
y=u^3y'+su^2x'+t.
\]

The exact transformed \(a\)-invariants must be generated from the frozen input models and these parameters. No alternative transformations may be selected after examining local-data outcomes.

**No live LMFDB query is performed.** The original snapshot, collision report, torsion reports, and frozen representative cohort are read-only inputs. A source-hash mismatch is fatal and prevents computation.

## 4. Fixed computational methods

Every one of the 222 curve classes is processed at every bad prime for all three fixed representatives (666 models total). Local minimalization is performed at each prime before local data are interpreted. Input models need not themselves be locally minimal.

### 4.1 Primary implementation — SageMath rational-field local data via PARI

The first implementation attempted SageMath's generic Tate path as originally proposed. In SageMath 10.10 that path fails over the rational field: the implementation attempts to call a uniformizer method on `QQ` during Tate's algorithm. This was reproduced on the fixed rational-affine representatives at $p=2$ and $p=3$. The generic path is therefore not used by the executable implementation. This is a documented implementation adjustment discovered before the cohort run; it does not alter the mathematical candidate tuple, the frozen cohort, or the pair-level decision rule.

Use SageMath's rational-field local-data interface with the PARI implementation explicitly selected:

~~~python
data = E.local_data(p, algorithm="pari", proof=True)
~~~

For $E/\mathbb Q$, Sage's `pari` branch calls PARI's `ellglobalred` implementation of Tate's algorithm. This route accepts rational Weierstrass models, including the fixed nonintegral rational-affine representatives. The selected algorithm is recorded in every machine-readable result. This is **not** described as a Sage-generic Tate computation.

For every bad prime record:

- bad_reduction_type();
- kodaira_symbol();
- tamagawa_number();
- conductor_valuation();
- discriminant_valuation();
- minimal_model().

For canonical encoding, map Sage's bad-reduction type values $+1,-1,0$ to **split_multiplicative**, **nonsplit_multiplicative**, and **additive**, respectively.

### 4.2 Independent implementation — Magma local information

Cross-check the same models and primes with Magma's rational elliptic-curve local-information routines:

- LocalInformation(E,p), recording its prime, minimal-discriminant valuation, conductor exponent, Tamagawa number, Kodaira symbol, split flag, and returned local minimal model;
- ReductionType(E,p), retaining the documented distinction among good, additive, split multiplicative, and nonsplit multiplicative reduction.

For multiplicative reduction, the split/nonsplit value is a required part of the candidate tuple because a Kodaira symbol \(I_n\) alone does not distinguish split from nonsplit multiplicative reduction. For additive reduction, encode the reduction class as **additive**; do not interpret Magma's split flag as a split/nonsplit additive classification.

SageMath's explicit PARI-backed rational local-data route and Magma's local-information routines are distinct software implementations of local reduction algorithms. Record the exact SageMath and Magma release/build identifiers, runtime environment, and command/API path used. A missing Magma result, failed computation, or disagreement is **UNRESOLVED** for that model/prime; do not silently substitute a database field or a second call to the same backend.

The software versions must be included in the machine-readable result. The implementation PR must pin the actual executable environment before the first prospective execution.

## 5. Required verification gates

### Gate I — source and cohort integrity

- Verify every pinned Git blob object ID and SHA-256 available in target_scope.json.
- Verify that the cohort contains exactly 111 pair IDs, 222 unique labels, and the expected three transformations.
- Verify each pair has two distinct labels and each label occurs in exactly one target pair.
- Verify the source curve coefficients and core-signature fields against the pinned cohort.
- Stop before computation on any mismatch.

### Gate II — bad-prime support and local consistency

For each rational-isomorphism class:

1. Factor \(N_E\) and \(|\Delta_E^{\min}|\) exactly.
2. Verify that their prime supports agree.
3. Compute local data at every prime in that complete support; no prime may be sampled or omitted.
4. Check that the local conductor exponent equals \(v_p(N_E)\) and the local minimal-discriminant valuation equals \(v_p(|\Delta_E^{\min}|)\).
5. Include \(p=2\) and \(p=3\) whenever they are in the support; they receive no special exclusion or weaker verification.
6. Treat a support mismatch, missing local prime, unexpected good-reduction classification at a bad prime, or failed valuation check as an unresolved integrity result.

The \(f_p\) and \(\delta_p\) checks establish consistency with source invariants. They are not counted as new discrimination.

### Gate III — representative invariance

For each of the 222 classes, compare the canonical local tuples from the identity, integral-translation, and rational-affine representatives at every bad prime. Verify that:

- the bad-prime support is identical;
- Kodaira symbols agree;
- reduction classes, including multiplicative splitting, agree;
- Tamagawa numbers agree;
- the two implementations agree on all candidate fields;
- local minimal-model coefficients may differ and are retained only as provenance.

A mismatch is a failed representative-invariance check and prevents the affected curve from supplying a certified candidate value. It must not be repaired by rounding or by dropping the prime or field that disagrees.

### Gate IV — independent implementation agreement

For each representative and bad prime, compare Sage/PARI and Magma results after canonical encoding. Record field-level differences, not only a single Boolean. Require agreement on the candidate tuple and on the \(f_p,\delta_p\) consistency checks.

A software disagreement, unavailable engine, or missing field remains **UNRESOLVED**. No majority vote or database fallback is allowed.

### Gate V — finite-cohort discrimination

Only after Gates I–IV pass for both endpoints may a pair be classified using \(\mathcal L\). Compare the full prime-indexed canonical tuples exactly.

For every original collision pair, report:

- local-only status: **SEPARATED**, **NOT_SEPARATED**, or **UNRESOLVED**;
- differing local primes and fields, when separated;
- the pre-existing torsion status;
- incremental status after torsion;
- joint status for the core signature, torsion, and local package.

The joint outcome must distinguish:
- **SEPARATED_BY_TORSION**: the pair was already separated by the certified torsion coordinate;
- **SEPARATED_BY_LOCAL_AFTER_TORSION**: torsion values agree but the local package differs;
- **NOT_SEPARATED_BY_EITHER**: both torsion and local package agree;
- **UNRESOLVED**: neither of the preceding conclusions is justified.

The local-only result is reported independently of the joint result. Thus a pair already separated by torsion does not inflate the number of pairs newly separated by Tamagawa/local data.

## 6. Machine-readable output contract

The implementation must produce:

reports/ACSC-TAMAGAWA-001/local_reduction_tamagawa_report.json

The report must be deterministic JSON, with no floating-point values, and contain at least:

| Section | Required contents |
|---|---|
| protocol | protocol ID/version, status, runner version |
| provenance | target-scope path and SHA-256, cohort/snapshot/fiber/torsion source hashes and blob IDs |
| environment | SageMath and Magma versions/builds, Python/runtime and platform identifiers |
| scope | exact pair count, curve count, transformation count, bad-prime total |
| curves | label, isogeny class, exact input a-invariants, core signature, torsion structure/status, bad primes |
| representatives | representative ID, exact transformed a-invariants, per-prime results from both engines, local minimal models as provenance, field-level agreement, invariance status |
| collision_pair_results | pair ID and labels, local-only result, differing primes/fields, torsion status, incremental result, joint result |
| summary | counts of representative passes/failures/unresolved, engine agreements/disagreements/unavailable, local-only pair statuses, incremental pair statuses, joint statuses |
| non_claims | explicit finite-cohort and physical-interpretation limitations |

Canonical encodings:

- primes: positive integers, strictly increasing;
- invariant factors and Tamagawa numbers: exact integers;
- Kodaira symbols and reduction classes: canonical strings;
- Weierstrass coefficients and any rational quantities: reduced rational strings;
- absent or uncertified information: explicit status and reason, never a fabricated numerical default.

The report must include every target pair exactly once. Its summary counts must reconcile with the 111 pair records. The summary must keep three distinct measures: cross-engine verified local-only classifications, cross-engine verified incremental classifications among the 89 torsion-unseparated pairs, and the joint core-plus-torsion-plus-local classification. Sage/PARI-only and Magma-only diagnostic classifications must also be reported separately and explicitly marked as single-engine diagnostics. The full prime-indexed local tuples must be retained; a product of Tamagawa numbers alone is insufficient.

## 7. Decision rule and next steps

The experiment is complete only when:

1. all input provenance checks pass;
2. the mathematical invariance lemma and fixed tuple are recorded;
3. all 666 representative models have been processed or explicitly marked unresolved;
4. all local data at every bad prime have field-level cross-engine outcomes;
5. all 111 collision pairs have exactly one local-only and one joint classification;
6. the report's counts reconcile exactly with its records.

A candidate that is invariant and independently reproduced but separates no pairs remains a valid local invariant and a negative discrimination result for this finite cohort. It is not discarded or retuned.

No value is appended to \(\mathcal A_0\) or to a proposed augmented signature by this experiment. Any later signature proposal requires a separate, explicit decision supported by the complete invariance and verification record. Regulators and periods remain downstream candidates; they are not part of this protocol.

## 8. Non-claims

This experiment does not:

- prove global injectivity of the v0.1 signature or any augmented signature;
- determine global fiber cardinalities over all elliptic curves over \(\mathbb Q\);
- establish completeness of any catalog beyond the qualifications of the frozen source snapshot;
- prove an arithmetic-to-geometric, arithmetic-to-cosmological, or physical correspondence;
- validate GLMPCT, ECC, RTCH, or a unified S.T.A.R. theory;
- add Tamagawa or local reduction data to the ACSC signature;
- substitute conductor exponents or minimal-discriminant valuations for new local information;
- claim independent Magma replication before the run is actually completed.

## 9. References and implementation documentation

1. [SageMath 10.10 reference: Local data for elliptic curves over number fields](https://doc.sagemath.org/html/en/reference/arithmetic_curves/sage/schemes/elliptic_curves/ell_local_data.html) — Tate's algorithm, Tamagawa numbers, Kodaira symbols, conductor exponents, the **pari** versus **generic** algorithm selection, and proof control.
2. [Magma Handbook: Curves over the Rationals — Local Invariants](https://docs.magma-maths.org/ArithmeticGeometry/EllipticCurvesOverQAndNumberFields/intro-2.html) — **BadPrimes**, **TamagawaNumber**, **LocalInformation**, and **ReductionType**.
3. J. Tate, "Algorithm for determining the type of a singular fiber in an elliptic pencil," in *Modular Functions of One Variable IV*, Lecture Notes in Mathematics 476 (1975).
4. J. H. Silverman, *The Arithmetic of Elliptic Curves*, Chapter IV, §9.
## 10. Implementation and reproducibility

The reference implementation is:

- Python/Sage orchestration: `tools/run_acsc_tamagawa.py`;
- Magma batch adapter template: `tools/acsc_tamagawa_magma.template.m`;
- exact regression tests: `tests/test_acsc_tamagawa.py`;
- GitHub Actions workflow: `.github/workflows/acsc-tamagawa.yml`;
- machine-readable output: `reports/ACSC-TAMAGAWA-001/local_reduction_tamagawa_report.json`.

Run the regression suite and Sage computation from the repository root with SageMath 10.10:

~~~bash
sage -python -m unittest discover -s tests -p 'test_acsc_tamagawa.py' -v
sage -python tools/run_acsc_tamagawa.py \
  --target-scope data/ACSC-TAMAGAWA-001/target_scope.json \
  --output reports/ACSC-TAMAGAWA-001/local_reduction_tamagawa_report.json
~~~

For the independent Magma path, install and license Magma separately and make its executable available on `PATH`, or set `MAGMA_EXECUTABLE` to its command. The runner generates a batch input from the frozen cohort and invokes `LocalInformation(E,p)` and `ReductionType(E,p)`. Magma's local minimal models are retained as provenance. The repository does not distribute Magma or its license.

The workflow runs SageMath 10.10 and the regression tests on every relevant same-repository pull request with `contents: read` permissions and checkout credentials disabled. It generates a fresh JSON report in the runner temporary directory, compares the full deterministic JSON with the committed report, and uploads the generated report as a workflow artifact. It does not write to repository refs or use a Contents API write token. The report path is included in the pull-request path filter; therefore a report-only change is also validated. If the committed report differs from the fresh output, the check fails and the artifact provides the exact report to commit in a subsequent reviewed change.

The workflow invokes Magma when a licensed executable is available. When Magma is genuinely unavailable, the workflow accepts only a Sage-complete **partial Sage/PARI diagnostic report** using `--allow-missing-magma`: it records Magma as unavailable, classifies local-only and incremental local outcomes as `UNRESOLVED`, and does not claim cross-engine agreement. The 22 pairs already separated by certified torsion remain `SEPARATED_BY_TORSION`; the remaining 89 joint outcomes stay unresolved until Magma verification is supplied. Failed Sage computations or a failed configured Magma execution/parser cause the workflow to fail.

The runner verifies the protocol-pinned target-scope blob ID, all frozen-source Git blob IDs and raw SHA-256 values, all source rows and fiber-pair reconstruction, and both completed torsion reports before computation. The report records a content-based SHA-256 fingerprint over the runner, Magma template, and protocol. A stale report therefore cannot be mistaken for the output of modified implementation files. The JSON is published atomically and contains no floating-point arithmetic. The report is a finite-cohort result only; it does not modify the ACSC signature.
