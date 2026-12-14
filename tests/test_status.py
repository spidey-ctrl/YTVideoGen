"""The next step of a Story, named by the Studio: from its script to the animatic.

Nothing is spoken or rendered: the Voiceover files are stamped as a run stamps them and the stills
are flat colours, as in test_judge.
"""

import contextlib
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np
import soundfile
from PIL import Image

from studio import judge, script, short as studio_short, status, still

SCRIPT = {"hero_object": "the cart", "lines": [{"id": "n1", "speaker": "narrator", "text": "One two."}]}
CLAIMS = {"claims": [{"id": "c1", "claim": "x", "lines": ["n1"], "sources": ["https://example.org/x"]}]}
SHOTS = ("s1", "s2")


class Story(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.short, self.out = Path(temp.name) / "beat", Path(temp.name) / "out"
        (self.out / "stills").mkdir(parents=True)
        self.short.mkdir()
        drawn = Path(temp.name) / "textures"  # these Shots show no asset, so none need drawing
        drawn.mkdir()
        mock.patch.object(still.Run, "textures", lambda run: drawn).start()
        mock.patch.object(judge.check, "reference_frames", lambda review: []).start()
        self.addCleanup(mock.patch.stopall)
        self.clock = 1_000_000_000
        self.write("script.json", SCRIPT)
        self.write("claims.json", CLAIMS)

    # What the roles and scripts would leave behind

    def write(self, name, data):
        path = self.short / name
        path.write_text(data if isinstance(data, str) else json.dumps(data), encoding="utf-8")
        if hasattr(self, "clock"):
            self.clock += 10  # so that "newer than" does not depend on how fast the test runs
            os.utime(path, (self.clock, self.clock))

    def read(self, name):
        return json.loads((self.short / name).read_text(encoding="utf-8"))

    def approve_script(self):
        version = script.fingerprint(self.short)
        self.write("script_check.json", {"version": version, "verdict": "PASS", "approval": {"version": version}})

    def voice(self):
        run = studio_short.Run(self.short, self.out, 1.0)
        for line in SCRIPT["lines"]:
            (self.out / "lines").mkdir(exist_ok=True)
            (self.out / f"lines/{line['id']}.wav").write_bytes(b"")
            run.stamp(f"lines/{line['id']}.wav", run.line_key(line, run.voice_of(line["speaker"])))
        words = [{"word": w, "start": i, "end": i + 0.5, "line": "n1", "speaker": "narrator"}
                 for i, w in enumerate(("One", "two."))]
        (self.out / "words.json").write_text(json.dumps(words), encoding="utf-8")
        soundfile.write(self.out / "voiceover.wav", np.zeros(48000 * 2), 48000)

    def plan(self, **changes):
        self.write("shot_plan.json", {"shots": [
            {"id": shot, "words": word, "on_screen": f"a cart in {shot}", **changes.get(shot, {})}
            for shot, word in zip(SHOTS, ("One", "two."))]})

    def build(self, *ids, **focal):
        self.write("shots.json", {"shots": [
            {"id": shot, "from": ["n1", SHOTS.index(shot)], "assets": [], "place": [],
             "focal_mm": focal.get(shot, 35)} for shot in ids or SHOTS]})

    def render(self, colour="red", shots=SHOTS):
        run, planned = still.planned_shots(self.short, self.out, judge.SCALE)
        for shot in shots:
            for at in judge.STILL_AT:
                target = self.out / "stills" / still.still_name(shot, at, planned[shot][2])
                Image.new("RGB", (20, 40), colour).save(target)
                still.stamp_still(target, run, *planned[shot])

    def judge(self):
        said = io.StringIO()
        with contextlib.redirect_stdout(said):
            judge.main([str(self.short), "--out", str(self.out)])
        return said.getvalue()

    def answer(self, **failing):
        """The Critic answers every waiting request; a Shot named gets that evidence against it."""
        for request in (self.out / "stills_review").glob("*/request.md"):
            if (request.parent / "verdict.json").is_file():
                continue
            verdict = {shot: {"checks": {name: {"verdict": "FAIL" if shot in failing else "PASS",
                                                "evidence": failing.get(shot, "seen")}
                                         for name in judge.checklist()}} for shot in SHOTS}
            (request.parent / "verdict.json").write_text(json.dumps(verdict), encoding="utf-8")

    def made_state(self, made):
        """What a finished animatic run records."""
        made.mkdir(parents=True, exist_ok=True)
        for name in ("script.json", "shots.json"):
            (made / name).write_bytes((self.short / name).read_bytes())
        run = studio_short.Run(self.short, self.out / "preview", 0.35)
        (made / "state.json").write_text(json.dumps({"inputs": run.inputs(), "scale": 0.35}), encoding="utf-8")

    def next(self):
        return status.next_step(self.short, self.out)

    def assert_next(self, *parts):
        said = self.next()
        for part in parts:
            self.assertIn(part, said)

    def ready_to_judge(self):
        self.approve_script()
        self.voice()
        self.plan()
        self.build()
        self.render()

    # The path

    def test_before_approval_each_step_is_named(self):
        (self.short / "script.json").unlink()
        (self.short / "claims.json").unlink()
        self.assert_next("Approval Stop 1", "writer", "proposals.md")
        self.write("proposals.md", "three of them")
        self.assert_next("human", "proposals.md")
        self.write("proposals.md", "three of them\nChosen by the human: 2")
        self.assert_next("writer", "script.json")
        self.write("script.json", SCRIPT)
        self.write("claims.json", CLAIMS)
        self.assert_next("Approval Stop 1", "studio.script")
        version = script.fingerprint(self.short)
        review = self.out / "script_review" / "r1"
        review.mkdir(parents=True)
        self.write("script_check.json", {"version": version, "verdict": "PENDING", "review": str(review)})
        self.assert_next("critic", str(review / "request.md"))
        (review / "verdict.json").write_text("{}", encoding="utf-8")
        self.assert_next("run .venv/bin/python -m studio.script")
        self.write("script_check.json", {"version": version, "verdict": "FAIL", "failed": [version]})
        self.assert_next("writer", "script_check.json")
        self.write("script_check.json", {"version": version, "verdict": "FAIL", "failed": [1, 2, 3]})
        self.assert_next("STOP")
        self.write("script_check.json", {"version": version, "verdict": "PASS"})
        self.assert_next("Approval Stop 1", "--approve")

    def test_from_an_approved_script_to_the_animatic_each_step_is_named(self):
        self.approve_script()
        self.assert_next("--voice")
        self.voice()
        self.assert_next("director", "new plan", "shot_plan.json")
        self.plan()
        self.assert_next("builder", "build", "shots.json")
        self.build("s1")
        self.assert_next("builder", "build")
        self.build()
        self.assert_next("studio.judge", "--stills")
        self.render()
        self.assert_next("studio.judge")
        self.judge()
        self.assert_next("critic", str(self.out / "stills_review" / "j01" / "request.md"))
        self.answer()
        self.assert_next("run .venv/bin/python -m studio.judge")
        self.judge()
        self.assert_next("--scale 0.35")
        self.made_state(self.out / "preview" / "made")
        self.assert_next("Approval Stop 2", "--approve-animatic")
        self.write("animatic_approval.json", {"version": studio_short.animatic_version(self.short)})
        self.assert_next("run .venv/bin/python -m studio.short")
        self.assertNotIn("Approval Stop", self.next())

    def test_a_failed_shot_goes_to_the_role_the_critic_named(self):
        self.ready_to_judge()
        self.judge()
        self.answer(s1="the hand floats (Builder)", s2="the plan shows no cart (Director)")
        self.judge()
        self.assert_next("director", "retry", "s2")
        self.plan(s2={"on_screen": "the cart, close"})
        self.assert_next("builder", "shot_plan.json")
        self.build()
        self.assert_next("run .venv/bin/python -m studio.judge")  # every verdict before the next fix
        self.judge()
        self.answer()
        self.judge()
        self.assert_next("builder", "retry", "s1")

    def test_a_shot_out_of_retries_stops_the_path(self):
        self.ready_to_judge()
        for number, colour in enumerate(("red", "blue", "green")):
            self.build(s1=40 + number)
            self.render(colour)
            self.judge()
            self.answer(s1="floats (Builder)")
            self.judge()
        self.assert_next("STOP", "s1", "--human")

    def test_a_revision_request_goes_to_the_director_then_the_builder(self):
        self.ready_to_judge()
        self.write("revision_request.md", "a closer cart")
        self.assert_next("director", "Revision")
        self.plan()
        self.assert_next("builder", "Revision")
        self.build()
        self.assert_next("studio.judge")

    def test_a_changed_script_needs_a_new_plan(self):
        self.ready_to_judge()
        changed = {**SCRIPT, "lines": [{**SCRIPT["lines"][0], "text": "One three."}]}
        self.write("script.json", changed)
        self.approve_script()
        self.assert_next("--voice")
        run = studio_short.Run(self.short, self.out, 1.0)
        line = changed["lines"][0]
        run.stamp("lines/n1.wav", run.line_key(line, run.voice_of("narrator")))
        self.assert_next("director", "new plan")

    def test_a_failed_render_goes_to_the_builder_until_something_changes(self):
        self.ready_to_judge()
        run = studio_short.Run(self.short, self.out / "preview", 0.35)
        run.record_failure("captions", ["'one' covers eyes or mouth"])
        self.assert_next("builder", "covers eyes")
        self.build(s1=50)
        self.assertNotIn("covers eyes", self.next())

    def test_an_approved_final_short_has_nothing_to_do_until_a_change_is_asked(self):
        self.approve_script()
        self.build()
        self.plan()  # newer than shots.json, as a fresh clone can leave them
        self.write("animatic_approval.json", {"version": studio_short.animatic_version(self.short)})
        self.write("final_approval.json", {"words": "yes"})
        self.assert_next("nothing", "approved the final Short")
        self.write("revision_request.md", "a closer cart")
        self.assert_next("--voice")

    def test_a_short_past_the_animatic_with_no_shot_verdicts_is_judged(self):
        self.ready_to_judge()
        self.write("animatic_approval.json", {"version": studio_short.animatic_version(self.short)})
        self.assert_next("run .venv/bin/python -m studio.judge")

    def test_retries_that_change_nothing_are_counted_and_stop(self):
        self.ready_to_judge()
        self.judge()
        self.answer(s1="floats (Builder)")
        self.judge()
        for _ in range(2):
            self.assert_next("builder", "retry", "s1")
            os.utime(self.short / "judge.json", (self.clock, self.clock))
            self.build()  # written again, to the same effect
            self.assert_next("run .venv/bin/python -m studio.judge")
            self.judge()
        self.assert_next("STOP", "s1")

    def test_a_removed_line_needs_the_voiceover_again(self):
        self.approve_script()
        self.voice()
        words = json.loads((self.out / "words.json").read_text(encoding="utf-8"))
        words.append({**words[-1], "line": "n2"})
        (self.out / "words.json").write_text(json.dumps(words), encoding="utf-8")
        self.assert_next("--voice")

    def test_an_animatic_made_before_an_asset_changed_is_made_again(self):
        self.ready_to_judge()
        self.judge()
        self.answer()
        self.judge()
        made = self.out / "preview" / "made"
        self.made_state(made)
        (made / "state.json").write_text(json.dumps({"inputs": "older", "scale": 0.35}), encoding="utf-8")
        self.assert_next("--scale 0.35")

    def test_the_voiceover_it_asks_for_is_made_though_the_animatic_is_not_approved(self):
        self.approve_script()
        self.build()

        def spoken(run):
            self.voice()
            run.seconds = 2.0

        with mock.patch.object(studio_short.Run, "voiceover", spoken), \
                mock.patch("sys.argv", ["short", str(self.short), "--out", str(self.out), "--voice"]), \
                contextlib.redirect_stdout(io.StringIO()) as said:
            code = studio_short.main()
        self.assertEqual(code, 0, said.getvalue())

    def test_a_crash_while_speaking_does_not_send_the_script_back_to_the_writer(self):
        self.approve_script()
        studio_short.Run(self.short, self.out, 1.0).record_failure("voiceover", ["RuntimeError: no model"])
        self.assert_next("--voice")
        self.assertNotIn("writer", self.next())

    def test_a_revision_asked_at_approval_stop_1_goes_to_the_writer(self):
        self.write("revision_request.md", "say it shorter")
        self.assert_next("Approval Stop 1", "writer", "Revision")

    # Passing Shots before and after a build

    def test_a_passing_shot_that_changed_in_a_build_is_named(self):
        self.ready_to_judge()
        self.judge()
        self.answer()
        self.judge()
        self.render("blue", shots=["s2"])
        said = self.judge()
        self.assertIn("CHANGED  s2", said)
        self.assertNotIn("CHANGED  s1", said)

    def test_stills_renders_only_what_is_stale_and_says_what_changed(self):
        self.ready_to_judge()
        self.judge()
        self.answer()
        self.judge()
        before = (self.short / "judge.json").read_bytes()
        self.build(s2=50)
        rendered = []

        def draw(run, stills, shot_id, shot, start, frames, at):
            rendered.append(shot_id)
            target = stills / still.still_name(shot_id, at, frames)
            Image.new("RGB", (20, 40), "blue").save(target)
            still.stamp_still(target, run, shot, start, frames)
            return target

        said = io.StringIO()
        with mock.patch.object(still, "render", draw), contextlib.redirect_stdout(said):
            code = judge.main([str(self.short), "--out", str(self.out), "--stills"])
        self.assertEqual(code, 0, said.getvalue())
        self.assertEqual(rendered, ["s2", "s2"])
        self.assertIn("CHANGED  s2", said.getvalue())
        self.assertEqual((self.short / "judge.json").read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
