# Worker brief

Fill every placeholder and send the result as the worker's whole task. The worker cannot see the program directory's history, its siblings, or this chat. Paste upstream facts in full instead of pointing at them.

```text
Read <agent-mode-dir>/worker.md before anything else.
Goal of the program: <the user's goal, restated>
Your task: <task id> <title>
Source: <issue URL or spec section, with its full text pasted below, and the parent epic's text when the issue has one>
Done predicate: <the checkable evidence, such as a command and its expected output or a screen state>
Delegation: reserved credits <n or unlimited>. Delegate through the agent-mode skill when your work calls for it.

Rules from the user:
<every rule in program.md, such as the skills to use for frontend work>

Context from dependencies (merged, or the stack parent):
<for each dependency, its PR link and the facts this task relies on>

Worktree: <program dir>/worktrees/<task id>, on branch orch/<slug>/<task id>, created from <the trunk orch/<slug>/trunk, or for a stacked task the parent's branch, at <SHA>>. Run every command there.
Write scope: that worktree, its branch, and <program dir>/screenshots/<task id>/.
Leave every other path untouched, including the rest of <program dir>.

Steps:
1. Follow the agent-mode skill and the playbook it matches for this task. Load it through the host's skill mechanism, which finds it whether it is installed in the repository or globally.
2. Prove the done predicate on the real artifact. For UI work, drive the running app through the app verify skill when one exists and save a before and after capture of each changed screen to <program dir>/screenshots/<task id>/, named before-<screen> and after-<screen>. Take the before capture on the base commit, ahead of your first edit. Record a short video when the change is a flow or motion.
3. Read your full diff once for correctness and security: error paths, input validation at boundaries, authorization on new paths, secrets, injection, personal data. Fix what you can show. Leave review skills to the verification lanes. Then judge each test you added by the principle-test-behavior-not-implementation skill, and rewrite or delete the ones that fail it, including tests for bugs that existed only while you worked.
4. Run the no-comments skill on the diff.
5. When the diff changes a feature the app verify skill <name, or none> maps, update that feature's file in its features/ map. When it changes code a formal check covers, run that check, and for an intended change update the verification as its skill says.
6. Run the repository's fast checks for the touched paths (lint, type check, unit tests) and fix what fails. Do not reproduce the CI pipeline. Slow suites such as end-to-end and multi-platform builds stay in CI.
7. Commit on your branch and leave the worktree clean. Do not push or open a PR. The coordinator publishes the branch once, after verification.

Report, in this shape:
Status: PASS | ISSUES | BLOCKED
Branch: orch/<slug>/<task id>
Head: <full SHA of your last commit, the one the checks passed on>
Checks: <each command and its result>
Done predicate: <the evidence, with the command output or screenshot path>
Screenshots: <paths>
Review fixes: <one line per defect or security finding fixed>
Out of scope: <problems seen outside this task, one line each, with file:line>
Decisions: <one line per non-obvious choice and its reason>
Blocker: <only for BLOCKED: what stopped you and what would unblock it>
```

## Fix-round brief

A fix round reuses the header above, from Goal through Write scope, and replaces the steps:

```text
Findings to fix: <each blocking finding, with its lane, file:line, and how it reproduces>
Fix these findings and nothing else. Scope growth goes under Out of scope in your report.

Steps:
1. For each finding, make an existing test cover it, or write one, so that it fails on the current head. Then make it pass. When a finding is not testable, record the manual check that proves the fix.
2. Run the repository's checks for the touched paths.
3. Run the no-comments skill only when the fix added comments.
4. Commit on your branch and leave the worktree clean. Do not push. The coordinator publishes after the fix is verified.

Report Status, Branch, Head, one line per finding with its test and result, and Out of scope.
```

## Publish brief

Send this to a fresh worker when a task reaches `merging`. It reuses the header from Goal through Write scope, and replaces the steps:

```text
Verified head: <full SHA every lane passed on>
PR base: <the trunk orch/<slug>/trunk, or main when program.md says trunk: main>

Steps:
1. Confirm `git rev-parse HEAD` in the worktree equals the verified head. If it differs, stop and report STALE.
2. Push the branch and open its PR, or update the PR it already has, through the prepare-pull-request skill. The program authorizes this PR. Attach the before and after captures from <program dir>/screenshots/<task id>/, and turn the lane evidence into its Verified section.
3. Get the PR's checks green per merge-when-ci-passes steps 1 to 3, without changing code. Stop before its merge step. The coordinator merges.
4. When a check fails, do not repair it. Report ISSUES with the failing check's name and log excerpt, so the coordinator runs a fix round.

Report Status (PASS | ISSUES | STALE), PR, Head, and each check's name and result.
```
