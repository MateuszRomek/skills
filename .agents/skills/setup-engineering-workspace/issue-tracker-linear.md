# Issue tracker: Linear

Issues and specs for this repo live in Linear, team **<team name or key>**. Use the Linear connector's tools for all operations. Pass issue identifiers such as `ENG-123` and `me` for the current user; the tools resolve them without a lookup.

When the session has no Linear connector, say so and ask the user to connect it. Do not fall back to another tracker.

## Conventions

- **Create an issue**: `save_issue` with `team`, `title`, and `description` as Markdown. Search with `list_issues` and `query` first, so you do not create a duplicate.
- **Read an issue**: `get_issue`, then `list_comments` for the discussion, because `get_issue` leaves comments out.
- **List issues**: `list_issues` filtered by `team`, `state`, `label`, `assignee`, or `project`. Follow `cursor` while `hasNextPage` is true.
- **Comment on an issue**: `save_comment` on the issue.
- **Apply / remove labels**: `save_issue` with `id` and `addLabels` / `removeLabels`. Labels belong to a team, so check `list_issue_labels` for the team before you use a new name.
- **Close**: `save_issue` with `id` and a completed `state`. Check `list_issue_statuses` for the team's state names.
- **Close from a pull request**: put `Fixes <identifier>` in the PR body. Linear's GitHub integration moves the issue when the PR merges.

## When a skill says "publish to the issue tracker"

Create a Linear issue in the team above.

## When a skill says "claim an issue"

Call `save_issue` with `id: <identifier>` and `assignee: "me"`. Skip it when the issue is already assigned to you. Ask the user before you take an issue someone else owns.

## When a skill says "fetch the relevant ticket"

Call `get_issue` with the identifier, then `list_comments`.

## Sub-issues

Set the epic as the ticket's parent issue when you create or update the ticket. List an epic's tickets by filtering issues on that parent.

## Blocking

`save_issue` with `blockedBy` on the blocked issue. A ticket is unblocked when every blocker is completed or canceled.
