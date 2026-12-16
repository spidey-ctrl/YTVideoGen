"""Studio command: have the Critic judge each Shot's two stills, and keep count.

    .venv/bin/python -m studio.judge shorts/<id>
    .venv/bin/python -m studio.judge shorts/<id> --stills   only render the stills that are out of date

It writes request.md from the Shot plan and studio/shot_checks.md for the Shots that need a
verdict; after the Critic has written verdict.json beside it, running again records the result in
the Short's judge.json. A Shot keeps its pass while its stills, its plan and the checklist stay the
same. A Shot gets two retries; after the third failed one it stops until the human says what to do
(--human "..."). A missing still, verdict or check is a FAIL.

Both forms name each passing Shot whose pictures are no longer the ones that passed, so that a build
that changed a Shot it should have left alone is seen.
"""

import argparse
import json
import re
import shutil
from pathlib import Path

from PIL import Image

from studio import check, still
from studio.config import OUT_DIR, REPO_ROOT
from studio.short import Failed, digest, read_json, replace_file

CHECKLIST = REPO_ROOT / "studio" / "shot_checks.md"
STILL_AT, SCALE = (0.25, 0.8), 0.35  # the stills the builder's role file asks for
TRIES = check.TRIES  # the first go and two retries
PER_REQUEST = 8
PLAN_FIELDS = {"on_screen": "On screen", "action": "Action", "framing": "Framing", "camera": "Camera"}


def checklist() -> dict:
    """The checks by name, from the tracked file."""
    text = CHECKLIST.read_text(encoding="utf-8")
    # A check that is written wrong must stop the run, not be left out of it.
    wrong = [line for line in text.splitlines() if re.match(r"\s+\S|[-*]", line) and not re.match(r"- \w+: \S", line)]
    if wrong:
        raise SystemExit(f"FAIL: {CHECKLIST} has a line that is not '- name: what passes': {wrong[0]!r}")
    checks = dict(re.findall(r"(?m)^- (\w+): (.+)$", text))
    if not checks:
        raise SystemExit(f"FAIL: no checks in {CHECKLIST}")
    return checks


def asked(planned: dict) -> str:
    """What the Critic is told one Shot should show."""
    lines = [f'words: "{planned.get("words", "")}"']
    lines += [f"{label} (plan): {planned[field]}" for field, label in PLAN_FIELDS.items() if planned.get(field)]
    text = planned.get("text")
    if text:
        lines.append(f"On-screen text (plan): {json.dumps(text, ensure_ascii=False)}")
    if planned.get("speaker_face_visible"):
        lines.append("A Dialogue Line is spoken here: the speaker's face is seen and its mouth moves.")
    return "\n".join(lines)


def current_stills(short: Path, out: Path, plan: list) -> tuple:
    """({Shot id: its two stills}, {Shot id: why they cannot be judged})."""
    run, built = still.planned_shots(short, out, SCALE)
    found, problems = {}, {}
    for shot_id in (entry["id"] for entry in plan):
        if shot_id not in built:
            problems[shot_id] = "it is not in shots.json"
            continue
        paths = [out / "stills" / still.still_name(shot_id, at, built[shot_id][2]) for at in STILL_AT]
        old = [path for path in paths if not still.is_current(path, run, *built[shot_id])]
        if old:
            problems[shot_id] = (f"no current still {', '.join(path.name for path in old)}; render with "
                                 f"python -m studio.still {short} {shot_id} --at {STILL_AT[0]} --scale {SCALE}, "
                                 f"and --at {STILL_AT[1]}")
        else:
            found[shot_id] = paths
    return found, problems


def shot_key(planned: dict, stills: list, checks: dict) -> str:
    """The same while the Critic would see the same pictures and be asked the same things."""
    return digest(asked(planned), checks, *_pixels(stills))


def read_answers(folder: Path, shots: dict, checks: dict) -> dict:
    """{Shot id: (its verdict, or None if unusable, the checks' results)} from a request's verdict.json.

    A FAIL counts whatever else is wrong with the answer. A PASS needs every check, each with evidence.
    """
    try:
        verdict = json.loads((folder / "verdict.json").read_text(encoding="utf-8"))
    except ValueError:
        verdict = {}
    answers = {}
    for shot_id in shots:
        try:
            given = dict(verdict[shot_id]["checks"])
        except (KeyError, TypeError, ValueError):
            given = {}
        results, unclear = {}, False
        for name in checks:
            answer = given.get(name)
            mark = answer.get("verdict") if isinstance(answer, dict) else answer
            evidence = answer.get("evidence") if isinstance(answer, dict) else None
            evidence = evidence.strip() if isinstance(evidence, str) else ""
            if str(mark).strip().upper() == "FAIL":
                results[name] = {"verdict": "FAIL", "evidence": evidence or "the Critic gave no reason (Builder)"}
            elif mark == "PASS" and evidence:
                results[name] = {"verdict": "PASS", "evidence": evidence}
            else:
                results[name] = {"verdict": "FAIL", "evidence": "no verdict with evidence"}
                unclear = True
        failed = any(str(a.get("verdict") if isinstance(a, dict) else a).strip().upper() == "FAIL"
                     for a in (given.get(name) for name in checks))
        answers[shot_id] = ("FAIL" if failed else None if unclear else "PASS", results)
    return answers


