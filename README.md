# Agent Mode

Skills that turn Claude Code or Codex into a disciplined engineering agent. It plans before it codes, works in small verified steps, reviews its own work, and opens one pull request only when the work is verified. It never merges unless you ask.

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

## Agent Mode: everyday engineering

Just describe your task. For anything beyond a one-line edit (a bug, a feature, a refactor, performance work, "how does this work?"), the agent switches into Agent Mode on its own. To start it explicitly, run `/agent-mode`.

In Agent Mode the agent:

- restates your goal and the smallest change that meets it
- picks a playbook for the task (bug fix, feature, refactor, investigation, and others)
- compares designs before it commits to one, and tries quick prototypes instead of asking you to guess
- reproduces bugs first and proves that the fix works
- commits each verified step on a branch, then opens one pull request after it verifies and reviews the whole task, because every push to a pull request reruns CI (say "keep it local" to stop before the pull request)

## Shape: think the architecture through

When a topic still has no design, talk it through before anyone writes code:

```text
/shape how should images work in our desktop app?
```

The agent reads the code, shows how things work today and what hurts, and researches how others solved it. Then you go down one level at a time: the system, its modules, and their contracts. It recommends, you decide, and you can stop at any level. The result is a short design document that you can hand to Orchestrate.

## Orchestrate: from issues to merged PRs

When you have more than one task, such as a set of issues, a spec, or a multi-PR plan, run:

```text
/orchestrate take #3 to #12 to main
```

Orchestrate becomes the coordinator. It never writes code itself:

- it builds a dependency graph of the tasks and shows it to you before starting
- it sends each task to a worker in its own git worktree
- it verifies each task's local commit independently, publishes its PR once, and merges in dependency order
- it lands the whole program on main through a single final PR
- it keeps its memory in files, so you can close the chat and resume later

It stops to ask you only at real decisions: migrations, public API changes, auth, product calls the spec does not settle, and anything irreversible.

## More

- See all skills: `npx skills add MateuszRomek/skills --list`
- Update: `npx skills update`

Inspired by [pstack](https://github.com/cursor/plugins/tree/main/pstack) by Lauren Tan ([guide](https://x.com/poteto/status/2094457600259842065)) and [Matt Pocock's skills](https://github.com/mattpocock/skills). MIT. See [LICENSE](LICENSE) and [third-party notices](.agents/THIRD_PARTY_NOTICES.md).
