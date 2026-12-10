# ACSC Exact Collision Audit Protocol v0.1

**Protocol ID:** ACSC-EXP-COLLISION-001  
**Version:** 0.1  
**Status:** Frozen prospective protocol; execution and results are documented in the downstream pilot artifacts  
**Theory track:** Arithmetic–Cosmic Structure Conjecture  
**Target specification:** `ACSC_MATHEMATICAL_SPECIFICATION_v0.1.md`  
**Primary question:** Does the core ACSC arithmetic signature collide on distinct rational-isomorphism classes within a complete, explicitly bounded cohort?

## 1. Research question and estimand

The v0.1 core signature is represented by
$$
\mathcal A_0(E)=
(\log N_E,\log |\Delta_E^{\min}|,\arctan(j_E),r_E).
$$

The audit must not compare floating-point evaluations of this expression. Since logarithm and real arctangent are injective on the relevant domains, exact equality of the feature vectors is equivalent to exact equality of

$$
\boxed{
S(E)=
\left(
N_E,
|\Delta_E^{\min}|,
j_E,
r_E
\right).
}
$$

Here $N_E$ and $|\Delta_E^{\min}|$ are positive integers, $j_E\in\mathbb Q$ is represented as a reduced rational number, and $r_E$ is the exact algebraic Mordell–Weil rank.

The primary estimand is the set of unordered pairs of distinct $\mathbb Q$-isomorphism classes in the cohort with identical exact signatures. The audit is a finite-cohort test; it does not claim global injectivity over all elliptic curves over $\mathbb Q$.

## 2. Hypotheses

- **H0 (no collision in the declared cohort):** for all distinct rational-isomorphism classes $E,E'$ in the complete cohort, $S(E)\ne S(E')$.
- **H1 (at least one collision):** there exist distinct rational-isomorphism classes $E,E'$ in the cohort with $S(E)=S(E')$.

A third operational outcome is required:

- **INCONCLUSIVE:** the cohort is not certified complete, a candidate group has unresolved algebraic rank, the snapshot fails integrity checks, or any candidate pair lacks enough evidence to decide equality of the rank coordinate.

Do not convert INCONCLUSIVE into acceptance of H0.

A witnessed collision has positive-existence precedence: if at least one pair of distinct labels has an identical exact four-coordinate key and the pair's rank and invariant evidence has been independently verified, report **COLLISION FOUND** even when the cohort snapshot is incomplete or another candidate group has unresolved ranks. In that case, scope the result to the observed records and retain all incompleteness and unresolved-group qualifications in the report. A collision witness is sufficient to establish existence; unresolved records elsewhere cannot erase it. If no such verified pair exists, apply **INCONCLUSIVE** whenever completeness or candidate-rank evidence is unresolved. **NO COLLISION IN COHORT** is available only when the cohort is complete and all candidate groups are resolved.

## 3. Cohort and source

### 3.1 Primary pilot cohort

The first preregistered cohort is:

$$
\mathcal C_{1000} = \{[E]_{\mathbb Q}: E/\mathbb Q\text{ elliptic}, 1\le N_E\le1000\}.
$$

Use the LMFDB rational elliptic-curve collection `ec_curvedata` as the catalog source. The LMFDB's reviewed completeness statement says that its rational elliptic-curve database contains all curves of conductor less than $500{,}000$. Therefore the proposed $N_E\le1000$ cohort lies within the stated complete range. Record the actual source statement and retrieval date in the dataset manifest; do not rely on this protocol's prose as a substitute for the source record.

The pilot bound is fixed before inspecting collision outcomes. It is a tractable, reproducible first cohort, not a claim that conductor 1000 is mathematically privileged.

### 3.2 Source fields

Export every curve record satisfying the conductor bound. Preserve at least:

- `lmfdb_label`: individual curve label used as the rational-isomorphism-class identifier;
- `lmfdb_iso`: isogeny-class label, retained only to distinguish isomorphism from isogeny;
- `conductor`;
- `absD`: absolute minimal discriminant;
- `jinv`: exact numerator/denominator representation;
- `ainvs`: source Weierstrass coefficients;
- `rank`, if present;
- `analytic_rank`, for context only, never as a substitute for algebraic rank.

The source label must identify an individual rational-isomorphism class. Do not use `lmfdb_iso` as the unique curve identifier: multiple non-isomorphic curves can lie in one rational isogeny class.

### 3.3 Snapshot and completeness

Save the unmodified source export and a manifest containing:

- source collection and query;
- retrieval timestamp in UTC;
- source version / page metadata where available;
- conductor lower and upper bounds;
- pagination completion evidence;
- expected and retrieved record counts, if the source provides them;
- SHA-256 digest of the exact exported file;
- the source's completeness statement and its URL;
- any excluded records and reasons.

