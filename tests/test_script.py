"""From a written script to Approval Stop 1, checked through the Studio commands."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHECKS = ["mystery_clear", "easy_to_follow", "no_filler", "story_shape", "one_protagonist",
          "claims_complete", "dramatized_marked"]


def script_of(words: int) -> dict:
    return {"hero_object": "the ball", "cast": {"mayor": "am_onyx"},
            "lines": [{"id": "n1", "speaker": "narrator", "text": " ".join(["word"] * (words - 3))},
                      {"id": "d1", "speaker": "mayor", "text": "Pull it apart.", "dramatized": True}]}


CLAIMS = {"claims": [{"id": "c1", "claim": "He pumped the air out of a copper ball.", "lines": ["n1"],
                      "sources": ["https://example.org/history"]}]}


class Script(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.short = Path(self.temp.name) / "story"
        self.out = Path(self.temp.name) / "out"
        self.short.mkdir()
        self.write(script_of(228), CLAIMS)

    def write(self, script, claims=None):
        (self.short / "script.json").write_text(json.dumps(script), encoding="utf-8")
        if claims is not None:
            (self.short / "claims.json").write_text(json.dumps(claims), encoding="utf-8")

    def command(self, module="studio.script", *extra):
        return subprocess.run([sys.executable, "-m", module, str(self.short), "--out", str(self.out), *extra],
                              cwd=ROOT, capture_output=True, text=True)

    def record(self):
        return json.loads((self.short / "script_check.json").read_text(encoding="utf-8"))

    def judge(self, **failing):
        """Write the Critic's verdict, with any named check or claim failing, and check again."""
        def entry(name):
            return {"verdict": "FAIL" if name in failing else "PASS",
                    "evidence": failing.get(name, "read the source")}
        verdict = {"script": self.record()["version"], "checks": {name: entry(name) for name in CHECKS},
                   "claims": {"c1": entry("c1")}}
        (Path(self.record()["review"]) / "verdict.json").write_text(json.dumps(verdict), encoding="utf-8")
        return self.command()

    def short_command(self, *extra):
        return self.command("studio.short", *extra)

    def test_length_and_sources_are_checked_by_script(self):
        for words, claims, expected in (
                (150, CLAIMS, "FAIL length"), (300, CLAIMS, "FAIL length"),
                (228, {"claims": []}, "FAIL claims"),
                (228, {"claims": [{**CLAIMS["claims"][0], "sources": ["https://www.google.com/search?q=x"]}]},
                 "FAIL claims")):
            self.write(script_of(words), claims)
            result = self.command("studio.script")
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn(expected, result.stdout)

    def test_nothing_runs_until_the_human_approves(self):
        first = self.command()
        self.assertEqual(first.returncode, 1, first.stdout + first.stderr)
        self.assertIn("Critic has not judged", first.stdout)
        too_soon = self.command("studio.script", "--approve", "yes")
        self.assertEqual(too_soon.returncode, 1)
        self.assertNotIn("approval", self.record())

        judged = self.judge()
        self.assertEqual(judged.returncode, 0, judged.stdout + judged.stderr)
        self.assertIn("Approval Stop 1", judged.stdout)
        refused = self.short_command()
        self.assertEqual(refused.returncode, 1, refused.stdout + refused.stderr)
        self.assertIn("Approval Stop 1", refused.stdout)
        self.assertFalse(self.out.joinpath("lines").exists())

        approved = self.command("studio.script", "--approve", "looks good")
        self.assertEqual(approved.returncode, 0, approved.stdout + approved.stderr)
        status = self.short_command("--status")
        self.assertEqual(status.returncode, 0, status.stdout + status.stderr)
        self.assertNotIn("Approval Stop 1", status.stdout)
        self.assertIn("Shot list", status.stdout)

        # A changed script is a different script: the approval does not carry over.
        self.write(script_of(229))
        self.assertIn("Approval Stop 1", self.short_command("--status").stdout)

    def test_marking_a_story_as_a_test_does_not_skip_approval(self):
        self.write({**script_of(228), "test": True})
        self.assertIn("Approval Stop 1", self.short_command("--status").stdout)

    def test_a_failed_claim_is_shown_and_after_two_retries_the_run_stops(self):
        for attempt, words in enumerate((228, 229, 230), 1):
            self.write(script_of(words))
            self.command()
            result = self.judge(c1="the source says copper, not this")
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("the source says copper", result.stdout)
            self.assertEqual("STOP" in result.stdout, attempt == 3, result.stdout)
        # The stop holds: a further change is not judged, and nothing can be approved.
        self.write(script_of(231))
        for extra in ((), ("--approve", "yes")):
            held = self.command("studio.script", *extra)
            self.assertEqual(held.returncode, 1, held.stdout)
            self.assertIn("STOP", held.stdout)
        resumed = self.command("studio.script", "--human", "one more go")
        self.assertNotIn("STOP", resumed.stdout)

    def test_the_full_render_waits_for_the_human_to_approve_the_animatic(self):
        self.command()
        self.judge()
        self.command("studio.script", "--approve", "yes")
        (self.short / "shots.json").write_text(json.dumps({"shots": []}), encoding="utf-8")
        status = self.command("studio.short", "--status")
        self.assertIn("Approval Stop 2", status.stdout)
        refused = self.command("studio.short")
        self.assertEqual(refused.returncode, 1, refused.stdout)
        self.assertIn("Approval Stop 2", refused.stdout)
        self.assertFalse(self.out.joinpath("lines").exists())

        # Nothing can be approved until the animatic of this exact Shot list exists.
        too_soon = self.command("studio.short", "--approve-animatic", "fine")
        self.assertEqual(too_soon.returncode, 1, too_soon.stdout)
        made = self.out / "preview" / "made"
        made.mkdir(parents=True)
        for name in ("script.json", "shots.json"):
            (made / name).write_bytes((self.short / name).read_bytes())
        (made / "state.json").write_text("{}", encoding="utf-8")
        approved = self.command("studio.short", "--approve-animatic", "fine")
        self.assertEqual(approved.returncode, 0, approved.stdout + approved.stderr)
        self.assertNotIn("Approval Stop 2", self.command("studio.short", "--status").stdout)

        # A changed Shot list is a different animatic.
        (self.short / "shots.json").write_text(json.dumps({"shots": [], "stage": {"x": 1}}), encoding="utf-8")
        self.assertIn("Approval Stop 2", self.command("studio.short", "--status").stdout)

    def test_the_voiceover_can_be_made_before_there_is_a_shot_list(self):
        (self.short / "claims.json").unlink()
        self.write({"test": True, "cast": {"man": "am_onyx"}, "lines": [
            {"id": "n1", "speaker": "narrator", "text": "The enemy was close, and he was still drilling."},
            {"id": "d1", "speaker": "man", "text": "Just three more holes."}]})
        made = self.short_command("--voice", "--engine", "kokoro")
        self.assertEqual(made.returncode, 0, made.stdout + made.stderr)
        words = json.loads((self.out / "words.json").read_text(encoding="utf-8"))
        self.assertEqual(len(words), 13)
        self.assertTrue((self.out / "voiceover.wav").is_file())
        self.assertIn("director", made.stdout)

    def test_a_script_that_failed_cannot_be_approved(self):
        self.command()
        self.judge(no_filler="line n1 is filler")
        refused = self.command("studio.script", "--approve", "fine")
        self.assertEqual(refused.returncode, 1, refused.stdout)
        self.assertNotIn("approval", self.record())


    def test_a_short_with_no_script_is_refused_not_crashed(self):
        (self.short / "script.json").unlink()
        done = subprocess.run([sys.executable, "-m", "studio.short", str(self.short), "--status"],
                              cwd=ROOT, capture_output=True, text=True)
        self.assertNotIn("Traceback", done.stderr)
        self.assertIn("has no script yet", done.stdout + done.stderr)


if __name__ == "__main__":
    unittest.main()
