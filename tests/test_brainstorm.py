"""From a Theme to Ideas in the Channel Plan, checked through the Studio commands and the files they leave."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CRITERIA = ["hook", "drawable", "mechanism_shown", "sourced", "novel", "fits_the_look", "proven_elsewhere"]


def idea(name, score=4, **extra):
    scores = {c: {"score": score, "reason": "a clear reason for this score"} for c in CRITERIA}
    scores["proven_elsewhere"]["reason"] = "@semigeniuss made a similar Short that did well"
    return {"id": name, "title": f"Title {name}", "niche": "science", "protagonist": "A person",
            "hero_object": f"object {name}", "mechanism": "pressure", "hook": "a strange act",
            "sources": ["https://example.org/a", "https://example.org/b"], "scores": scores, **extra}


class Brainstorm(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.dir = Path(self.temp.name)
        self.theme = self.dir / "themes" / "t1"
        self.theme.mkdir(parents=True)
        (self.theme / "theme.md").write_text("# Theme")
        self.plan_file = self.dir / "plan.json"
        self.competitors = self.dir / "competitors.md"
        self.competitors.write_text("- https://www.youtube.com/@semigeniuss\n")
        self.out = self.dir / "out"

    def ideas(self, *items):
        (self.theme / "ideas.json").write_text(json.dumps({"theme": "t1", "ideas": list(items)}))

    def run_command(self, *extra, ok=None):
        done = subprocess.run([sys.executable, "-m", "studio.brainstorm", str(self.theme), "--out", str(self.out),
                               "--plan-file", str(self.plan_file), "--competitors", str(self.competitors), *extra],
                              cwd=ROOT, capture_output=True, text=True)
        if ok is not None:
            self.assertEqual(done.returncode == 0, ok, done.stdout + done.stderr)
        return done.stdout + done.stderr

    def plan(self, *args):
        return subprocess.run([sys.executable, "-m", "studio.plan", "--plan-file", str(self.plan_file), *args],
                              cwd=ROOT, capture_output=True, text=True, check=True).stdout

    def entries(self):
        return {e["id"]: e for e in json.loads(self.plan_file.read_text())["entries"]}

    def critic(self, verdicts):
        review = next((self.out / "review").iterdir())
        version = review.name
        full = json.loads((self.theme / "brainstorm_check.json").read_text())["version"]
        (review / "verdict.json").write_text(json.dumps({"ideas": full, "verdicts": verdicts}))
        self.assertTrue(full.startswith(version))

    def good(self):
        self.ideas(idea("a", 5), idea("b", 4), idea("c", 3), idea("d", 2))

    def test_without_ideas_the_writer_is_given_a_request_with_the_rejected_list(self):
        self.plan("add", "--title", "Old", "--niche", "x", "--id", "old")
        self.plan("reject", "old", "--reason", "too dark for the Look")
        self.assertIn("no ideas.json", self.run_command(ok=False))
        request = (self.out / "writer_request.md").read_text()
        self.assertIn("too dark for the Look", request)
        self.assertIn("hook", request)

    def test_scores_and_sources_are_checked_before_the_critic_is_asked(self):
        bad = idea("b")
        bad["scores"]["hook"] = {"score": 9, "reason": "x"}
        bad["sources"] = ["https://www.google.com/url?q=x", "https://example.org/b"]
        self.ideas(idea("a"), bad, idea("c"))
        said = self.run_command(ok=False)
        self.assertIn("b: score hook 1-5", said)
        self.assertIn("not a durable source", said)
        self.assertFalse((self.out / "review").exists())

    def test_proven_elsewhere_must_name_a_listed_channel(self):
        weak = idea("c")
        weak["scores"]["proven_elsewhere"]["reason"] = "many people like this kind of thing"
        self.ideas(idea("a"), idea("b"), weak)
        self.assertIn("c: proven_elsewhere above 2 must name", self.run_command(ok=False))

    def test_a_rejected_or_existing_idea_is_not_proposed_again(self):
        self.plan("add", "--title", "Title a", "--niche", "x", "--id", "old")
        self.ideas(idea("a"), idea("b"), idea("c"))
        self.assertIn("a: already in the Plan", self.run_command(ok=False))

    def test_the_critic_is_asked_about_the_top_three_and_nothing_enters_the_plan_until_it_passes(self):
        self.good()
        self.assertIn("critic", self.run_command(ok=False))
        request = (next((self.out / "review").iterdir()) / "request.md").read_text()
        self.assertIn("`a`", request), self.assertIn("`c`", request)
        self.assertNotIn("`d`", request)
        self.assertIn("Not imported", self.run_command("--import", ok=False))
        self.assertFalse(self.plan_file.exists())

    def test_a_failed_idea_blocks_the_import_and_a_pass_imports_them_ranked(self):
        self.good()
        self.run_command()
        self.critic({"a": {"verdict": "FAIL", "evidence": "the source does not mention him"},
                     "b": {"verdict": "PASS", "evidence": "quote"}, "c": {"verdict": "PASS", "evidence": "quote"}})
        self.assertIn("the source does not mention him", self.run_command("--import", ok=False))
        self.assertFalse(self.plan_file.exists())
        self.critic({n: {"verdict": "PASS", "evidence": "quote"} for n in "abc"})
        self.assertIn("Added 4 Ideas", self.run_command("--import", ok=True))
        found = self.entries()
        self.assertEqual([found[n]["rank"] for n in "abcd"], [1, 2, 3, 4])
        self.assertEqual((found["a"]["status"], found["a"]["sources_checked"], found["d"]["sources_checked"]),
                         ("idea", True, False))
        self.assertEqual(found["a"]["scores"]["hook"]["score"], 5)
        self.assertIn("Added 0 Ideas", self.run_command("--import", ok=True))  # a second import adds nothing

    def test_three_failures_stop_the_run_until_the_human_speaks(self):
        for count in range(3):
            self.ideas(idea("a"), idea("b"), idea("c", hero_object=""), idea(f"x{count}"))
            self.run_command()
        self.assertIn("STOP", self.run_command(ok=False))
        self.assertNotIn("STOP: these Ideas have failed 3 times. Show the human what failed and wait. Resume",
                         self.run_command("--human", "go on"))

    def test_niches_hold_three_or_four_shorts(self):
        self.plan("niche", "add", "science", "--name", "Science surprises", "--shorts", "3")
        self.assertIn("science", self.plan("niche", "list"))
        bad = subprocess.run([sys.executable, "-m", "studio.plan", "--plan-file", str(self.plan_file),
                              "niche", "add", "x", "--name", "X", "--shorts", "9"], cwd=ROOT, capture_output=True)
        self.assertNotEqual(bad.returncode, 0)


if __name__ == "__main__":
    unittest.main()