The LMFDB API documents pagination and an overall query limit. If a query is partitioned, partitions must be disjoint, cover the full declared conductor interval, and be recorded in the manifest. The audit program verifies the snapshot digest and row count; it cannot independently prove that a remote catalog export was complete. Completeness remains a separately evidenced input to the conclusion.

## 4. Exact signature key

For each record, construct the exact key

$$
K(E)=
\left(
N_E,
|\Delta_E^{\min}|,
\frac{a_E}{b_E},
r_E
\right),
\qquad
\gcd(|a_E|,b_E)=1, b_E>0.
$$

Use arbitrary-precision integers and exact rational parsing. The JSON input stores $j_E$ as a string such as `"-52893159101157376/11"` or `"1728"`. Never parse it through binary floating point.

The audit implementation uses a two-stage grouping strategy:

1. Group the entire cohort by the exact triple $(N_E,\lvert\Delta_E^{\min}\rvert,j_E)$.
2. Only groups with at least two distinct rational-isomorphism labels can possibly collide. Resolve their exact rank values and compare the complete four-coordinate key.

This is logically equivalent to grouping by the full signature, while making the rank-certification burden explicit. If all triple groups are singletons, no four-coordinate collision is possible regardless of rank.

## 5. Rank certification policy

The fourth coordinate is the algebraic Mordell–Weil rank, not analytic rank.

A rank is eligible for a definitive comparison only when accompanied by a certification record containing:

- exact nonnegative integer rank;
- method (for example, a proved analytic-rank-0/1 theorem in the applicable hypotheses, or matching unconditional Mordell–Weil lower and upper bounds from descent);
- software and version, if computational;
- source record or certificate identifier;
- evidence location / stable URL;
- any hypotheses used.

For a descent-based certificate, record the independently verified lower bound from independent rational points and the unconditional upper bound from the relevant Selmer/descent computation. Equality of lower and upper bounds certifies the rank. A rank estimate, analytic rank alone, point search, or lower bound alone is not a certificate.

The LMFDB reliability documentation explains which individual data are rigorous and how Mordell–Weil ranks are determined. Its displayed `rank` field must not be accepted blindly: verify that the individual record has an exact-rank determination under the stated reliability conditions. Where that cannot be established, mark the rank unresolved.

**Candidate-only certification:** ranks need only be certified for records in a shared first-three-coordinate group. For singleton groups, the first three coordinates already prove that no full-signature collision exists with another record in the cohort.

If any candidate group contains unresolved ranks and no already-certified equal-rank pair, the group outcome is unresolved. If two distinct labels in a group have the same certified rank, that is a definite collision even if another member of the group is unresolved.

## 6. Input contract

The implementation consumes UTF-8 JSON Lines. Each nonblank line is one normalized curve record:

```json
{
  "label": "11.a1",
  "isogeny_class": "11.a",
  "conductor": 11,
  "abs_minimal_discriminant": 11,
  "j_invariant": "-52893159101157376/11",
  "rank": 0,
  "rank_status": "certified",
  "rank_method": "documented exact-rank determination",
  "rank_evidence": "https://example.invalid/evidence"
}
```

The example illustrates the schema only; its rank-evidence URL is deliberately non-operative and is not a source citation. Production records must contain real evidence.

For unresolved rank, set `rank` to JSON null, `rank_status` to `"unresolved"`, and explain the missing evidence in `rank_method` or a separate evidence note. Do not populate `rank` with an analytic rank or bound.

The accompanying JSON manifest must contain:

- `dataset_name`;
- `source_url`;
- `retrieved_utc`;
- `conductor_min` and `conductor_max`;
- `cohort_complete` (boolean, set true only when independently supported);
- `completeness_basis`;
- `record_count`;
- `sha256` (of the exact JSONL bytes).

The audit fails closed on malformed records, duplicate labels, invalid rationals, impossible rank/status combinations, hash mismatch, or record-count mismatch.

## 7. Procedure

1. Freeze the cohort bound and source query before downloading records.
2. Retrieve the complete catalog cohort and preserve the raw export.
3. Normalize the records into the exact JSONL schema without rounding or lossy conversion.
4. Independently verify the source invariants for all records, or document a validation plan and status for each field. At minimum, verify the conductor, minimal discriminant, and (j)-invariant for all members of every candidate group using an independent implementation.
5. Validate the isomorphism-class labels and ensure each label occurs exactly once.
6. Generate the manifest and SHA-256 digest after normalization.
7. Run the audit script and preserve its JSON report.
8. Independently recompute each candidate group's exact signature from the source Weierstrass data using a second implementation (for example, SageMath or Magma); do not use the same parsing or calculation path as the primary normalizer.
9. Obtain exact algebraic-rank certificates for each candidate group.
10. Classify each candidate group as collision, no collision, or unresolved.
11. Have a second operator reproduce the result from the pinned input snapshot and documented commands. External review is welcome but is not a gate to the principal investigator's own research workflow.

## 8. Outcomes and decision rules

