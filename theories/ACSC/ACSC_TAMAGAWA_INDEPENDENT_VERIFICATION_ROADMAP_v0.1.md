# ACSC-TAMAGAWA-001 — Independent implementation and verification roadmap

**Document version:** 0.1  
**Status:** Implemented in part by PR #15; full-cohort engine comparison and later reference-data stages remain pending  
**Research track:** Arithmetic–Cosmic Structure Conjecture (ACSC)  
**Related protocol:** `ACSC_TAMAGAWA_LOCAL_REDUCTION_PROTOCOL_v0.2.md`

## 1. Relationship to PR #14

PR #14's executed result remains the v0.2 dual-algorithm SageMath result. It compares SageMath's PARI-backed Tate path with SageMath's generic Tate path over the fixed 666 representative models and 1,560 model/prime rows. The two paths agreed on all 1,560 rows, and all 222 rational-isomorphism classes passed representative-invariance checks.

That result is a **dual-algorithm computational cross-check within SageMath**. It is not independent replication by a second software stack or investigator.

This roadmap governs a separately versioned verification extension now being implemented in PR #15. It does not change, replace, reclassify, or retroactively strengthen the v0.2 result. The implementation contract is recorded in `ACSC_TAMAGAWA_INDEPENDENT_IMPLEMENTATION_PROTOCOL_v0.1.md`. In particular, it does not modify:

- `tools/run_acsc_tamagawa.py`;
- `tests/test_acsc_tamagawa.py`;
- `theories/ACSC/ACSC_TAMAGAWA_LOCAL_REDUCTION_PROTOCOL_v0.2.md`;
- `.github/workflows/acsc-tamagawa.yml`;
- the committed v0.2 JSON report or its implementation fingerprint.

The existing `signature_update_authorized: false` status remains in force. No local coordinate is added to the ACSC signature by this roadmap.

## 2. Verification architecture

### 2.1 Primary implementation — standalone pure-Python Tate algorithm

The PR #15 Python engine implements Tate's algorithm from the published mathematical references, not by translating or adapting SageMath, PARI/GP, Hecke.jl, or eclib source code.

The implementation target is:

- Python standard library only;
- arbitrary-precision integer arithmetic;
- exact rational coefficients represented by normalized integer numerator/denominator pairs where the fixed rational-affine representatives require them;
- no floating-point calculations;
- no SageMath, PARI/GP, Julia, Magma, or third-party Python package at runtime.

The local routine should accept a rational Weierstrass model and a rational prime `p`, perform the local integrality/minimality work required by the algorithm, and return at least:

- local minimal-model coefficients, encoded as reduced rational strings for audit only (not a direct cross-implementation equality field);
- minimal-discriminant valuation `v_p(Delta_min)`;
- conductor exponent `f_p`;
- Kodaira symbol;
- reduction class, distinguishing additive, split multiplicative, and nonsplit multiplicative reduction;
- Tamagawa number `c_p`;
- component count `m_p`, with the derivation recorded for consistency checks;
- an explicit status and diagnostic if a result cannot be certified.

The initial domain is the frozen ACSC-TAMAGAWA-001 cohort: 222 rational-isomorphism classes, three existing representatives per class, and the exact bad-prime incidences already identified in `target_scope.json`. The implementation must support the non-integral rational-affine representative already locked by v0.2; narrowing the input domain to globally integral coefficients would not be sufficient.

The algorithm specification must map the full eleven-step procedure and its exceptional branches to the published references. Residue characteristics `p=2` and `p=3` require explicit implementation paths and dedicated tests. No divisions by 2 or 3 may be used in a residue field where those elements are not invertible.

**Primary mathematical references**

