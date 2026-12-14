"""What happens next for a Story: the role or command, and its files. studio.short --status prints it.

It is read from the Short's files as they are now, so it is right even before studio.judge or
studio.check has been run again. It changes nothing but the drawn textures, which are a cache.
"""

import json
import re
from pathlib import Path

from studio import check, judge, script
from studio.short import Failed, Run, animatic_made, animatic_stop, animatic_version, read_json

PY = ".venv/bin/python -m"


def next_step(short: Path, out: Path) -> str:
    """out is where the full-size version is made; the animatic goes to its preview folder."""
    if script.approval_stop(short):
        return "Approval Stop 1 is not passed. " + _script_step(short, out)
    stopped = check.stop_message(short)
    if stopped:
        return stopped
    if _approved_as_it_is(short):
        return "nothing: the human approved the final Short. A change they ask for goes in revision_request.md"
    past_animatic = not animatic_stop(short, out)
    before = "" if past_animatic else "Approval Stop 2 is not passed. "
    step = _voice_step(short, out) or _director(short, out) or _builder(short) or _judging(short, out)
    if step:
        return before + step
    if past_animatic:
        step = Run(short, out, 1.0).next_step()
        if step == "run" or step.startswith("run ("):
            return f"run {PY} studio.short {short}{step[3:]}"
        return step
    if _animatic_current(short, out):
        return (f"Approval Stop 2: show the human {out / 'preview' / (short.name + '.mp4')} and wait. Then: "
                f'{PY} studio.short {short} --approve-animatic "<their words>"')
    return f"{before}run {PY} studio.short {short} --scale 0.35, to make the animatic"


def _approved_as_it_is(short: Path) -> bool:
    """Whether the final Short is approved, and nothing has been asked for or changed since."""
    final, animatic = short / "final_approval.json", short / "animatic_approval.json"
    return (final.is_file() and animatic.is_file() and (short / "shots.json").is_file()
            and read_json(animatic).get("version") == animatic_version(short)
            and not judge.newer(short / "revision_request.md", final))


def _animatic_current(short: Path, out: Path) -> bool:
    """Whether the animatic shows the Short as it is now: its script, Shot list, assets and Studio code."""
    if not animatic_made(short, out):
        return False
    state = read_json(out / "preview" / "made" / "state.json")
    return state.get("inputs") == Run(short, out / "preview", state.get("scale", 0.35)).inputs()


def _script_step(short: Path, out: Path) -> str:
    """The way to Approval Stop 1."""
    checking = f"run {PY} studio.script {short}"
    if not (short / "script.json").is_file() or not ((short / "claims.json").is_file() or script.is_test(short)):
        proposals = short / "proposals.md"
        chosen = proposals.is_file() and "Chosen by the human" in proposals.read_text(encoding="utf-8")
        if chosen or (short / "writer_request.md").is_file():
            source = "proposals.md" if chosen else "writer_request.md"
            return (f"{short} has no script yet. Next: writer on {short} (script): reads {source}; "
                    f"writes script.json and claims.json")
        if proposals.is_file():
            return f"{short} has no script yet. Next: the human picks a Story from {proposals}"
        return f"{short} has no script yet. Next: writer on {short} (three proposals): writes proposals.md"

    if judge.newer(short / "revision_request.md", short / "script.json"):
        return f"writer on {short} (Revision): reads revision_request.md; writes script.json and claims.json"
    record_path = short / "script_check.json"
    record = read_json(record_path) if record_path.is_file() else {}
    if record.get("version") != script.fingerprint(short):
        return checking
    if len(record.get("failed", [])) >= script.TRIES:
        return (f"STOP: the script has failed {len(record['failed'])} times. Show the human what failed "
                f'and wait. Resume with: {PY} studio.script {short} --human "<their words>"')
    if record["verdict"] == "FAIL":
        return f"writer on {short} (retry): reads script_check.json; writes script.json and claims.json"
    if record["verdict"] == "PENDING":
        review = Path(record["review"])
        if judge.newer(review / "verdict.json", record_path):
            return checking
        return f"critic on {short}: judge {review / 'request.md'}"
    return (f"Show the human the script and claim list, and wait. Then: "
            f'{PY} studio.script {short} --approve "<their words>"')


def _failed_run(short: Path) -> tuple:
    """(the state, the stages that failed in the last run), if nothing it was made from has changed since."""
    path = short / "state.json"
    if not path.is_file() or judge.newer(short / "sound.json", path):
        return {}, {}
    state = read_json(path)
    failed = {name: "; ".join(stage["problems"]) for name, stage in state["stages"].items()
              if stage["verdict"] == "FAIL"}
    if not failed or state["inputs"] != Run(short, Path(state["out"]), state.get("scale", 1.0)).inputs():
        return {}, {}
    return state, failed


