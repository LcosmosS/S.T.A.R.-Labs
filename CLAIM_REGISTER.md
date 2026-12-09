# S.T.A.R. Labs Claim Register

**Version:** 0.1  
**Purpose:** Track the exact scope, evidence, and current status of substantive mathematical and empirical claims.

A claim is not promoted by a passing workflow, a repository merge, or a generated report alone. Status labels describe the kind of evidence available, not a single linear ranking.

## ACSC claims

| Claim ID | Claim | Status | Evidence and scope |
|---|---|---|---|
| ACSC-C001 | The v0.1 core signature is well-defined on rational-isomorphism classes. | Derived in v0.1 | ACSC Mathematical Specification v0.1, Proposition 7.1. The conductor, absolute minimal discriminant, rational j-invariant, and algebraic rank are rational-isomorphism invariants. |
| ACSC-C002 | The v0.1 local refinement is well-defined on rational-isomorphism classes. | Derived in v0.1 | ACSC Mathematical Specification v0.1, Proposition 7.2. It is determined by prime valuations of the conductor and absolute minimal discriminant. |
| ACSC-C003 | The weighted representation induces a pseudometric on rational-isomorphism classes. | Derived in v0.1 | ACSC Mathematical Specification v0.1, Proposition 7.4. Injectivity is not required for the pseudometric conclusion. |
| ACSC-C004 | Equality of core signatures defines a quotient on which the induced distance is a metric. | Derived in v0.1 | ACSC Mathematical Specification v0.1, Corollary 7.5. This quotient identifies classes with equal selected signatures; it is not automatically the original curve space. |
| ACSC-C005 | The v0.1 four-coordinate core signature is injective on all rational-isomorphism classes. | Refuted under stated witness premises | ACSC v0.1 finite-cohort counterexample lemma. Exact witnesses 32.a1 / 32.a2 and 96.a3 / 96.b3 have equal exact core keys while representing distinct rational-isomorphism classes. |
| ACSC-C006 | The non-singleton first-three-coordinate fibers in the observed conductor-1-through-1,000 pilot cohort are classified. | Author-executed; reproducibility artifact | reports/ACSC-COLLISION-001/signature_fiber_analysis.json; 217 candidate fibers, 111 full-signature collision fibers, 106 rank-separated fibers, and zero unresolved fibers. The analysis is limited to the hash-identified observed snapshot. |
| ACSC-C007 | The existing local refinement separates members of the observed non-singleton candidate fibers. | Refuted by definition on this cohort | All members of each candidate fiber share conductor and absolute minimal discriminant. The local refinement uses only their prime valuations, so it is identical within each such fiber. |
| ACSC-C008 | The v0.1 representation defines a canonical geometric structure or metric on the original arithmetic domain. | Open; not established | The induced Euclidean construction is a declared representation choice. The core signature is non-injective, so the induced distance is only a pseudometric on the original domain. |
| ACSC-C009 | A defined arithmetic-to-physical or cosmological correspondence follows from ACSC v0.1. | Not defined; not tested | No target space, structure-preserving map, physical mechanism, or independently falsifiable prediction is specified in v0.1. |

## Cross-track claims

| Claim ID | Claim | Status | Evidence and scope |
|---|---|---|---|
| STAR-C001 | ACSC, GLMPCT, ECC, and RTCH are mathematically coupled into one validated theory. | Not established | The Research Charter requires independent development and an explicit derived bridge before any synthesis claim. |

## Update rules

1. Give each substantive claim a stable identifier.
2. Record the exact statement, scope, assumptions, evidence artifact, and status.
3. Separate proof status from computational status and empirical support.
4. Preserve refuted or superseded claims with their evidence; do not erase negative results.
5. When a claim changes, record the reason and the new evidence rather than silently rewriting its history.
6. A finite-cohort counterexample may refute a global injectivity claim when the explicit witness classes satisfy the claim's full mathematical domain and the witness premises are established. It does not prove global completeness of the dataset.