1. J. H. Silverman, *The Arithmetic of Elliptic Curves*, Chapter IV, §9 (Tate's algorithm).
2. J. E. Cremona, *Algorithms for Modular Elliptic Curves*, the local reduction/Tate-algorithm treatment.

The implementation document should give a step-to-code traceability table, identify the exact branch conditions and transformations, and explain why each termination case returns its stated Kodaira symbol, conductor exponent, and Tamagawa number. The implementation must be independently authored from these mathematical references; source-code similarity with an existing CAS is not an acceptable implementation strategy.

### 2.2 Independent runtime comparison — Hecke.jl

Hecke.jl is the separate software implementation used as the external runtime oracle in PR #15. Its public API exposes the required local data:

~~~julia
using Hecke

E = elliptic_curve([a1, a2, a3, a4, a6])
ld = tates_algorithm_local(E, p, EllipticCurveLocalData)

ld.minimal_model
ld.kodaira_symbol
ld.conductor_valuation
ld.discriminant_valuation
ld.tamagawa_number
ld.reduction_type
~~~

The inspected source implements `tates_algorithm_local` in Hecke's own `src/EllCrv/LocalData.jl`. The `EllipticCurveLocalData` structure exposes the local minimal model, Kodaira symbol, conductor valuation, minimal-discriminant valuation, Tamagawa number, and reduction type. The source handles `p=2` and `p=3` explicitly and describes its implementation with reference to Cremona and Silverman. The returned minimal model is useful diagnostic output, but its raw coefficients must not be compared for literal equality: two correct implementations may choose models related by an integral coordinate translation.

The pinned source and test suite establish the adapter API and provide reference fixtures. PR #15 adds a Julia adapter that invokes this API over the frozen 1,560-row input matrix. The PR workflow, not source inspection or the Python fixture suite, determines whether full-cohort Hecke execution and Python/Hecke agreement have been demonstrated.

For reproducibility, the first integration should pin:

- Hecke source commit: `6db2ba3dcee80d76f98e945f6dc6a44394c5cc47`;
- Hecke package version recorded by that source: `0.41.4`;
- Julia compatibility: `1.10`;
- the fully resolved dependency manifest used by CI.

Hecke's declared direct dependencies include Nemo and AbstractAlgebra. The Julia job is therefore a separate verification environment, not part of the dependency-free Python runtime. Its output must be serialized to a stable machine-readable format and compared field by field with the Python result for the invariant fields: bad-prime support, Kodaira symbol, reduction class (including multiplicative splitting), conductor exponent, minimal-discriminant valuation, and Tamagawa number. Exclude raw minimal-model coefficients from equality unless a separate admissible-coordinate-equivalence check is implemented and proved to accept equivalent models.

The comparison is a **cross-implementation software check**. It does not constitute an independent mathematical proof or independent-investigator replication.

Implementation source: [Hecke.jl LocalData.jl at the pinned commit](https://github.com/thofma/Hecke.jl/blob/6db2ba3dcee80d76f98e945f6dc6a44394c5cc47/src/EllCrv/LocalData.jl)  
Tests: [Hecke.jl LocalData tests at the pinned commit](https://github.com/thofma/Hecke.jl/blob/6db2ba3dcee80d76f98e945f6dc6a44394c5cc47/test/EllCrv/LocalData.jl)  
Package metadata: [Hecke Project.toml at the pinned commit](https://github.com/thofma/Hecke.jl/blob/6db2ba3dcee80d76f98e945f6dc6a44394c5cc47/Project.toml)

### 2.3 Optional third implementation — Cremona's eclib

eclib is a candidate for a later third software comparison. Its C++ header exposes a `CurveRed` class whose constructor is documented as constructing the reduction data by Tate's algorithm. The interface exposes:

- `ord_p_discr(p)`: valuation of the minimal discriminant;
- `ord_p_N(p)`: conductor exponent;
- `c_p(p)`: Tamagawa number;
- `getKodaira_code(curve, p)`: Kodaira code;
- `conductor()`: global conductor.

The constructor comment states that its input need not already be minimal and that the reduced form will be computed. A small C++ driver would still be required to serialize the local results for comparison. Before counting eclib as a third independent Tate implementation, pin the source revision and verify from the implementation and build configuration that the Tate local-data calculation is not delegated to PARI's `elllocalred`. Do not treat the `mwrank` command-line interface alone as a structured local-data API.

Reviewed interface: [eclib curve.h](https://github.com/JohnCremona/eclib/blob/master/libsrc/eclib/curve.h)

eclib is optional and is not a prerequisite for the Python/Hecke milestone. Its build and dependency requirements should be evaluated separately before adding another CI environment.

### 2.4 Independence boundary for PARI/GP

Installing `pari-gp` as a separate Ubuntu package does not create a second Tate implementation for this experiment: the Sage/PARI path already uses PARI's `elllocalred` routine. A direct `pari-gp` invocation may be retained as a command-line regression check, but it must not be counted as independent software-stack replication. The separate Hecke implementation, and potentially eclib after source-level verification, provide the meaningful cross-implementation comparisons.

## 3. Exact local arithmetic and component counting

All calculations must be exact. Use integer valuations of normalized rational numerator/denominator pairs; use exact modular arithmetic for residue-field calculations. No float conversion, approximate root finding, or tolerance comparison is permitted.

Where a Tamagawa case requires the number of roots of a low-degree polynomial `g(X)` in the finite field `F_p`, implement exact polynomial arithmetic over `F_p`. The number of distinct roots in `F_p` can be calculated as:

~~~text
degree(gcd(g(X), X^p - X))  in  F_p[X]
~~~

Since `X^p-X` is the product of the distinct linear factors over `F_p`, this degree counts precisely the distinct roots in the base residue field. Implement polynomial remainder, multiplication, modular exponentiation, and Euclidean gcd using Python integers modulo `p`. Add direct tests against exhaustive enumeration for small primes and low-degree polynomials.

The special `p=2` and `p=3` branches must be tested independently of this generic root-count helper. Include fixtures that exercise every Tamagawa-number branch, not merely every Kodaira symbol.

## 4. Validation obligations

### 4.1 Global conductor identity against a pinned reference

For each curve, verify:

~~~text
N_E = product over p in B(E) of p^(f_p), where B(E) is the complete bad-prime set
~~~

The conductor `N_E` and complete bad-prime set must be obtained from the frozen reference cohort/local-data snapshot, not recomputed from the same locally generated exponents and then compared to themselves. Require exact support agreement: every reference bad prime is processed exactly once, no extra prime is silently included, and no reference prime is omitted.

A local call `local_data(E, p)` does not need to factor the global discriminant. Keep local computation separate from any optional global helper that factors integers.

### 4.2 Ogg's formula as a structural consistency check

For every processed prime, independently verify:

~~~text
f_p = v_p(Delta_min) + 1 - m_p
~~~

where `m_p` is the number of geometric irreducible components of the special fiber, derived from the Kodaira symbol:

| Kodaira type | Geometric component count m_p |
|---|---:|
| I0 | 1 |
| I_n, n >= 1 | n |
| II, III, IV | 1, 2, 3 |
| I0* | 5 |
| I_n*, n >= 1 | n + 5 |
| IV*, III*, II* | 7, 8, 9 |

The component count `m_p` is not the Tamagawa number `c_p`. Do not conflate geometric components with the number of rational points in the component group.

Ogg's formula is retained only as an internal consistency identity, because the Kodaira symbol/component count and minimal discriminant valuation are outputs of the same Tate run. For `p>=5`, independently recompute `f_p` from the invariant valuations of an independently checked p-minimal model: zero when `v_p(Delta_min)=0`, one when `v_p(c4)=0`, and two otherwise. For `p=2,3`, `f_p-epsilon_p` is only a Tate-derived wild-exponent candidate until an external newform-level/functional-equation check or a definition-level Swan computation validates it. The newform reference registry remains a separate outstanding artifact.

### 4.3 Representative and transformation invariance

First reproduce the three representatives already locked in v0.2, including its rational-affine representative. Preserve the existing change-of-variables convention:

~~~text
x = u^2*x' + r
y = u^3*y' + s*u^2*x' + t
~~~

Then add deterministic seeded metamorphic tests with additional admissible rational transformations. Cover:

- transformations with `u` a `p`-adic unit;
- transformations with `u` not a `p`-adic unit, requiring local re-minimization;
- translations in `r,s,t`;
- residue characteristics 2 and 3;
- both integral and rational input coefficients.

Every transformed curve must be constructed exactly from a valid Weierstrass isomorphism. Do not choose transformations after inspecting whether they preserve a desired output. Record the seed, generated parameters, exact transformed coefficients, and local result. Require invariance of bad-prime support, Kodaira symbol, reduction class including multiplicative splitting, Tamagawa number, conductor exponent, and minimal-discriminant valuation.

### 4.4 Frozen LMFDB local-data snapshot

Use the LMFDB `ec_localdata` API/table as an external reference corpus for the 222 frozen curve labels. Its published schema includes:

- `lmfdb_label`;
- `prime`;
- `conductor`;
- `conductor_valuation`;
- `discriminant_valuation`;
- `kodaira_symbol`;
- `reduction_type`;
- `tamagawa_number`.

The API is documented at [LMFDB ec_localdata](https://www.lmfdb.org/api/ec_localdata/).

Retrieve the required rows once using a documented, fixed query. Commit both the raw response and a canonical CSV, together with:

- retrieval timestamp in UTC;
- exact query/filter and pagination/offset details;
- schema and field-mapping version;
- expected and retrieved row counts;
- unique-key definition, with duplicate and missing-row checks;
- SHA-256 hashes for the raw response and canonical CSV;
- the source URL and retrieval script/version.

The canonical key should be `(lmfdb_label, p)`. The acquisition must establish that exactly the expected local rows for the 222 labels are present. Freeze and test the Kodaira-code and reduction-type mappings explicitly. CI must never query LMFDB live; it should consume only the committed snapshot and verify its hashes before comparison.

Treat LMFDB as an external reference dataset, not as a separate implementation of Tate's algorithm. The implementation provenance for a given table must not be overstated. Agreement with this snapshot is an external-data regression result, distinct from Python-versus-Hecke software comparison.

## 5. CI layout and acceptance criteria

PR #15 adds `.github/workflows/acsc-tamagawa-independent.yml` with three jobs: a standard-library Python run, a pinned Hecke run, and an exact cross-engine comparison. The Hecke job resolves the exact source commit and retains the generated `Manifest.toml` as an artifact. The transitive dependency manifest is not yet committed as a tracked lockfile. The offline LMFDB regression job described below remains pending.

1. **Python standalone job:** run the standard-library-only implementation and its tests under `actions/setup-python`; no Sage, PARI, Julia, Magma, network access, or third-party dependency is required.
2. **Hecke comparison job:** use a pinned Julia/Hecke environment to independently compute the same fixed local rows, then compare the serialized outputs field by field.
3. **Frozen-data regression job:** verify the committed LMFDB snapshot hashes, row counts, key uniqueness, schema mapping, and exact local-data comparisons entirely offline.

The optional eclib driver may be added as a fourth job only after its source revision, API mapping, build dependencies, and independence boundary have been established.

Acceptance requires:

- complete coverage of all 1,560 existing representative/prime rows;
- explicit, passing fixtures for every Kodaira family and every Tamagawa branch;
- dedicated `p=2` and `p=3` edge cases;
- exact conductor identity against the pinned reference conductor and complete prime support;
- Ogg's identity checked as a structural consistency condition (not represented as an independent derivation of `f_p`), with the returned exponent also compared against the frozen global conductor;
- exact invariance under all fixed and generated admissible transformations;
- Python/Hecke field-level agreement with zero unclassified rows;
- frozen-snapshot hash, completeness, uniqueness, and comparison checks passing;
- deterministic output with no floating-point values.

Any error, missing row, disagreement, or unsupported case must remain explicit and unresolved. No fallback from Python to Hecke, LMFDB, Sage, PARI, or eclib may silently replace a failed primary result.

## 6. Staged implementation plan

| Stage | Artifact | Current state / completion condition |
|---|---|---|
| 1 | Tate algorithm specification | Implemented in `ACSC_TAMAGAWA_INDEPENDENT_IMPLEMENTATION_PROTOCOL_v0.1.md`; mathematical source-to-code traceability recorded |
| 2 | Pure-Python local engine | Candidate implemented with exact rational arithmetic; full 1,560-row execution and frozen conductor checks pending PR #15 CI |
| 3 | Branch/edge-case test suite | Local fixtures cover the nine Kodaira families, selected Tamagawa values 1–4, split/nonsplit multiplicative cases, and `p=2,3`; broader branch completeness remains a review obligation |
| 4 | Metamorphic test suite | Three locked PR #14 representatives are included in the matrix; full 222-class run pending CI; further deterministic seeded transformations remain pending |
| 5 | Hecke comparison harness | Adapter pinned to Hecke 0.41.4 source commit `6db2ba3dcee80d76f98e945f6dc6a44394c5cc47`; full comparison pending PR #15 CI; generated Manifest retained as an artifact, not yet tracked |
| 6 | Frozen LMFDB corpus | Not implemented in PR #15; requires raw JSON/CSV, retrieval metadata, hashes, exact row coverage, and offline regression |
| 7 | Optional eclib driver | Deferred; requires pinned source and confirmation that its local Tate calculation is not delegated to PARI |

The implementation status is deliberately staged. The standalone Python engine, input builder, Hecke adapter, and three-job CI workflow are present in PR #15. The local standard-library fixture suite passes, but the 1,560-row end-to-end result is pending the PR workflow. The LMFDB snapshot, broader seeded transformation suite, and optional eclib path are not complete. None of these items changes the completed v0.2 Sage result or supersedes the separate mathematical priority of defining the geometry of the ACSC arithmetic representation.

## 7. Evidence labels and non-claims

Report these outcomes separately:

- **Python implementation checks:** branch tests, exact identities, and metamorphic invariance.
- **Cross-implementation agreement:** Python versus Hecke, and optionally eclib if completed.
- **External reference agreement:** Python/Hecke versus the frozen LMFDB snapshot.
- **Scientific conclusion:** finite-cohort local-reduction findings for the fixed 222-class cohort only.

This roadmap does not establish global injectivity, global fiber cardinalities, a canonical geometry, an arithmetic-to-cosmological correspondence, or any GLMPCT, ECC, RTCH, or unified S.T.A.R. physical theory. It does not authorize a signature update. No future implementation result should be described as independent investigator replication unless a separate investigator has actually reproduced it.

## Implementation status (PR #15)

The proposed standalone Python/Hecke path has been promoted into implementation candidate code in PR #15: standard-library Python Tate engine, pinned Hecke.jl adapter, cohort-input builder, result runners/comparator, and a separate workflow. This does not supersede the proposed scope or non-claims above. Full-cohort execution and cross-engine agreement remain pending until the dedicated workflow passes all 1,560 rows and representative-invariance checks. The LMFDB reference snapshot and optional eclib comparison remain deferred.
