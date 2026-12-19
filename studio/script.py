"""Studio command: check a Short's script, take the Critic's verdict, and record the human's approval.

    .venv/bin/python -m studio.script shorts/<id>                      check, and ask the Critic
    .venv/bin/python -m studio.script shorts/<id> --approve "<words>"  Approval Stop 1
    .venv/bin/python -m studio.script shorts/<id> --human "<words>"    resume after a STOP

The Short's folder holds script.json and claims.json. Length, word count and sources are checked
here; the Critic checks every claim against its source and judges the script. Approval belongs to
the exact script and claim list approved: change either and it has to be approved again.
"""

import argparse
import hashlib
import json
from pathlib import Path

from studio.config import CHARACTER_VOICES, OUT_DIR, PACE_MAX, PACE_MIN
from studio.measure import LENGTH_MAX_S, LENGTH_MIN_S

TRIES = 3  # the first script and two retries
EXPECTED_PACE = (PACE_MIN + PACE_MAX) / 2
NOT_SOURCES = ("google.com/url", "vertexaisearch", "bing.com", "duckduckgo.com", "/search?", "grounding-api-redirect")
CRITIC_CHECKS = {
    "mystery_clear": "A new viewer can say what the mystery is after the first sentence.",
    "easy_to_follow": "It is clear who did what, in plain words, and each sentence causes the next.",
    "no_filler": "No line is filler: removing any one of them loses something.",
    "story_shape": "Hook, doubt, escalation in time steps, consequence, Mechanism, payoff. The Mechanism can "
                   "be drawn. The last line is the payoff, with no call to action.",
    "one_protagonist": "Third person, following one Protagonist, with short Dialogue Lines.",
    "claims_complete": "Every factual statement in the script is in the claim list.",
    "dramatized_marked": "Every invented moment and invented line is marked dramatized, and no false fact "
                         "hides behind that mark.",
}