def write_request(review: Path, short: Path, shots: list, plan: dict, stills: dict, checks: dict) -> None:
    review.mkdir(parents=True)
    reference = check.reference_frames(review)
    shutil.rmtree(review / "frames", ignore_errors=True)
    order = list(plan)
    blocks = []
    for shot_id in shots:
        names = [f"{shot_id}_{letter}.png" for letter in "ab"]
        for path, name in zip(stills[shot_id], names):
            shutil.copy(path, review / name)
        at = order.index(shot_id)
        beside = []
        for other, side, of_it in ((at - 1, "before", 1), (at + 1, "after", 0)):
            if 0 <= other < len(order) and order[other] in stills:
                name = f"{shot_id}_{side}.png"
                shutil.copy(stills[order[other]][of_it], review / name)
                beside.append(f"`{name}` (the Shot {side})")
        neighbours = f"\nOnly to compare, not to judge: {', '.join(beside)}.\n" if beside else ""
        blocks.append(f"## {shot_id} — {', '.join(names)}\n\n{asked(plan[shot_id])}\n{neighbours}")
    form = ", ".join(f'"{name}": {{"verdict": "PASS or FAIL", "evidence": "..."}}' for name in checks)
    listed = "\n".join(f"- {name}: {text}" for name, text in checks.items())
    (review / "request.md").write_text(f"""# Judge these Shots of {short.name}

You are the Critic and made none of this. For each Shot below open both stills (`_a` is early in the Shot, `_b` later) and {', '.join(f'`{name}`' for name in reference)}, frames of a Reference Video. Judge only what you see; open nothing else. A mouth moves only in a Shot that says a Dialogue Line is spoken there. On-screen text must be readable in a still taken during its time.

## Checks

{listed}

## Write verdict.json in this folder

{{"<shot id>": {{"checks": {{{form}}}}}, ...every Shot below}}

Each PASS says what you looked at. Each FAIL names the frame, what you saw, and which agent fixes it (Director for the plan's picture, Builder for the drawing). If you cannot see an image, say so and FAIL what depends on it.

{chr(10).join(blocks)}""", encoding="utf-8")


def new_folder(reviews: Path) -> Path:
    number = 1
    while (reviews / f"j{number:02d}").exists():
        number += 1
    return reviews / f"j{number:02d}"


def stopped(entry: dict) -> bool:
    """Out of retries: failed Shots, or answers from the Critic that could not be used."""
    return len(entry["tries"]) >= TRIES or entry["unclear"] >= TRIES


def retry_roles(checks: dict) -> list:
    """Who fixes a failed Shot: the Director, the Builder or both. The Builder, if the Critic named neither."""
    said = " ".join(c["evidence"] for c in checks.values() if c["verdict"] == "FAIL")
    return [role for role in check.roles_named(said) if role != "writer"] or ["builder"]


def retried_in_vain(short: Path, checks: dict) -> bool:
    """Whether the role that fixes this failed Shot has written its file since the last judging.

    Asked of a Shot whose pictures and plan are still the ones that failed: that retry changed nothing,
    and it counts as one all the same. A file written for a Revision asked since then is not a retry:
    the Revision may be about other Shots.
    """
    record, plan = short / "judge.json", short / "shot_plan.json"
    if newer(short / "revision_request.md", record):
        return False
    if "director" in retry_roles(checks):
        return newer(plan, record)
    # A newer plan means the Builder was working from the plan, not retrying this Shot.
    return newer(short / "shots.json", record) and not newer(plan, record)


def newer(path: Path, than: Path) -> bool:
    return path.is_file() and than.is_file() and path.stat().st_mtime_ns > than.stat().st_mtime_ns


def read_record(short: Path) -> dict:
    path = short / "judge.json"
    return read_json(path) if path.is_file() else {"shots": {}, "open": {}, "human": []}


