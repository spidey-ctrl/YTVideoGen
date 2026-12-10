"""The Channel Plan, checked through the Studio command and the files it leaves."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEST_SCRIPT = {"test": True, "hero_object": "x", "cast": {}, "lines": []}


class Plan(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.dir = Path(self.temp.name)
        self.shorts = self.dir / "shorts"
        self.plan_file = self.dir / "plan.json"

    def plan(self, *args, ok=True):
        done = subprocess.run([sys.executable, "-m", "studio.plan", "--plan-file", str(self.plan_file),
                               "--shorts-dir", str(self.shorts), *args],
                              cwd=ROOT, capture_output=True, text=True)
        if ok:
            self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        else:
            self.assertNotEqual(done.returncode, 0, done.stdout)
        return done.stdout + done.stderr

    def entries(self):
        return {e["id"]: e for e in json.loads(self.plan_file.read_text())["entries"]}

    def short(self, name, **files):
        folder = self.shorts / name
        folder.mkdir(parents=True)
        (folder / "script.json").write_text(json.dumps(TEST_SCRIPT))
        for file in files:
            (folder / file).write_text("{}")

    def add(self, entry_id="a", **extra):
        self.plan("add", "--title", "Ball", "--niche", "science", "--id", entry_id,
                  *[x for k, v in extra.items() for x in (f"--{k}", v)])

    def test_new_entry_is_an_idea_and_lists_by_status(self):
        self.add("a")
        self.add("b")
        self.plan("move", "b")
        self.assertEqual(self.entries()["a"]["status"], "idea")
        listed = self.plan("list", "--status", "shortlisted")
        self.assertIn("b", listed)
        self.assertNotIn("\na ", "\n" + listed)

    def test_an_entry_moves_one_status_at_a_time_and_only_if_the_stage_passed(self):
        self.add("a", short="s1")
        self.plan("move", "a"), self.plan("move", "a")
        self.assertEqual(self.entries()["a"]["status"], "chosen")
        # A real Story's script is not approved: the Plan refuses.
        (self.shorts / "s1").mkdir(parents=True)
        (self.shorts / "s1" / "script.json").write_text(json.dumps({"hero_object": "x", "lines": []}))
        (self.shorts / "s1" / "claims.json").write_text("{}")
        self.assertIn("Approval Stop 1", self.plan("move", "a", ok=False))
        self.assertEqual(self.entries()["a"]["status"], "chosen")

    def test_stops_two_and_three_need_their_approval_files(self):
        self.short("s1")
        self.add("a", short="s1")
        for _ in range(3):
            self.plan("move", "a")  # idea -> shortlisted -> chosen -> scripted (a test Short needs no approval)
        self.assertEqual(self.entries()["a"]["status"], "scripted")
        self.assertIn("Approval Stop 2", self.plan("move", "a", ok=False))
        (self.shorts / "s1" / "animatic_approval.json").write_text("{}")
        self.plan("move", "a")
        self.assertIn("Approval Stop 3", self.plan("move", "a", ok=False))
        (self.shorts / "s1" / "final_approval.json").write_text("{}")
        self.plan("move", "a"), self.plan("move", "a")
        self.assertEqual(self.entries()["a"]["status"], "uploaded")

    def test_measured_needs_metrics(self):
        self.short("s1", **{"animatic_approval.json": 1, "final_approval.json": 1})
        self.add("a", short="s1")
        for _ in range(6):
            self.plan("move", "a")
        self.assertEqual(self.entries()["a"]["status"], "uploaded")
        self.assertIn("no metrics", self.plan("move", "a", ok=False))
        self.plan("metrics", "a", "--watch-through", "0.62", "--views-7d", "1200")
        self.plan("move", "a")
        entry = self.entries()["a"]
        self.assertEqual((entry["status"], entry["metrics"]), ("measured", {"watch_through": 0.62, "views_7d": 1200}))

    def test_rejected_entry_keeps_its_reason_and_cannot_move_on(self):
        self.add("a")
        self.plan("reject", "a", "--reason", "too dark for the Look")
        self.assertEqual(self.entries()["a"]["reason"], "too dark for the Look")
        self.assertIn("too dark for the Look", self.plan("list"))
        self.plan("move", "a", ok=False)
        self.plan("reject", "a", "--reason", " ", ok=False)

    def test_a_chosen_entry_gets_a_short_folder_and_the_writers_request(self):
        self.short("story_01")
        self.add("a")
        self.assertIn("only a chosen entry", self.plan("start", "a", ok=False))
        self.plan("move", "a"), self.plan("move", "a")
        self.plan("start", "a")
        entry = self.entries()["a"]
        self.assertEqual(entry["short"], "story_02")
        request = (self.shorts / "story_02" / "writer_request.md").read_text()
        self.assertIn("Ball", request)
        self.assertIn("script.json", request)
        self.assertFalse((self.shorts / "story_02" / "script.json").exists())
        self.assertIn("already has the Short", self.plan("start", "a", ok=False))

    def test_no_script_means_the_entry_cannot_become_scripted(self):
        self.add("a")
        self.plan("move", "a"), self.plan("move", "a")
        self.plan("start", "a")
        said = self.plan("move", "a", ok=False)
        self.assertIn("no script yet", said)
        self.assertNotIn("Traceback", said)

    def test_bad_metrics_and_duplicate_ids_are_refused(self):
        self.add("a")
        self.plan("metrics", "a", "--watch-through", "62", "--views-7d", "10", ok=False)
        self.plan("add", "--title", "T", "--niche", "n", "--id", "a", ok=False)
        self.assertEqual(len(self.entries()), 1)


if __name__ == "__main__":
    unittest.main()
