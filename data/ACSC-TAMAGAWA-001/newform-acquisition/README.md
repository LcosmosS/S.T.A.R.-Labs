# Frozen LMFDB newform acquisition inputs

This directory documents the exact 222-class source inputs used for the PR #20 Route C revalidation.

## Source artifact and retrieval

- GitHub Actions artifact: `acsc-222-newform-acquisition-and-validation`
- Artifact ID: `16654869591`
- Workflow run: `49064461594`
- Format: ZIP
- Original ZIP SHA-256: `da6269177f5ea37ae897e1323bd43af2cfe4fc137cac7a76491a15b5c1fbd6eb`
- Size: 238,969 bytes
- GitHub-reported expiration: `2027-03-13T04:01:12Z`

A fresh checkout can retrieve the source ZIP while GitHub retains the artifact:

```sh
gh api repos/LcosmosS/S.T.A.R.-Labs/actions/artifacts/16654869591/zip > acsc-222-newform-acquisition-and-validation.zip
printf '%s  %s\n' 'da6269177f5ea37ae897e1323bd43af2cfe4fc137cac7a76491a15b5c1fbd6eb' acsc-222-newform-acquisition-and-validation.zip | sha256sum --check -
unzip -q acsc-222-newform-acquisition-and-validation.zip -d newform-acquisition
```

The PR #20 workflow performs the same authenticated download and digest check using its read-only Actions token. It does not attempt to create a GitHub Release or require `contents: write`. The workflow preserves the existing cohort-count and manifest checks, then regenerates the derived `newform-match-report.json` through the exact q-expansion validator.

**Retention limitation:** this is the original Actions artifact, not a permanent repository archive. It is currently recoverable but expires on the date above. A durable repository or release copy must be published before expiry; the read-only pull-request workflow deliberately does not create or publish one.

## Snapshot provenance

The source manifest records the LMFDB read-only PostgreSQL SQL-mirror snapshot timestamp `2026-12-13T04:01:29.566439+00:00`. The artifact contains the acquisition receipt, 222-row newform registry, source manifest, derived match report, and 222 canonical per-label source-row JSON records. The workflow regenerates the match report and does not treat that derived report as source evidence.

## Scientific boundary

This is a preserved source-channel acquisition, not independent investigator replication. Its form-level validator can establish only `FORM_LEVEL_MATCH_ONLY`. It does not provide local inertia-filtration or Swan-integral evidence and does not promote ACSC signature, global-injectivity, or physical-correspondence claims.
