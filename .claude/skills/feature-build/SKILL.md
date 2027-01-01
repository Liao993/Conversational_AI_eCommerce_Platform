---
name: "feature-build"
description: "Build and verify one feature from its approved Feature plan, one subfeature per session. Use when the message is only a link to a feature page or Feature plan, when the user says to build or continue a feature, or reports own steps (\"step 3 done\"). Not for writing or approving the plan (feature-plan), or for comments on the review page and closing the feature (feature-review)."
---

# Feature build

Second of three skills for one feature: `feature-plan`, then **`feature-build`**, then `feature-review`. The building agent builds, verifies and merges, one pull request at a time. One session builds one subfeature, or a part of it.

## Which skill now
Take the first row that fits, and load that skill if it is not this one. "15.1 done" during the build means that the user has read the files of that subfeature. "done" after the review page exists closes the feature.

| State of the feature | Skill |
| --- | --- |
| No Feature plan, no approval in its top line, or comments or approval on the plan | `feature-plan` |
| Approved, and a build step is still ⬜, also a step of the user | `feature-build` |
| Every build step ✅ and the user wrote that the last subfeature is done, or comments on the Review & Learning page, or "done" | `feature-review` |

With separate approvals, apply the table to the subfeature the user names, or else the first unfinished one. "check F1.2" means the Review page once every build step is ✅, and before that the Feature plan, Implementation and the subfeature pages. The user pastes one link, usually the feature page; "Start" below says which pages to open. A bare link to a feature that is not approved: say so and stop.

## Start
1. From the link, read the Feature plan (the decisions), Implementation (what the subfeatures share, and "Build order"), the page of the subfeature you build (its steps), and "Claude's notes" on Questions & notes, which say what is waiting. If the Feature plan names rows of the Metrics page, read that page too. That subfeature is the one the user names, or else the first one not ticked in "Build order". Leave the other subfeature pages closed. A feature without them has its steps on Implementation, and if "Build order" has no Done column, take the first subfeature with a ⬜ step. Then build from these pages. Never open the project plan during the build, except for "When something new comes up".
2. Look for the approval date in the top line of the Feature plan. If this subfeature has none, stop and say so. The user can write "check F1.2" for another review round or "approve F1.2".
3. Find the first ⬜ in the build steps of that subfeature, and continue there. The ticks show what earlier sessions finished. If that step belongs to the user and they say it is done, check it first. This session builds that step's row in "Build order", and never starts a subfeature before the one above it is finished. If the last merged pull request is not ticked yet, tick it first.
4. Check the plan against the real code and against what "Facts for the build" expects. If something differs, follow "When the plan and the code differ".

## Build one pull request
1. Take the next pull request of the plan, on its own branch, test first. Work out the files and tests yourself, since the plan does not list them.
2. Solve routine problems yourself: a failing test, a library quirk, a small gap in the plan that changes no decision. Note it under "Claude's notes" if it is worth remembering.
3. Keep command output short, because it stays in the conversation and costs tokens: use quiet flags, print only the lines or counts you need, and save long output to a file and read the part that matters. When something fails, show the error, not the whole log. If only a long log can explain a failure, give the log file and one question to a read-only subagent on a small model such as Haiku. It starts empty, so it does not read this conversation.
4. Put decision records and doc changes in the same pull request as the code.
5. Verify as below, then merge as below.
6. Before you tick, add up to three lines for this pull request to the table under "Claude's notes": subfeature, what happened, what we did, the lesson, and the pull request. The session closes later, and the review is written from these lines. Write nothing if nothing is worth remembering.
7. After the merge, tick all steps of that pull request and add its link in one update, without reading the page again. When the subfeature's last step is ticked, tick its row in "Build order" too. On the approved pages, change only the ticks, the links, the change log on the Feature plan, the status of a metric that is now released, and what the user agreed to.
8. Go on to the next pull request of this session. Do not stop to report progress. At the end of the subfeature, do "Files to read" below.

**Questions during the build:** answer in chat, in a few lines, what the user needs for a step or asks you directly. Comments on Implementation or a subfeature page wait until the user writes "check F1.2". Then answer them in one round, between two pull requests, with the "Comments in rounds" rules of `feature-plan`. What they write under "Your questions" is for the review: do not answer it, and do not remind them of it.

