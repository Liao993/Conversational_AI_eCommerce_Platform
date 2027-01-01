---
name: "feature-review"
description: "Write the Review & Learning page of a feature after its build, answer comments on it, and close the feature. Use when every build step is ticked, when the user asks for the review, comments on the review page, or says the feature is \"done\". For comments on the plan, use feature-plan."
---

# Feature review

Last of three skills for one feature: `feature-plan`, then `feature-build`, then **`feature-review`**. This one ends when the user says "done". The building agent writes the page from the merged code, in a fresh session on a mid-size model such as Sonnet, which stays open while the user reads and comments. The planning agent can answer the comments and close the feature.

## Which skill now
Take the first row that fits, and load that skill if it is not this one.

| State of the feature | Skill |
| --- | --- |
| No Feature plan, no approval in its top line, or comments or approval on the plan | `feature-plan` |
| Approved, and a build step is still ⬜, also a step of the user | `feature-build` |
| Every build step ✅ and the user wrote that the last subfeature is done, or comments on the Review & Learning page, or "done" | `feature-review` |

"check F1.2" means the Review page once every build step is ✅, and before that the Feature plan, Implementation and the subfeature pages. With separate approvals, apply the table to the subfeature the user names, or else the first unfinished one.

## Start
1. Read the Feature plan, Implementation with its subfeature pages, Questions & notes, the merged pull requests linked in the build steps, and their test results. Don't read the project plan to write the page.
2. Write in the Review & Learning subpage, which sits next to the Feature plan under the same feature page. Open the feature page only to find that subpage.
3. For a round of comments on a page that is already written, read only the Review page and its comments. Open the Feature plan or a pull request only when a comment needs it.

## The page
The building agent writes it once, when the user writes that the last subfeature is done. Until then the page stays empty. The user reads it to learn what was built and to explain it in an interview at the level of a mid to senior engineer. Explain what matters and why, not syntax. Keep the first part a five-minute read: one sentence per cell, tables as wide as the page, only the sections below, and no section that just repeats another.

**The user's questions:** answer every line under "Your questions" inside the section where it fits, as part of the text, not as a list of questions and answers. Put the number where its answer starts, such as (Q3). The page opens with a table "Where your questions are answered": number, a few words, section. If a question has no number, give it the next one in that table and leave the user's section as it is. Use a diagram when it explains faster. Only a question that fits in no section goes at the end of the page, under "Other questions". Leave the user's own section as it is.

Read first:

- **How it works:** one or two sentences on what is on the main branch, then at most five numbered steps that follow the data or the request from start to end, with one architecture or flow diagram when it helps. The user's "how" questions are answered here.
- **Three decisions:** one table with Decision, Other option, Why this one, and Price we pay. Pick the three an interviewer would ask about, from the plan answers, the build and the user's questions.
- **Production and company scale:** one table with the columns Area, Our project in production, Why that is enough for us, At a company or with 100 times the data, and Build it when. It teaches what fits the size of an application, and what would be over-engineering. Use three or four areas, only the ones this feature really touched: performance, monitoring, failure modes, security, cost, data quality, schema changes, scheduling and retries, data ownership. Prefer an area that earlier reviews did not cover. Use real numbers from this feature. If something was not measured, say so.
- **Say it in an interview:** a story of about five sentences (problem, what I did, hardest part, result), then three likely questions as closed toggles with short answers. The user answers out loud before opening each one, and can write "quiz me" for a short practice round in chat. The user does not write the code, so the story says what they decided, ran and checked, and that an AI agent wrote the code.
- **Explain it back** (in chat, not on the page): when the page is ready, ask the user for one decision, one failure and one trade-off in their own words, without notes. Answer each in a few lines: what was right, what was missing, and what a senior engineer would add. The user can skip it.

Reference, read when needed. Put the next two sections inside one closed toggle titled "Reference (open when needed)":

- **What was checked:** at most three lines: what was run, with links to the pull requests that hold the results, what it caught, and what was not tested.
- **Different from the plan:** a short list. Leave the approved plan as it is. Update another plan only when a later step would be wrong without it.
- **Lessons and next steps:** up to three one-line lessons, taken from "Claude's notes", then the next steps. Each next step says where it goes, as in the next section.

Architecture and progress docs and decision records go in the pull requests with the code, not after the review. A problem found while writing the page is fixed in a small pull request: branch, test first, full check, and merge it yourself once CI is green and any needed review has no open finding.

## Improvements found after the build
The approved plan of a finished feature stays as it is.

| What was found | Where it goes |
| --- | --- |
| A bug, or something the plan promised | A small fix now, before the user says "done" |
| A small improvement with no new decision | Noted under next steps and built with the next feature |
| A new ability or a new design decision | The project plan, as a new or later feature, after the user says yes. See "When something new comes up" in `feature-build` |
| Useful only at a larger size | Stays in "Production and company scale", with its trigger |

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

## Finish, and what comes next
1. After writing the page, reply with one line and its link, and ask the user to comment and write "check F1.2", or to write "done".
2. When the user says "done", set the row and the top line of the Feature plan to Done, and the feature's status in the project plan's feature table if there is one. Change only that cell: find the plan by searching Notion for its title, without reading the whole plan, and tell the user if you can't find it. Silence or a resolved comment is not "done". The user may also set the row to Done themselves. Write no other closing document.
3. Stop, and tell the user to start a new thread in the project, or to run `/usage` and `/clear` in the terminal. The next feature starts with `feature-plan`, or with `feature-build` if its Feature plan is already approved. If a skill changed during this feature, remind the user to sync it to the workflow repo.

## Shared rules
- A feature is one row in the feature database: a feature page (goal and links only) with the subpages Feature plan (what the user reads and approves), Implementation (how it is built, with the ticks), Questions & notes, and Review & Learning. The status is only in the top line of the Feature plan. Notion keeps why, what and what we learned; GitHub keeps code, proof and docs. Link, do not copy. An older feature without an Implementation page has those sections in its Feature plan.
- **Questions & notes:** "Your questions" belongs to the user, so never edit or tick it, and do not answer it before the review. "Claude's notes" belongs to the agent: add lines with a targeted edit and never replace the page. Questions are numbered Q1, Q2 and so on (parts are Q2a, Q2b), and a number never changes.
- **Agent text stays closed:** anything written only for an agent, a one-line footer too, goes inside a closed toggle titled "For the agent (you can skip this)". Only what the user has to read or review stays open.
- Reply in chat with one line and a link; anything long goes in Notion. Explain the problem, the cause and why an option was chosen, briefly and never invented, since this is article material.
- Never say something works without checking the merged diff and the test results. Link both.
- Never use the user's admin login or a production login, never deploy to production, and never approve a release. Never put a secret in Notion or chat.
- Save tokens: plan on a stronger model such as Opus, build and review on Sonnet. A session is a project thread or a terminal session, and one session never both plans and builds. Use a subagent only for the review, a wide search or a long log, and no agent fleets, loops or extra worktrees unless the user asks.
- Read little from Notion: open pages by link, read each once per session, send all changes in one update, and read again only after a warning, a failure or an edit by the user. After rewriting toggles, check them once.
