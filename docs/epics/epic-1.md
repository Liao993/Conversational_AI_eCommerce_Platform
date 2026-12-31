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

### What the independent review found in the safety hook
- **It did nothing on a Mac with Apple's Python.** macOS ships Python 3.9, which can't read the type hint `str | None` without a special import. The hook crashed, and Claude Code treats a crashed hook as "allowed", so every command would have passed. The tests ran on Python 3.13 and could not see it. Fixed with that import, and checked by hand on Python 3.9. The workflow template has the same bug.
- **Common forms got through,** for example `cat .env*`, `bq rm`, `git push origin +branch`, `git checkout main && git push` and a command split over two lines. Each one is a test now.
- **The lesson:** a hook that matches text finds the mistakes that somebody thought of. GitHub's ruleset would have refused the pushes to `main` anyway, and that is why the hook is the second line and not the first.

### The proof that a failing pull request can't be merged
Pull request 2 held one test that always fails. In its [CI run](https://github.com/Liao993/Conversational_AI_eCommerce_Platform/actions/runs/53025641576) the job `check` failed, and the last job `ci` failed with it. A merge was then tried on purpose, and GitHub refused it with HTTP 405:

```text
Repository rule violations found
Required status check "ci" is failing.
```

The pull request was closed without merging. The try matters, because a red cross on a pull request only warns. It is the rule on `main` that stops the merge, also for the owner, since the bypass list is empty.

### Shorter agent rules
`AGENTS.md` had grown to 430 words, and every session loads it. Most of the detail (merging, reviews, saving tokens, decision records) was already in the feature skills, so it was deleted here, not moved into a new skill. A new skill loads only when an agent decides to use it, which is too weak for safety rules. Those stay in `AGENTS.md`, because cloud threads don't run the safety hook.