## Files to read, after each subfeature
When the last step of a subfeature is ticked, the user reads its code before anything else is built.
- Add one table at the top of Questions & notes, without reading the page: heading "Files to read: 15.1", columns File, New or Changed, Read or Skim, What it does, Skill, GitHub link. Take the files from the merged diff, one row per file, and link the changed lines for a changed file. "Read" is for logic: SQL and dbt YAML, scripts, workflows, Terraform. "Skim" is for tests and docs. Leave out generated lock files. Skill names the area (DE, AE, AI, SE) and two to four standard terms that the file really shows.
- Then stop: ask the user to read the files, write numbered questions under "Your questions", and write "15.1 done" in the project chat. Save the state under "Claude's notes" and resolve the thread.
- Do not answer the questions now, and do not write on the Review & Learning page. All answers go there once, after the last subfeature.
- When the user writes "15.1 done", the next session builds the next subfeature, or after the last one writes the review with `feature-review`.

## Hand over to a fresh session
A long session pays for its old output on every turn, and the ticks, "Claude's notes" and merged code hold all the next one needs.
- Hand over when the subfeature is finished, when the user has a step that will probably take more than an hour, after about three pull requests, or as soon as the conversation was summarized once. Never hand over in the middle of a pull request.
- First save the state: tick the steps, and write under "Claude's notes" what the next session must know, such as a waiting release run, never only in chat.
- **Nothing to wait for:** in a Claude project, ask the coordinator to start the next thread with the feature page link, the steps that are done and the steps that come next. Then resolve this thread. In a terminal, print the link and ask the user to run `/clear` and paste it.
- **A long step of the user comes next:** tell them what to do, save the state and resolve the thread. When they write "15.1 step 4 done" in the project chat, the coordinator starts a new thread, which checks the step and continues.
- **A short step comes next**, such as a release approval or a quick check: keep the thread open and check a release yourself. If nothing has happened after about 50 minutes, save the state and resolve the thread. After an hour the saved copy of the conversation expires, and one message in a long thread costs more than a fresh start.
- End every message that stops with where to answer: "write here", or "this thread is closed, write 15.1 step 4 done in the project chat".

## Verify before merge
- During a step, run only the tests for the code you changed. Run the project's full check command once before you open the pull request. CI must be green. A repo without CI runs the full check in the session.
- A change that produces data gets a data quality check in the sandbox: row counts, keys and nulls. Then check that the results are plausible: compare each number with its range or comparison on the Metrics page, and read a few of the highest and lowest rows. Explain or fix a result outside it, and never widen the range just to pass. Run both checks on the real input the release will use, all of it when it is reachable. Test data does not show a blank row or a duplicate name in one source file.
- When the real files are only on the user's computer, the file check the user runs there applies the same rules as the release: blank rows, repeated names, keys, missing columns, currency. A file that fails it never reaches a release.
- **Independent review**, for a pull request that changes data logic, security or access, release or CI setup, or more than about 100 lines of code. Not for wording, docs or ticks. Start one read-only subagent on a mid-size model such as Sonnet. Give it only the diff and the plan's "Done when", "How it is tested" and the metric definitions it touches. Ask for bugs, missed acceptance criteria, security or data risks, and any number whose definition could mislead a reader, not style. Fix what is real and rerun the tests. One round, and a second only if a fix changed the design. This skill asking for it is the user's permission.
- The pull request has a "Verification" section: the commands and their results, the CI link, what the review found and how it was fixed, and what was not checked. "Done" without this evidence does not count.

## Merge
- If an independent review is required and no subagent can be started, don't merge: give the user the link.
- Merge your own pull request when CI is green and the review has no open finding. Never merge while a check fails.
- First check whether the merge starts a release. If a merge would deploy to production without the user's approval, don't merge: print the link and wait. If it only queues a release that waits for approval and the feature is not ready, merge only when the change is safe to release on its own, keep building, and tell the user not to approve that run. If it is not safe on its own, keep it on the branch and merge it together with the pull request that completes it.
- If the user asked to merge this feature themselves, print the link and what to check, and wait.
- Never deploy to production yourself, and never approve a release. The user does that. Before you ask for the approval, tell the user in a few lines what will be deployed: the pull requests, what changes for the data, what to upload first, and how to go back. Link the run, where the preview shows the same.
- The user should not have to notice a failed release. While one waits or runs, look at its status yourself: in a Claude project with a scheduled check, at most three and further apart each time, otherwise when the session continues. If part of it failed, find the cause, reproduce it in a test, open the fix, and tell the user what happened in plain words. Tick the step only after you saw the result.

## When to stop
Apart from the hand-over and "Files to read", stop only for: a step of the user, a missing approval, or a change that materially alters scope, architecture, security, cost or production setup. When you stop, say what you need and where to answer, as in the hand-over. A question that needs reading goes under "Waiting for you", as in "When something new comes up". While you wait, do the work that does not depend on the answer.

## After the last step
When every build step is ✅, do "Files to read" for the last subfeature. A fresh Sonnet session writes the review page with `feature-review` after the user writes that it is done. Do not write it here.