A witnessed collision has positive-existence precedence: if at least one pair of distinct labels has an identical exact four-coordinate key and the pair's rank and invariant evidence has been independently verified, report **COLLISION FOUND** even when the cohort snapshot is incomplete or another candidate group has unresolved ranks. In that case, scope the result to the observed records and retain all incompleteness and unresolved-group qualifications in the report. A collision witness is sufficient to establish existence; unresolved records elsewhere cannot erase it. If no such verified pair exists, apply **INCONCLUSIVE** whenever completeness or candidate-rank evidence is unresolved. **NO COLLISION IN COHORT** is available only when the cohort is complete and all candidate groups are resolved.

| Outcome | Required condition | Interpretation |
|---|---|---|
| COLLISION FOUND | Two distinct rational-isomorphism labels have identical exact $\left(N,\lvert\Delta^{\min}\rvert,j,r\right)$, with all four values independently verified | H0 is refuted for the observed pair; the signature is not injective on the observed cohort |
| NO COLLISION IN COHORT | Cohort completeness is supported; every record is present exactly once; all candidate groups have fully certified ranks; no full keys repeat | No collision was found in this finite cohort only |
| INCONCLUSIVE | Incomplete cohort, integrity failure, unresolved candidate rank, or unverified candidate invariant | No injectivity conclusion |

A collision does not invalidate the well-definedness or pseudometric propositions in ACSC v0.1. It establishes that the selected signature does not separate all rational-isomorphism classes in the cohort. The correct mathematical consequence is to characterize its fibers or consider a refined signature, not to hide or remove the collision.

A no-collision result through $N\le1000$ is not a proof of global injectivity and must not be reported as such.

## 9. Controls and failure prevention

- **Floating-point collision control:** all grouping uses exact integer and rational values. Decimal renderings are display-only.
- **Rank substitution control:** analytic rank, rank lower bounds, and conjectural rank values are never substituted for $r_E$.
- **Label control:** use individual curve labels, not isogeny-class labels, to distinguish rational-isomorphism classes.
- **Model control:** compute the minimal discriminant, not the discriminant of an arbitrary input model.
- **Duplicate control:** repeated source labels are a fatal data-integrity error, not additional observations.
- **Catalog control:** record query pagination and completeness evidence; a successful script run does not establish source completeness.
- **Independent calculation control:** recompute candidate invariants from the Weierstrass model in a second computer algebra system or independently implemented path.
- **Selection control:** do not select a conductor window after inspecting collision outcomes.
- **Reporting control:** publish the entire candidate-group table, unresolved cases, exclusions, snapshot hash, and software environment.
- **Isogeny control:** report isogeny-class labels separately; equality of isogeny labels is not equality of rational-isomorphism classes.

## 10. Outputs

The run produces a machine-readable JSON report containing:

- protocol identifier and audit version;
- dataset manifest identity and digest;
- total records and unique rational-isomorphism labels;
- number of distinct first-three-coordinate groups;
- number and contents of candidate groups;
- certified and unresolved rank counts within candidate groups;
- exact collision pairs;
- unresolved candidate groups;
- cohort-level conclusion and its scope.

No graphical clustering, distance threshold, approximate equality, or optimized feature weighting is used in the primary outcome.

## 11. Reproducibility and activation boundary

The audit code is deliberately standard-library-only. It performs exact key construction, validation, grouping, and report generation. It does not download data, certify rank, prove catalog completeness, or independently verify source arithmetic invariants. Those responsibilities remain explicit upstream evidence obligations.

The protocol's activation preconditions were met for the conductor-1-through-1,000 pilot: PR #4 froze the normalized snapshot and manifest, and PR #5 verified the snapshot and candidate-rank evidence before classification. The completed execution and its observed-cohort result are documented separately in the [ACSC LMFDB pilot experiment](ACSC_LMFDB_PILOT_EXPERIMENT_v0.1.md), with the explicit witnesses and proof in the [finite-cohort counterexample lemma](ACSC_V0.1_FINITE_COHORT_COUNTEREXAMPLE_LEMMA.md). This document remains the frozen prospective protocol; it is not the machine-readable record of the execution.

## 12. References

1. LMFDB, [Database: `ec_curvedata`](https://www.lmfdb.org/api/ec_curvedata/), schema and rational elliptic-curve records.
2. LMFDB, [Completeness of elliptic curve data over `Q`](https://www.lmfdb.org/knowledge/show/rcs.cande.ec.q), reviewed completeness statement.
3. LMFDB, [Reliability of elliptic curve data over `Q`](https://www.lmfdb.org/knowledge/show/rcs.rigor.ec.q), rigor and rank-determination notes.
4. LMFDB, [API documentation](https://www.lmfdb.org/api/), pagination, query limits, and export formats.
5. J. H. Silverman, *The Arithmetic of Elliptic Curves*, 2nd ed., Graduate Texts in Mathematics 106, Springer, 2009.
