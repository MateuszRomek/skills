---
name: no-prose
description: "Audit the text agents read in this repo, replace enforceable rules with types, lints, and tests, and prune the rest by a blinded test. Use for /no-prose."
disable-model-invocation: true
---

# No prose

Cut the text agents read down to what changes their behavior. Replace each rule a machine can check with a type, lint, or test.

Scope defaults to the repository, or to the paths the user names. Leave skills installed from another repository alone, because the next update restores them.

`/correct` starts from mistakes agents repeat. This skill starts from the text that already exists.

## 1. Inventory and classify

List every agent-facing file in scope: `AGENTS.md`, `CLAUDE.md`, `.claude/**`, `.agents/**`, any other host's rules folder, and architecture or spec docs. Record each file's size in bytes. Classify each claim, not each file:

- **Restated.** Code, types, package scripts, or an existing check already says it.
- **Enforceable.** A type, lint, or test could catch the violation.
- **Judgment.** Neither applies.

The step is complete when every claim in scope has a class.

## 2. Enforce, then delete

Read the **principle-encode-lessons-in-structure** skill first.

1. Delete restated claims.
2. Turn each enforceable claim into a type, a typed API, a lint whose error names the replacement, or a test. Prove the check fails on a real violation. Then delete the text it replaces.
3. Keep an operational, security, or permission rule until a check that enforces it exists and passes.
4. Keep always-loaded files to judgment calls that every task needs. Move task-specific ones to a skill or a path-scoped rule.

Stop here when no judgment text survives, or when all that survives is a few short operational rules. Otherwise report the result, then propose step 3 with its run count, which is at least nine agent runs. Start it only on the user's yes.

## 3. Test the surviving text

Follow the [Eval playbook](../agent-mode/playbooks/eval.md) for blinding, dispatch, and grading, with this design:

1. Pick one or two real tasks from the repository, each with automated checks.
2. Preregister the prune rule. For example, drop the larger text set unless its median beats the smaller set by at least 2 points and no check regresses.
3. Run three fresh replicates per condition, on commits that differ only in the text under test:
   - **A.** All current instructions and skills.
   - **B.** Domain instructions only.
   - **C.** Minimal root instructions, with no skills and no extra docs.
4. Strip branch names, SHAs, and agent notes from the diffs before grading.

## 4. Report and prune

1. Report medians, spread, check pass rates, and bytes before and after for each condition.
2. List every file no run opened, every leak found in task history, and every case where the extra text helped or hurt.
3. List each text that missed the preregistered rule as a proposed deletion. Delete the ones the user approves. One or two tasks cannot show that a rule for a rare case is useless, so mark those.
4. Turn each failure that repeats across replicates into a type, lint, or test instead of new text.

**Reply:** bytes before and after, each new check with the violation it caught, what you deleted, and the deletions that wait on the user.
