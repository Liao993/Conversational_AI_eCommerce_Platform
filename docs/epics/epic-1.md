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

## 1.2 Google Cloud and cost controls

### The order of the steps
The owner tried step 9 (`bash infra/bootstrap.sh`) before step 8 had written the script: "No such file or directory". The page showed the owner's steps and the agent's step as one list, and nothing said that step 9 waits for a merged pull request. **Lesson:** a step of the owner that depends on code needs its "not before" written next to the command.

### Choices
- **`scripts/terraform.sh` instead of the Terraform that is installed.** The plan let the start script check the version in Cloud Shell and stop if it was too old. Downloading the pinned version with a checksum removes that stop, and threads and CI use the same file.
- **`terraform test` with fake providers.** It plans the whole setup without a Google login, so quota numbers, account grants and trust rules are tested before anything exists. It does not prove that Google accepts them. Step 9 and step 11 do.
- **The account for pull requests is `sa-ci-pr`, not `sa-ci`.** Google wants 6 to 30 characters for an account name, and `sa-ci` has 5. The plan had not been checked against that rule. A test holds it now.
- **One yes-or-no attribute per account in the sign-in rule.** A grant can match only one attribute of the token, but `sa-prod` needs branch and environment together. So each account's full condition is computed into its own attribute.
- **`google.subject` is the repository id and run id, not GitHub's `sub`.** Google allows 127 bytes, which this repository's name and a long branch name can pass.
- **The live test is a Python script, not steps in the workflow.** A refusal only counts if it has the expected reason. That logic has its own tests, so a network error can't pass as "refused".

### What the independent review found
- **`sa-plan` could have overwritten the Terraform state.** It had `storage.objectUser`, to save plans and locks. It runs on `main` without a click, so merged code could have changed the state that `sa-terraform` applies later. It now only reads. 1.4 has to plan with `-lock=false`, and needs a narrow create-only grant if it stores the plan in the bucket.
- **The byte-cap test could have been answered by the wrong limit.** The very large query is over the cap and over the daily quota, and Google does not say which it checks first. The cap is now proven with a tiny cap on a small table, and the large query records what either limit refuses.
- **The budget would have stayed silent during a free trial,** because credits lower the counted cost to 0. It now counts the cost before credits.

### Known gap for 1.4
Terraform prints ids of budget and billing grants, and they contain the billing account id. In Cloud Shell only the owner sees it. A workflow in this public repo has to mask it before the first run.

### Creating the setup in Cloud Shell
`terraform plan` first failed with HTTP 403, "Caller does not have required permission to use project", although the same person had just created the project. It worked after `export GOOGLE_OAUTH_ACCESS_TOKEN="$(gcloud auth print-access-token)"`, which makes Terraform use the sign-in of `gcloud`. The likely cause is that Terraform was using other credentials than `gcloud`. This was not confirmed. **Lesson:** two tools in the same shell do not always sign in the same way.

Terraform then created all 44 parts. The quota and budget numbers in the console matched the code, so the unit of the quota is MiB.

