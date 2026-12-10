# ACSC LMFDB Pilot Collision Experiment

This experiment runs the exact arithmetic-signature collision audit from the PR #3 protocol against the conductor 1-through-1000 cohort frozen from the LMFDB read-only PostgreSQL mirror.

## Canonical acquisition and snapshot products

PR #4 executes the fixed ec_curvedata query for conductor 1 through 1,000, ordered by conductor and lmfdb_label. The count query and data query execute in one read-only REPEATABLE READ transaction. The freezer records the exact query, bound parameters, query SHA-256, retrieval timestamp, database version, current schema and required column metadata, transaction state, count result, returned row count, and hashes for each output.

A successful freeze preserves:

- query.sql: exact parameterized SQL statement.
- source_rows.jsonl: lossless JSON serialization of the selected SQL fields. PostgreSQL numeric values are retained as exact decimal strings rather than converted to binary floating point.
- curves.jsonl: normalized records consumed by the exact collision classifier.
- manifest.json: source, schema, transaction, count, query, hash, rank-policy, completeness, and limitation metadata.
- ecdata/: selected files from a fixed upstream JohnCremona/ecdata commit, including its license and format documentation.
- ecdata_comparison.json: reproducible comparison of LMFDB labels, conductors, Weierstrass coefficients, and descriptive rank values.

The query COUNT(*) and returned row count must agree in the same transaction. Required columns must exist, result columns must match the frozen field order, rows must be strictly ordered by conductor and label, labels must be unique, and all numeric values must be converted exactly. A failure at any point prevents publication of a partial or apparently complete snapshot.

## Secondary ecdata comparison

The comparison inputs are pinned to commit 6fedd3ab463a70e52061ebc0b04832ad19fd2e01. The repository is not added as a Git submodule. Selected raw files are checked against upstream Git blob SHA-1 values and recorded with independently computed SHA-256 values and byte counts.

The alllabels mapping is required: Cremona labels and LMFDB labels are not interchangeable. The verifier first maps Cremona labels into LMFDB labels and then compares the allcurves Weierstrass coefficient vectors with SQL records. The allbsd/bsd.1-1000 file is preserved and hash-verified as a supplemental reference, but it is not parsed or used to certify algebraic rank.

The upstream ecdata README states that the data files provide source data for LMFDB elliptic-curve pages. This comparison therefore checks data ingestion, label mapping, and model consistency against a separately pinned representation of shared source data. It is not treated as an independent rank-certification source. Rank-value comparisons are descriptive only and do not promote a rank to certified status. A model or label discrepancy is retained explicitly in ecdata_comparison.json; the SQL dataset remains canonical and the discrepancy is not silently discarded.

## Preflight and verification

Before collision grouping, the PR #5 runner verifies:

1. The normalized curves.jsonl SHA-256 and record count against the main manifest.
2. The exact SQL query text and query SHA-256 against the fixed query contract.
3. The transaction was read-only and REPEATABLE READ; count and export were recorded as occurring in the same transaction; database metadata agrees with the transaction manifest.
4. The source export SHA-256 and record count; exact reconstruction of curves.jsonl from source_rows.jsonl; strict conductor/label ordering; and unique LMFDB labels.
5. The pinned ecdata commit, exact file set, upstream Git blob SHA-1 values, recorded SHA-256 values, byte counts, and reproducibility of the label/model comparison report.
6. Each model's b-invariants, c4, discriminant, and rational j-invariant from its five Weierstrass coefficients using integer and Fraction arithmetic.
7. Agreement of the recomputed absolute discriminant and exact j-invariant with the LMFDB SQL catalog values.

The conductor and minimal-model designation remain catalog-supplied data. The local verifier independently recomputes the discriminant and j-invariant from the supplied Weierstrass coefficients; it does not independently prove minimality or catalog completeness.

## Rank policy

The runner uses the conservative rank status assigned by the snapshot freezer. Analytic rank 0 or 1 with the displayed LMFDB rank agreeing may be promoted under the cited LMFDB reliability conditions. All other ranks remain unresolved unless separately supported by individual descent evidence. Agreement with ecdata rank fields does not certify rank. An unresolved rank in a candidate group prevents a no-collision conclusion.

## Transaction and mirror limitations

REPEATABLE READ provides a transaction-consistent view of the read-only mirror for the count and export; it does not establish when that mirror last synchronized with the production LMFDB. The finite-cohort completeness claim is conditional on the mirror faithfully representing the relevant ec_curvedata table and the cited LMFDB completeness statement. The acquisition is not described as an atomic snapshot of the live production system.

## Cohort-completeness declaration and witness precedence

The manifest `source_url` is constructed from the effective connection metadata
(host, port, and database) returned by the SQL extraction, with no username,
password, or other credential included. The `completeness_basis` text is
generated from the actual pinned-comparison status and its discrepancy counts;
it does not assert a clean comparison when a discrepancy exists.

