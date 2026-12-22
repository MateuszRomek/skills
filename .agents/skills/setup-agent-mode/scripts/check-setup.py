#!/usr/bin/env python3

import argparse
import copy
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
SOURCE = "https://github.com/MateuszRomek/skills.git"
UPSTREAM_SKILLS = ".agents/skills"
IGNORED = {"__pycache__", ".DS_Store"}


def load(name: str):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def git(*args: str, cwd: Path | None = None) -> str:
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}
    return subprocess.run(["git", *args], cwd=cwd, env=env, check=True, capture_output=True, text=True, timeout=60).stdout


def files(root: Path) -> set[str]:
    return {
        str(path.relative_to(root))
        for path in root.rglob("*")
        if path.is_file() and not IGNORED & set(path.relative_to(root).parts)
    }


def upstream_skills(clone: Path) -> dict[str, dict[str, str]]:
    skills: dict[str, dict[str, str]] = {}
    for line in git("ls-tree", "-r", "-z", "HEAD", f"{UPSTREAM_SKILLS}/", cwd=clone).split("\0"):
        if not line:
            continue
        meta, path = line.split("\t", 1)
        name, _, relative = path.removeprefix(f"{UPSTREAM_SKILLS}/").partition("/")
        if relative:
            skills.setdefault(name, {})[relative] = meta.split()[2]
    return skills


def matches(installed: Path, upstream: dict[str, str]) -> bool:
    if files(installed) != set(upstream):
        return False
    names = sorted(upstream)
    hashes = git("hash-object", "--no-filters", "--", *(str(installed / name) for name in names)).split()
    return hashes == [upstream[name] for name in names]


def installed_commits(root: Path) -> dict[str, str]:
    lock = root / ".agents/.skill-lock.json"
    if not lock.is_file():
        return {}
    return {name: entry["commit"] for name, entry in json.loads(lock.read_text())["skills"].items() if entry.get("commit")}


def changes(clone: Path, name: str, commit: str | None) -> list[str]:
    if not commit:
        return []
    try:
        return git("log", "--format=%h %s", f"{commit}..HEAD", "--", f"{UPSTREAM_SKILLS}/{name}", cwd=clone).splitlines()
    except subprocess.CalledProcessError:
        return []


def check_skills(root: Path, source: str) -> list[tuple[str, str, str]]:
    with tempfile.TemporaryDirectory() as directory:
        clone = Path(directory) / "upstream"
        try:
            git("clone", "--quiet", "--bare", "--filter=blob:none", source, str(clone))
            upstream = upstream_skills(clone)
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as error:
            detail = (getattr(error, "stderr", None) or str(error)).strip().splitlines()[-1]
            return [("unknown", "skills", f"cannot read {source}: {detail}")]
        rows = []
        commits = installed_commits(root)
        for name, tree in sorted(upstream.items()):
            path = root / UPSTREAM_SKILLS / name
            if not path.is_dir():
                rows.append(("available", f"skill {name}", "published but not installed"))
            elif not matches(path, tree):
                log = changes(clone, name, commits.get(name))
                rows.append(("outdated", f"skill {name}", "; ".join(log) or "differs from the published version"))
        if not any(state == "outdated" for state, _, _ in rows):
            rows.insert(0, ("current", "skills", f"match {git('rev-parse', '--short', 'HEAD', cwd=clone).strip()}"))
        return rows


def check_shared(root: Path) -> list[tuple[str, str, str]]:
    assets = SCRIPTS.parent / "assets/agent-mode"
    target = root / ".agents/agent-mode"
    rows = []
    for name in sorted(files(assets)):
        path = target / name
        if not path.is_file():
            rows.append(("missing", f"shared {name}", str(path)))
        elif path.read_bytes() != (assets / name).read_bytes():
            rows.append(("outdated", f"shared {name}", str(path)))
    return rows or [("current", "shared files", str(target))]


def check_profile(host: str, root: Path) -> tuple[str, str, str]:
    path = root / f".agents/agent-mode/models.{host}.yaml"
    if not path.is_file():
        return "missing", "profile", str(path)
    routing = SCRIPTS.parent / "assets/agent-mode/ROUTING.md"
    result = subprocess.run(
        [sys.executable, str(SCRIPTS / "validate-profile.py"), str(path), str(routing)],
        capture_output=True, text=True,
    )
    if result.returncode:
        return "invalid", "profile", f"{path}: {(result.stderr or result.stdout).strip()}"
    return "current", "profile", str(path)


def check_agents(scope: str, repo: Path, home: Path) -> list[tuple[str, str, str]]:
    agents = load("claude-agents")
    target, wanted = agents.plan(scope, repo, home)
    rows = []
    for name, text in wanted.items():
        path = target / f"{name}.md"
        if not path.is_file():
            rows.append(("missing", f"agent {name}", str(path)))
        elif path.read_text() != text:
            rows.append(("outdated", f"agent {name}", str(path)))
    rows += [("outdated", f"agent {path.stem}", "no longer in the profile") for path in agents.stale(target, wanted)]
    return rows or [("current", "agents", str(target))]


def check_hooks(host: str, scope: str, repo: Path, home: Path) -> tuple[str, str, str]:
    hooks = load("session-hook")
    path, command = hooks.targets(repo, home)[(host, scope)]
    settings = json.loads(path.read_text()) if path.is_file() else {}
    reminder = hooks.reminder_hooks(host, scope, home)
    if hooks.apply(copy.deepcopy(settings), command, False, reminder) == settings:
        return "off", "session hooks", str(path)
    if hooks.apply(copy.deepcopy(settings), command, True, reminder) == settings:
        return "current", "session hooks", str(path)
    return "outdated", "session hooks", str(path)


def main() -> None:
    parser = argparse.ArgumentParser(description="Report which installed Agent mode pieces differ from the published version. Changes nothing.")
    parser.add_argument("host")
    parser.add_argument("scope", choices=["repo", "global"])
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--home", type=Path, default=Path.home())
    parser.add_argument("--source", default=SOURCE)
    args = parser.parse_args()

    root = args.home if args.scope == "global" else args.repo
    profile = check_profile(args.host, root)
    rows = [*check_skills(root, args.source), *check_shared(root), profile]
    if args.host == "claude-code" and profile[0] == "current":
        rows += check_agents(args.scope, args.repo, args.home)
    if args.host in ("claude-code", "codex"):
        rows.append(check_hooks(args.host, args.scope, args.repo, args.home))
    masking = args.repo / f".agents/agent-mode/models.{args.host}.yaml"
    if args.scope == "global" and args.repo.resolve() != args.home.resolve() and masking.is_file():
        rows.append(("masked", "profile", f"this checkout uses {masking}"))

    for row in rows:
        print("\t".join(row))
    if any(state in ("outdated", "missing", "invalid", "unknown") for state, _, _ in rows):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
