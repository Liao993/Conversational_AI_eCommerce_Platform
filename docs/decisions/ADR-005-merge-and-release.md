# ADR-005: A merge is not a release

Status: Accepted, Dec 30, 2026 (written Dec 31, 2026)
Feature: F1 Project setup

## Context
The agent merges its own pull requests when CI is green. Writing `analytics_prod` needs the owner's click.

## Decision
- A pull request builds and tests the models as `sa-ci-pr` in its own dataset, `analytics_ci_pr_NUMBER`, which the same job removes.
- A merge that changes `dbt/` starts `release.yml`. A preview job without a Google sign-in lists the merges since the last successful release and the models. The deploy job waits in the `production` environment, then runs `dbt build` as `sa-prod`.
- A new release cancels older ones that still wait. After the click, the deploy also refuses to run if a newer release exists, so an old approval can't put old code into prod.

## Alternatives
- **Release on every merge without a click.** Faster, but nothing stops a wrong model before it reaches prod.
- **A release branch or tags.** One more thing for the agent and the owner to keep in step, with no extra protection.
- **GitHub's concurrency group alone to replace waiting runs.** It replaces runs that are queued, and it can only cancel a running one by also cancelling a deploy that is half done. The workflow cancels waiting runs itself.

## Consequences
- Merged and released can differ until the owner clicks. The preview shows the difference.
- To go back, revert in a new pull request and release it.
- A change outside `dbt/`, such as a dbt version update in `uv.lock`, reaches prod with the next release that changes `dbt/`.
