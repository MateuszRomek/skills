---
name: prepare-pull-request
description: Prepare, open, or update a GitHub pull request for review. Use when the user asks to prepare, publish, create, open, or make a pull request ready for review.
---

# Prepare Pull Request

Show the change, then say the little the pictures cannot. A reviewer should know what was wrong and what is different now from the title, the first paragraph, and the captures, before opening a file.

## 1. Establish the handoff

1. Proceed when the user asks to prepare, open, publish, or update a pull request, or when the agent-mode skill's **Commit freely, publish once** rule or an orchestrate brief calls for one. Either authorizes the Git delivery needed for the pull request, but not merging it. Open it only on a head whose checks pass locally, so the first CI run is the only one.
2. Inspect the branch, complete diff, commits, and validation results. Derive every statement in the pull request from those facts.
3. Identify the ticket being delivered from the user's request, branch context, commits, or tracker. If the ticket is ambiguous, fetch the plausible ticket before writing the body; ask the user only when the ambiguity remains material.

Complete this step when the change, its validation, and its ticket relationship are known well enough to write a factual review handoff.

## 2. Capture the evidence

Pick the evidence by what the change does:

| The change | Evidence |
| --- | --- |
| Alters how a screen looks | Before and after screenshots, same screen, size, theme, and data |
| Alters a flow, gesture, or animation, or adds a whole feature | One video of the flow, 30 seconds or less, plus a screenshot of the end state |
| Alters CLI, API, or log output | Before and after output as text in a code block |
| Fixes a bug nobody sees on screen | The test or command that failed, and the same one passing |
| Improves speed or size | One before and after number with its unit |
| Is internal only | None. The Scope sketch carries it |

Reuse captures the task already made. For a missing Before, run the merge base in a scratch worktree. Drop Before when nothing existed before. Capture the running app, never a mockup, and say so in the body when you could not capture a visible change.

Uploading publishes a capture to everyone who can read the repository. Look at each file first, and retake any that shows a secret, a customer's data, or another private window.

Complete this step when every visible change has a capture or a stated reason for its absence.

## 3. Write the pull request

**Title.** State the result for the person affected, within the repository's commit convention: `fix(editor): pasted images survive a restart`, not `fix(editor): update image persistence logic`.

**Body.** Use this order, and drop each part marked optional when it adds nothing:

```md
<Two or three sentences in plain words. What the user ran into or lacked, then what happens now. No file, function, or class names.>

| Before | After |
| --- | --- |
| ![Editor with an empty image frame after a restart](./before.png) | ![The same document with its image after a restart](./after.png) |

## Scope

<Optional. The smallest sketch that shows the change, or up to four bullets. Name an exclusion when the boundary matters.>

## Tradeoffs

<Optional. A rejected alternative that a reviewer would otherwise ask about.>

## Risk

<One or two sentences: what this can break, and whether a revert undoes it.>

## Verified

- <What you ran or did, and what you saw.>
- <Not tested: what, and why.>

Closes #<issue-number>
```

- Keep the text under about 200 words, without the sketch, code blocks, and captures. Cut any sentence that repeats a capture or the diff.
- Put a video on its own line under the first paragraph, because GitHub shows a player only there.
- Pick the Scope sketch per [`references/scope-sketches.md`](references/scope-sketches.md). A small change whose captures explain it needs no Scope.
- Say in Risk when a revert does not undo the change: a data migration, a deletion, a published API or schema.
- Say in Risk what a developer must do after pulling the change, such as set a new environment variable or run a script.
- List only checks that ran. Link logs, measurements, and decision records instead of pasting them.
- `Closes #<n>` closes an issue in the same repository on merge. For a ticket elsewhere, link it instead. With no ticket, leave the line out.

Complete this step when someone who has not seen the code could say what changed after reading only the title, the first paragraph, and the captures.

## 4. Publish for review

1. Create a new pull request as a non-draft by default. Use `--draft` only when the user directly requests a draft pull request.
2. Attach captures with GitHub CLI. Reference each file in the body by its relative path, and pass the same path to `--attach`, which uploads the file and rewrites the reference:

   ```bash
   gh pr create --title "<title>" --body-file body.md --attach ./before.png --attach ./after.png
   ```

   `gh pr edit` and `gh pr comment` take the same flag. When `gh pr create --help` lists no `--attach`, tell the user to update `gh` and name the missing captures in your reply. Never commit captures to the repository to host them.
3. If an existing pull request on the branch is a draft and the user did not directly request it remain a draft, update its body and mark it ready for review.
4. Set the requested base branch; otherwise use the repository's normal default branch. Preserve the branch and complete diff unless the user directs a narrower scope.
5. After publishing, read the pull request back. Verify its target branch, that it is open and not a draft, and that no local path is left in the body.

Complete this step only when GitHub shows the pull request with the required body, captures, and state. Report its URL, state, verification, and linked ticket.
