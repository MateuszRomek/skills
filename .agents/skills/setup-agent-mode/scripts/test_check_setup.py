from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
ASSETS = SCRIPTS.parent / "assets/agent-mode"
ENV = {k: v for k, v in os.environ.items() if k not in ("CLAUDE_CONFIG_DIR", "CODEX_HOME")}


def run(script: str, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, str(SCRIPTS / script), *args], capture_output=True, text=True, env=ENV)


def git(cwd: Path, *args: str) -> str:
    identity = ("-c", "user.name=t", "-c", "user.email=t@example.test", "-c", "commit.gpgsign=false")
    return subprocess.run(["git", *identity, *args], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


def profile() -> str:
    roles = [line.split("`")[1] for line in (ASSETS / "ROUTING.md").read_text().splitlines() if line.startswith("| `")]
    workers = "    execution: workers\n    workers:\n      - model: opus\n        reasoning: low\n"
    return (
        "version: 2\nhost: claude-code\nintent:\n  optimization: balanced\n  budget: none\n"
        "delegation:\n  mode: enabled\n  max-workers-per-task: unlimited\n  max-concurrent-workers: 3\nroles:\n"
        + "".join(f"  {role}:\n{workers}" for role in roles)
    )


class CheckSetupTests(unittest.TestCase):
    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        self.source, self.home, self.repo = root / "source", root / "home", root / "repo"
        self.repo.mkdir()
        skill = self.source / ".agents/skills/demo/SKILL.md"
        skill.parent.mkdir(parents=True)
        skill.write_text("one\n")
        git(self.source, "init", "-q")
        git(self.source, "add", ".")
        git(self.source, "commit", "-qm", "first")

        shutil.copytree(self.source / ".agents", self.home / ".agents")
        self.shared = self.home / ".agents/agent-mode"
        shutil.copytree(ASSETS, self.shared)
        (self.shared / "models.claude-code.yaml").write_text(profile())
        paths = ("--repo", str(self.repo), "--home", str(self.home))
        self.assertEqual(run("claude-agents.py", "global", *paths).returncode, 0)
        self.assertEqual(run("session-hook.py", "claude-code", "global", "on", *paths).returncode, 0)

    def check(self, source: str | None = None) -> tuple[int, dict[str, str], str]:
        result = run(
            "check-setup.py", "claude-code", "global",
            "--repo", str(self.repo), "--home", str(self.home), "--source", source or str(self.source),
        )
        self.assertEqual(result.stderr, "")
        rows = [line.split("\t") for line in result.stdout.splitlines()]
        return result.returncode, {piece: state for state, piece, _ in rows}, result.stdout

    def test_fresh_setup_is_current(self) -> None:
        code, rows, _ = self.check()
        self.assertEqual(code, 0)
        self.assertEqual(set(rows.values()), {"current"})
        self.assertEqual(set(rows), {"skills", "shared files", "profile", "agents", "session hooks"})

    def test_old_shared_file_is_reported_while_skills_are_current(self) -> None:
        (self.shared / "worker.md").write_text("old rules\n")
        code, rows, _ = self.check()
        self.assertEqual(code, 1)
        self.assertEqual(rows["shared worker.md"], "outdated")
        self.assertEqual(rows["skills"], "current")

    def test_new_upstream_commit_is_listed_for_the_outdated_skill(self) -> None:
        commit = git(self.source, "rev-parse", "HEAD")
        (self.home / ".agents/.skill-lock.json").write_text('{"skills": {"demo": {"commit": "%s"}}}' % commit)
        (self.source / ".agents/skills/demo/SKILL.md").write_text("two\n")
        git(self.source, "commit", "-qam", "teach demo a trick")
        code, rows, output = self.check()
        self.assertEqual(code, 1)
        self.assertEqual(rows["skill demo"], "outdated")
        self.assertIn("teach demo a trick", output)

    def test_unreachable_source_is_unknown_not_current(self) -> None:
        code, rows, _ = self.check(str(self.source / "nowhere"))
        self.assertEqual(code, 1)
        self.assertEqual(rows["skills"], "unknown")

    def test_agents_that_drift_from_the_profile_are_reported(self) -> None:
        agents = self.home / ".claude/agents"
        (agents / "am-opus-low.md").rename(agents / "am-opus-high.md")
        code, rows, _ = self.check()
        self.assertEqual(code, 1)
        self.assertEqual(rows["agent am-opus-low"], "missing")
        self.assertEqual(rows["agent am-opus-high"], "outdated")

    def test_profile_missing_a_role_is_invalid(self) -> None:
        path = self.shared / "models.claude-code.yaml"
        path.write_text(path.read_text().replace("  verify-live:\n    execution: workers\n    workers:\n      - model: opus\n        reasoning: low\n", ""))
        code, rows, _ = self.check()
        self.assertEqual(code, 1)
        self.assertEqual(rows["profile"], "invalid")

    def test_disabled_hooks_and_a_masking_repo_profile_need_no_fix(self) -> None:
        run("session-hook.py", "claude-code", "global", "off", "--repo", str(self.repo), "--home", str(self.home))
        masking = self.repo / ".agents/agent-mode/models.claude-code.yaml"
        masking.parent.mkdir(parents=True)
        masking.write_text(profile())
        code, rows, output = self.check()
        self.assertEqual(code, 0)
        self.assertEqual(rows["session hooks"], "off")
        self.assertIn("masked\tprofile", output)

    def test_check_changes_nothing(self) -> None:
        (self.shared / "worker.md").write_text("old rules\n")
        before = {path: path.read_bytes() for path in self.home.rglob("*") if path.is_file()}
        self.check()
        self.assertEqual({path: path.read_bytes() for path in self.home.rglob("*") if path.is_file()}, before)


if __name__ == "__main__":
    unittest.main()
