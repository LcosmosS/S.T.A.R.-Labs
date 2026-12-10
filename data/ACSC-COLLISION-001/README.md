# ACSC-EXP-COLLISION-001 — LMFDB SQL Pilot Snapshot

Primary source: the officially documented, read-only LMFDB PostgreSQL mirror (devmirror.lmfdb.xyz:5432, database/user lmfdb). The snapshot is obtained with direct parameterized SQL, not the HTTP API.

The freezer executes COUNT(*) and the ordered ec_curvedata query inside one read-only REPEATABLE READ transaction. It records the exact SQL text and hash, parameters, schema/columns, database version, transaction isolation/read-only state, retrieval time, row count, and SHA-256 hashes for both the raw SQL-row export and normalized JSONL.

Expected outputs after a successful freeze:

- source_rows.jsonl: exact, losslessly serialized SQL result rows.
- curves.jsonl: normalized audit input with exact rational j and conservative rank status.
- query.sql and manifest.json: the complete query and source/transaction/hash provenance.
- ecdata/: selected upstream files pinned to one Git commit, including the upstream Artistic License 2.0.
- ecdata_comparison.json: label/model comparison results. Any discrepancy is retained rather than silently repaired.

The SQL mirror is read-only but may lag production. A repeatable-read transaction makes the count and row extraction internally consistent; it does not prove that the mirror is synchronized with the production database.

The ecdata files are source data for LMFDB elliptic-curve pages. They are a pinned secondary comparison for label and Weierstrass-model ingestion, not an independent algebraic-rank certification source. The `allbsd` file is retained and hash-verified but is not used to certify ranks.

Rank policy: promote only analytic rank 0 or 1 when the displayed rank agrees under the cited LMFDB reliability statement. Other ranks remain JSON null and unresolved pending individual descent evidence.

GitHub Actions must be configured with the repository secret LMFDB_PGPASSWORD, containing the documented read-only mirror password. The password is not stored in Git. The workflow first checks runner TCP reachability to port 5432 and then fails closed if the secret or connection is unavailable.

No collision outcome is claimed by snapshot acquisition.
