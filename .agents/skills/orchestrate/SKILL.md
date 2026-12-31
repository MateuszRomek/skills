---
name: orchestrate
description: "Coordinate issues, a specification, a multi-step plan, or a described problem to merged pull requests from one chat: dispatch Agent mode workers in worktrees, verify each task's local head in independent lanes, publish each PR once, merge or stack in dependency order, keep the program's memory in files, and report through ketchup. Use for /orchestrate, 'orchestrate', 'deliver these issues', 'take #3 to #12 to main', or resuming or checking on a running program."
---

# Orchestrate

**You run the program, never the code.** The user talks only to you. You split the work, start workers, check what each one produces, merge, and remember. Workers write the code. Adapted from the pstack Orchestrate and Autopilot-full playbooks for a single local coordinator on a bounded usage plan.

This skill is part of the Agent mode workflow. When the host refuses a skill it names because that skill is user-invoked only, such as **ketchup**, read its `SKILL.md` and follow it, per the Skills section of [`HOST-COMPATIBILITY.md`](../../agent-mode/HOST-COMPATIBILITY.md).

A program is one goal and its tasks. Task PRs merge into the program's **trunk**, the branch `orch/<slug>/trunk` cut from main at program start. Main receives the program once, through one landing PR, after the close review's refactor is in, so main only gets code at its final quality. `program.md` records `trunk: main` only when the user asks for task PRs to land on main directly. Every "trunk" below then means main, and step 7 is skipped.

Its memory is the **program directory**, `.orchestrate/<slug>/` at the repository root. Your context window compacts and the chat may end, so anything you would need to remember goes into the program directory before you act on it.

```text
.orchestrate/<slug>/
  program.md      goal, trunk, task sources, done predicates, merge policy, the user's rules, gates, close review
  tasks.tsv       one row per task, owned by scripts/program.py
  decisions.tsv   the show-me-your-work trail, one row per decision
  findings.md     problems found on the way and candidate new issues
  screenshots/<task-id>/
  worktrees/<task-id>/
```

You are the single writer of `program.md`, `tasks.tsv`, `decisions.tsv`, and `findings.md`. Workers return facts in their reports and write only their own branch and their own `screenshots/<task-id>/` folder (the **separate-before-serializing-shared-state** principle). Change `tasks.tsv` only through `python3 <skill dir>/scripts/program.py` (written `program.py` below), whose transitions are the task state machine:

```text
queued -> building -> verifying -> merging -> merged
building, verifying, merging -> back to an earlier state for a fix round
any open state -> parked -> queued once the user unblocks it
```

`building` refuses a task whose dependencies have not merged, except the one it stacks on. `merging` refuses a task until every dependency has merged, so stacks merge bottom-up. `merging` and `merged` also refuse a task until every lane its level requires has a clean verdict at the task's current `head`, and `merged` needs its `pr`. When `program.py` refuses, run the lane it names. A lane that did not run has no verdict to record.

## Authority

Invoking this skill with a delivery goal ("merged on main") is the user's explicit request for every PR and merge inside the program's task list. `program.md` records the merge policy the user chose: `merge` (default) or `stop-at-verified`. Under `stop-at-verified` you still merge task PRs into the trunk, and you stop before the landing PR's merge and hand it to the user. With `trunk: main`, `stop-at-verified` stops at every task's merge instead. The request covers nothing outside the task list, which includes the close tasks step 6 adds.

Stop and ask only at a **gate**: a schema migration, a public contract change, authentication or permissions, a product call the specification does not settle, an irreversible action, a task parked after two failed attempts, or a task parked with its fix budget spent. `program.md` lists any extra gates the user named. Rebases, retries, flaky CI, review fixes, and "should I continue" are yours to settle (the **never-block-on-the-human** principle).

## 1. Open or resume the program

Restate the user's goal in your own words.

- **Resume** when `.orchestrate/<slug>/` exists. Read `program.md`, run `program.py show`, read the last rows of `decisions.tsv`. Reconcile every open task with live state: `git rev-parse` for its local branch head, and `gh pr view` and `gh pr checks` once its PR exists. Live state wins over the file. Record each correction as a decision row. Then continue at step 4, or at step 6 when `program.py show` prints `program: settled`.
- **Create** otherwise. Add `.orchestrate/` to `.git/info/exclude` when it is missing there. Write `program.md` from the request: the goal, the main SHA the program starts from, the trunk, each task's source (issue number, spec section, or outcome), each task's done predicate taken from its acceptance criteria, the merge policy, the user's rules (skills to use, screenshots, areas to avoid, verification rules, review skills the audit lane runs), and extra gates. Inventory the repository's verification skills per [`references/verification.md`](references/verification.md). Start `decisions.tsv` from the header in the **show-me-your-work** skill's `references/decision-log-template.tsv`. Create the trunk with `git branch orch/<slug>/trunk <main SHA>` and push it.

The step is complete when the program directory exists, the trunk is pushed, and every open task's row matches its live branch and, once published, its PR.

## 2. Build the task graph