def _voice_step(short: Path, out: Path) -> str:
    """The Voiceover and its word times, which the Shot list is timed to."""
    rewrite = f"writer on {short} (retry): reads state.json; writes script.json and claims.json. It failed: "
    state, failed = _failed_run(short)
    # Only a measured pace is the script's fault. A crash is not, and is run again.
    if "voiceover" in failed and "words_per_second" in state["stages"]["voiceover"]:
        return rewrite + failed["voiceover"]
    run = Run(short, out, 1.0)
    try:
        current = all(run.current(f"lines/{line['id']}.wav",
                                  run.line_key(line, run.voice_of(line["speaker"])))
                      for line in run.script["lines"])
    except Failed as failure:
        return rewrite + "; ".join(failure.problems)
    words = out / "words.json"
    if current and words.is_file() and (out / "voiceover.wav").is_file() \
            and list(dict.fromkeys(w["line"] for w in read_json(words))) == [l["id"] for l in run.script["lines"]]:
        return ""
    return f"Shot list: first make the Voiceover, run {PY} studio.short {short} --voice"


def _spoken(texts) -> str:
    return "".join(re.findall(r"\w+", " ".join(texts).lower()))


def _director(short: Path, out: Path) -> str:
    plan = short / "shot_plan.json"
    role = f"director on {short}"
    writes = f"reads script.json, {out / 'words.json'} and assets/index.json; writes shot_plan.json and new_assets.md"
    if not plan.is_file() or _spoken(shot.get("words", "") for shot in read_json(plan)["shots"]) \
            != _spoken(line["text"] for line in read_json(short / "script.json")["lines"]):
        return f"Shot list: {role} (new plan): {writes}"
    if judge.newer(short / "revision_request.md", plan):
        return (f"{role} (Revision): reads revision_request.md and shot_plan.json; writes shot_plan.json. "
                f"If the request changes the words, the writer first")
    return ""


def _builder(short: Path) -> str:
    plan, shots = short / "shot_plan.json", short / "shots.json"
    role = f"builder on {short}"
    planned = [shot["id"] for shot in read_json(plan)["shots"]]
    built = [shot["id"] for shot in read_json(shots)["shots"]] if shots.is_file() else []
    if not shots.is_file() or set(planned) - set(built):
        return f"{role} (build): reads shot_plan.json and new_assets.md; writes shots.json, assets and stills"
    if judge.newer(short / "revision_request.md", shots):
        return f"{role} (Revision): reads revision_request.md and shots.json; writes shots.json, assets and stills"
    if judge.newer(plan, shots):
        return f"{role} (Revision): reads shot_plan.json, which is newer than shots.json; writes shots.json"
    if set(built) - set(planned):
        return f"{role} (Revision): shots.json has Shots the plan does not: {', '.join(sorted(set(built) - set(planned)))}"
    state, failed = _failed_run(short)
    failed.pop("voiceover", None)
    if failed:
        scale = "" if state.get("scale", 1.0) == 1.0 else f" --scale {state['scale']}"
        return (f"{role}: fix {' | '.join(f'{name}: {found}' for name, found in failed.items())}. "
                f"If nothing needs fixing, run {PY} studio.short {short}{scale} again")
    return ""


def _judging(short: Path, out: Path) -> str:
    """Each Shot's two stills, judged by the Critic."""
    plan = {entry["id"]: entry for entry in read_json(short / "shot_plan.json")["shots"]}
    try:
        waits = judge.progress(short, out, plan)
    except Failed as failure:
        return f"builder on {short}: fix {failure}"
    if waits["stop"]:
        look = [str(path) for shot_id in waits["stop"] for path in sorted((out / "stills").glob(f"{shot_id}_*.png"))]
        return (f"STOP: {', '.join(waits['stop'])} out of retries. Show the human and wait. Look at: "
                f'{", ".join(look)}. Resume with: {PY} studio.judge {short} --human "<their words>"')
    if waits["render"]:
        return f"run {PY} studio.judge {short} --stills, to render the stills of {', '.join(waits['render'])}"
    if waits["judge"]:
        return f"run {PY} studio.judge {short}"
    if waits["critic"]:
        return f"critic on {short}: judge {', '.join(map(str, waits['critic']))}"
    for role, reads in (("director", "judge.json and shot_plan.json; writes shot_plan.json"),
                        ("builder", "judge.json and shots.json; writes shots.json, assets and stills")):
        theirs = [shot_id for shot_id, roles in waits["failed"].items() if role in roles]
        if theirs:
            return f"{role} on {short} (retry of {', '.join(theirs)}): reads {reads}"
    return ""
