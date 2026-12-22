#!/usr/bin/env python3

import argparse
import importlib.util
import os
from pathlib import Path

PREFIX = "am-"
OWNED = "Agent mode worker pinned to"
SCRIPTS = Path(__file__).resolve().parent

spec = importlib.util.spec_from_file_location("validate_profile", SCRIPTS / "validate-profile.py")
validate_profile = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validate_profile)


def pairs(profile_path: Path) -> list[tuple[str, str]]:
    profile = validate_profile.parse_profile(profile_path)
    found = {
        (worker["model"], worker["reasoning"])
        for route in profile.roles.values()
        for worker in route.workers
        if worker.get("model") and worker.get("reasoning") and worker["model"] != "inherit-parent"
    }
    return sorted(found)


def slug(value: str) -> str:
    return "".join(c if c.isalnum() else "-" for c in value.lower()).strip("-")


def definition(model: str, reasoning: str, worker: str) -> tuple[str, str]:
    name = f"{PREFIX}{slug(model)}-{slug(reasoning)}"
    return name, f"""---
name: {name}
description: {OWNED} {model} with {reasoning} effort. Use only when the selected Agent mode profile routes a role to model "{model}" with reasoning "{reasoning}"; the brief must state the role, scope, remaining budget, and evidence to return.
model: {model}
effort: {reasoning}
---

Read `{worker}` before anything else.

Do only the bounded task in your brief, stay inside the scope and writable location it names, and return the evidence it asks for. Report consumed and unused delegation credits when the brief gives you any.
"""


def plan(scope: str, repo: Path, home: Path) -> tuple[Path, dict[str, str]]:
    if scope == "global":
        profile = home / ".agents/agent-mode/models.claude-code.yaml"
        worker = str(home / ".agents/agent-mode/worker.md")
        target = Path(os.environ.get("CLAUDE_CONFIG_DIR", home / ".claude")) / "agents"
    else:
        profile = repo / ".agents/agent-mode/models.claude-code.yaml"
        worker = ".agents/agent-mode/worker.md"
        target = repo / ".claude/agents"
    if not profile.is_file():
        raise SystemExit(f"blocked: no profile at {profile}")
    return target, dict(definition(model, reasoning, worker) for model, reasoning in pairs(profile))


def stale(target: Path, wanted: dict[str, str]) -> list[Path]:
    return [path for path in sorted(target.glob(f"{PREFIX}*.md")) if path.stem not in wanted and OWNED in path.read_text()]


def main() -> None:
    parser = argparse.ArgumentParser(description="Write one Claude Code subagent per model and effort pair the profile routes to.")
    parser.add_argument("scope", choices=["repo", "global"])
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--home", type=Path, default=Path.home())
    args = parser.parse_args()

    target, wanted = plan(args.scope, args.repo, args.home)
    target.mkdir(parents=True, exist_ok=True)
    for path in stale(target, wanted):
        path.unlink()
        print(f"removed: {path}")
    for name, text in wanted.items():
        path = target / f"{name}.md"
        if not path.is_file() or path.read_text() != text:
            path.write_text(text)
            print(f"wrote: {path}")
    print(f"agents: {', '.join(wanted) or 'none'}")


if __name__ == "__main__":
    main()
