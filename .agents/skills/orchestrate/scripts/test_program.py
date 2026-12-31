from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("program.py")


def run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True)


class ProgramTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.program = str(Path(self.tmp.name) / "difi")

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def init(self, *tasks: str) -> None:
        result = run("init", self.program, *tasks)
        self.assertEqual(result.returncode, 0, result.stderr)

    def verdict(self, task: str, lane: str, result: str, head: str = "") -> subprocess.CompletedProcess[str]:
        return run("verdict", self.program, task, lane, result, head or f"sha-{task}")

    def move(self, task: str, status: str, *fields: str) -> subprocess.CompletedProcess[str]:
        return run("set", self.program, task, "--status", status, *fields)

    def test_ready_lists_only_tasks_whose_dependencies_merged(self) -> None:
        self.init("3|Auth", "5|Feed", "7|Profile|3")
        out = run("ready", self.program).stdout
        self.assertIn("start: 3", out)
        self.assertIn("start: 5", out)
        self.assertNotIn(": 7", out)
        self.advance("3", "building", "verifying", "merging", "merged")
        self.assertIn("start: 7", run("ready", self.program).stdout)

    def test_limit_counts_building_tasks(self) -> None:
        self.init("1|A", "2|B", "3|C", "4|D")
        self.move("1", "building")
        out = run("ready", self.program, "--limit", "3").stdout
        self.assertIn("building: 1 of 3", out)
        self.assertIn("start: 2", out)
        self.assertIn("start: 3", out)
        self.assertIn("waiting-for-slot: 4", out)

    def test_dependent_task_cannot_start_before_its_dependency_merges(self) -> None:
        self.init("3|Auth", "7|Profile|3")
        result = self.move("7", "building")
        self.assertEqual(result.returncode, 1)
        self.assertIn("without a merge or a stack base: 3", result.stderr)

    def test_illegal_transition_is_rejected(self) -> None:
        self.init("1|A")
        result = self.move("1", "merged")
        self.assertEqual(result.returncode, 1)
        self.assertIn("queued -> merged is not allowed", result.stderr)

    def test_cycle_and_unknown_dependency_are_rejected(self) -> None:
        self.assertIn("cycle", run("init", self.program, "1|A|2", "2|B|1").stderr)
        self.assertIn("unknown task", run("init", self.program, "1|A|9").stderr)

    def test_init_is_idempotent(self) -> None:
        self.init("1|A")
        self.move("1", "building", "branch=orch/difi/1")
        again = run("init", self.program, "1|Different")
        self.assertIn("exists: 1 tasks", again.stdout)
        self.assertIn("1\tbuilding\tstandard", run("show", self.program).stdout)

    def test_retry_counts_attempts_and_fields_persist(self) -> None:
        self.init("1|A")
        self.move("1", "building")
        self.move("1", "queued", "note=context limit")
        self.assertIn("attempts 2", self.move("1", "building", "pr=https://example.test/pr/4").stdout)
        self.assertIn("https://example.test/pr/4", run("show", self.program).stdout)

    def test_show_reports_settled_when_every_task_is_merged_or_parked(self) -> None:
        self.init("1|A", "2|B")
        self.advance("1", "building", "verifying", "merging", "merged")
        self.assertIn("program: open", run("show", self.program).stdout)
        self.move("2", "parked", "note=needs product call")
        self.assertIn("program: settled", run("show", self.program).stdout)

    def advance(self, task: str, *statuses: str) -> None:
        """Walk a standard task through its statuses, passing the lanes on the way to merging."""
        for status in statuses:
            if status == "merging":
                for lane in ("gates", "audit"):
                    self.assertEqual(self.verdict(task, lane, "PASS").returncode, 0)
            fields = {"verifying": [f"head=sha-{task}"], "merged": [f"pr=https://example.test/pr/{task}"]}.get(status, [])
            result = self.move(task, status, *fields)
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_stack_on_a_dependency_that_has_a_pr(self) -> None:
        self.init("3|Auth", "7|Profile|3")
        self.advance("3", "building")
        self.assertNotIn("can-stack", run("ready", self.program).stdout)
        self.advance("3", "verifying")
        self.assertIn("can-stack: 7 on 3", run("ready", self.program).stdout)
        result = self.move("7", "building", "base=3")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("7\tbuilding\tstandard\tdeps[3]\ton[3]", run("show", self.program).stdout)

    def test_stacked_task_merges_only_after_its_base_and_then_needs_a_restack(self) -> None:
        self.init("3|Auth", "7|Profile|3")
        self.advance("3", "building", "verifying")
        self.move("7", "building", "base=3")
        self.advance("7", "verifying")
        blocked = self.move("7", "merging")
        self.assertEqual(blocked.returncode, 1)
        self.assertIn("cannot merge before its dependencies merge: 3", blocked.stderr)
        self.advance("3", "merging", "merged")
        self.assertIn("restack: 7 onto trunk, 3 merged", run("ready", self.program).stdout)
        self.assertEqual(run("set", self.program, "7", "base=trunk").returncode, 0)
        self.assertNotIn("restack", run("ready", self.program).stdout)
        self.advance("7", "merging", "merged")

    def test_base_must_be_the_trunk_or_a_dependency(self) -> None:
        self.init("1|A", "2|B")
        result = run("set", self.program, "2", "base=1")
        self.assertEqual(result.returncode, 1)
        self.assertIn("base must be trunk or one of its dependencies", result.stderr)

    def test_stack_needs_every_other_dependency_merged(self) -> None:
        self.init("1|A", "2|B", "3|C|1,2")
        self.advance("1", "building", "verifying")
        self.assertNotIn("can-stack", run("ready", self.program).stdout)
        result = self.move("3", "building", "base=1")
        self.assertEqual(result.returncode, 1)
        self.assertIn("without a merge or a stack base: 2", result.stderr)

    def test_level_defaults_to_standard_and_accepts_only_known_levels(self) -> None:
        self.init("1|A")
        self.assertEqual(run("set", self.program, "1", "level=behavioral").returncode, 0)
        self.assertIn("1\tqueued\tbehavioral", run("show", self.program).stdout)
        result = run("set", self.program, "1", "level=paranoid")
        self.assertEqual(result.returncode, 1)
        self.assertIn("level must be one of", result.stderr)

    def test_fix_rounds_stop_at_the_budget(self) -> None:
        self.init("1|A")
        self.advance("1", "building", "verifying", "building", "verifying")
        result = self.move("1", "building")
        self.assertEqual(result.returncode, 1)
        self.assertIn("spent its fix budget (1 of 1)", result.stderr)
        self.assertIn("fixes 1/1", run("show", self.program).stdout)
        self.advance("1", "parked")

    def test_raised_budget_allows_another_fix_round(self) -> None:
        self.init("1|A")
        self.advance("1", "building", "verifying", "building", "verifying")
        self.assertEqual(run("set", self.program, "1", "max_fixes=2").returncode, 0)
        self.advance("1", "building")
        self.assertIn("fixes 2/2", run("show", self.program).stdout)

    def test_rebase_from_merging_does_not_spend_the_fix_budget(self) -> None:
        self.init("1|A")
        self.advance("1", "building", "verifying", "merging", "building", "verifying", "building")
        self.assertIn("fixes 1/1", run("show", self.program).stdout)

    def test_a_program_written_before_the_fix_budget_loads_with_defaults(self) -> None:
        self.init("1|A")
        path = Path(self.program) / "tasks.tsv"
        old = ["id", "title", "deps", "base", "level", "status", "attempts", "branch", "pr", "head", "verdict", "updated", "note"]
        rows = [line.split("\t") for line in path.read_text().splitlines()]
        header = rows[0]
        path.write_text("".join("\t".join(r[header.index(c)] for c in old) + "\n" for r in rows))
        self.assertIn("fixes 0/1", run("show", self.program).stdout)
        self.advance("1", "building")
        self.assertIn("max_fixes", path.read_text().splitlines()[0])

    def test_a_program_written_with_main_as_the_base_loads_on_the_trunk(self) -> None:
        self.init("1|A")
        path = Path(self.program) / "tasks.tsv"
        path.write_text(path.read_text().replace("\ttrunk\t", "\tmain\t"))
        self.assertEqual(self.move("1", "building").returncode, 0)
        self.assertIn("\ttrunk\t", path.read_text())

    def test_close_refactor_task_reopens_a_settled_program_once(self) -> None:
        self.init("1|A")
        self.advance("1", "building", "verifying", "merging", "merged")
        self.assertIn("program: settled", run("show", self.program).stdout)
        self.assertIn("added: refactor: queued", run("add", self.program, "refactor|Close review fixes|1").stdout)
        self.assertIn("exists: refactor: queued", run("add", self.program, "refactor|Close review fixes|1").stdout)
        self.assertIn("program: open", run("show", self.program).stdout)
        self.assertIn("start: refactor", run("ready", self.program).stdout)
        self.advance("refactor", "building", "verifying", "merging", "merged")
        self.assertIn("program: settled", run("show", self.program).stdout)

    def verifying(self, level: str) -> None:
        self.init("1|A")
        self.move("1", "building", f"level={level}")
        self.move("1", "verifying", "head=old")

    def assert_blocked(self, status: str, *reasons: str) -> None:
        result = self.move("1", status, "pr=https://example.test/pr/1")
        self.assertEqual(result.returncode, 1, result.stdout)
        for reason in reasons:
            self.assertIn(reason, result.stderr)

    def test_each_level_merges_only_after_its_own_lanes_pass(self) -> None:
        lanes = {
            "light": ["gates"],
            "standard": ["gates", "audit"],
            "behavioral": ["gates", "live", "audit"],
            "security": ["gates", "audit", "interrogate"],
            "security-behavioral": ["gates", "live", "audit", "interrogate"],
        }
        for level, required in lanes.items():
            with self.subTest(level=level):
                self.program = str(Path(self.tmp.name) / level)
                self.verifying(level)
                for lane in required:
                    self.assert_blocked("merging", f"{lane} has no verdict")
                    self.assertEqual(self.verdict("1", lane, "PASS", "old").returncode, 0)
                self.assertEqual(self.move("1", "merging").returncode, 0)

    def test_a_lane_with_issues_blocks_the_merge(self) -> None:
        self.verifying("standard")
        self.verdict("1", "gates", "PASS", "old")
        self.verdict("1", "audit", "ISSUES", "old")
        self.assert_blocked("merging", "audit is ISSUES")

    def test_a_new_head_needs_every_lane_rerun_or_kept(self) -> None:
        self.verifying("behavioral")
        for lane in ("gates", "live", "audit"):
            self.verdict("1", lane, "PASS", "old")
        run("set", self.program, "1", "head=new")
        self.assert_blocked("merging", "gates covers old", "live covers old", "audit covers old")
        self.verdict("1", "gates", "PASS", "new")
        self.verdict("1", "audit", "PASS", "new")
        self.assert_blocked("merging", "live covers old")
        self.assertEqual(self.verdict("1", "live", "KEPT", "new").returncode, 0)
        self.assertEqual(self.move("1", "merging").returncode, 0)

    def test_only_a_pass_can_be_kept_and_gates_always_rerun(self) -> None:
        self.verifying("behavioral")
        self.assertIn("no earlier PASS", self.verdict("1", "live", "KEPT", "old").stderr)
        self.verdict("1", "live", "ISSUES", "old")
        self.assertIn("no earlier PASS", self.verdict("1", "live", "KEPT", "old").stderr)
        self.verdict("1", "gates", "PASS", "old")
        self.assertIn("gates always rerun", self.verdict("1", "gates", "KEPT", "old").stderr)

    def test_a_verdict_must_cover_the_recorded_head(self) -> None:
        self.verifying("light")
        result = self.verdict("1", "gates", "PASS", "other")
        self.assertEqual(result.returncode, 1)
        self.assertIn("head is old", result.stderr)

    def test_a_verdict_needs_a_task_under_verification(self) -> None:
        self.init("1|A")
        self.move("1", "building", "head=old")
        self.assertIn("is building", self.verdict("1", "gates", "PASS", "old").stderr)

    def test_a_head_moved_while_merging_is_verified_again(self) -> None:
        self.verifying("light")
        self.verdict("1", "gates", "PASS", "old")
        self.move("1", "merging")
        run("set", self.program, "1", "head=rebased")
        self.assert_blocked("merged", "gates covers old")
        self.assertEqual(self.verdict("1", "gates", "PASS", "rebased").returncode, 0)
        self.assertEqual(self.move("1", "merged", "pr=https://example.test/pr/1").returncode, 0)

    def test_merged_needs_a_pr(self) -> None:
        self.init("1|A")
        self.advance("1", "building", "verifying", "merging")
        result = self.move("1", "merged")
        self.assertEqual(result.returncode, 1)
        self.assertIn("has no pr", result.stderr)

    def test_a_verdict_written_as_free_text_does_not_count(self) -> None:
        self.verifying("light")
        self.assertIn("must be key=value", run("set", self.program, "1", "verdict=gates PASS").stderr)
        path = Path(self.program) / "tasks.tsv"
        header, row = (line.split("\t") for line in path.read_text().splitlines())
        row[header.index("verdict")] = "gates PASS"
        path.write_text("\t".join(header) + "\n" + "\t".join(row) + "\n")
        self.assert_blocked("merging", "gates has no verdict")

    def test_unknown_field_is_rejected(self) -> None:
        self.init("1|A")
        result = run("set", self.program, "1", "status=merged")
        self.assertEqual(result.returncode, 1)
        self.assertIn("must be key=value", result.stderr)


if __name__ == "__main__":
    unittest.main()
