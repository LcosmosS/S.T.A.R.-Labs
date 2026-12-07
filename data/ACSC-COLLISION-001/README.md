# ACSC-EXP-COLLISION-001 — LMFDB Pilot Snapshot

This directory is reserved for the frozen LMFDB ec_curvedata pilot snapshot with conductor 1 through 1000.

The intended freeze outputs are:

- curves.jsonl: normalized exact cohort, one rational-isomorphism class per line.
- manifest.json: SHA-256, query provenance, page offsets, per-page timestamps and hashes, plus the observed cutoff witness.
- raw_pages/: byte-preserved LMFDB API responses through the first record with conductor greater than 1000.

**Current state: blocked; no snapshot has been frozen.** GitHub-hosted runners currently receive a Google reCAPTCHA challenge instead of the LMFDB JSON API response. The freezer fails closed and does not write a manifest or declare the cohort complete. A workflow warning is not a data snapshot.

The freeze must be performed through a legitimate retrieval path that can access the public LMFDB API. The raw pages and their provenance must then be preserved and validated before PR #5 can run a scientific audit.

Rank policy: only analytic rank 0 or 1, with displayed LMFDB rank agreeing, is promoted to algebraic rank under the reviewed LMFDB reliability statement. All other ranks remain JSON null and unresolved pending individual descent evidence.

No collision outcome is claimed by snapshot acquisition alone.
