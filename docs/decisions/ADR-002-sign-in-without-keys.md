# ADR-002: GitHub Actions signs in without a key, with one account per job

Status: Accepted, Dec 30, 2026 (written Dec 31, 2026)
Feature: F1 Project setup

## Context
The repo is public, and agents work in it. Runs have to read and write BigQuery, and only an approved release may write prod.

## Decision
Workload Identity Federation: a GitHub Actions run trades its short-lived token for a Google one. There is no key file, and a cloud thread has no Google login. Six service accounts, one per job. Google trusts only this repository's and owner's ids, and each account has its own condition on event, branch and GitHub environment. `sa-prod` and `sa-terraform` work only from `main` through an environment that waits for the owner's click.

## Alternatives
- **A key file as a GitHub secret.** Simple, but it is valid until someone deletes it, and a mistake in a public repo or a log leaks it. Google advises against keys.
- **One account for everything.** Less to set up, but a pull request run could write prod.
- **Match GitHub's `sub` text.** One string that changes its shape with the kind of run. Separate claims are easier to read and test, and ids survive a rename while a recreated repo of the same name is not trusted.

## Consequences
- Every test against BigQuery goes through GitHub Actions.
- `sa-dev` works from any branch. Whoever can push a branch can write dev, which holds nothing that dbt can't rebuild.
- `sa-plan` runs on `main` without a click and can read the Terraform state, which holds the owner's email and billing account id. A workflow that uses it must not print them.
- The real limit of an agent is what these accounts may do, not the safety hook.
