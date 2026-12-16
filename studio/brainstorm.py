"""Studio command: turn a Theme into ranked Story Ideas and put the checked ones in the Channel Plan.

    .venv/bin/python -m studio.brainstorm plan/themes/<id>             check, and ask the Critic
    .venv/bin/python -m studio.brainstorm plan/themes/<id> --import   put the passed Ideas in the Plan
    .venv/bin/python -m studio.brainstorm plan/themes/<id> --human "<words>"   resume after a STOP

The Theme's folder holds theme.md, which the human writes, and ideas.json, which the Writer writes.
Every Idea is scored 1-5 on seven criteria, each with its reason. The scores, the Plan's rejected list
and the sources are checked here; the Critic opens the sources of the three top-ranked Ideas.
"""

import argparse
import hashlib
import json
import re
from pathlib import Path

from studio import plan as channel_plan
from studio.config import OUT_DIR, REPO_ROOT
from studio.script import NOT_SOURCES

TRIES = 3  # the first attempt and two retries
TOP = 3  # how many ranked Ideas the Critic checks
COMPETITORS = REPO_ROOT / "plan" / "competitors.md"
CRITERIA = {
    "hook": "The first sentence holds a surprise or a strange action with something at stake.",
    "drawable": "There is one Hero Object, a physical thing that can be drawn and shown again and again.",
    "mechanism_shown": "The cause and effect behind the surprise can be seen on screen, not only told.",
    "sourced": "Two or more reliable, durable sources support the claims.",
    "novel": "Not already in the Plan and not rejected there, by title or by Hero Object.",
    "fits_the_look": "The 2.5D Look and the Asset Library can depict it: ink-outlined people in 3D sets.",
    "proven_elsewhere": "A competitor channel has a similar Story or niche that did well. Name the channel.",
}
FIELDS = ("id", "title", "niche", "protagonist", "hero_object", "mechanism", "hook")


