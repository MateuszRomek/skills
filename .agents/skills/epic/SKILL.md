---
name: epic
description: "Write work down as issues an agent can deliver: one issue for one task, or an epic with sub-issues for several. Use for /epic, 'write this up as an issue', 'split this into tickets', turning a conversation, plan, or agreed design into issues, or updating an epic after a prototype or decision changed it. When the design is still open use shape. To deliver the issues use orchestrate."
---

# Epic

Write for an agent that starts with an empty context. It can read the code, so give it what the code cannot tell: the goal, the limits, what this conversation learned, and the proof that ends the work. It chooses the steps.

## 1. Gather

Read the source in full: this conversation, or the issue the user points to with its comments and sub-issues. Check every claim you will write down by reading its source, whether that is this repository or another project, and use the terms in `CONTEXT.md` when it exists.

Look up facts yourself. Ask the user only about decisions that change scope or behavior. When the main parts or their contracts are still undecided, propose the **shape** skill and stop. A question that one prototype can answer becomes a ticket instead.

When the code already does part of what the user asked for, say so first and write up only the rest.

This step is complete when each decision, constraint, measurement, and pitfall in the source is either in your notes or dropped on purpose.

## 2. Pick the smallest form

| The work | Write |
| --- | --- |
| One task | One ticket, no epic |
| Several tasks | An epic with one sub-issue per task |
| Later tasks depend on a prototype or a decision | Sub-issues for what is certain now, and one line each under Later for the rest |
| An existing design or spec issue | For several tasks, that issue becomes the epic: keep its text and add the Plan section. For one task, add Done when to it |
| An existing epic whose facts changed | Step 5 |

Cut tasks by the "Cut the tasks" section of [`slicing.md`](../orchestrate/references/slicing.md).

## 3. Draft

Write the drafts in a scratch directory, in the language of the project's other issues. State each fact once: what several tickets share goes in the epic, and a ticket links to it.

**Ticket.** Drop a section that would be empty, except Goal and Done when.

```markdown
# <The result, in a few words>

## Goal
<What works afterwards, for whom, and why it matters. For a prototype: the question it answers.>

## Limits
<What must keep working, what stays out, and decisions already made.>

## What we know
<Pitfalls, measurements, failed attempts, and references, each with its source. Mark what is assumed.>

## Done when
- [ ] <Something a person or a command can observe, and how to observe it.>
- [ ] Owner: <a check or decision only the user can make.>

## Links
<The epic, designs, prototypes.>
```

A file path or a snippet belongs under What we know when finding it again would be expensive, such as where another project solved this, or a schema a prototype settled. Leave out a list of files to edit.

**Epic.** Aim for a five-minute read. A design issue from **shape** already covers everything above Plan.

```markdown
# <The outcome>

## Problem
<What hurts today, for whom, and why now.>

## Outcomes
<Each result someone can observe when all of this is done. One line each.>

## Out of scope
<What a reader could expect here and will not get, with the reason.>

## Decisions
<Each choice and its reason. Add the alternative that lost when someone would propose it again.>

## Open
<Each question, and the ticket or person that settles it.>

## Risks
<Each risk and its first sign of trouble.>

## Plan
**Now**
- <ticket>

**Later**
- <one-line outcome, and what it waits for>
```

Then reread each ticket as an agent that sees only that ticket, its epic, and the repository. Wherever it would have to guess something the source answers, add the answer. The step is complete when every outcome in the epic is covered by a ticket or a Later line, and every ticket has a Done when that fails today.

## 4. Agree and publish

Show the user a table with each ticket, what they will see when it is done, what blocks it, and who checks it. Name the calls you made yourself, including every number you picked, and link the drafts. Ask one question: may you publish these to <tracker and project>? Say so when that project is public. Take the tracker from `docs/agents/issue-tracker.md`. Without that file, propose the one the repository uses.

On a yes, publish:

1. Create or update the epic, then create its tickets, blockers first. Before each create, check that the issue does not exist yet, so a rerun after a failure adds no duplicate.
2. Set each parent and each blocker with the tracker's native link. Without one, write `Part of <epic>` and `Blocked by <ticket>` at the top of the ticket.
3. Replace the ticket names under Now with links.
4. When `docs/agents/triage-labels.md` exists, label each ticket an agent can start with its `ready-for-agent` label, and each ticket only the user can do with its `ready-for-human` label. The epic gets neither.

Read the published issues back and check their parents, blockers, and links. Then name the next step and wait:

- **One ticket, or a few independent ones:** Agent mode, one chat per ticket.
- **Several tickets that depend on each other:** `/orchestrate deliver <epic>`.

## 5. Keep the epic true

When a ticket closes, a prototype answers its question, or the user changes a decision, update the epic in place: move the answer from Open to Decisions, correct what it made wrong in the open tickets, and turn each Later line that is now certain into a ticket through steps 3 and 4. Copy the pitfalls the closed ticket found into the new tickets that will meet them. Show the user what changes before you publish it.

Propose closing the epic when every sub-issue is closed and Later is empty.
