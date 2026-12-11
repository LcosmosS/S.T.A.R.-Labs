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

Current arithmetic-screening sequence: the frozen 5,113-record pilot and 111 core-signature collision pairs have been analyzed; the 222-class rational-torsion screen is complete (22 pairs separated, 89 not separated, zero unresolved). The next candidate is the prospective Tamagawa/local-reduction screen in ACSC_TAMAGAWA_LOCAL_REDUCTION_PROTOCOL_v0.1.md. These finite-cohort screens test arithmetic invariants only; no candidate has been added to the ACSC signature, and no geometric or physical correspondence is implied.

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

The ACSC v0.1 mathematical specification and the collision, fiber, and torsion screens are complete for the fixed pilot cohort. The core signature's non-injectivity is refuted under the stated witness premises; rational torsion separates 22 of the 111 collision pairs.

PR #13 completed the Sage/PARI baseline for ACSC-TAMAGAWA-001: 1,560 local rows and 222/222 representative-invariance checks. The local result remains partial because the hosted environment had no licensed Magma executable. Its pair-separation differences remain diagnostics only.

The current priority is PR #14: compare the same frozen local data using SageMath's PARI-backed path and its separate generic Tate implementation (globally=True). The intended output is a field-level dual-algorithm result, with explicit limits: both algorithms run within SageMath, so their agreement is not independent software-stack replication. No signature update is authorized by this screen. Once the v0.2 run, report and claim register reconcile, the next ACSC milestone should return to the mathematical geometry of the representation rather than immediately introducing another arithmetic coordinate.

This does not imply that GLMPCT, ECC, or RTCH depend on ACSC for their mathematical validity.



At any point, select the next milestone by the highest-leverage unresolved mathematical dependency. Prefer a small, verifiable artifact over a broad speculative expansion.

The initial ACSC mathematical specification v0.1 is complete. Its subsequent finite-cohort collision, fiber, and torsion screens have identified non-injectivity of the core signature and a partial torsion refinement (22/111 original pairs separated). The next ACSC milestone is the Tamagawa/local-reduction screen, beginning with the frozen protocol and target scope. This does not imply that the other theory tracks depend on ACSC for their mathematical validity.