def _read(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def fingerprint(theme: Path) -> str:
    return hashlib.sha256(json.dumps(_read(theme / "ideas.json"), sort_keys=True).encode()).hexdigest()


def handles(competitors: Path) -> list:
    return re.findall(r"youtube\.com/(@[\w.-]+)", competitors.read_text(encoding="utf-8")) if competitors.is_file() else []


def total(idea: dict) -> int:
    return sum(idea["scores"][name]["score"] for name in CRITERIA if isinstance(idea.get("scores", {}).get(name), dict)
               and isinstance(idea["scores"][name].get("score"), int))


def ranked(ideas: list) -> list:
    return sorted(ideas, key=lambda idea: (-total(idea), idea.get("id", "")))


def problems(ideas: dict, entries: list, channels: list) -> list:
    """What is wrong with the Writer's Ideas: shape, scores, sources and repeats of the Plan."""
    found, listed = [], ideas.get("ideas", [])
    if len(listed) < 3:
        return ["propose at least 3 Story Ideas"]
    ids = [idea.get("id") for idea in listed]
    if len(set(ids)) != len(ids) or None in ids:
        found.append("every Idea needs its own id")
    taken = {e["id"] for e in entries}
    held = {str(e.get("hero_object", "")).lower() for e in entries if e.get("hero_object")}
    titles = {e["title"].lower() for e in entries}
    for idea in listed:
        name = idea.get("id")
        found += [f"{name}: no {field}" for field in FIELDS if not str(idea.get(field, "")).strip()]
        sources = idea.get("sources", [])
        if len(sources) < 2:
            found.append(f"{name}: needs two sources")
        found += [f"{name}: {url} is not a durable source" for url in sources
                  if not str(url).startswith("https://") or any(bad in url for bad in NOT_SOURCES)]
        for criterion in CRITERIA:
            entry = idea.get("scores", {}).get(criterion)
            if not isinstance(entry, dict) or not isinstance(entry.get("score"), int) or not 1 <= entry["score"] <= 5:
                found.append(f"{name}: score {criterion} 1-5 with a reason")
            elif len(str(entry.get("reason", "")).split()) < 4:
                found.append(f"{name}: give a real reason for {criterion}")
        proven = idea.get("scores", {}).get("proven_elsewhere", {})
        if isinstance(proven.get("score"), int) and proven["score"] >= 3 and channels \
                and not any(handle.lower() in str(proven.get("reason", "")).lower() for handle in channels):
            found.append(f"{name}: proven_elsewhere above 2 must name one of {', '.join(channels)}")
        if name in taken or str(idea.get("title", "")).lower() in titles or str(idea.get("hero_object", "")).lower() in held:
            found.append(f"{name}: already in the Plan (or rejected there) by id, title or Hero Object")
    return found


def writer_request(theme: Path, entries: list) -> str:
    rejected = "\n".join(f"- {e['title']} ({e.get('hero_object', 'no object')}): {e['reason']}"
                         for e in entries if e["status"] == channel_plan.REJECTED) or "- none yet"
    existing = "\n".join(f"- {e['title']}" for e in entries if e["status"] != channel_plan.REJECTED) or "- none yet"
    rubric = "\n".join(f"- `{name}`: {text}" for name, text in CRITERIA.items())
    return f"""# Propose ranked Story Ideas

You are the Writer. Read `CONTEXT.md`, the Theme in `{theme / 'theme.md'}` and the channels in `{COMPETITORS}`.
Look at what those channels make and which of their Shorts do best (use search). Never reuse their footage.

Never propose again, whatever the wording:

{rejected}

Already in the Plan:

{existing}

Score every Idea 1-5 on each criterion, with a reason of at least a short sentence:

{rubric}

When `proven_elsewhere` is 3 or more, the reason names the channel handle, such as @semigeniuss.
Each source is a durable publisher page, never a search redirect. If you cannot source it, cut it.

Write `{theme / 'ideas.json'}`:

{{"theme": "{theme.name}",
  "ideas": [{{"id": "short_slug", "title": "...", "niche": "...", "protagonist": "...", "hero_object": "...",
    "mechanism": "...", "hook": "...", "sources": ["https://...", "https://..."],
    "scores": {{"hook": {{"score": 4, "reason": "..."}}, ...every criterion}}}}]}}

You don't judge your own Ideas. The Critic does.
"""


def critic_request(review: Path, ideas: list, version: str) -> None:
    review.mkdir(parents=True, exist_ok=True)
    body = "\n".join(f"### `{i['id']}`: {i['title']}\n- Protagonist: {i['protagonist']}\n- Hero Object: {i['hero_object']}\n"
                     f"- Mechanism: {i['mechanism']}\n- Hook: {i['hook']}\n"
                     + "".join(f"- source: {url}\n" for url in i["sources"]) for i in ideas)
    (review / "request.md").write_text(f"""# Judge the sources of these Story Ideas

You are the Critic and wrote none of this.

{body}
Open every source. For each Idea, PASS only if the sources really say that this Protagonist did this with
this Hero Object, and show this Mechanism. A source that will not open, or an invented person, object or
event, is a FAIL. The evidence for a PASS quotes the source.

## Write verdict.json in this folder

{{"ideas": "{version}", "verdicts": {{"<idea id>": {{"verdict": "PASS or FAIL", "evidence": "..."}}, ...every Idea above}}}}
""", encoding="utf-8")


def read_verdict(review: Path, version: str, ids: list) -> tuple:
    path = review / "verdict.json"
    if not path.is_file():
        return {}, f"the Critic has not judged these Ideas; give it {review / 'request.md'}"
    try:
        verdict = _read(path)
        if verdict["ideas"] != version:
            return {}, "the verdict is for different Ideas"
        judged = {name: verdict["verdicts"].get(name, {}) for name in ids}
        missing = [n for n, e in judged.items() if e.get("verdict") not in ("PASS", "FAIL") or not str(e.get("evidence", "")).strip()]
        if missing:
            return {}, f"no verdict with evidence for: {', '.join(missing)}"
    except (ValueError, KeyError, TypeError, AttributeError) as error:
        return {}, f"verdict.json cannot be read ({error!r})"
    return judged, ""


def add_to_plan(plan: dict, theme: Path, ideas: list, checked: set) -> int:
    added = 0
    for rank, idea in enumerate(ideas, 1):
        if any(e["id"] == idea["id"] for e in plan["entries"]):
            continue
        entry = {"id": idea["id"], "title": idea["title"], "niche": idea["niche"], "status": "idea", "history": [],
                 "theme": theme.name, "rank": rank, "total": total(idea), "protagonist": idea["protagonist"],
                 "hero_object": idea["hero_object"], "mechanism": idea["mechanism"], "hook": idea["hook"],
                 "sources": idea["sources"], "scores": idea["scores"], "sources_checked": idea["id"] in checked}
        channel_plan.stamp(entry, "idea")
        plan["entries"].append(entry)
        added += 1
    return added


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("theme", type=Path, help="the Theme's folder")
    parser.add_argument("--out", type=Path, help="where the Critic's request goes; default out/<theme>")
    parser.add_argument("--plan-file", type=Path, default=channel_plan.PLAN_FILE)
    parser.add_argument("--competitors", type=Path, default=COMPETITORS)
    parser.add_argument("--import", dest="do_import", action="store_true", help="put the passed Ideas in the Plan")
    parser.add_argument("--human", metavar="WORDS", help="the human's words, to resume after a STOP")
    args = parser.parse_args(argv)
    theme = args.theme.resolve()
    out = (args.out or OUT_DIR / "brainstorm" / theme.name).resolve()
    if not (theme / "theme.md").is_file():
        print(f"FAIL: {theme} has no theme.md")
        return 1
    plan = channel_plan.load(args.plan_file)
    if not (theme / "ideas.json").is_file():
        out.mkdir(parents=True, exist_ok=True)
        (out / "writer_request.md").write_text(writer_request(theme, plan["entries"]), encoding="utf-8")
        print(f"FAIL: no ideas.json yet; give the writer {out / 'writer_request.md'}")
        return 1

    version = fingerprint(theme)
    ideas = _read(theme / "ideas.json")
    imported = {e["id"] for e in plan["entries"] if e.get("theme") == theme.name}
    if ideas.get("ideas") and all(i.get("id") in imported for i in ideas["ideas"]):
        print(f"Added 0 Ideas: all {len(imported)} of this Theme's Ideas are already in the Plan.")
        return 0
    record_path = theme / "brainstorm_check.json"
    record = _read(record_path) if record_path.is_file() else {}
    failed = record.get("failed", [])
    if len(failed) >= TRIES:
        if not args.human:
            print(f'STOP: these Ideas have failed {len(failed)} times. Show the human what failed and wait. '
                  f'Resume with: python -m studio.brainstorm {theme} --human "<their words>"')
            return 1
        failed = []
        record.setdefault("human", []).append(args.human)

    found = problems(ideas, plan["entries"], handles(args.competitors))
    order = [] if found else ranked(ideas["ideas"])
    top = order[:TOP]
    judged, unusable = {}, "the Ideas must pass the checks above before the Critic is asked"
    if not found:
        review = out / "review" / version[:12]
        if not (review / "request.md").is_file():
            critic_request(review, top, version)
        judged, unusable = read_verdict(review, version, [i["id"] for i in top])
    found += [f"FAIL {name}: {e['evidence']}" for name, e in judged.items() if e["verdict"] == "FAIL"]
    verdict = "FAIL" if found else "PENDING" if unusable else "PASS"
    if verdict == "FAIL" and version not in failed:
        failed = failed + [version]
    elif verdict == "PASS":
        failed = []
    record.update({"version": version, "verdict": verdict, "problems": found, "failed": failed})
    record_path.write_text(json.dumps(record, indent=1), encoding="utf-8")

    for line in found:
        print(line)
    if unusable:
        print(f"FAIL  critic: {unusable}")
    print(f"Verdict: {'PASS' if verdict == 'PASS' else 'FAIL'}")
    if verdict == "PASS":
        for rank, idea in enumerate(order, 1):
            print(f"{rank:>2}. {total(idea):>2}/35  {idea['id']}  [{idea['niche']}]  {idea['title']}")
        if args.do_import:
            added = add_to_plan(plan, theme, order, {i["id"] for i in top})
            channel_plan.save(args.plan_file, plan)
            print(f"Added {added} Ideas to the Plan.")
        else:
            print("Show the human the ranking. Then put the Ideas in the Plan with --import.")
    elif args.do_import:
        print("Not imported: only Ideas that passed, with their sources checked, go in the Plan.")
        return 1
    if len(failed) >= TRIES:
        print(f'STOP: these Ideas have failed {len(failed)} times. Show the human what failed and wait.')
    return 0 if verdict == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
