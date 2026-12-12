# S.T.A.R. Labs Research Roadmap

**Version:** 1.0  
**Status:** Initial plan; milestones are revised when mathematical findings justify revision

## Guiding sequence

The project advances from established mathematics to precise constructions, then to derivations, verification, and empirical investigation.

The phases below describe dependencies and deliverables. They are not external approval gates. The principal investigator may work on independent tracks in parallel when their prerequisites are satisfied.

## Phase 0 — Project definition

**Objective:** Establish a stable, compact scientific and operational baseline.

Deliverables:

- Research Charter.
- Mathematical Foundations document.
- Notation and Conventions standard.
- A concise roadmap.
- A small claim register introduced when the first formal claims are ready to be recorded.

Completion criteria:

- The project distinguishes mathematical results, assumptions, conjectures, models, predictions, and empirical findings.
- Each theory track has a defined scope.
- Repository and licensing rules are explicit.
- No scientific claim is promoted by software status alone.

## Phase 1 — Shared mathematical foundations

**Objective:** Establish the mathematics required by the proposed theories without assuming those theories.

Work areas:

1. Elliptic curves over number fields, with initial emphasis on the rationals.
2. Weierstrass models and arithmetic invariants.
3. Isomorphism, isogeny, and equivalence relations.
4. Smooth manifolds, metrics, connections, and curvature.
5. Differential forms, de Rham cohomology, and characteristic classes.
6. Variational calculus, field equations, conservation laws, and dimensional analysis.
7. Metric spaces, persistent homology, and statistical inference.

Deliverables:

- Formal definitions and notation.
- A reference bibliography tied to individual topics.
- Small symbolic or numerical checks for elementary identities.
- A list of unresolved mathematical prerequisites.

Completion criteria:

- Terms used in theory documents have unambiguous meanings.
- Model-dependent quantities are distinguished from invariant quantities.
- Sign, unit, and normalization conventions are declared wherever needed.

## Phase 2 — Independent theory formalization

The four theory tracks are developed as separate mathematical programs.

### 2A. ACSC — Arithmetic–Cosmic Structure Conjecture

Primary question: Can specified arithmetic objects be mapped into a well-defined geometric representation, and what properties does that map possess?

Work sequence:

1. Define the arithmetic domain and equivalence relation.
2. Define candidate feature maps and codomains separately.
3. Establish well-definedness and invariance properties.
4. Characterize degeneracy, injectivity, surjectivity, and isogeny behavior.
5. Define any metric on the representation space and quantify distortion.
6. State geometric or observational interpretations only after the mathematical map is fixed.

Initial deliverable: ACSC mathematical specification v0.1.

Current arithmetic-screening sequence: the frozen 5,113-record pilot and 111 core-signature collision pairs have been analyzed; the 222-class rational-torsion screen is complete (22 pairs separated, 89 not separated, zero unresolved). PR #14 completed the dual-algorithm SageMath v0.2 local-reduction screen. PR #15 introduces a standalone exact Python Tate implementation and a pinned Hecke.jl comparison workflow; the full-cohort run has passed with 1,560/1,560 rows per engine and zero cross-engine disagreements. These finite-cohort screens test arithmetic invariants only; no candidate has been added to the ACSC signature, and no geometric or physical correspondence is implied.

### 2B. GLMPCT — Global-to-Local Mapping Paradox Correction Theory

Primary question: Under what conditions are global structures, local representations, and reconstruction procedures consistent?

Work sequence:

1. Define the global and local objects.
2. Define restriction, projection, and reconstruction operators.
3. State the consistency property to be investigated.
4. Identify conditions for existence, uniqueness, stability, and error bounds.
5. Treat correction algorithms as candidate methods, not axioms.

Initial deliverable: GLMPCT mathematical problem statement v0.1.

### 2C. ECC — Entropy Cohomology Conjecture

Primary question: Can a precisely defined entropy-related field or differential form support a nontrivial and mathematically consistent cohomological construction?

Work sequence:

1. Specify the base space, field, differential-form degree, and coefficient structure.
2. Distinguish closedness from exactness.
3. Define the proposed cohomology class and how it is evaluated.
4. Construct positive and negative mathematical examples.
5. Establish whether any coupling to ACSC or RTCH is derived rather than assumed.

Initial deliverable: ECC foundations and candidate-definition comparison v0.1.

### 2D. RTCH — Relativistic Thermodynamic Cohomology

Primary question: Can thermodynamic and geometric structures be coupled through a consistent variational theory that recovers established physics in a defined limit?

