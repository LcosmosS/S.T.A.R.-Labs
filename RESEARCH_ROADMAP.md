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

Current arithmetic-screening sequence: the frozen 5,113-record pilot and 111 core-signature collision pairs have been analyzed; the 222-class rational-torsion screen is complete (22 pairs separated, 89 not separated, zero unresolved). PR #14 completed the dual-algorithm SageMath v0.2 local-reduction screen. The PR #15 Python/Hecke implementation was integrated into `main` through clean PR #16; its full-cohort run passed with 1,560/1,560 rows per engine and zero cross-engine disagreements. These finite-cohort screens test arithmetic invariants only; no candidate has been added to the ACSC signature, and no geometric or physical correspondence is implied.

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

The [independent implementation roadmap](theories/ACSC/ACSC_TAMAGAWA_INDEPENDENT_VERIFICATION_ROADMAP_v0.1.md) was implemented in PR #15 and cleanly integrated into `main` through PR #16; its design contract is recorded in the [Python/Hecke implementation protocol](theories/ACSC/ACSC_TAMAGAWA_INDEPENDENT_IMPLEMENTATION_PROTOCOL_v0.1.md). The standard-library Python engine, pinned Hecke adapter, fixed-cohort input builder, tests, and separate CI workflow have been added. The Python cohort job has passed all 1,560 rows against frozen conductor/discriminant references, including representative invariance and global conductor/minimal-discriminant products. The Julia Project and exact Manifest are committed and CI uses Pkg.instantiate() without dependency re-resolution. Cross-engine agreement has passed; the independent LMFDB local-data snapshot, further seeded transformations, and eclib remain pending. The frozen LMFDB reference corpus, further seeded transformations, and eclib remain pending. This reproducibility workstream does not change the v0.2 Sage result or displace the separate mathematical priority of defining the geometry of the ACSC arithmetic representation.

No candidate has been added to the ACSC signature. The highest-leverage next mathematical dependency is now the geometry of the arithmetic representation: specify the target space and its structure independently, define the map into it, distinguish intrinsic from imposed metrics/topology, and prove the properties claimed or construct counterexamples. Do not introduce another invariant merely because it separates more members of this finite cohort.

This does not imply that GLMPCT, ECC, or RTCH depend on ACSC for their mathematical validity.



At any point, select the next milestone by the highest-leverage unresolved mathematical dependency. Prefer a small, verifiable artifact over a broad speculative expansion.

The ACSC v0.1 mathematical specification and the collision, fiber, and torsion screens are complete for the fixed pilot cohort. The core signature's injectivity is refuted by the stated witness pairs under the stated premises; rational torsion separates 22 of the 111 collision pairs.

PR #13 completed the Sage/PARI baseline for ACSC-TAMAGAWA-001: 1,560 local rows and 222/222 representative-invariance checks. The hosted environment had no licensed Magma executable, so its pair-separation differences remain single-algorithm diagnostics only.

PR #14 completed the Sage generic Tate path as a second algorithmic cross-check. It reported 1,560/1,560 row agreements and 222/222 representative-invariance passes, with both algorithms running within SageMath; this is not independent software-stack replication. The separately authored standard-library Python engine and pinned Hecke.jl adapter from PR #15 are integrated through PR #16. The mainline workflow completed all 1,560 rows per implementation with zero disagreements; no ACSC signature update is authorized.

The ACSC geometry specification is now recorded in `theories/ACSC/ACSC_GEOMETRY_SPECIFICATION_v0.1.md`. Its quotient-image result is registered as ACSC-C016; the original-domain metric, canonical manifold, and physical correspondence questions remain open.

This does not imply that GLMPCT, ECC, or RTCH depend on ACSC for their mathematical validity.

## ACSC-TAMAGAWA-001: independent software verification status

The PR #15 standalone Python Tate engine and pinned Hecke.jl adapter are integrated into main through PR #16. Their 1,560-row agreement remains an author-executed software cross-implementation result on the frozen pilot matrix. PR #19 acquired the LMFDB weight-two form-level anchor for 222/222 classes (48,112 Sturm coefficients; 73 labels; 24 levels), with status FORM_LEVEL_MATCH_ONLY. PR #20 revalidated that exact anchor, certified 520 identity-model class/prime p-minimality cases (including 222 at p=2), and compared 1,560 generic-Sage, Python and Hecke rows with zero disagreements across local classification and the ordered (epsilon_p,delta_p,f_p) tuple. For p=2,3 the wild term is the Route C residual, not direct Route D inertia-filtration evidence. The input matrix reuses the frozen cohort and is not an independent curve dataset. No signature update or physical correspondence follows.


