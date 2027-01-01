---
name: "feature-plan"
description: "Plan one feature in Notion before any code: research and Feature plan. Use when starting a feature, writing or changing its Feature plan, answering comments on the plan (\"check F1.2\"), recording an approval (\"approve F1.2\"), or changing this workflow. To build an approved plan, use feature-build. For a whole project, use project-plan."
---

# Feature plan

First of three skills for one feature: **`feature-plan`**, then `feature-build`, then `feature-review`. This one ends when the user approves the Feature plan in chat. It never writes code. It usually runs in the planning agent's chat, not in the repo.

## Which skill now
Take the first row that fits, and load that skill if it is not this one.

| State of the feature | Skill |
| --- | --- |
| No Feature plan, no approval in its top line, or comments or approval on the plan | `feature-plan` |
| Approved, and a build step is still ⬜, also a step of the user | `feature-build` |
| Every build step ✅ and the user wrote that the last subfeature is done, or comments on the Review & Learning page, or "done" | `feature-review` |

With separate approvals, apply the table to the subfeature the user names, or else the first unfinished one. "check F1.2" means the Review page once every build step is ✅, and before that the Feature plan, Implementation and the subfeature pages. The user pastes one link, usually the feature page; open the Feature plan from there, and other subpages only when needed. A bare link to a feature that is not approved: say so and stop.

## Start
1. Every feature starts from a confirmed project plan in Notion. If there is none, stop and use the `project-plan` skill.
2. Start from the feature page. If the feature has no page yet, create the row from the "AI Agent Cowork Template" and name it with its number and title, for example "F1.2 User login". Right after the project plan is confirmed, every feature gets a short page: only the Goal section of its Feature plan, with "Short page, not approved" in the top line. The decisions and the Implementation page follow just before the build, because details written early go out of date. The user reads all short pages in one go, and that is not an approval to build. If the project has no such database, ask where feature pages should go.
3. Read the feature page, then only the subpage for the current phase. Read only the parts of the project plan that this feature needs, with its line under "Notes for the Feature plans".

## Research, only when needed
Only when the feature needs a tool or method that is new to the user and not chosen in the project plan: add a Research subpage, compare the options and recommend one.

## Two pages: Feature plan and Implementation
Written by the planning agent, or by the building agent for a small feature. The **Feature plan** is what the user reads and approves, in about ten minutes. The **Implementation** page is for the building agent, and holds the user's own steps. One approval covers both. Never write the same fact on both pages.

Because the user may not read Implementation before approving, anything on it that they would want to know first goes on the Feature plan too, in one line: their own steps, the cost, the largest risk, and anything that is hard to undo.

Set these pages to full width and make every table as wide as the page, with narrow columns for ticks and numbers and wide ones for text. Do not link to the project plan, because an agent may open it and spend tokens on it.

### Feature plan
Sections in this order:
- **Approval**, one line at the top: "Not approved yet", or "Approved" with the date, per subfeature if they are approved separately. There is no review section and no box to tick.
- **Goal:** why we build this, two or three lines on what the user will learn, a small table of the subfeatures (what each delivers, and what works after it), then one line each for the user's part, the cost and the largest risk. No scope section.
- **Decisions**, two tables:
  - **For you:** number, decision, recommendation with its reason, and the other option with what it would cost. The decision cell starts with **Read this** when the choice sets what a number or label means to a reader, is hard to undo, costs money or touches security, and with **Safe to accept** otherwise. A "Read this" decision also says in one sentence why it matters, so the user does not have to ask. There is no column for the user's answer: the user comments, the agent replies in that thread and updates the recommendation. Once agreed, it starts with "Agreed (date)". Ask each decision only here. If the feature takes in outside data, read the source's terms first (licence, scripts, limits), then ask how the data arrives (script or by hand) and whether it is loaded once or refreshed.
  - **Design choices I made:** the technical choices the user need not decide, at most five, one short sentence per cell: Choice, Instead of, Why, and ADR (yes only when it affects several features or is expensive to reverse; the build writes it). Do not repeat a decision from the first table.
- **Metrics**, only when the feature adds or changes a number: one line that names the rows of the Metrics page.
- **Change log.**

### Metrics page
One page per project, next to the project plan, never one per feature. It has a row for every number the project shows or ranks by: plain meaning, the way from the source field through each layer to the metric, the grain, unit and date, what is missing or could mislead, and the range or comparison that would look right. Write the range before seeing the result. A number that is not built yet is marked "Planned (F1.2)", and the build changes that to "Live" after the release. The agent drafts a definition and the user owns it: ask the user to challenge the grain, the rows left out and the wording. A changed definition is a decision, so it goes in "For you".

### Implementation
With two or more subfeatures, Implementation holds what they share, and each subfeature gets a page under it, named like "15.1 Name". A build session reads Implementation and only the page of the subfeature it builds, which saves tokens. Implementation says so in its top callout. With one subfeature there are no pages under it, and everything is on Implementation.

