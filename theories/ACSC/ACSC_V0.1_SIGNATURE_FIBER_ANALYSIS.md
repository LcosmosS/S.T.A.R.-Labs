# ACSC v0.1 Signature Fiber Analysis

**Research track:** Arithmetic–Cosmic Structure Conjecture (ACSC)  
**Protocol:** ACSC-EXP-COLLISION-001  
**Analysis version:** 0.1  
**Status:** Author-executed; full-snapshot re-analysis completed and report committed by PR #7 CI

## 1. Purpose

The PR #5 pilot established that the ACSC v0.1 core signature is not injective under the stated witness and rank premises. This analysis classifies every non-singleton fiber of the first three exact coordinates in the observed LMFDB pilot cohort and determines whether the algebraic-rank coordinate merges or separates its members.

The analysis does not modify the v0.1 signature, its weights, the frozen data, or the original collision report. It is a downstream, deterministic analysis of those preserved inputs.

## 2. Exact objects and method

For a rational-isomorphism class, the first three exact coordinates are

$$
T(E)=(N_E,D_E,j_E),
\qquad D_E=|\Delta_E^{\min}|.
$$

The fourth coordinate is the algebraic Mordell–Weil rank $r_E$. The exact core key is therefore

$$
K(E)=(N_E,D_E,j_E,r_E).
$$

The program reads the normalized JSONL snapshot and verifies its SHA-256 and record count against both the snapshot manifest and completed pilot report. It groups by the exact tuple $(N_E,D_E,j_E)$, using rational arithmetic for $j_E$. Each non-singleton group is then partitioned by certified rank. It independently reconstructs the complete collision-pair set and requires exact agreement with the pilot report before writing the analysis artifact.

Rank values are used only where the snapshot marks them certified under the pilot's stated LMFDB reliability policy. Unresolved values are never substituted.

## 3. Observed results

The analyzed snapshot contains 5,113 rational-isomorphism classes.

| Quantity | Result |
|---|---:|
| Distinct first-three-coordinate groups | 4,896 |
| Singleton first-three-coordinate groups | 4,679 |
| Non-singleton candidate fibers | 217 |
| Candidate fibers with equal certified rank (core collisions) | 111 |
| Candidate fibers separated by rank | 106 |
| Candidate fibers with unresolved rank | 0 |
| Exact collision-pair entries | 111 |
| Same-isogeny-class collision pairs | 5 |
| Different-isogeny-class collision pairs | 106 |
| Maximum first-three-coordinate fiber size | 2 |
| Maximum observed core-signature fiber size | 2 |

Every non-singleton candidate fiber contains exactly two classes. In 111 fibers both classes have the same certified algebraic rank, and therefore the same exact four-coordinate core signature. In the remaining 106 fibers the rank pair is $(0,1)$, so the fourth coordinate separates those two classes. No candidate fiber contains an unresolved rank in this snapshot.

The JSON field core_signature_fiber_size_distribution is restricted to the certified-rank subset: 5,095 of the 5,113 records, comprising 4,873 singleton core-signature groups and 111 two-record groups. The other 18 records have unresolved ranks and are excluded from that distribution rather than assigned a rank. All 18 occur in singleton first-three-coordinate groups; none belongs to a non-singleton candidate fiber. The artifact records both the distribution scope and these excluded-record counts explicitly.

These figures are fiber and pair counts for the observed cohort. The 111 pair entries are 111 distinct two-element fibers within the analyzed finite dataset; they are not a claim about the cardinalities of fibers over the entire mathematical domain.

## 4. Isogeny-class distribution

Of the 111 exact collision pairs:

- 5 pairs lie within a single rational isogeny class.
- 106 pairs lie in different rational isogeny classes.

The cross-isogeny collisions show that non-injectivity is not confined to multiple rational-isomorphism classes inside one isogeny class. This is not a claim that the core signature is isogeny-invariant. Its definition and domain remain rational-isomorphism classes.

## 5. Consequence for the existing local refinement

The v0.1 local refinement is

$$
\mathcal A_{\mathrm{loc}}(E):
p\longmapsto
\left(v_p(N_E),v_p(D_E)\right).
$$

It is a prime-by-prime decomposition of the conductor and absolute minimal discriminant. Every candidate fiber in this analysis fixes both $N_E$ and $D_E$. Therefore all members of each candidate fiber have identical local-refinement values at every prime.

Consequently, appending the existing local refinement cannot separate any of the 217 observed candidate fibers. It cannot repair the 111 full core-signature collisions, and it also does not add separation to the 106 groups that are already separated by rank.

This conclusion follows directly from the definition of the local refinement; it is not an empirical failure of a new independently measured physical coordinate.

## 6. Claim status and next proof obligation

The appropriate status of ACSC-P02 is:

> The injectivity of the v0.1 core signature is refuted by exact witnesses. The observed pilot's non-singleton first-three-coordinate fibers are classified. Separation by any augmented signature remains open.

A future augmented signature must be specified as a new mathematical map. Each proposed additional coordinate requires:
1. A precise definition and normalization.
2. Proof of invariance under rational isomorphism.
3. An explicit computational status and source for each record.
4. A statement of whether it is intended to separate rational-isomorphism classes, isogeny classes, or another quotient.
5. A prospective test with controls for source dependence and rank uncertainty.

Regulators, periods, Tamagawa numbers, torsion, and local reduction data remain candidate research quantities; none is validated as a separating coordinate by this analysis.

## 7. Non-claims and limitations

This analysis does not establish:
- Global fiber cardinalities over all elliptic curves over $\mathbb Q$.
- Production-catalog completeness or mirror synchronization.
- Independent descent certificates for the ranks.
- Injectivity of any augmented signature.
- A canonical metric, topology, geometric embedding, or arithmetic-to-physical correspondence.
- Any cosmological or astronomical prediction.

The result is limited to the hash-identified observed snapshot and the declared rank policy. The source and mirror qualifications in the pilot experiment and counterexample lemma continue to apply.

## 8. Reproducibility

Run:

```bash
python -m unittest discover -s tests -p 'test_acsc_signature_fibers.py' -v
python tools/analyze_acsc_signature_fibers.py \
  --snapshot data/ACSC-COLLISION-001/curves.jsonl \
  --manifest data/ACSC-COLLISION-001/manifest.json \
  --audit-report reports/ACSC-COLLISION-001/audit_report.json \
  --output reports/ACSC-COLLISION-001/signature_fiber_analysis.json
```

The generated JSON records every non-singleton first-three-coordinate fiber, its classification, member labels, rank information, and every exact collision pair. The script verifies that its independently reconstructed collision-pair set agrees exactly with the completed pilot report. The committed artifact is [`reports/ACSC-COLLISION-001/signature_fiber_analysis.json`](https://github.com/LcosmosS/S.T.A.R.-Labs/blob/research/acsc-signature-fiber-analysis-v0.1/reports/ACSC-COLLISION-001/signature_fiber_analysis.json). The full-snapshot execution, report commit, and artifact upload completed successfully in [PR #7 workflow run 48264854175](https://github.com/LcosmosS/S.T.A.R.-Labs/actions/runs/48264854175).
