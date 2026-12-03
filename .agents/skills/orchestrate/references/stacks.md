# Stacked tasks

Read this when `program.py ready` prints a `can-stack:` or `restack:` line.

## When to stack

Waiting for the parent's merge is the default. Stack a dependent task on its parent's verified branch only when all of these hold:

- a worker slot is free and no unstacked task is ready to fill it;
- the parent is in `verifying` or `merging`, so its head exists;
- every other dependency of the task has merged.

`program.py` enforces the last two. Start the stacked worker with `program.py set <program-dir> <task> --status building base=<parent>`. Its brief names the parent's local branch at its head SHA as the starting point, and pastes the parent's report in full.

A stacked task never opens a PR on its parent's branch. `program.py` refuses `merging`, the step that publishes, until every dependency has merged, so the child publishes after its restack, with the trunk as its PR base.

## Restack

After the parent merges, `program.py ready` prints `restack:` for its child. Send a fresh worker to move the child onto the trunk locally. With squash merges the child branch still carries the parent's original commits, so it rebases with `git rebase --onto <trunk> <parent's verified head SHA>` and runs the repository's checks. Record the new head, run `program.py set <program-dir> <task> base=trunk`, and rerun the lanes the rebase rule in [`verification.md`](verification.md) names.