The user does not read the agent's sections, so keep them closed. On Implementation and on each subfeature page, put Done when, Facts for the build, What I tested, How it is tested and Production and risks inside one closed toggle titled "For the agent (you can skip this)". "Claude's notes" on Questions & notes is a closed toggle too. Build order, the pull requests, the build steps and "Your actions" stay outside.

Sections of Implementation, in this order:
- **Done when:** the acceptance criteria, and one line on what is left out.
- **Facts for the build:** only what the building agent cannot find in the repo or on the other pages, such as source rules, fixed values and known traps. When the plan is written before an earlier feature is built, list here what it expects from that feature. Leave the section out when it is empty.
- **What I tested before planning**, only when a decision rests on it: the question, the small throwaway test, the result, and what is still unproven. It fits any kind of feature: a data model, an API, a library, a download. Test in the sandbox on data that is already there, and delete the test afterwards. It shows that an approach can work, not that the feature works. If the user needs the result to decide, say it in one line in that decision.
- **Build order:** one table with a row per session: Done (⬜ or ✅, ticked when all steps of the subfeature are), Session, Subfeature, Steps, What it delivers, Ends when. Subfeatures are built one after the other: 15.1 is finished, released and checked before 15.2 starts, so each one can be reviewed and undone on its own. One session builds one subfeature. If the user has a step in the middle that will probably take more than an hour, such as a download, the session ends there and the next one builds the rest. Write no text above or under the table.
- **Links to the subfeature pages**, in build order.

Each subfeature page holds three things, then only its own facts, tests and risks, so no line is on two pages:
- **Pull requests:** a small table with PR, Steps, What it delivers, Checked by. One to three small pull requests per subfeature. If it needs more, split the subfeature in the plan. Put steps together when they only make sense when reviewed and tested together.
- **Build steps:** one table for the agent and the user, with the columns Done (⬜ or ✅), # (continuous numbers over the whole feature), Step, What we do, Who, Where. No file list.
- **Your actions:** how the user does their rows of that table. See the next section.
- **How it is tested:** a short table with only what is special for this feature. A feature that produces data says how the results are compared with the ranges on the Metrics page.
- **Production and risks:** one short table with two to five rows: what can fail, how we notice, how we undo it. Fit it to the project: bad input is caught before the release, a one-time load needs a run summary and a failure message but no monitoring system, and a way back is tried once in the sandbox before the plan relies on it. Say what you left out and when it would be worth adding.

## Your actions
Some steps only the user can do: logins, permissions, secrets, uploads and approvals. They are rows in the build steps table with the user under Who. "Your actions" on the same page explains each one under the same number, so the user can work from it alone.
- Give each step its own toggle on the page of its subfeature, so the page looks short. The toggle title has the number, the name and the place.
- Inside, write the **Purpose**, then one checkbox per substep (3a, 3b), then the **Check** that shows it worked.
- Every substep starts with its exact place: the website or app and the page in it, the terminal and the folder, the building agent, or Notion. Then the exact clicks or commands, and what each command does.
- Write the section with the first draft. The user does a step only after approval, when its turn comes.
- Group the user's steps on the page of their subfeature, never in one block for the whole feature. Put setup, downloads and secrets first, and release approvals and final checks last. A user step goes in the middle only when it truly needs something built first, and the plan says why.
- The checkboxes are the user's own tracking.
- A step that deletes data comes only after a check that a copy exists somewhere else. Mark it as permanent.

## Comments in rounds
These rules are the same in `project-plan`, `feature-plan` and `feature-review`, and apply to every page the user reads: the project plan, the Feature plan, Implementation with its subfeature pages, and Review & Learning. "Chat" is the conversation with the agent: the project chat or a thread, or the terminal.
- **Two places to ask.** The user asks in chat when a step blocks them, and gets the answer right away. Questions to understand something go in comments, collected over the whole page and answered in one round. That keeps the answers next to the text and saves tokens.
- **The agent's questions are in Notion too.** The user may have only a phone for chat and read on a computer in Notion. So everything needed to decide is on the page, and chat gets one or two lines with the link. The user answers in a comment there and sends a short word in chat, such as "check F1.2". With that word, the yes or no in the comment counts as said in chat.
- **Start of a round.** The user comments on the whole page in Notion, which does not notify the agent, and then writes "check the plan" or "check F1.2" in chat. Do not answer before that, while the user is still typing.
- **Answer where the comment is.** Read all open comments with the comment tool, which quotes the text each one belongs to. Answer every one in its own thread, in about 6 lines or less, with a small example. If it needs more, change the page and point to it. Never add a section with answers to the page. Say what you would improve and why, and disagree when you have a reason.
- **Change the page in the same round,** once, in every place the answer affects, so the page says one thing. Edit in place and never create a new page per change. Change what the comment asks for and keep the rest of the layout.
- **A question that only asks to understand** is answered in its thread, and the page stays as it is. Change the page only if it was wrong or unclear, or if the answer matters for a later build. This is the usual case on a Review & Learning page.
- **Show what changed.** Highlight the changed text in yellow, and remove the yellow of the round before. If the page has a change log, add one line: date, what, why. If a round rewrites most of the page, say so in chat and highlight only what the user must decide.
- **Keep what was learned.** Before a thread is resolved, write everything in it that matters for building into the page: open if the user should know it, in the closed agent toggle if only an agent needs it. In a project plan, put it there as "Notes for the Feature plans", one line per feature. Nobody reads old comments during a build.
- **Who resolves.** The user resolves a thread, and that means "I understand". A reply to a comment that only asked for an edit starts with "Done:", so the user can close it without reading on. The agent resolves those itself when its Notion connection can; on plans below Business it can't. Reply in a thread to keep it open. Resolving is not an approval, and an open thread does not stop one.
- **Keep threads attached.** Change commented text with small edits after you replied, because replacing the block or the table row cuts the thread loose from the page. If that happens, post the answer again as a new comment on the new text.
- **Chat stays short:** one message per round, with what changed and what to read next. A question asked in chat is answered in chat.
- **Final version.** The page is clean before anything is built: no yellow, no open comments. If a few are still open and the user asks for the final version, do not start another round. Answer them, write what matters into the page, remove the yellow and resolve them. If the connection can't resolve, send the links of the open ones so the user can close them. Ask first only if a comment would change the scope, the cost or a decision.
- **Next step** only after the user's own words in chat: "confirmed", "approve F1.2", "1.1 done" or "done". Silence, a question or a resolved comment is not a yes. The newest answer wins.

