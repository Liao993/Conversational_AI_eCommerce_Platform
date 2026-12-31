# Conversational AI for E-commerce

Stack: dbt, BigQuery, GitHub Actions, Terraform.

## Workflow
- Features: `feature-plan`, `feature-build`, then `feature-review`. A bare feature page link means `feature-build`. Build only what the owner approved in chat. Feature pages: Notion database "Epics".
- Every change: new branch, tests first, pull request, `uv run just check` (`uv sync` installs, `uv run just fix` repairs style). Merge when CI is green and any review is closed, unless it releases unfinished work. Say "it works" only with diff and test results linked.

## Never
- Deploy to production, use the owner's or a production login, approve a release, or change a release environment.
- Read secret or Google login files. Ask for or write a secret.
- Drop tables, force push, push to `main`, or run `--target prod`, `terraform apply` or `gcloud auth login`.
- Put Notion links, emails or billing ids in this public repo.

## Good to know
- Threads have no Google login: BigQuery work runs in GitHub Actions. A `DATABRICKS_` variable means wrong environment: stop and tell the owner.
- In `docs/` and `docs/decisions/`, record what went wrong and why each option was chosen.
