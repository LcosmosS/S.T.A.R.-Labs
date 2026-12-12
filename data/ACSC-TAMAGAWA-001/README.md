# ACSC-TAMAGAWA-001 target data

This directory contains the frozen target-scope lock and implementation notes for the exact local reduction and Tamagawa invariant screen.

- target_scope.json pins the existing 222-class / 111-pair cohort from ACSC-TORSION-001.
- The source cohort, original LMFDB snapshot, fiber report, and completed torsion reports are pinned by SHA-256 and Git blob object IDs.
- The three representative transformations are inherited unchanged from the torsion cohort.
- No live LMFDB acquisition is performed.

## Active protocol and runner

The original mathematical and prospective specification is preserved in theories/ACSC/ACSC_TAMAGAWA_LOCAL_REDUCTION_PROTOCOL_v0.1.md. PR #14 adds theories/ACSC/ACSC_TAMAGAWA_LOCAL_REDUCTION_PROTOCOL_v0.2.md, which replaces the unavailable Magma requirement with a dual-algorithm Sage check:

1. SageMath local_data(p, algorithm=pari, proof=True), using PARI ellglobalred.
2. SageMath local_data(p, algorithm=generic, proof=True, globally=True), using Sage's generic number-field local-data implementation and principal prime-ideal generators.

The two paths are different algorithms and code paths within SageMath. Agreement is a dual-algorithm computational cross-check, not independent replication by a separate software system or investigator. Magma remains a deferred possible third-system check; the active v0.2 workflow does not require or invoke it.

Run from the repository root with SageMath 10.10:

~~~bash
sage -python -m unittest discover -s tests -p 'test_acsc_tamagawa.py' -v
sage -python tools/run_acsc_tamagawa.py \
  --target-scope data/ACSC-TAMAGAWA-001/target_scope.json \
  --output reports/ACSC-TAMAGAWA-001/acsc-tamagawa-generated-report.json
~~~

The v0.2 runner processes all 666 fixed representative models at every bad prime. It compares Kodaira symbol, reduction class, Tamagawa number, conductor exponent, and minimal-discriminant valuation field by field. Generic-algorithm errors and algorithm disagreements are retained, never replaced by PARI values.

## Executed v0.2 result

The committed report records `DUAL_ALGORITHM_AGREEMENT` for the fixed cohort:

| Measure | Result |
|---|---:|
| Sage/PARI local rows | 1,560 / 1,560 |
| Sage generic Tate local rows | 1,560 / 1,560 |
| Field-level algorithm agreements | 1,560 / 1,560 |
| Algorithm disagreements or missing rows | 0 |
| Representative-invariance classes passing each path and agreement | 222 / 222 |
| Original collision pairs separated by the local tuple | 95 / 111 |
| Additional local separations after torsion | 73 / 89 |
| Pairs not separated by torsion or local data | 16 |
| Unresolved pair classifications | 0 |

The joint pair classification is 22 already separated by torsion, 73 additionally separated by local data, and 16 not separated by either. These are author-executed dual-algorithm results within SageMath 10.10. They are not independent replication by a second computer algebra system or investigator. Magma remains a deferred optional third-system check.

The result is finite-cohort evidence only. It does not establish global injectivity, a canonical geometric structure, a physical correspondence, or permission to change the ACSC signature.

## Proposed independent verification extension

The proposed follow-on is documented in [ACSC-TAMAGAWA-001 independent implementation and verification roadmap v0.1](../../theories/ACSC/ACSC_TAMAGAWA_INDEPENDENT_VERIFICATION_ROADMAP_v0.1.md). It plans a separately authored pure-Python Tate implementation using exact integer-backed arithmetic, a pinned Hecke.jl local-data comparison, a committed LMFDB `ec_localdata` JSON/CSV snapshot used offline by CI, and an optional later eclib driver. It also specifies independent conductor-identity and Ogg-formula checks, finite-field root counting, and deterministic Weierstrass-transformation invariance tests.

This is a planning document only. The active v0.2 execution continues to use the two existing SageMath algorithms. The Python engine, Hecke comparison, LMFDB snapshot, and eclib driver have not been implemented or executed by PR #14; they must be introduced as a separately versioned follow-on without changing the v0.2 report or its historical status.

## Output contract

The active deterministic JSON result is:

reports/ACSC-TAMAGAWA-001/acsc-tamagawa-generated-report.json

It reports Sage/PARI local-only diagnostics, Sage-generic local-only diagnostics, dual-algorithm certified local-only classifications, incremental classifications among the 89 pairs not separated by torsion, the joint core + torsion + local result, representative invariance, and per-field algorithm comparisons.

No local coordinate is added to the ACSC signature. A green pull-request computation run does not by itself establish report freshness: the publisher dispatches a separate read-only `workflow_dispatch` run after publishing the generated artifact. Check that dispatched run's conclusion and branch revision before claiming the committed report is fresh. The read-only dispatch run fails if the committed report is missing or differs from the freshly generated JSON. In all cases, the report's scientific status must still be read before claiming an outcome.

## Report/code binding and reproducibility

The report records a SHA-256 implementation fingerprint over the active runner and v0.2 protocol. The report and the fingerprint itself are excluded from the fingerprint inputs. The Sage computation job is read-only and validates provenance, full row counts, every field-level algorithm comparison, representative invariance, and pair accounting. A separate publisher job runs only after successful same-repository PR validation; it commits the exact generated JSON artifact to the PR branch and dispatches a fresh read-only run to verify full report equality on the updated head. Fork PRs do not receive repository write permissions.