## ACSC geometry and wild-conductor evidence: v0.1 specifications

Two bounded artifacts define the next mathematical and arithmetic work.

1. **Representation geometry:** `theories/ACSC/ACSC_GEOMETRY_SPECIFICATION_v0.1.md` separates the rational-isomorphism domain, the `A_0` feature image, and the quotient by equal signatures. It proves the induced quotient-image isometry and records the countability obstruction to a positive-dimensional manifold under the inherited subspace topology. It does not assert an intrinsic metric on the original domain, a canonical completion, or a physical target.

2. **Wild conductor:** `theories/ACSC/ACSC_TAMAGAWA_WILD_CONDUCTOR_EVIDENCE_PROTOCOL_v0.2.md` specifies two independent evidence routes: (C) a source-pinned normalized newform registry with exact q-expansion matching through the Sturm bound plus independent local reduction classification; or (D) a direct local ramification-filtration certificate. Either complete route can resolve a row independently; completing both supplies a stronger cross-check. A global level/root-number check alone is not labeled independent Swan verification. The newform template is header-only until genuine source records are acquired.

The frozen target remains 222 classes. There are 222 additive cases at `p=2` and 16 at `p=3` (the latter a subset). Every missing source record, ambiguous match, or uncertified finite-level stabilization remains unresolved. No p=2 or p=3 Swan value is promoted by this protocol.


## ACSC image topology, independent metric, and wild-conductor execution

The post-PR #18 work is divided into three separate artifacts and evidence tracks.

1. **Independent local certification (Route C residual only for p=2,3).** PR #20 completed the generic Sage local-data pass for all 1,560 rows. It issued 520 identity-representative p-minimality certificates, including all 222 p=2 certificates; all passed. Generic local classification was invariant across the three fixed representatives in 520 class/prime groups. The LMFDB anchor remains FORM_LEVEL_MATCH_ONLY. The final comparison found exact agreement with Python and Hecke on all 1,560 rows and zero component or tuple mismatches. For p=2,3 the reported term is `delta_p^{C,res}=v_p(N_f)-epsilon_p^{Sage,generic}`: a residual from the matched newform-level total exponent and the generic-Sage tame classification, not a direct inertia-filtration calculation or a separately evaluated Swan integral. Route D is separate and unexecuted.

2. **ACSC image geometry.** The [image topology addendum](theories/ACSC/ACSC_IMAGE_TOPOLOGY_ADDENDUM_v0.1.md) proves that the full v0.1 feature image is locally finite, closed, and discrete in $\mathbb R^4$ under the inherited Euclidean topology. The proof uses bounded conductor on compact image subsets and Shafarevich finiteness. This does not make the original arithmetic domain discrete under an independently defined arithmetic topology, remove signature fibers, or establish a physical correspondence.

3. **Independent source metric proposal.** The [independent metric proposal](theories/ACSC/ACSC_INDEPENDENT_METRIC_PROPOSAL_v0.1.md) defines $d_W$ from a minimal-model coefficient tuple selected by minimum coefficient height and a lexicographic tie-break. It is a candidate metric on rational-isomorphism classes and is mathematically distinct from the pullback pseudometric of $\mathcal A_0$. It is not uniquely natural or intrinsic. The canonicalizer, exact representative-invariance checks, and 222-class injectivity audit remain unimplemented.