### The broken moment: what the limits stopped
From the [live test](https://github.com/Liao993/Conversational_AI_eCommerce_Platform/actions/runs/53046947654), Dec 31, 2026. All refusals came from Google on the first run.

| Tried, signed in as `sa-dev` | Google's answer |
| --- | --- |
| Create a table in `analytics_prod` | `Access Denied` |
| Sign in as `sa-prod` from a branch | `Permission 'iam.serviceAccounts.getAccessToken' denied` |
| Read a small table with a 10 MiB cap | `Query exceeded limit for bytes billed` |
| `SELECT content FROM bigquery-public-data.github_repos.contents` | `Query exceeded limit for bytes billed: 1000000000. 2665528426496 or higher required.` |

That one column is 2.42 TiB. Without the limits, one run would cost about USD 8.90 after the free 1 TiB, and a job that runs it every day about USD 448 in 30 days (USD 6.25 per TiB). Nothing was read, so it cost nothing. The daily quota of 30 GiB would also have refused it, but the byte cap answered first.

### Dev tables live one year, not 180 days
The owner asked for a longer life after seeing the setup. Prod tables never expire either way. The cost of the longer time: a forgotten test table uses the free 10 GiB, which dev and prod share, for up to a year. Release checks add up the storage, so it shows there. A change of this value reaches only tables created afterwards, and dev was still empty.

## 1.3 First dbt model and release

### Choices
- **The first model is a view on the public table of distribution centers.** It is one of the planned models, so it is not thrown away, and it stores no data while the licence question is open (ADR 001).
- **A CI dataset per pull request** (`analytics_ci_pr_NUMBER`), so two open pull requests can't overwrite each other's tables.
- **`ci` expects the dbt job to be skipped on `main`.** Google lets `sa-ci-pr` in from a pull request only. The old rule, "every job must succeed", would have failed every run on `main`, so the last job now states what it expects from each job.
- **sqlfluff reads the SQL with the Jinja templater,** not the dbt one. The dbt templater needs a connection to BigQuery, and a thread has no Google login.
- **The release cancels waiting runs itself** instead of relying on GitHub's concurrency group (ADR 005).

### The proof that CI removes its dataset after a failure
A test was broken on purpose (`accepted_values` of the key set to 0). In the [CI run](https://github.com/Liao993/Conversational_AI_eCommerce_Platform/actions/runs/53049520838) dbt reported `FAIL 10`, the job `ci` failed, and the step that removes `analytics_ci_pr_14` still ran.

### What the independent review found
- **An old release could still reach prod.** Cancelling older waiting runs is not enough: two merges close together, or a rerun of an old release, leave an older run that can be approved later. The deploy job now checks after the click that no newer release exists.
- **The storage line was misleading.** It showed the size of one dataset next to the 10 GiB that dev and prod share. It now says "this dataset alone". No account may read both datasets, so the total is added up by hand in step 14.
- **The GitHub token with `actions: write` was visible to all steps of the preview,** also to third-party packages. Only the two steps that call `gh` get it now.

### The first release
The owner approved the [release run](https://github.com/Liao993/Conversational_AI_eCommerce_Platform/actions/runs/53050189174) on Dec 31, 2026. It built the view in `analytics_prod`, and both dbt tests passed (PASS=3). The CI datasets were removed. `analytics_prod` and `analytics_dev` each hold 0 bytes of the free 10 GiB, because a view stores no data.

A Dependabot run can sign in to Google and run the dbt tests, so monthly updates are tested like any other change. An update that edits `release.yml` also queues a release after its merge.

## 1.4 Later Google Cloud changes through GitHub

`.github/workflows/infra.yml` runs on `main`: `sa-plan` shows the change, the run waits for the owner's click in the environment `infra`, and `sa-terraform` applies it.

### Choices
- **No saved plan file.** The plan saved Terraform plans to the private bucket. `sa-plan` may only read that bucket, so it would have needed a new write grant, and a plan file holds the email and billing id in clear text. Instead, `apply` plans again and compares a fingerprint (SHA-256) of the changes with the one that was shown. If they differ, for example because someone changed something in the console in between, nothing is applied. The other option, a create-only grant on a `plans/` folder, applies the very same file but keeps a copy of the private values and needs clean-up.
- **All Terraform output goes through one filter.** The repo and its logs are public, and ids of budget and billing grants contain the billing account id. `scripts/infra_run.py` captures the output and hides billing ids and email addresses before anything is printed. GitHub's own masking was the other option, but it needs the values to be read first.
- **Every run waits, also with no changes.** That is what the test run of step 16 shows. The workflow starts only when the Terraform code or the workflow changes, so there are few useless clicks.

### What went wrong
- **`sa-plan` could read, but not count its calls.** The provider sends every call with the project to count it on (`user_project_override`), which needs `serviceusage.services.use`. None of the read roles of `sa-plan` holds it, so it gets `roles/serviceusage.serviceUsageConsumer`. Found by reading the roles before the first run, not by a failure. Only the owner can apply this first grant, because the workflow that could is the one that needs it.

### What the independent review found
- **The fingerprint was built from private values.** It is printed in the public log, so someone who knew the rest of a change could have tested guesses of the email against it. It is now built after the private values are hidden. The price: a change of only the email between plan and apply would not be noticed, and only the owner can make one.
- **The click depends on a GitHub setting that the code can't see.** A job that names an environment without a required reviewer runs at once. The owner set up `infra` in step 5, and the test run has to show that it waits.

### What this workflow can't change
- **Grants on the billing account.** `sa-terraform` may manage budgets, not who may see the billing account. Such a change runs in Cloud Shell.
- **A new Google service.** `infra/bootstrap.sh` turns services on, so it runs again in Cloud Shell.

### The test run
The first [Infra run](https://github.com/Liao993/Conversational_AI_eCommerce_Platform/actions/runs/53049557913) failed at `plan`, as expected before the grant. The owner applied the grant in Cloud Shell. The agent then could not start the run again: GitHub refuses rerun and manual start from a thread (HTTP 403), so the owner clicked "Re-run all jobs". `plan` said `No changes`, `apply` waited for the click in `infra`, and then changed nothing (0 added, 0 changed, 0 destroyed). **Lesson:** a step that needs a run restarted is the owner's step, and the plan should say so.

### The first Dependabot update
Pull request 9 moved `google-github-actions/auth` from 3.0.0 to 3.1.0. It edits `release.yml` and `infra.yml`, so its merge started both a release and an Infra run, and each waited for a click. Both passed: the [release](https://github.com/Liao993/Conversational_AI_eCommerce_Platform/actions/runs/53057714666) and the [Infra run](https://github.com/Liao993/Conversational_AI_eCommerce_Platform/actions/runs/53057714667).

## Proof for each "Done when" point

| Point | Proof |
| --- | --- |
| The first model reached `analytics_prod` after a click | [Release run](https://github.com/Liao993/Conversational_AI_eCommerce_Platform/actions/runs/53050189174) |
| A pull request with a failing test can't be merged | [Pull request 2](https://github.com/Liao993/Conversational_AI_eCommerce_Platform/pull/2), refused |
| Budget and quota show the right numbers | Checked by the owner in the console (step 10) |
| A query over the byte cap is refused, with its cost recorded | [Live test](https://github.com/Liao993/Conversational_AI_eCommerce_Platform/actions/runs/53046947654) and "The broken moment" above |
| `sa-dev` writes dev and is refused in prod | Same live test |
| A branch can't sign in as `sa-prod` | Same live test |
| A Terraform run waits for a click and reports no changes | [Infra run](https://github.com/Liao993/Conversational_AI_eCommerce_Platform/actions/runs/53049557913) |
| A new thread finds the rules, skills and tools, and no Databricks login | Checked in a thread on Dec 31: four skills, `uv`, `gcloud`, `bq`, `gh`, no `DATABRICKS_` variable |

One thing did not work: the thread still lists the marketing, design and pdf-viewer plugins, which step 1 and `.claude/settings.json` were meant to turn off.