def _read(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def fingerprint(short: Path) -> str:
    """Identifies this exact script and claim list, however the files happen to be laid out."""
    parts = [_read(short / name) if (short / name).is_file() else None for name in ("script.json", "claims.json")]
    return hashlib.sha256(json.dumps(parts, sort_keys=True).encode()).hexdigest()


def _record(short: Path) -> dict:
    path = short / "script_check.json"
    return _read(path) if path.is_file() else {}


def is_test(short: Path) -> bool:
    return _read(short / "script.json").get("test") is True and not (short / "claims.json").is_file()


def approval_stop(short: Path) -> str:
    """Why nothing further may run for this Short, or nothing if it may.

    A test Short, marked "test" in its script, has no Story to approve. A Story has a claim list,
    and no mark lets it skip approval.
    """
    if not (short / "script.json").is_file():
        return (f"Approval Stop 1: {short} has no script yet. Give the writer {short / 'writer_request.md'}, "
                f"then check it with python -m studio.script {short}")
    if is_test(short):
        return ""
    if _record(short).get("approval", {}).get("version") == fingerprint(short):
        return ""
    return (f"Approval Stop 1: the human has not approved this script. Check it with "
            f"python -m studio.script {short}")


def script_problems(script: dict, claims: dict) -> dict:
    """The checks a script can make: length, word count, voices and sources."""
    lines = script.get("lines", [])
    words = sum(len(line.get("text", "").split()) for line in lines)
    seconds = words / EXPECTED_PACE
    results = {"length": [] if LENGTH_MIN_S <= seconds <= LENGTH_MAX_S else [
        f"{words} words is about {seconds:.0f} s; wanted {LENGTH_MIN_S:.0f}-{LENGTH_MAX_S:.0f} s"]}

    ids = [line.get("id") for line in lines]
    cast = script.get("cast", {})
    speakers = {line.get("speaker") for line in lines} - {"narrator"}
    results["lines"] = [] if len(set(ids)) == len(ids) and None not in ids else ["every line needs its own id"]
    results["lines"] += [f"cast {name!r} with one of {', '.join(CHARACTER_VOICES)}"
                         for name in sorted(speakers, key=str) if cast.get(name) not in CHARACTER_VOICES]
    voices = [cast.get(name) for name in speakers]
    if len(set(voices)) != len(voices):
        results["lines"].append("every character needs a different voice")
    if not script.get("hero_object"):
        results["lines"].append("name the hero_object")

    problems = []
    listed = claims.get("claims", [])
    if not listed:
        problems.append("there is no claim list")
    claim_ids = [claim.get("id") for claim in listed]
    if len(set(claim_ids)) != len(claim_ids) or None in claim_ids:
        problems.append("every claim needs its own id")
    for claim in listed:
        sources = claim.get("sources", [])
        if not str(claim.get("claim", "")).strip():
            problems.append(f"{claim.get('id')} says nothing")
        if not sources:
            problems.append(f"{claim.get('id')} has no source")
        problems += [f"{claim.get('id')}: {url} is not a durable source" for url in sources
                     if not url.startswith("https://") or any(bad in url for bad in NOT_SOURCES)]
        problems += [f"{claim.get('id')} names line {line!r}, which does not exist"
                     for line in claim.get("lines", []) if line not in ids]
    results["claims"] = problems
    return results


def write_request(review: Path, script: dict, claims: dict, script_id: str) -> None:
    review.mkdir(parents=True, exist_ok=True)
    spoken = "\n".join(f"{line['id']:>4}  {line['speaker']}{'  [DRAMATIZED]' if line.get('dramatized') else ''}: "
                       f"{line['text']}" for line in script["lines"])
    listed = "\n".join(f"- `{c['id']}` (lines {', '.join(c.get('lines', []))}): {c['claim']}\n"
                       + "".join(f"    source: {url}\n" for url in c["sources"]) for c in claims["claims"])
    questions = "\n".join(f"- `{name}`: {text}" for name, text in CRITIC_CHECKS.items())
    (review / "request.md").write_text(f"""# Judge this script

You are the Critic and wrote none of this.

## Script

{spoken}

## Claim list

{listed}
## Claims

Open every source and check each claim against it: does the source really say it, with the same
subject, number and time span? A claim you cannot confirm is a FAIL, including when a source will
not open. The evidence for a PASS quotes the source.

## Script checks

{questions}

A FAIL names the line and what is wrong.

## Write verdict.json in this folder

{{"script": "{script_id}",
  "checks": {{"mystery_clear": {{"verdict": "PASS or FAIL", "evidence": "..."}}, ...every script check}},
  "claims": {{"c1": {{"verdict": "PASS or FAIL", "evidence": "..."}}, ...every claim}}}}
""", encoding="utf-8")


def read_verdict(review: Path, script_id: str, claim_ids: list) -> tuple:
    """(results by check and claim, why they cannot be used). The first usable verdict is final."""
    final = review.parent / "final" / f"{review.name}.json"
    if final.is_file():
        return _read(final), ""
    path = review / "verdict.json"
    if not path.is_file():
        return {}, f"the Critic has not judged this script; give it {review / 'request.md'}"
    try:
        verdict = _read(path)
        if verdict["script"] != script_id:
            return {}, "the verdict is for a different script"
        judged = {name: verdict["checks"].get(name, {}) for name in CRITIC_CHECKS}
        judged.update({f"claim {name}": verdict["claims"].get(name, {}) for name in claim_ids})
        missing = [name for name, entry in judged.items()
                   if entry.get("verdict") not in ("PASS", "FAIL") or not str(entry.get("evidence", "")).strip()]
        if missing:
            return {}, f"no verdict with evidence for: {', '.join(missing)}"
    except (ValueError, KeyError, TypeError, AttributeError) as error:
        return {}, f"verdict.json cannot be read ({error!r})"
    final.parent.mkdir(parents=True, exist_ok=True)
    final.write_text(json.dumps(judged), encoding="utf-8")
    return judged, ""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("short", type=Path, help="the Short's folder")
    parser.add_argument("--out", type=Path, help="where the Critic's request goes; default out/<name>")
    parser.add_argument("--approve", metavar="WORDS", help="the human's words approving this script")
    parser.add_argument("--human", metavar="WORDS", help="the human's words, to resume after a STOP")
    args = parser.parse_args()
    short = args.short.resolve()
    out = (args.out or OUT_DIR / short.name).resolve()
    missing = [name for name in ("script.json", "claims.json") if not (short / name).is_file()]
    if missing:
        print(f"FAIL: {short} has no {' or '.join(missing)}")
        return 1
    script, claims = _read(short / "script.json"), _read(short / "claims.json")
    script_id = fingerprint(short)

    record = _record(short)
    failed = record.get("failed", [])
    # Only a script already judged PASS, and so already shown to the human, can be approved.
    shown = record.get("version") == script_id and record.get("verdict") == "PASS"
    if len(failed) >= TRIES:
        if not args.human:
            for problem in record.get("problems", []):
                print(problem)
            print(f'STOP: this script has failed {len(failed)} times. Show the human what failed and wait. '
                  f'Resume with: python -m studio.script {short} --human "<their words>"')
            return 1
        failed = []
        record.setdefault("human", []).append(args.human)

    results = script_problems(script, claims)
    review = out / "script_review" / script_id[:12]
    judged, unusable = {}, "the script must pass the checks above before the Critic is asked"
    if not any(results.values()):
        if not (review / "request.md").is_file():
            write_request(review, script, claims, script_id)
        judged, unusable = read_verdict(review, script_id, [claim["id"] for claim in claims["claims"]])
    problems = [f"FAIL {name}: {'; '.join(found)}" for name, found in results.items() if found]
    problems += [f"FAIL {name}: {entry['evidence']}" for name, entry in judged.items() if entry["verdict"] == "FAIL"]
    verdict = "FAIL" if problems else "PENDING" if unusable else "PASS"
    if verdict == "FAIL" and script_id not in failed:
        failed = failed + [script_id]
    elif verdict == "PASS":
        failed = []

    record.update({"version": script_id, "verdict": verdict, "review": str(review), "problems": problems,
                   "failed": failed})
    approving = args.approve and shown and verdict == "PASS"
    if approving:
        record["approval"] = {"version": script_id, "words": args.approve}
    (short / "script_check.json").write_text(json.dumps(record, indent=1), encoding="utf-8")

    words = sum(len(line["text"].split()) for line in script.get("lines", []))
    print(f"{words} words, about {words / EXPECTED_PACE:.0f} s")
    for problem in problems:
        print(problem)
    if unusable:
        print(f"FAIL  critic: {unusable}")
    print(f"Verdict: {'PASS' if verdict == 'PASS' else 'FAIL'}")
    if args.approve:
        if not approving:
            print("Not approved: only a script that has passed, and been shown to the human, can be approved.")
            return 1
        print(f"Approved: {args.approve}")
        print(f"Next: have the writer write {short / 'tts_script.json'} from the approved script, "
              f"then run python -m studio.short {short} --voice")
        return 0
    if len(failed) >= TRIES:
        print(f'STOP: this script has failed {len(failed)} times. Show the human what failed and wait. '
              f'Resume with: python -m studio.script {short} --human "<their words>"')
    elif verdict == "PASS":
        print(f"Approval Stop 1: show the human the script and claim list, and wait. Then: "
              f'python -m studio.script {short} --approve "<their words>"')
    return 0 if verdict == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
