# Conversational AI for E-commerce

Business users ask questions in plain English and get correct, explainable answers from curated BigQuery tables. Stack: dbt, BigQuery, GitHub Actions, Terraform.

## Workflow
- Features go through three skills, which hold the full rules: `feature-plan` until the owner approves the Feature plan, `feature-build` (one session per subfeature), then `feature-review`. A message that is only a link to a feature page or Feature plan means `feature-build`.
- Build only from a Feature plan the owner approved in chat, and never write an approval the owner did not give. Do not open the project plan during a build.
- Every change goes on a new branch, tests first, with a pull request. Run only the tests for the changed code, and `uv run just check` once before the pull request. Merge it yourself when CI is green and any needed review has no open finding, unless that would release unfinished work.
- Never deploy to production, never use the owner's admin login or a production login, never approve a release (also not through the GitHub API) and never change a release environment.
- Never ask for a secret in chat, and never write one in Notion or in code.
- Save tokens: keep command output short (show the error, not the whole log), search before reading, read a file or page once, use a subagent only for the review, a wide search or a long log, and no agent teams, loops or extra worktrees.
- Say "it works" only after checking the diff and the test results. Link both.
- Important decisions go in docs/decisions/ as ADRs.
- A cloud thread in a project may not run `.claude/hooks/guard.py`. Follow its rules anyway: no secret or Google login files, no table drops, no force push, no push to `main`, no `--target prod`, no `terraform apply` and no `gcloud auth login`.
- Feature pages: the Notion database "Epics". This repo is public, so write Notion page names here, never links, email addresses or billing ids.

## This project
- `uv sync` installs everything. `uv run just check` is the full check, and `uv run just fix` repairs the style.
- No Google login exists in a thread. Anything that touches BigQuery runs in GitHub Actions, as the dev or CI account.
- If a variable that starts with `DATABRICKS_` is set, the thread runs in the wrong cloud environment: stop and tell the owner.
- Docs: `docs/architecture.md`, `docs/implementation-status.md`, `docs/epics/epic-N.md` and `docs/decisions/`. Say what went wrong and why each option was chosen, because the owner writes articles from them.
