"""Judging Shots by script, one rule at a time, through the command's main().

Stills are flat colours, stamped as studio.still stamps them, so nothing is rendered or spoken.
"""

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np
import soundfile
from PIL import Image

from studio import judge, still

CHECKS = ["shows_the_words", "framing", "contact", "motion", "no_cropping", "look", "props_readable",
          "human_review"]
SHOTS = ("s1", "s2")


class Judging(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.short, self.out = Path(temp.name) / "beat", Path(temp.name) / "out"
        (self.out / "stills").mkdir(parents=True)
        self.short.mkdir()
        self.reference_stub = mock.patch.object(judge.check, "reference_frames", self.stub_reference)
        self.reference_stub.start()
        self.addCleanup(mock.patch.stopall)
        drawn = Path(temp.name) / "textures"  # these Shots show no asset, so none need drawing
        drawn.mkdir()
        mock.patch.object(still.Run, "textures", lambda run: drawn).start()
        self.write("script.json", {"test": True, "hero_object": "the cart",
                                   "lines": [{"id": "n1", "speaker": "narrator", "text": "one two"}]})
        words = [{"word": w, "start": i, "end": i + 0.5, "line": "n1", "speaker": "narrator"}
                 for i, w in enumerate(("one", "two"))]
        (self.out / "words.json").write_text(json.dumps(words), encoding="utf-8")
        soundfile.write(self.out / "voiceover.wav", np.zeros(48000 * 2), 48000)
        self.write("shots.json", {"shots": [{"id": shot, "from": ["n1", i], "assets": [], "place": [],
                                             "focal_mm": 35} for i, shot in enumerate(SHOTS)]})
        self.write("shot_plan.json", {"shots": [
            {"id": shot, "words": f"words of {shot}", "on_screen": f"a cart in {shot}", "action": "it rolls",
             "framing": "wide", "camera": "push in", "speaker_face_visible": None} for shot in SHOTS]})
        for shot in SHOTS:
            self.render(shot, "red")

    @staticmethod
    def stub_reference(review):
        (review / "reference_01.jpg").write_bytes(b"")
        return ["reference_01.jpg"]

    def write(self, name, data):
        (self.short / name).write_text(json.dumps(data), encoding="utf-8")

    def read(self, name):
        return json.loads((self.short / name).read_text(encoding="utf-8"))

    def change(self, shot, focal):
        shots = self.read("shots.json")
        next(s for s in shots["shots"] if s["id"] == shot)["focal_mm"] = focal
        self.write("shots.json", shots)

    def render(self, shot, colour):
        """What studio.still leaves for this Shot: both stills and their stamps."""
        run, planned = still.planned_shots(self.short, self.out, judge.SCALE)
        for at in judge.STILL_AT:
            target = self.out / "stills" / still.still_name(shot, at, planned[shot][2])
            Image.new("RGB", (20, 40), colour).save(target)
            still.stamp_still(target, run, *planned[shot])

    def judge(self, *extra):
        said = io.StringIO()
        with contextlib.redirect_stdout(said):
            code = judge.main([str(self.short), "--out", str(self.out), *extra])
        return code, said.getvalue()

    def waiting(self):
        return [p.parent for p in sorted((self.out / "stills_review").glob("*/request.md"))
                if not (p.parent / "verdict.json").is_file()]

    def answer(self, **overrides):
        """The Critic answers the one waiting request: all PASS but what is overridden."""
        [folder] = self.waiting()
        request = (folder / "request.md").read_text(encoding="utf-8")
        verdict = {shot: {"checks": {name: {"verdict": "PASS", "evidence": "seen"} for name in CHECKS}}
                   for shot in SHOTS if f"## {shot} " in request}
        for shot, checks in overrides.items():
            if checks is None:
                del verdict[shot]
            else:
                verdict[shot]["checks"].update(checks)
        (folder / "verdict.json").write_text(json.dumps(verdict), encoding="utf-8")
        return folder

    FAIL = {"contact": {"verdict": "FAIL", "evidence": "the hand floats (Builder)"}}

    def statuses(self):
        return {shot: entry["status"] for shot, entry in self.read("judge.json")["shots"].items()}

    def test_the_request_comes_from_the_plan_and_the_tracked_checklist(self):
        self.reference_stub.stop()  # the one test that cuts real Reference Video frames
        code, said = self.judge()
        self.assertEqual(code, 1, said)
        [folder] = self.waiting()
        request = (folder / "request.md").read_text(encoding="utf-8")
        for text in ("words of s1", "a cart in s2", "it rolls", "push in", *CHECKS):
            self.assertIn(text, request)
        for name in ("s1_a.png", "s1_b.png", "s2_a.png", "s2_b.png", "reference_01.jpg"):
            self.assertTrue((folder / name).is_file(), name)

    def test_no_verdict_file_is_a_fail_and_not_a_try(self):
        self.judge()
        code, said = self.judge()
        self.assertEqual(code, 1, said)
        self.assertEqual(self.statuses(), {"s1": "FAIL", "s2": "FAIL"})
        self.assertEqual(self.read("judge.json")["shots"]["s1"]["tries"], [])
        self.assertEqual(len(self.waiting()), 1)

    def test_all_checks_passed_passes_and_is_kept_without_asking_again(self):
        self.judge()
        self.answer()
        for _ in range(2):
            code, said = self.judge()
            self.assertEqual(code, 0, said)
        self.assertIn("2 of 2 Shots pass", said)
        self.assertEqual(self.waiting(), [])

    def test_a_missing_check_evidence_or_shot_is_a_fail_and_is_asked_again(self):
        self.judge()
        self.answer(s1={"motion": {"verdict": "PASS", "evidence": " "}}, s2=None)
        code, said = self.judge()
        self.assertEqual(code, 1, said)
        self.assertEqual(self.statuses(), {"s1": "FAIL", "s2": "FAIL"})
        self.assertIn("motion", said)
        self.assertEqual(self.read("judge.json")["shots"]["s1"]["tries"], [])
        self.answer()
        self.assertEqual(self.judge()[0], 0)

    def test_evidence_that_is_not_words_is_no_evidence(self):
        self.judge()
        self.answer(s1={name: {"verdict": "PASS", "evidence": None} for name in CHECKS})
        self.assertEqual(self.judge()[0], 1)
        self.assertEqual(self.statuses(), {"s1": "FAIL", "s2": "PASS"})

    def test_a_malformed_check_does_not_discard_a_fail(self):
        self.judge()
        self.answer(s1={**self.FAIL, "look": "PASS"})
        self.judge()
        self.assertEqual(len(self.read("judge.json")["shots"]["s1"]["tries"]), 1)
        self.assertEqual(self.waiting(), [])

    def test_a_critic_that_keeps_answering_badly_is_stopped(self):
        self.judge()
        for _ in range(3):
            self.answer(s1={"look": None})
            self.judge()
        self.assertEqual(self.statuses()["s1"], "STOP")
        self.assertEqual(self.waiting(), [])
        self.judge("--human", "ask again")
        self.assertEqual(len(self.waiting()), 1)

    def test_a_shot_keeps_its_count_while_out_of_the_plan(self):
        self.judge()
        self.answer(s1=self.FAIL)
        self.judge()
        plan = self.read("shot_plan.json")
        self.write("shot_plan.json", {"shots": plan["shots"][1:]})
        code, said = self.judge()
        self.assertEqual(code, 1, said)  # s1 is still in shots.json
        self.assertIn("not in the Shot plan", said)
        self.assertEqual(len(self.read("judge.json")["shots"]["s1"]["tries"]), 1)

    def test_the_neighbouring_shots_are_given_to_compare(self):
        self.judge()
        [folder] = self.waiting()
        self.assertTrue((folder / "s1_after.png").is_file())
        self.assertTrue((folder / "s2_before.png").is_file())

    def test_a_check_written_wrong_stops_the_run(self):
        other = self.short.parent / "checks.md"
        for text in ("- shows the words: x\n", "- look: x\n  and y\n"):
            other.write_text(text, encoding="utf-8")
            with mock.patch.object(judge, "CHECKLIST", other), self.assertRaises(SystemExit):
                self.judge()

    def test_a_fail_cannot_be_rewritten_into_a_pass(self):
        self.judge()
        folder = self.answer(s1=self.FAIL)
        self.judge()
        verdict = json.loads((folder / "verdict.json").read_text(encoding="utf-8"))
        verdict["s1"]["checks"]["contact"] = {"verdict": "PASS", "evidence": "fine"}
        (folder / "verdict.json").write_text(json.dumps(verdict), encoding="utf-8")
        code, said = self.judge()
        self.assertEqual(code, 1, said)
        self.assertIn("the hand floats", said)
        self.assertEqual(self.statuses(), {"s1": "FAIL", "s2": "PASS"})
        self.assertEqual(self.waiting(), [])

    def test_an_unchanged_shot_keeps_its_pass_and_only_the_changed_one_is_judged(self):
        self.judge()
        self.answer(s1=self.FAIL)
        self.judge()
        self.change("s1", 50)
        self.render("s1", "blue")
        self.judge()
        [folder] = self.waiting()
        request = (folder / "request.md").read_text(encoding="utf-8")
        self.assertIn("## s1 ", request)
        self.assertNotIn("## s2 ", request)
        self.assertEqual(self.statuses()["s2"], "PASS")

    def test_a_shot_that_renders_the_same_after_an_edit_keeps_its_pass(self):
        self.judge()
        self.answer()
        self.judge()
        self.change("s2", 50)
        self.render("s2", "red")
        code, said = self.judge()
        self.assertEqual(code, 0, said)

    def test_a_missing_or_stale_still_is_a_fail(self):
        self.judge()
        self.answer()
        self.judge()
        self.change("s1", 50)  # edited, not rendered again
        next((self.out / "stills").glob("s2_*.png")).unlink()
        code, said = self.judge()
        self.assertEqual(code, 1, said)
        self.assertEqual(self.statuses(), {"s1": "FAIL", "s2": "FAIL"})
        self.assertIn("studio.still", said)
        self.assertEqual(self.waiting(), [])

    def test_an_unanswered_request_about_old_stills_is_withdrawn(self):
        self.judge()
        self.change("s1", 50)
        self.render("s1", "blue")
        self.judge()
        [folder] = self.waiting()
        with Image.open(folder / "s1_a.png") as picture:
            self.assertEqual(picture.getpixel((0, 0)), (0, 0, 255))

    def test_a_shot_stops_after_two_retries_until_the_human_speaks(self):
        for number, colour in enumerate(("red", "blue", "green")):
            self.change("s1", 40 + number)
            self.render("s1", colour)
            self.judge()
            self.answer(s1=self.FAIL)
            code, said = self.judge()
        self.assertEqual(code, 1, said)
        self.assertEqual(self.statuses(), {"s1": "STOP", "s2": "PASS"})
        self.assertIn("STOP", said)
        self.assertIn("s1_", said)  # a still to look at
        self.change("s1", 60)
        self.render("s1", "white")
        self.judge()
        self.assertEqual(self.waiting(), [])

        self.judge("--human", "try once more")
        self.assertEqual(len(self.waiting()), 1)
        self.assertEqual(self.read("judge.json")["human"], ["try once more"])

    def test_a_revision_is_not_counted_as_a_retry_of_the_other_failed_shots(self):
        self.judge()
        self.answer(s1={"contact": {"verdict": "FAIL", "evidence": "the hand floats (Director)"}}, s2=self.FAIL)
        self.judge()
        for written in ("shots.json", "shot_plan.json"):  # the Builder's Revision, then the Director's
            self.write("revision_request.md", "change some other Shot")
            self.write(written, self.read(written))
            self.judge()
            tries = {shot: len(entry["tries"]) for shot, entry in self.read("judge.json")["shots"].items()}
            self.assertEqual(tries, {"s1": 1, "s2": 1}, written)

    def test_a_pass_clears_the_tries(self):
        self.judge()
        self.answer(s1=self.FAIL)
        self.judge()
        self.render("s1", "blue")
        self.judge()
        self.answer()
        self.judge()
        self.assertEqual(self.read("judge.json")["shots"]["s1"]["tries"], [])

    def test_a_changed_checklist_judges_again(self):
        self.judge()
        self.answer()
        self.judge()
        other = self.short.parent / "checks.md"
        other.write_text("- shows_the_words: x\n- new_rule: y\n", encoding="utf-8")
        with mock.patch.object(judge, "CHECKLIST", other):
            code, said = self.judge()
        self.assertEqual(code, 1, said)
        self.assertIn("new_rule", (self.waiting()[0] / "request.md").read_text(encoding="utf-8"))

    def test_the_tracked_checklist_holds_the_eight_checks(self):
        self.assertEqual(list(judge.checklist()), CHECKS)


if __name__ == "__main__":
    unittest.main()
