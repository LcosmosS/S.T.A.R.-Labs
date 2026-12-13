# Frozen LMFDB newform acquisition inputs

This directory preserves the exact 222-class source inputs used for the PR #20 Route C revalidation. The workflow no longer depends on the original expiring Actions artifact.

## Content-addressed bundle

- File: `acsc-222-newform-acquisition-inputs-v1.tar.xz`
- SHA-256: `ed31929e082168b779c7da8b64ff5d880f815a77818b96a2146322b80d052b86`
- Size: 46,620 bytes
- Contents: acquisition receipt, 222-row newform registry, source manifest, and 222 canonical per-label source-row JSON records.

The generated `newform-match-report.json` is intentionally excluded because it is a derived output. PR #20 regenerates it by running the committed validator against the frozen cohort, target-scope pins, registry, manifest, and source records.

## Original acquisition lineage

The source files were unpacked from Actions artifact `acsc-222-newform-acquisition-and-validation`, artifact ID `16654869591`, from workflow run `49064461594`. The original downloaded ZIP was re-hashed against the GitHub artifact digest `sha256:da6269177f5ea37ae897e1323bd43af2cfe4fc137cac7a76491a15c5b1fbd6eb`. That temporary artifact expires; this checked-in archive is the durable, versioned copy used by CI.

The frozen LMFDB read-only SQL-mirror snapshot timestamp recorded in the acquisition receipt is `2026-12-13T04:01:29.566439+00:00`. The source manifest retains the original query, protocol, file hashes, frozen cohort and target-scope pins, and promotion boundaries.

## Scientific boundary

This is a preserved source-channel acquisition, not independent investigator replication. Its form-level validator can establish only `FORM_LEVEL_MATCH_ONLY`. It does not provide local inertia-filtration or Swan-integral evidence and does not promote ACSC signature, global-injectivity, or physical-correspondence claims.