def new_entry() -> dict:
    return {"judged": {}, "tries": [], "unclear": 0}


def changed_passes(out: Path, record: dict, plan: dict, stills: dict) -> list:
    """A line for each Shot that passed and whose pictures now differ from the ones that passed."""
    changed = []
    for shot_id, paths in stills.items():
        passed = record["shots"].get(shot_id, {}).get("passed")
        if not passed:
            continue
        before = [out / "stills_review" / passed["review"] / f"{shot_id}_{letter}.png" for letter in "ab"]
        if all(path.is_file() for path in before) and _pixels(before) == _pixels(paths):
            continue
        cause = "though its plan did not change" if passed["asked"] == digest(asked(plan[shot_id])) \
            else "its plan changed too"
        changed.append(f"CHANGED  {shot_id}: it passed, and its pictures now differ ({cause}). "
                       f"Before: {', '.join(map(str, before))}. Now: {', '.join(map(str, paths))}")
    return changed


def progress(short: Path, out: Path, plan: dict) -> dict:
    """What the Shots of the plan are waiting for, going by their stills as they are now.

    "stop", "render": Shot ids. "judge": whether studio.judge has something to do. "critic": the
    requests not yet answered. "failed": {Shot id: the roles that fix it}.
    """
    stills, _ = current_stills(short, out, list(plan.values()))
    checks, record = checklist(), read_record(short)
    waits = {"stop": [], "render": [], "judge": False, "critic": [], "failed": {}}
    for shot_id in plan:
        entry = record["shots"].get(shot_id, new_entry())
        key = shot_key(plan[shot_id], stills[shot_id], checks) if shot_id in stills else None
        result = entry["judged"].get(key)
        if result and result["verdict"] == "PASS":
            continue
        if stopped(entry):
            waits["stop"].append(shot_id)
        elif key is None:
            waits["render"].append(shot_id)
        elif result and retried_in_vain(short, result["checks"]):
            waits["judge"] = True
        elif result:
            waits["failed"][shot_id] = retry_roles(result["checks"])
        else:
            folders = [out / "stills_review" / name for name, shots in record["open"].items()
                       if shots.get(shot_id) == key]
            unanswered = [folder / "request.md" for folder in folders
                          if (folder / "request.md").is_file() and not (folder / "verdict.json").is_file()]
            if not unanswered:
                waits["judge"] = True
            elif unanswered[0] not in waits["critic"]:
                waits["critic"].append(unanswered[0])
    return waits


def _pixels(paths: list) -> list:
    pictures = []
    for path in paths:
        with Image.open(path) as picture:
            pictures.append(picture.convert("RGB").tobytes())
    return pictures


def render_stills(short: Path, out: Path, plan: dict) -> int:
    """Render each still of the plan's Shots that is missing or out of date. Writes no verdict."""
    run, built = still.planned_shots(short, out, SCALE)
    code = 0
    for shot_id in (shot_id for shot_id in plan if shot_id in built):
        for at in STILL_AT:
            target = out / "stills" / still.still_name(shot_id, at, built[shot_id][2])
            if still.is_current(target, run, *built[shot_id]):
                continue
            try:
                print(still.render(run, out / "stills", shot_id, *built[shot_id], at), flush=True)
            except Failed as failure:
                print(failure)
                code = 1
    stills, _ = current_stills(short, out, list(plan.values()))
    for line in changed_passes(out, read_record(short), plan, stills):
        print(line)
    return code