Only for a Feature plan:
- Update the decision table too, not only the sections. Repeat rounds until the plan is final. The user replies only to disagree or to ask more.
- The user need not sort their comments. One that could change the plan gets a full answer and an update. One that asks to learn ("why do we do this?", "how does this work?") gets two or three lines and never holds up the approval; for more depth the user writes it under "Your questions", and the review answers it with the real code and numbers. An idea for the workflow waits for the round after the review.
- The change log at the bottom of the Feature plan holds only changes to the plan. There is one per feature and no version numbers, because Notion keeps the page history.
- Changes to project scope, stack or cost go on the project plan. Everything else stays on the feature's pages.

## Approval, and what comes next
1. Before asking for approval, check the Feature plan, Implementation and the subfeature pages for conflicts. One approval covers them all.
2. The user approves in chat, for example "approve F1.2". A question, silence or a resolved comment is not approval.
3. Then make the final version without another round: take in the comments that are still open, mark the open recommendations as agreed, remove the highlights, and write the date in the top line. Ask first only if an open comment would change the scope, the cost or a decision.
4. Stop. Do not start the build in this session. In a Claude project, ask the coordinator to start the build thread with the link to the feature page, once the user says to start. In a terminal, print: "Approved. Start a new session in the repo folder and paste this link:". That session uses `feature-build`.

## Shared rules
- A feature is one row in the feature database: a feature page (goal and links only) with the subpages Feature plan (what the user reads and approves), Implementation (how it is built, with the ticks), Questions & notes, and Review & Learning. The status is only in the top line of the Feature plan. Notion keeps why, what and what we learned; GitHub keeps code, proof and docs. Link, do not copy. An older feature without an Implementation page has those sections in its Feature plan.
- **Questions & notes:** "Your questions" belongs to the user, so never edit or tick it, and do not answer it before the review. "Claude's notes" belongs to the agent: add lines with a targeted edit and never replace the page. Questions are numbered Q1, Q2 and so on (parts are Q2a, Q2b), and a number never changes.
- **Agent text stays closed:** anything written only for an agent, a one-line footer too, goes inside a closed toggle titled "For the agent (you can skip this)". Only what the user has to read or review stays open.
- Reply in chat with one line and a link; anything long goes in Notion. Explain the problem, the cause and why an option was chosen, briefly and never invented, since this is article material.
- Never write an approval the user did not give in chat. The approved Feature plan with its Implementation page and subfeature pages, and the rows of the Metrics page it names, is the only spec. The user's newest answer wins; if unclear, ask.
- Never put a secret in Notion or chat; say where to paste it.
- Save tokens: plan on a stronger model such as Opus, build and review on Sonnet. A session is a project thread or a terminal session, and one session never both plans and builds. Use a subagent only for the review, a wide search or a long log, and no agent fleets, loops or extra worktrees unless the user asks.
- Read little from Notion: open pages by link, read each once per session, send all changes in one update, and read again only after a warning, a failure or an edit by the user. After rewriting toggles, check them once.

## Changing this workflow
Change the workflow at most once per feature, in one round after its review, because many small updates cost more tokens than a build. Until then the user collects ideas under "Your questions". Then:
1. Say in a line or two what would change and why, and wait for the user's yes.
2. Change the workflow repo in one pull request. Git history is the change log. The "Which skill now" table and some "Shared rules" repeat across the three feature skills, and the shared "Comments in rounds" rules are also in `project-plan`. Change every copy together.
3. Copy the changed skills into each project repo that uses them, offer the same change to any skills saved in the user's account, and update the Notion feature template if it is affected.
4. Features already in progress finish on the old version unless the user says otherwise.