## Steps of the user
Some steps only the user can do: logins, permissions, secrets, uploads, approvals, and work this session cannot reach. They have the user under Who, and "Your actions" explains them under the same number.
- When the build reaches one, print its number, where to do it, how to check it, and how to resume. Do every step that does not depend on it first, then stop.
- Never tick the boxes in "Your actions". The user reports in chat, for example "steps 1 to 3 done".
- Then check the steps where you can, for example by listing the permissions. Where you have no access, ask for the result, never a secret. Then tick all rows you checked in one update and continue.
- If a new one comes up during the build, add it to the table, to "Your actions" and to the change log. Give it a toggle like the others: Purpose, one checkbox per substep that starts with its exact place, and the Check.
- A step that deletes data comes only after a check that a copy exists somewhere else. Mark it as permanent.

## When the plan and the code differ
- **Small difference** (a name, a path, a detail that changes no decision): do what fits the code, add one change log line (date, what, why), and go on.
- **Material difference** (scope, architecture, security, cost, production setup, or an agreed decision): stop. Update the plan in place, mark the changed text in color with "Updated (date)", add the change log line, and ask the user to review only the changed lines. Continue after the user agrees in chat. If it also changes the project plan, follow the next section.

## When something new comes up
The agent or the user finds something during the build that the plans do not have. The user decides, and the agent updates every page, so the user never has to carry a change from one page to another.

| What it is | Where it goes | Does the user say yes first? |
| --- | --- | --- |
| A detail of this feature that changes no decision | This feature's pages | No |
| Something this feature can't work without | This Feature plan, and the project plan if its row changes | Yes |
| Something useful with its own topic | The project plan, as a new feature | Yes |
| A change to another feature, or to the order, tools or cost | The project plan, and the pages of that feature | Yes |

1. Ask in Notion, at the top of Questions & notes, in a small table "Waiting for you": what was found, where it belongs, what it costs in time or money, and your recommendation, short but complete. In chat send one or two lines with the link, because the user may be on a phone. The user answers in a comment on that row and writes "check F1.2", or answers in chat. Meanwhile go on with the work that does not depend on it. Write the answer into the pages it affects, then remove the row, and the heading when it is empty.
2. After the yes, update the project plan: find it by searching Notion for its title, and change only the rows it touches. Mark them yellow with "Updated (date)" and add one change log line. The yellow goes away at the next update.
3. A new feature gets the next free number, and its place in the table shows when it is built. Existing numbers never change. Create its short page in the same step. It is not approved yet, and it gets its own Feature plan before its build.
4. Tell the user in one line what changed, with the link, and continue the current feature. Build the new one first only if the current one needs it.

## Decision records (ADRs)
Write one only when a decision affects several features or is expensive to reverse. Save it as `docs/decisions/ADR-NNN-title.md` in the feature's pull request, with Context, Decision, Alternatives and Consequences. When a decision changes, write a new ADR and mark the old one superseded. Notion keeps only an index of links.

## Shared rules
- A feature is one row in the feature database: a feature page (goal and links only) with the subpages Feature plan (what the user reads and approves), Implementation (how it is built, with the ticks), Questions & notes, and Review & Learning. The status is only in the top line of the Feature plan. Notion keeps why, what and what we learned; GitHub keeps code, proof and docs. Link, do not copy. An older feature without an Implementation page has those sections in its Feature plan.
- **Questions & notes:** "Your questions" belongs to the user, so never edit or tick it, and do not answer it before the review. "Claude's notes" belongs to the agent: add lines with a targeted edit and never replace the page. Questions are numbered Q1, Q2 and so on (parts are Q2a, Q2b), and a number never changes.
- **Agent text stays closed:** anything written only for an agent, a one-line footer too, goes inside a closed toggle titled "For the agent (you can skip this)". Only what the user has to read or review stays open.
- Reply in chat with one line and a link; anything long goes in Notion. Explain the problem, the cause and why an option was chosen, briefly and never invented, since this is article material.
- The approved Feature plan with its Implementation page and subfeature pages, and the rows of the Metrics page it names, is the only spec. The user's newest answer wins; if unclear, ask.
- Never say something works without checking the merged diff and the test results. Link both.
- Never use the user's admin login or a production login. Never put a secret in Notion or chat; say where to paste it.
- Save tokens: plan on a stronger model such as Opus, build and review on Sonnet. A session is a project thread or a terminal session, and one session never both plans and builds. Use a subagent only for the review, a wide search or a long log, and no agent fleets, loops or extra worktrees unless the user asks.
- Read little from Notion: open pages by link, read each once per session, send all changes in one update, and read again only after a warning, a failure or an edit by the user. After rewriting toggles, check them once.