def main(argv: list = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("short", type=Path, help="the Short's folder")
    parser.add_argument("--out", type=Path, help="where the stills are; default: out/<name>")
    parser.add_argument("--human", help="the human's words, to resume stopped Shots")
    parser.add_argument("--stills", action="store_true", help="only render the stills that are out of date")
    args = parser.parse_args(argv)
    short = args.short.resolve()
    out = (args.out or OUT_DIR / short.name).resolve()
    for needed in (short / "shot_plan.json", short / "shots.json", out / "words.json", out / "voiceover.wav"):
        if not needed.is_file():
            print(f"FAIL: there is no {needed}")
            return 1

    checks = checklist()
    plan = {entry["id"]: entry for entry in read_json(short / "shot_plan.json")["shots"]}
    if args.stills:
        try:
            return render_stills(short, out, plan)
        except Failed as failure:
            print(failure)
            return 1
    record = read_record(short)
    entries = {shot_id: record["shots"].get(shot_id, new_entry()) for shot_id in plan}
    if args.human:
        for entry in entries.values():
            if stopped(entry):
                entry["tries"], entry["unclear"] = [], 0
        record["human"].append(args.human)

    try:
        stills, problems = current_stills(short, out, list(plan.values()))
    except Failed as failure:
        print(failure)
        return 1
    keys = {shot_id: shot_key(plan[shot_id], paths, checks) for shot_id, paths in stills.items()}
    # Before anything is taken from the Critic: only a verdict already on record can have been retried.
    for shot_id, entry in entries.items():
        result = entry["judged"].get(keys.get(shot_id))
        if result and result["verdict"] == "FAIL" and not stopped(entry) and retried_in_vain(short, result["checks"]):
            entry["tries"] = entry["tries"] + [keys[shot_id]]
    for line in changed_passes(out, record, plan, stills):
        print(line)

    # Take what the Critic has answered; withdraw what it has not and is no longer the picture.
    reviews = out / "stills_review"
    unanswered, unusable = {}, {}
    for name, shots in record["open"].items():
        folder = reviews / name
        if (folder / "verdict.json").is_file():
            for shot_id, (verdict, results) in read_answers(folder, shots, checks).items():
                entry = entries.get(shot_id)
                key = shots[shot_id]
                if entry is None or key in entry["judged"]:
                    continue
                if verdict is None:
                    unusable[shot_id] = results
                    entry["unclear"] += 1
                    continue
                entry["unclear"] = 0
                entry["judged"][key] = {"verdict": verdict, "checks": results, "review": name}
                entry["tries"] = [] if verdict == "PASS" else entry["tries"] + [key]
        elif all(keys.get(shot_id) == key for shot_id, key in shots.items()) and (folder / "request.md").is_file():
            unanswered[name] = shots
        else:
            (folder / "request.md").unlink(missing_ok=True)

    waiting = {shot_id for shots in unanswered.values() for shot_id in shots}
    wanted = [shot_id for shot_id in plan
              if shot_id in keys and shot_id not in waiting and keys[shot_id] not in entries[shot_id]["judged"]
              and not stopped(entries[shot_id])]
    for start in range(0, len(wanted), PER_REQUEST):
        batch = wanted[start:start + PER_REQUEST]
        folder = new_folder(reviews)
        write_request(folder, short, batch, plan, stills, checks)
        unanswered[folder.name] = {shot_id: keys[shot_id] for shot_id in batch}

    passed = 0
    for shot_id, entry in entries.items():
        result = entry["judged"].get(keys.get(shot_id))
        entry.pop("checks", None)
        if result and result["verdict"] == "PASS":
            entry["status"], why = "PASS", {}
            entry["passed"] = {"review": result["review"], "asked": digest(asked(plan[shot_id]))}
            passed += 1
        else:
            if result:  # the changed pictures have been judged: the old pass is no longer the measure
                entry.pop("passed", None)
            entry["status"] = "STOP" if stopped(entry) else "FAIL"
            shown = result["checks"] if result else unusable.get(shot_id, {})
            if not shown and entry["tries"] and entry["status"] == "STOP":
                shown = entry["judged"][entry["tries"][-1]]["checks"]
            why = {name: c["evidence"] for name, c in shown.items() if c["verdict"] == "FAIL"}
            why = why or {"not_judged": problems.get(shot_id, "the Critic has not judged these stills")}
            entry["checks"] = why
        for name, evidence in why.items():
            print(f"{entry['status']}  {shot_id} {name}: {evidence}")
        if entry["status"] == "STOP":
            look = stills.get(shot_id) or sorted((out / "stills").glob(f"{shot_id}_*.png"))
            failures = (f"has failed {len(entry['tries'])} times" if len(entry["tries"]) >= TRIES
                        else f"got {entry['unclear']} unusable answers from the Critic")
            print(f"STOP: {shot_id} {failures}. Show the human and wait. "
                  f"Look at: {', '.join(map(str, look))}. Resume with: python -m studio.judge {short} "
                  f'--human "<their words>"')

    unplanned = [shot["id"] for shot in read_json(short / "shots.json")["shots"] if shot["id"] not in plan]
    for shot_id in unplanned:
        print(f"FAIL  {shot_id}: it is in shots.json but not in the Shot plan, so it cannot be judged")

    # A Shot taken out of the plan keeps its count, should it come back.
    record = {"shots": {**record["shots"], **entries}, "open": unanswered, "human": record["human"]}
    replace_file(short / "judge.json", json.dumps(record, indent=1).encode())
    for name in unanswered:
        print(f"Critic: judge {reviews / name / 'request.md'}")
    print(f"{passed} of {len(plan)} Shots pass")
    return 0 if passed == len(plan) and not unplanned else 1


if __name__ == "__main__":
    raise SystemExit(main())
