# Architecture

What exists, and what is planned. A part moves from "planned" to "built" in the pull request that builds it.

## The path of a change

1. A change goes on a branch and gets a pull request.
2. CI runs `uv run just check`. The ruleset on `main` requires one check, `ci`.
3. The agent merges when `ci` is green.
4. Planned (1.3): a merge that changes `dbt/` starts a release, which waits for the owner's click before it writes to `analytics_prod`.

## Parts

| Part | State | Where |
| --- | --- | --- |
| Agent rules, skills and safety hook | Built (1.1) | `AGENTS.md`, `.claude/`, `.agents/` |
| Check command and CI | Built (1.1) | `justfile`, `.github/workflows/ci.yml` |
| Monthly version updates | Built (1.1) | `.github/dependabot.yml` |
| Google Cloud project, datasets, accounts, budget and quota | Planned (1.2) | `infra/` |
| dbt project, first model and release | Planned (1.3) | `dbt/` |
| Google Cloud changes through GitHub | Planned (1.4) | `.github/workflows/` |

## Why there is one required check

GitHub blocks a merge by the name of a check. If every job were required by name, each new job would need another visit to the repository settings, and a forgotten one would not block anything. So one last job, `ci`, waits for all others and fails when any of them failed, was cancelled or was skipped. A new job only has to be added to its `needs` list.

The last job runs with `if: always()`. Without it, GitHub skips the job when an earlier one fails, and a skipped required check counts as passed.

## What limits an agent

| Limit | Strength |
| --- | --- |
| Ruleset on `main`: pull request and green `ci`, no bypass | GitHub enforces it for everyone |
| Environments `production` and `infra` with a required reviewer | GitHub waits for a click, but it sees the agent and the owner as the same person. That an agent never clicks is a rule, not a full block |
| `.claude/hooks/guard.py` | Blocks commands in a session on a computer. Cloud threads don't run it and follow the same rules as text |

The hook matches the text of a command, so it also blocks harmless mentions and misses a command that is put together at run time. It prevents accidents. The real limit is what each Google account may do (1.2).