Work sequence:

1. Define spacetime, fields, configuration space, and units.
2. Specify a candidate action and boundary terms.
3. Derive the Euler–Lagrange equations.
4. Derive the stress-energy tensor from the same action.
5. Check conservation laws, Bianchi compatibility, signs, and dimensions.
6. Establish the standard-physics recovery limit.
7. Investigate well-posedness and stability before observational fitting.

Initial deliverable: RTCH action and recovery specification v0.1.

## Phase 3 — Explicit theory connections

**Objective:** Determine whether the independently defined theories can be connected.

No integration is presumed. Each proposed bridge must identify:

- The mathematical objects on both sides.
- The map or coupling between them.
- The assumptions required.
- A derivation of the claimed relationship.
- Counterexamples or conditions where the relationship fails.

A unified S.T.A.R. field formulation should be attempted only if the component definitions and couplings are coherent.

## Phase 4 — Physical mechanism investigation

**Objective:** Determine whether any proposed arithmetic or cohomological structure arises from an independently motivated physical theory.

Required sequence:

1. Select a parent physical theory for reasons independent of the desired arithmetic result.
2. Derive a structure-determining principle from that theory.
3. Establish whether an elliptic, modular, or other arithmetic sector arises endogenously.
4. Derive the resulting physical dynamics.
5. Identify observables only after the construction is fixed.
6. Test the mechanism against alternatives and counterexamples.

A failure within a defined search class is a scoped result, not a universal impossibility theorem.

## Phase 5 — Numerical and empirical investigation

**Objective:** Test specified predictions using reproducible methods.

Candidate areas:

- Arithmetic and geometric representation tests.
- Topological data analysis with appropriate metric and selection controls.
- Numerical solutions of derived field equations.
- Cosmological and astronomical comparisons.
- Star-formation-rate prediction with leakage-resistant validation.
- Cross-dataset and out-of-sample tests.

Every confirmatory experiment should specify its data, endpoint, controls, uncertainty treatment, exclusions, and decision rule before examining the relevant outcome.

## Phase 6 — Applications and dissemination

Applications are developed only where their underlying methods are justified.

Potential outputs include:

- STARMAP: visualization and exploration of explicitly identified data and model outputs.
- SFR modeling: an independently evaluated astronomical prediction task.
- SMAT: a possible application to trajectory or mission analysis, contingent on validated physical models.
- Manuscripts, technical reports, datasets, and reproducible software releases.

## Priority rule

At any point, select the next milestone by the highest-leverage unresolved mathematical dependency. Prefer a small, verifiable artifact over a broad speculative expansion.

The ACSC v0.1 mathematical specification and the collision, fiber, and torsion screens are complete for the fixed pilot cohort. The four-coordinate core signature's injectivity is refuted by the stated witness pairs under the stated premises; rational torsion separates 22 of the 111 collision pairs.

ACSC-TAMAGAWA-001 v0.2 is now complete for the fixed cohort under a dual-algorithm Sage check. PARI and Sage's generic Tate implementation agreed on all 1,560 representative/prime rows; all 222 classes passed the three-representative invariance checks. The full local tuple separates 95/111 original collision pairs. Of the 89 pairs not separated by torsion, local data additionally separate 73; 16 are not separated by either torsion or local data; none remain unresolved. The two algorithms are distinct paths within the same SageMath software stack, not independent software-stack replication.

The [independent implementation roadmap](theories/ACSC/ACSC_TAMAGAWA_INDEPENDENT_VERIFICATION_ROADMAP_v0.1.md) is now being implemented in PR #15, with its design contract recorded in the [Python/Hecke implementation protocol](theories/ACSC/ACSC_TAMAGAWA_INDEPENDENT_IMPLEMENTATION_PROTOCOL_v0.1.md). The standard-library Python engine, pinned Hecke adapter, fixed-cohort input builder, tests, and separate CI workflow have been added. The Python cohort job has passed all 1,560 rows against frozen conductor/discriminant references, including representative invariance and global conductor/minimal-discriminant products. The Julia Project and exact Manifest are committed and CI uses Pkg.instantiate() without dependency re-resolution. Cross-engine agreement has passed; the independent LMFDB local-data snapshot, further seeded transformations, and eclib remain pending. The frozen LMFDB reference corpus, further seeded transformations, and eclib remain pending. This reproducibility workstream does not change the v0.2 Sage result or displace the separate mathematical priority of defining the geometry of the ACSC arithmetic representation.

