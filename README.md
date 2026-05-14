# B12 Application Submission

This repository submits a B12 application from GitHub Actions using a canonical JSON payload and an `X-Signature-256` HMAC header.

## Required GitHub configuration

Add these repository variables:

- `B12_NAME`
- `B12_EMAIL`
- `B12_RESUME_LINK`

Add this repository secret:

- `B12_SIGNING_SECRET`

Use the signing secret value:

`hello-there-from-b12`

## Run it

1. Open the repository Actions tab.
2. Run the `Submit B12 Application` workflow manually.
3. Copy the printed `Submission receipt` value from the workflow logs.

The workflow automatically derives:

- `repository_link` from the current repository
- `action_run_link` from the current GitHub Actions run
- `timestamp` as the current UTC ISO 8601 timestamp