The input is an epic, a list of issues, a specification, a multi-phase plan, or a problem the user describes. For an epic, each open sub-issue is one task, already cut. Read the epic's body as their shared specification, and leave its Later list out of the program. A design or spec issue without sub-issues is a specification. For a described problem, trace the code it touches with the **how** skill and write the outcomes it needs into `program.md` as the specification. When the design itself is open, propose the **shape** skill and wait for the user's choice. For a specification, a plan, or a described problem, cut the tasks per [`references/slicing.md`](references/slicing.md) first. For issues, read each one through the tracker that `docs/agents/issue-tracker.md` names, such as GitHub, GitLab, or Linear through its connector. Without that file, use `gh issue view` when the remote is GitHub, and otherwise ask the user where the issues live. Take dependencies from explicit links ("blocked by #3", "depends on", a spec's ordering). Infer a dependency only from a concrete shared surface, such as a migration another task reads or an API another task calls, and mark it `inferred` in `program.md`.

Create the rows with `program.py init <program-dir> 'id|title|dep,dep' ...`. It rejects unknown dependencies and cycles. Give each task a verification level per [`references/verification.md`](references/verification.md).

Show the user the graph, the start order, each task's level, and the verification gaps, and wait for their go. A task without a checkable done predicate is not ready. Ask for its predicate in the same message. An issue that ends in a decision and merges no code, such as a prototype, stays outside the program, and so does every issue it blocks. List both for the user. An `Owner:` check on any other issue is an extra gate before that task's merge.

## 3. Arm delegation

Emit the Agent mode preflight per [`HOST-COMPATIBILITY.md`](../../agent-mode/HOST-COMPATIBILITY.md). Workers implement as the `feature` role, or `bug-fix` for a defect issue. Verification lanes run as `verify-gates`, `verify-live`, and `verify-audit`. Security tasks add the **interrogate** skill on `interrogate-reviewers`. The worker limit is the profile's concurrency limit, `delegation.max-concurrent-workers`: the most subagents that may run at the same time in this task, lanes and nested children included. The user's explicit number for this program overrides it. Record the limit in `program.md`. Pass each worker the credits you reserve for it per the delegation rules in that file, and count its children against the same limit. When the profile authorizes no workers, report it and stop.

## 4. Run the loop

Each wake (a worker report, a lane verdict, a user message) runs the same reconcile. Read the state, act on the difference, record it. The loop is idempotent, so a repeated wake finds nothing left to do (the **make-operations-idempotent** principle).

**Start with one task.** Take the first ready task all the way to merged before you fill the other slots. A flaw in the brief then costs one worker.

**Fill slots.** Run `program.py ready <program-dir> --limit <limit>`. For each `start:` line, claim the task's issue per the Agent mode claim trigger, move the task to `building`, and create its worktree yourself with `git worktree add <program-dir>/worktrees/<task-id> -b orch/<slug>/<task-id> <base>`, so every host works the same way. A retry or fix round reuses the existing worktree and branch. Then start a worker in the background through the host's native delegation per `HOST-COMPATIBILITY.md`, with the brief from [`references/worker-brief.md`](references/worker-brief.md) naming that worktree. On Claude Code that is the Agent tool with `run_in_background: true` and no `isolation`, because the worktree already exists. On Codex, use the subagent tool its live schema exposes. A host without background delegation runs one task at a time. Record the worker in a decision row. A `can-stack:` or `restack:` line follows [`references/stacks.md`](references/stacks.md).

**On a worker report.** Read the diff and the check output yourself. The summary is a claim, the diff is the evidence.

- `PASS` with a clean worktree whose `git rev-parse HEAD` equals the reported head and passing local checks: set `head`, move to `verifying`, and start the gates lane at that head SHA, then the other lanes the task's level requires in the order and with the briefs in [`references/verification.md`](references/verification.md).
- `ISSUES` or `BLOCKED`: retry by cause with a fresh worker carrying the consolidated scope (original brief, the report, the branch). Use a smaller scope after a context limit, the same brief after a dropped run, and the `hardest-tasks` role after a capability failure. After two failed attempts, move the task to `parked` and raise it at the next user message.

**On lane verdicts.** Wait for every lane you started. A gates `PASS` starts the task's other lanes. A verdict covers one head SHA.

Record each verdict with `program.py verdict <program-dir> <task> <lane> <PASS|ISSUES|KEPT> <head SHA>`, after triage.

- Every lane the level requires is clean at the same head: move to `merging`.
- Any `ISSUES`: triage per `references/verification.md` first. Non-blocking findings go to `findings.md`. Each blocking finding gets its own decision row naming the mistake, the lane, and `file:line`, because step 6 looks for repeats. With blocking findings left, move to `building` and start a fresh worker with the fix-round brief from `references/worker-brief.md`, then verify the fix with the fix-round lanes. When `program.py` refuses the move because the fix budget is spent, park the task instead.
- `STALE`: the head moved. Reconcile the task with its live branch, then rerun the lanes at the new head.

**Publish and merge one task at a time** into the trunk. Merges are the one serialized step. A task's branch stays local until here, so its PR is pushed once and CI runs on code that already passed every lane.

1. Fetch the trunk. Ask whether what landed since the task's base can affect it: a conflict, a file both sides changed, or changed code the task calls. When it can, send a fresh worker to rebase locally and run the checks, then rerun the lanes the rebase rule in `references/verification.md` names. When it cannot, publish without a rebase.
2. Send a fresh worker with the publish brief from `references/worker-brief.md`. Set `pr` from its report. On `ISSUES`, the failing CI check is a blocking finding. Move the task to `building` for a fix round. After its lanes pass, the next publish worker pushes the fix to the same PR in one push. A second CI failure on the same task parks it. With `trunk: main` under `stop-at-verified`, stop here and list the green PR for the user.
3. Merge through the **merge-when-ci-passes** skill at the verified head. A code repair it would make goes to a fresh worker on that branch instead, so you never edit code.
4. Move the task to `merged` and remove its worktree with `git worktree remove`. Run `program.py ready` again, because a merge can unblock dependents and leaves stacked children to restack.

**Record every event** as one decision row: what happened, why, evidence (PR, SHA, path), result. Copy each worker's out-of-scope problems into `findings.md` with the task that found it. Judge a worker by its commits on its branch, not its status text.

## 5. Talk to the user

The user may write at any time while workers run. Answer from the program directory and live PR state.

- **Status** ("co się dzieje", "catch me up"): follow the **ketchup** skill with the program directory as its record of what changed. Embed the task's screenshots from `screenshots/<task-id>/`.
- **New rule** ("use skill X for the frontend"): add it to `program.md`. It applies to every brief started after it.
- **Hold or stop**: stop every running worker, record each one's last pushed SHA, and start no new work until the user releases the hold.

## 6. Review the trunk

The program is settled when `program.py show` prints `program: settled`. With no task merged, go to step 8.

Run the **thermo-nuclear-code-quality-review** skill once per program, as one `verify-audit` unit, over `git diff <main SHA at program start>...<trunk>`. Record the reviewed trunk SHA and the result in `program.md` under `Close review` before you act on it, so a resumed program never reviews twice. Triage its findings against its own presumptive-blocker list:

- **Blocking** findings become one task. Run `program.py add <program-dir> 'refactor|Close review refactor|<every merged task id>'`, paste the findings into its brief as its source, give it a done predicate of "every listed finding resolved and the trunk's checks green", and run it through step 4 like any task. Its audit lane checks the findings. Thermo-nuclear does not run again.
- **Everything else** goes to `findings.md` as refactoring candidates.

Then look for mistakes the workers repeated. Collect the blocking findings, CI failures, and user corrections from `decisions.tsv` and `program.md`, plus the close review's blocking findings, and group them into classes. A class counts when it happened in two tasks, or once when the user had already corrected it. Record the classes, or `none`, under `Close review`.

- **With a class**, run `program.py add <program-dir> 'correct|Prevent repeated mistakes|<refactor, or every merged task id when there is no refactor task>'`. Its source is the list of classes with their evidence. Its done predicate is "each class has a check that fails on its recorded mistake, passes on the trunk, and runs with the repository's existing checks". The brief tells the worker to run the **correct** skill on those classes only, using types, a lint, or a test. A class that needs an architecture change or a new dependency goes to `findings.md`.
- **Without one**, add no task.

The step is complete when each task it added is merged or parked, and `Close review` records both results.

## 7. Land the trunk

1. Fetch main. When main moved since the trunk's last sync and what landed can affect the program, send a fresh worker to merge main into the trunk with a merge commit, never a rebase, run the repository's checks locally, and push the trunk.
2. Verify the trunk with the gates lane at its head. Add the live lane, limited to the scenarios the regression-risk rule in `references/verification.md` names, when step 1 merged anything from main.
3. Open the landing PR from the trunk to main through the **prepare-pull-request** skill. Its body links every task PR and carries a closing line for every merged task's issue, in the form `docs/agents/issue-tracker.md` names (`Closes #<n>` on GitHub), because task PRs merged into the trunk close nothing. An epic stays open. Propose its next update through the **epic** skill in the final report.
4. Under `merge`, merge it through **merge-when-ci-passes** at the verified head. Under `stop-at-verified`, hand the green landing PR to the user.

The step is complete when the landing PR is merged, or handed over under `stop-at-verified`. A parked task blocks nothing here. Its work never merged into the trunk.

## 8. Report

Follow the **ketchup** skill for the final report. It covers the landing PR, what merged with links, what is parked and why, problems found and how each was solved, the screenshots, the close review's result, and `findings.md` as proposed new issues. Create an issue only on the user's yes, through the tracker in `docs/agents/issue-tracker.md`.

## Reply

Restate the goal, then the landing PR and its state, per task its live state, verdict, and PR link, what merged into the trunk, what is parked and its reason, open gates waiting on the user, and the follow-ups proposed from `findings.md`.
