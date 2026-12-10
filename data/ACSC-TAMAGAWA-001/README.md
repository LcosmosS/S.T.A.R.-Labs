# ACSC-TAMAGAWA-001 target data

This directory contains the prospective target-scope lock for the exact local reduction and Tamagawa invariant screen.

- target_scope.json pins the existing 222-class / 111-pair cohort from ACSC-TORSION-001.
- The source cohort, original LMFDB snapshot, fiber report, and completed torsion reports are referenced by hashes and/or Git blob object IDs.
- The three representative transformations are inherited unchanged from the torsion cohort.
- No new LMFDB acquisition, local-data output, or experiment execution is present in this directory yet.

The runner must fail closed on any provenance mismatch. Local results will be written to reports/ACSC-TAMAGAWA-001/local_reduction_tamagawa_report.json only after the protocol is fixed and its implementation is reviewed.
