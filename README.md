# Agent Mode

Skills that turn Claude Code or Codex into a disciplined engineering team. You think a feature through with the agent, it delivers the work as verified pull requests, and it never merges unless you ask.

Four skills cover the whole way from an idea to merged code:

| Skill | Use it when | You get |
| --- | --- | --- |
| **Shape** | you have an idea or a problem, and no design yet | a short design you agreed to, saved as an issue |
| **Epic** | you know what to build and want it written down as tickets | one issue, or an epic with sub-issues |
| **Orchestrate** | you know what you want done, and it takes several tasks | merged pull requests, coordinated from one chat |
| **Agent Mode** | you have one task | one verified pull request |

```text
idea ──> /shape ──> design issue ──> /orchestrate ──> merged PRs
                          │               ▲    │
                          └──> /epic ─────┘    └─ each task runs in Agent Mode
                               (optional)
```

You can enter at any point. A bug fix goes straight to Agent Mode. A list of ready issues goes straight to Orchestrate.

## Get started

**1. Install the skills** (once, in your terminal):

```bash
npx skills add MateuszRomek/skills -g
```

**2. Set up Agent Mode** (once per machine). Start a new Claude Code or Codex session and run:

```text
/setup-agent-mode
```

In Codex, use `$setup-agent-mode`. Choose the `global` scope.

**3. Set up each project** (once per repository). In the project, run:

```text
/setup-engineering-workspace
```

Both setups ask a few short questions, show what they will write, and write nothing until you confirm. Run them again any time to change your answers. When Agent Mode is already set up, `setup-agent-mode` first checks it against this repository, shows what is outdated, and offers to update it.

| Setup | What it decides |
| --- | --- |
| `setup-agent-mode` | which models do the work and how many subagents may run |
| `setup-engineering-workspace` | where your issues and project docs live |

## Shape: from an idea to a design

Use it when you know what you want but not how it should work:

```text
/shape how should images work in our desktop app?
```

The agent reads your code, shows how things work today and what hurts, and looks up how other teams solved it when a choice is hard to undo. Then you go down one level at a time:

1. **System.** The parts, how data flows, and what stays out.
2. **Modules.** What each part owns, and what happens when it fails.
3. **Contracts.** The data model and the interfaces.

At each level it lists the decisions, compares options, and recommends one. You decide, and you can stop at any level. It saves the agreed design as one issue in your tracker and writes nothing in the repository unless you ask. It checks facts in the code or with a quick prototype instead of asking you.

| Good topics | Use something else |
| --- | --- |
| A new feature that touches data, storage, or several parts | A clear task or a bug: Agent Mode |
| A file format, an integration, sync, or offline support | How a screen looks: ask for a prototype |
| An old part of the system you want to redesign | Questions that are not about software: just ask |

## Epic: from a conversation to tickets

Use it when you want the work written down before anyone builds it:

```text
/epic
/epic #42
```

It turns the conversation, or a design from Shape, into the smallest form that fits: one issue for one task, or an epic with sub-issues for several. Each ticket gives the agent a goal, the limits, what you already learned, and the proof that it is done. The agent picks the steps. Work that depends on a prototype stays as one line under Later until you know more. It shows you the drafts and publishes only after you agree.

You can skip it. Orchestrate splits a design into tasks on its own.

## Orchestrate: from a plan or a problem to merged PRs

Use it for work that takes more than one step. Give it a design from Shape, an epic, a set of issues, a multi-step plan, or just a description of the problem, and it splits the work into tasks for you:

```text
/orchestrate deliver #42
/orchestrate take #3 to #12 to main
/orchestrate search is slow and misses results in long documents. split it into tasks and fix it
```

Orchestrate becomes the coordinator. It never writes code itself:

- it splits the work into tasks, orders them by what depends on what, and shows you the plan before starting
- it sends each task to a worker in its own git worktree
- it verifies each task's local commit independently, publishes its PR once, and merges in dependency order
- it refuses to merge a task until every required check passed on its exact commit
- it turns mistakes the workers repeated into automatic checks before the program lands
- it lands the whole program on main through a single final PR
- it keeps its memory in files, so you can close the chat and resume later

It stops to ask you only at real decisions: migrations, public API changes, auth, product calls the spec does not settle, and anything irreversible.

## Agent Mode: everyday engineering

Just describe your task. For anything beyond a one-line edit (a bug, a feature, a refactor, performance work, "how does this work?"), the agent switches into Agent Mode on its own. To start it explicitly, run `/agent-mode`.

In Agent Mode the agent:

- restates your goal and the smallest change that meets it
- picks a playbook for the task (bug fix, feature, refactor, investigation, and others)
- compares designs before it commits to one, and tries quick prototypes instead of asking you to guess
- reproduces bugs first and proves that the fix works
- commits each verified step on a branch, then opens one pull request after it verifies and reviews the whole task, because every push to a pull request reruns CI (say "keep it local" to stop before the pull request)

## More

- See all skills: `npx skills add MateuszRomek/skills --list`
- Update: `npx skills update`

Inspired by [pstack](https://github.com/cursor/plugins/tree/main/pstack) by Lauren Tan ([guide](https://x.com/poteto/status/2094457600259842065)) and [Matt Pocock's skills](https://github.com/mattpocock/skills). MIT. See [LICENSE](LICENSE) and [third-party notices](.agents/THIRD_PARTY_NOTICES.md).
