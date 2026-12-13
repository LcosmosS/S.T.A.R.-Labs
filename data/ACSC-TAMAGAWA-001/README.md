# ACSC-TAMAGAWA-001 target data

This directory contains the frozen target-scope lock and implementation notes for the exact local reduction and Tamagawa invariant screen.

- target_scope.json pins the existing 222-class / 111-pair cohort from ACSC-TORSION-001.
- The source cohort, original LMFDB snapshot, fiber report, and completed torsion reports are pinned by SHA-256 and Git blob object IDs.
- The three representative transformations are inherited unchanged from the torsion cohort.
- No live LMFDB acquisition is performed.

## Active protocol and runner

The original mathematical and prospective specification is preserved in theories/ACSC/ACSC_TAMAGAWA_LOCAL_REDUCTION_PROTOCOL_v0.1.md. PR #14 adds theories/ACSC/ACSC_TAMAGAWA_LOCAL_REDUCTION_PROTOCOL_v0.2.md, which replaces the unavailable Magma requirement with a dual-algorithm Sage check:

1. SageMath `local_data(p, algorithm="pari", proof=True)`, using PARI `elllocalred` for local conductor/Kodaira/Tamagawa data; Sage's global minimal-model calculation supplies the minimal-discriminant valuation separately.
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

## Independent Python/Hecke implementation — PR #15

The implementation design is specified in [ACSC-TAMAGAWA-001 independent implementation protocol v0.1](../../theories/ACSC/ACSC_TAMAGAWA_INDEPENDENT_IMPLEMENTATION_PROTOCOL_v0.1.md), under the staged plan in the [independent verification roadmap](../../theories/ACSC/ACSC_TAMAGAWA_INDEPENDENT_VERIFICATION_ROADMAP_v0.1.md).

PR #15 adds:

- `tools/acsc_tamagawa_python.py`: standard-library-only exact rational Tate algorithm with explicit characteristic-2/3 branches and finite-field polynomial root counting;
- `tools/build_acsc_tamagawa_independent_inputs.py`: SHA/blob-verified construction of the exact 1,560-row matrix from the frozen PR #14 scope and cohort;
- `tools/run_acsc_tamagawa_python.py`: per-row Python execution, frozen conductor/discriminant checks, and three-representative invariance checks;
- `julia/acsc-tamagawa/run_hecke.jl`: Hecke 0.41.4 adapter pinned to source commit `6db2ba3dcee80d76f98e945f6dc6a44394c5cc47`;
- `tools/compare_acsc_tamagawa_engines.py` and `.github/workflows/acsc-tamagawa-independent.yml`: exact key coverage and field comparison across the two engines.

The standard-library fixtures cover selected Kodaira/Tamagawa cases, split/nonsplit multiplicative reduction, characteristics 2 and 3, rational-affine model invariance, tame conductor recomputation for p>=5, and a small completed-L-function t-split smoke test. The Python 1,560-row cohort run has passed against the frozen references, and the Python/Hecke field comparison has also passed with 1,560/1,560 agreements and zero disagreements. The Julia application Project.toml and pinned Manifest.toml are committed; CI instantiates that lock without re-resolving dependencies. The optional functional-equation run is blocked until an independently sourced and SHA-pinned newform label/level/root-number registry covering all 222 classes is provided.

The Python/Hecke work does not change the Sage v0.2 runner, workflow, report, or historical status. Its conductor record explicitly separates the tame term `epsilon_p` from the wild candidate `delta_p`; the p>=5 tame exponent is independently checked by the invariant-valuation criterion on a p-minimal model. The p=2,3 wild candidates are not certified by the Ogg identity. The frozen cohort's additive subsets are 222 classes at p=2 and 16 at p=3. The functional-equation harness checks global level/root number against a separately sourced newform registry, but that 222-entry registry has not yet been collected; it cannot uniquely identify a local Swan exponent if several primes are wrong. The frozen offline LMFDB `ec_localdata` dataset, additional seeded rational transformations, and optional eclib driver remain deferred.

## p=2,3 wild-term interpretation and Route D boundary

The p=2,3 quantity included in the completed PR #20 comparison is the Route C residual
`delta_p^{C,res}=v_p(N_f)-epsilon_p^{Sage,generic}`. The matched LMFDB newform level supplies the source-channel total-conductor exponent; SageMath 10.10 generic local reduction classification supplies the tame term. This residual is not a direct inertia-filtration calculation and is not a separately evaluated Swan integral. The 1,560-row Python/Hecke/Sage agreement verifies componentwise software agreement on the prescribed inputs, not a Route D Swan calculation.

Route D remains a separate, unexecuted project. It requires its own exact local-field data, ramification-group filtration with explicit numbering conventions, representation action for an auxiliary `ell != p`, explicit residue-field/valuation/uniformizer/Frobenius conventions, and a separately evaluated exact Swan sum/integral. Required certificates are specified in [wild-conductor evidence protocol v0.2](../../theories/ACSC/ACSC_TAMAGAWA_WILD_CONDUCTOR_EVIDENCE_PROTOCOL_v0.2.md). No Route D data or Swan certificate is claimed in this directory.

## Output contract

The active deterministic JSON result is:

reports/ACSC-TAMAGAWA-001/acsc-tamagawa-generated-report.json

It reports Sage/PARI local-only diagnostics, Sage-generic local-only diagnostics, dual-algorithm certified local-only classifications, incremental classifications among the 89 pairs not separated by torsion, the joint core + torsion + local result, representative invariance, and per-field algorithm comparisons.

No local coordinate is added to the ACSC signature. A green pull-request computation run does not by itself establish report freshness: the publisher dispatches a separate read-only `workflow_dispatch` run after publishing the generated artifact. Check that dispatched run's conclusion and branch revision before claiming the committed report is fresh. The read-only dispatch run fails if the committed report is missing or differs from the freshly generated JSON. In all cases, the report's scientific status must still be read before claiming an outcome.

## Report/code binding and reproducibility

The report records a SHA-256 implementation fingerprint over the active runner and v0.2 protocol. The report and the fingerprint itself are excluded from the fingerprint inputs. The Sage computation job is read-only and validates provenance, full row counts, every field-level algorithm comparison, representative invariance, and pair accounting. A separate publisher job runs only after successful same-repository PR validation; it commits the exact generated JSON artifact to the PR branch and dispatches a fresh read-only run to verify full report equality on the updated head. Fork PRs do not receive repository write permissions.

## Independent Python/Hecke follow-on

The implementation is tracked in PR #15. The standard-library Python engine and pinned Hecke.jl adapter are executed by a separate workflow. Do not infer cross-engine agreement from the existing PR #14 SageMath results or from Python unit fixtures. Report the independent result only after the workflow artifact demonstrates 1,560/1,560 rows per engine, no errors or mismatches, exact agreement on the prescribed local invariant fields, and representative invariance. The cohort is reused from PR #14; it is not a newly acquired independent dataset. Ogg's formula is a structural consistency check, not an independent conductor computation. No ACSC signature update is authorized.
