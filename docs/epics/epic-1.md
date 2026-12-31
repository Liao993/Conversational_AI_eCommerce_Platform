# Epic 1: build notes

What was built, what went wrong and why each option was chosen. The approved plan is the Notion page "F1 Project setup".

## 1.1 Threads, repo and rules

### Before the first pull request
- The thread sees both repos and Notion, the four workflow skills, `uv`, `gcloud`, `bq` and `gh`, and Python 3.13. No Databricks variable is set, so the project's own cloud environment works.
- The plan put the GitHub rules after the first pull request, because it assumed that GitHub needs to have seen the check `ci` before a rule can require it. The rules were set first instead, and the ruleset accepted the name. The first pull request therefore already had to pass its own new check.

### Choices
- **`just` as a Python package (`rust-just`).** One `uv sync` installs it with a locked version. A cloud thread is a new computer each time, so a tool that is installed by hand is missing in the next thread.
- **Actions are pinned to a commit, not a tag.** A tag can be moved to other code later. Dependabot updates the commit and the version comment together.
- **The check command holds only what exists.** It starts with ruff and pytest. sqlfluff, dbt and Terraform join with the first code they check. An empty check is green and proves nothing.
- **Dependabot for Terraform waits for `infra/`,** because it fails on a folder that does not exist.
- **The hook tests were written first.** 17 of 39 failed against the hook of the workflow template: all of them production commands and Google login files, which the template leaves to each project.
