# Issue tracker: Local Markdown

Issues and specs for this repo live as markdown files in `.scratch/`.

## Conventions

- One feature per directory: `.scratch/<feature-slug>/`
- The spec or epic is `.scratch/<feature-slug>/spec.md`
- Implementation issues are one file per ticket at `.scratch/<feature-slug>/issues/<NN>-<slug>.md`, numbered from `01`, never a single combined tickets file
- Triage state is recorded as a `Status:` line near the top of each issue file (see `triage-labels.md` for the role strings)
- Comments and conversation history append to the bottom of the file under a `## Comments` heading

## When a skill says "publish to the issue tracker"

Create a new file under `.scratch/<feature-slug>/` (creating the directory if needed).

## When a skill says "claim an issue"

Add an `Owner: <git config user.name>` line under the `Status:` line and save before any work. Ask the user before you replace another owner.

## When a skill says "fetch the relevant ticket"

Read the file at the referenced path. The user will normally pass the path or the issue number directly.

## Sub-issues

Every file in `.scratch/<feature-slug>/issues/` belongs to the epic in that feature's `spec.md`.

## Blocking

A `Blocked by: NN, NN` line near the top. Set `Status: resolved` on a finished ticket. A ticket is unblocked when every file it lists is `resolved`.