No candidate has been added to the ACSC signature. The highest-leverage next mathematical dependency is now the geometry of the arithmetic representation: specify the target space and its structure independently, define the map into it, distinguish intrinsic from imposed metrics/topology, and prove the properties claimed or construct counterexamples. Do not introduce another invariant merely because it separates more members of this finite cohort.

This does not imply that GLMPCT, ECC, or RTCH depend on ACSC for their mathematical validity.



At any point, select the next milestone by the highest-leverage unresolved mathematical dependency. Prefer a small, verifiable artifact over a broad speculative expansion.

The ACSC v0.1 mathematical specification and the collision, fiber, and torsion screens are complete for the fixed pilot cohort. The core signature's injectivity is refuted by the stated witness pairs under the stated premises; rational torsion separates 22 of the 111 collision pairs.

PR #13 completed the Sage/PARI baseline for ACSC-TAMAGAWA-001: 1,560 local rows and 222/222 representative-invariance checks. The hosted environment had no licensed Magma executable, so its pair-separation differences remain single-algorithm diagnostics only.

PR #14 completed the Sage generic Tate path as a second algorithmic cross-check. It reported 1,560/1,560 row agreements and 222/222 representative-invariance passes, with both algorithms running within SageMath; this is not independent software-stack replication. PR #15 now tests a separately authored standard-library Python engine against Hecke.jl at the pinned source commit. Its Python/Hecke cross-implementation result has passed across all 1,560 rows with zero disagreements; no ACSC signature update is authorized.

After the v0.2 report, claim register, README and protocol reconcile, the next ACSC milestone should return to the mathematical geometry of the representation rather than immediately introducing another arithmetic coordinate.

This does not imply that GLMPCT, ECC, or RTCH depend on ACSC for their mathematical validity.

## ACSC-TAMAGAWA-001: independent software verification status

PR #15 carries a standalone Python Tate engine and a pinned Hecke.jl adapter. Its acceptance gate requires all 1,560 frozen model/prime rows, exact invariant agreement, frozen conductor/discriminant references, and three-representative invariance. The conductor is recorded as `f_p = epsilon_p + delta_p`: for `p>=5`, the tame exponent is independently recomputed from the invariant valuations of each engine's p-minimal model; for `p=2,3`, the wild term remains only a Tate-derived candidate. Ogg is only an internal identity. The cohort has 222/222 additive classes at p=2 and 16/222 at p=3. The external newform level/root-number registry needed to run the functional-equation gate across all 222 classes is absent, so no independent wild-exponent result is claimed. The input matrix reuses the PR #14 cohort and is not independent source data. LMFDB local-data snapshot acquisition and optional eclib remain deferred. No signature update or theorem-level ACSC result follows.


## ACSC geometry and wild-conductor evidence: v0.1 specifications

Two bounded artifacts now define the next mathematical and arithmetic work.

1. **Representation geometry:** \`theories/ACSC/ACSC_GEOMETRY_SPECIFICATION_v0.1.md\` separates the rational-isomorphism domain, the \(\mathcal A_0\) feature image, and the quotient by equal signatures. It proves the induced quotient-image isometry and records the countability obstruction to a positive-dimensional manifold under the inherited subspace topology. It deliberately does not assert an intrinsic metric on the original domain, a canonical completion, or a physical target.

2. **Wild conductor:** \`theories/ACSC/ACSC_TAMAGAWA_WILD_CONDUCTOR_EVIDENCE_PROTOCOL_v0.1.md\` requires two distinct routes: (C) a source-pinned normalized newform registry and exact level/coefficient match; (D) a local Galois-representation ramification-filtration certificate. A global level/root-number check alone is not a local Swan calculation. The newform template is header-only until source records are collected.

The 222-row target remains frozen. The additive subsets are 222 classes at \(p=2\) and 16 at \(p=3\). Every p=2,3 curve/prime row must end as \`VERIFIED_AGREEMENT\`, \`CONTRADICTION\`, or \`UNRESOLVED\`; absent records and uncertified finite-level stabilization cannot be interpreted as zero. Full independent wild-conductor verification requires both evidence routes, and no signature update is authorized.

The next execution sequence is: freeze the independently sourced newform records and coefficient fingerprints; validate the level factorization against each local Tate exponent; develop the local-field/representation certificate separately for potentially good and potentially multiplicative cases; only then compare the exact Swan sums with the Python and Hecke candidates. If the \(\ell\)-adic inertia action cannot be certified from finite-level data, preserve the result as unresolved instead of promoting empirical stabilization.