The snapshot freezer sets `cohort_complete` to true only when the count/export
transaction is internally consistent and the pinned ecdata comparison reports
`PASS_FULL_LABEL_AND_MODEL_MATCH` with the missing-label, extra-label, and
model/conductor-mismatch lists explicitly empty. Any discrepancy leaves the
cohort declaration false; the discrepant comparison artifacts are retained.

The audit runner validates the fixed conductor bounds and requires
`cohort_complete` to be a Boolean, but it does not suppress analysis solely
because that Boolean is false. It still tests the observed records. A verified
exact collision witness may therefore be reported as
`COLLISION_FOUND_IN_OBSERVED_COHORT` even for an incomplete cohort. In the
absence of a verified collision, an incomplete cohort yields
`INCONCLUSIVE`, never `NO_COLLISION_IN_DECLARED_COMPLETE_COHORT`. This
implements the positive-witness precedence already specified by the protocol.

## Outcomes

- COLLISION_FOUND_IN_OBSERVED_COHORT: at least one distinct rational-isomorphism pair has a fully verified exact four-coordinate key.
- NO_COLLISION_IN_DECLARED_COMPLETE_COHORT: the declared complete cohort is verified, every candidate-group rank is certified, and no key repeats.
- INCONCLUSIVE: invariant/snapshot verification fails or candidate ranks remain unresolved.
- BLOCKED_MISSING_SNAPSHOT / NOT_RUN: PR #4 has not supplied a real verified SQL snapshot. This is a preflight status, not an experiment result.

Synthetic fixtures are used only for unit tests of arithmetic, reconstruction, and failure handling. They are never accepted as scientific inputs.

## Non-claims

- A no-collision result on this finite cohort would not establish global injectivity; a verified collision does refute global injectivity of the same signature on its full domain, subject to the witness invariant and rank evidence.
- No result establishes a geometric or cosmological correspondence.
- A passing CI run without a real SQL snapshot is not a scientific result.
- The ecdata comparison is not an independent rank certificate.
- A repeatable-read mirror transaction does not establish synchronization with production at retrieval time.


## Acquisition history and canonical frozen snapshot

The first successful SQL mirror acquisition completed on 2026-12-07 at 16:37:07.349641 UTC. Its read-only REPEATABLE READ transaction returned 5,113 rows from `public.ec_curvedata`; the in-transaction `COUNT(*)` result and fetched row count both equaled 5,113. The database reported PostgreSQL 18.4. This initial acquisition did not independently measure mirror replication lag.

PR #4 subsequently refreshed and froze the canonical snapshot on 2026-12-09 at `2026-12-09T07:42:15.780303Z`, as recorded in the current manifest. The refresh returned the same 5,113 rows and preserved the same normalized, raw-export, and query digests. The 2026-12-07 timestamp is retained as the historical first acquisition; the manifest's 2026-12-09 timestamp is the canonical retrieval time.

Recorded digests (identical in the initial acquisition and canonical refresh):

- Normalized `curves.jsonl` SHA-256: `254521bad45439af7c45eb1179751dfcf05eb6ac7f717d7867ee1d071d74f33c`.
- Raw `source_rows.jsonl` SHA-256: `a758e5a67b329e7e0da183bb287ae0115a787ac99bbdd4014e8fce491a1ec7a6`.
- Fixed `query.sql` SHA-256: `906b51b7ac5aded7a3b400e1573051eb22eb1294058a4f2813f85266bab09f43`.

The pinned ecdata comparison completed with `PASS_FULL_LABEL_AND_MODEL_MATCH`: 5,113 labels compared, no missing or extra labels, no model/conductor mismatches, and no mismatch among the 5,113 displayed rank values compared. The rank comparison remains descriptive and does not certify any additional algebraic rank.

The rebased PR #5 snapshot verifier and exact classifier, including all three Python test suites, completed successfully on 2026-12-09 ([GitHub Actions run 48261319813](https://github.com/LcosmosS/S.T.A.R.-Labs/actions/runs/48261319813)). The report status is `COMPLETED` and its conclusion is `COLLISION_FOUND_IN_OBSERVED_COHORT`. It records 5,113 records, 4,896 distinct first-three-coordinate groups, 217 candidate groups, 434 candidate-group rank-certified records, zero unresolved candidate-group rank records, 111 exact pair entries, and 5,113 exact Weierstrass-invariant verifications.

The explicit witnesses, rank justification, and formal injectivity consequence are stated in [ACSC v0.1 finite-cohort counterexample lemma](ACSC_V0.1_FINITE_COHORT_COUNTEREXAMPLE_LEMMA.md). A verified collision in a subset refutes injectivity of the same map on its full domain; a no-collision result on a finite subset would not establish global injectivity. The conclusion remains subject to the witness invariant/rank and mirror-fidelity qualifications. It does not establish a physical or cosmological correspondence.
