# ACSC-TAMAGAWA-001 target data

This directory contains the prospective target-scope lock and implementation notes for the exact local reduction and Tamagawa invariant screen.

- `target_scope.json` pins the existing 222-class / 111-pair cohort from ACSC-TORSION-001.
- The source cohort, original LMFDB snapshot, fiber report, and completed torsion reports are pinned by SHA-256 and Git blob object IDs.
- The three representative transformations are inherited unchanged from the torsion cohort.
- No live LMFDB acquisition is performed.

## Runner and output

The implementation is `tools/run_acsc_tamagawa.py`, with a Magma batch template at `tools/acsc_tamagawa_magma.template.m`. It processes all bad primes for the 666 fixed representative models. Sage calls `local_data(p, algorithm="pari")`; this uses PARI `ellglobalred` explicitly. SageMath 10.10's generic Q-field path was tested but failed at `QQ.uniformizer()` for the local Tate calculation; Magma's `LocalInformation` / `ReductionType` routines provide the independent cross-check when a licensed Magma executable is configured.

Run from the repository root:

~~~bash
sage -python -m unittest discover -s tests -p 'test_acsc_tamagawa.py' -v
sage -python tools/run_acsc_tamagawa.py \
  --target-scope data/ACSC-TAMAGAWA-001/target_scope.json \
  --output reports/ACSC-TAMAGAWA-001/local_reduction_tamagawa_report.json
~~~

Set `MAGMA_EXECUTABLE` or put `magma` on `PATH` to enable the independent Magma computation. Magma and its license are not distributed with this repository.

The GitHub Actions workflow runs SageMath 10.10's explicit PARI-backed rational local-data path with `contents: read` permissions and checkout credentials disabled. It generates a fresh report in the runner temporary directory, compares the full deterministic JSON with the committed report, and uploads the generated artifact. It does not overwrite the committed report or push to the PR branch. The report path is included in the pull-request path filter, so report-only changes are validated. If the comparison fails, download the artifact and commit its JSON in a reviewed change.

If Magma is not available to the runner, the workflow accepts only a Sage-complete `PARTIAL_SAGE_ONLY_MAGMA_UNAVAILABLE` report: Magma agreement is marked unavailable; cross-engine verified local-only and incremental local separation remain `UNRESOLVED`; the 22 already-certified torsion separations remain identified separately. Sage/PARI-only diagnostic differences are listed separately and are not promoted to verified separations. A partial report is not a completed two-engine experiment. Failed Sage computations or failed configured Magma execution/parsing fail the workflow.

## Output contract

The reproducible JSON result is:

`reports/ACSC-TAMAGAWA-001/local_reduction_tamagawa_report.json`

It keeps separate:
- local-only separation across the 111 core-signature collision pairs;
- incremental local separation among the 89 pairs not separated by torsion;
- the joint core + torsion + local outcome.

No local coordinate is added to the ACSC signature by this experiment.


## Report/code binding

Every generated JSON report records `environment.implementation_fingerprint`: SHA-256 hashes of the runner, Magma adapter template, and local-reduction protocol, plus a canonical hash over that mapping. The fingerprint intentionally does not include the report file or the commit SHA, so committing a regenerated report does not invalidate its own provenance. The `environment.platform` field records the stable operating-system family (for example, `Linux`), not the ephemeral kernel release, runner image, or cloud-host identifier; those host-specific values made otherwise identical runs differ across GitHub-hosted runner instances. CI generates a fresh report separately and compares the full JSON to the committed copy; stale or hand-edited report content fails validation.