No new ACSC signature coordinate is introduced. The frozen PR #20 acquisition inputs are durably preserved in the repository as 26 ordered base64 shards reconstructing `data/ACSC-TAMAGAWA-001/newform-acquisition/acsc-222-newform-acquisition-inputs-v1.tar.xz` (44,752 bytes; SHA-256 `00c0da2cee1739c7fb1e3d444c5be35ea9ad80146ae54f395ae9754a62c96621`). The original Actions ZIP (artifact `16654869591`, SHA-256 `da6269177f5ea37ae897e1323bd43af2cfe4fc137cac7a76491a15c1fbd6eb`) is recorded as transfer lineage and expires `2027-03-13T04:01:12Z`; CI no longer depends on it. The PR #20 workflow reconstructs and verifies the tracked archive before extraction and reruns exact q-expansion validation. The derived match report is regenerated in CI and is not treated as a source input. No direct Route D Swan-filtration result is claimed. The reduced-minimal-model metric is verified on its frozen cohort; the separate minimum-height d_W proposal remains unimplemented. These tracks do not establish an ACSC physical correspondence.


### ACSC v0.1 geometry follow-up (PR #19)

1. Preserve the locally-finite, closed, discrete image theorem and exact finite-cohort bounded-conductor counts; do not interpret the 222-row pilot as a complete conductor census.
2. Completed for the frozen cohort: the separate reduced-minimal-model metric canonicalizer passed all 666 representative checks and 24,531 positive pairwise-distance checks. The minimum-height proposal d_W remains separate and unimplemented.
3. Acquire LMFDB weight-two newform records through a pinned API query, then require exact coefficient agreement through the Sturm bound. Keep form-level matching separate from p-minimality and Swan certification.
4. Only after these arithmetic evidence gates are reviewed should the cross-track definitions be expanded.


### ACSC reduced minimal-model metric result

The SageMath 10.10 canonicalizer passed against the pinned 222-class / 666-model cohort. See [verification summary](reports/ACSC-METRIC-REDUCED-MINIMAL-001/verification-summary.json) and [workflow artifact](https://github.com/LcosmosS/S.T.A.R.-Labs/actions/runs/49061770289). This verifies the reduced-minimal-model construction d_red only; it does not verify the minimum-height d_W proposal.


### PR #20 independent local certification result

Workflow 49065620449 passed all jobs. SageMath 10.10 generic Tate issued 520 passing identity-model class/prime p-minimality certificates, including 222 at p=2; generic local classification was invariant across all 520 class/prime groups. The comparator checked all 1,560 model/prime keys across Python, Hecke 0.41.4 and Sage generic, including Kodaira/reduction class, minimal-discriminant valuation, Tamagawa number, and the ordered (epsilon_p,delta_p,f_p) tuple: status AGREEMENT, zero disagreements. See reports/ACSC-TAMAGAWA-001/independent-local-certification-summary.json. The Route C wild residual at p=2,3 is not a direct Route D ramification-filtration certificate.

### Route D — direct Swan-conductor pilot (PR #22; full tuple unresolved)

Route D is not a relabeling or post-processing of the PR #20 Route C residual. It requires a separate per-curve/per-prime evidence package for each claimed p=2 or p=3 row:

1. Exact local-field data: the local base field, chosen extension or Galois closure, defining polynomial, embedding, ring of integers, uniformizer, ramification index, residue degree, and normalized valuation.
2. Explicit residue conventions: exact residue-field model, residue map, prime-subfield embedding, reduction conventions, and arithmetic/geometric Frobenius convention.
3. Representation action: the selected auxiliary prime `ell != p`, the representation `V_ell(E)`, and exact action data (matrices or a mathematically equivalent certificate) sufficient to determine inertia and wild-inertia invariants.
4. Ramification filtration: certified lower and/or upper ramification groups, numbering convention, Herbrand conversion where needed, breaks, subgroup orders, and invariant dimensions.
5. Swan calculation: an exact, reconstructible sum/integral with each rational contribution and the resulting `delta_p^{D,Swan}`; finite-level stabilization must have a mathematical capture/bound certificate.

PR #22 adds a finite-torsion pilot on three predeclared curves and both p=2,3. It constructs Q(E[3]) at p=2 and Q(E[2]) at p=3, records the local decomposition/inertia and lower ramification groups, and attempts an exact Swan-only calculation using the faithful wild action on E[ell]. The pro-p/pro-ell kernel argument plus p-group averaging is the finite-level capture proof; this is not empirical stabilization. The tame term is deliberately not certified, and every complete conductor row remains `UNRESOLVED`. The aggregate has all 444 frozen curve/prime rows, with out-of-pilot rows explicitly unresolved. The PR #20 Route C residual remains unchanged and is not used in this computation.