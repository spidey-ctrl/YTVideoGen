"""Studio command: the Channel Plan, the ordered list of Stories the human has chosen to make.

    .venv/bin/python -m studio.plan list [--status chosen]
    .venv/bin/python -m studio.plan add --title "..." --niche "..." [--id ID] [--short story_02]
    .venv/bin/python -m studio.plan move ID            move an entry to its next status, if that stage has passed
    .venv/bin/python -m studio.plan reject ID --reason "..."
    .venv/bin/python -m studio.plan metrics ID --watch-through 0.62 --views-7d 1200
    .venv/bin/python -m studio.plan niche add ID --name "..." --shorts 3     a candidate niche to test
    .venv/bin/python -m studio.plan niche list

The Plan is one file, plan/plan.json. Each entry is one Story Idea or Story and holds its status,
the Short it became, the reason if it was rejected, and the metrics the human typed in.
"""

import argparse
import json
import os
import sys
from datetime import date
from pathlib import Path

from studio.config import REPO_ROOT, SHORTS_DIR
from studio.script import approval_stop

PLAN_FILE = REPO_ROOT / "plan" / "plan.json"
# The statuses in order. An entry moves to the next one only when that stage has passed.
LADDER = ("idea", "shortlisted", "chosen", "scripted", "animatic_approved", "final_approved",
          "uploaded", "measured")
REJECTED = "rejected"
REJECTABLE = LADDER[:3]  # once a script exists the Story is no longer a candidate to reject


def load(plan_file: Path) -> dict:
    if not plan_file.is_file():
        return {"entries": []}
    return json.loads(plan_file.read_text(encoding="utf-8"))


def save(plan_file: Path, plan: dict) -> None:
    """Write the whole file or none of it, so an interruption never leaves half a Plan."""
    plan_file.parent.mkdir(parents=True, exist_ok=True)
    part = plan_file.with_name(plan_file.name + ".part")
    part.write_text(json.dumps(plan, indent=1) + "\n", encoding="utf-8")
    os.replace(part, plan_file)


def find(plan: dict, entry_id: str) -> dict:
    for entry in plan["entries"]:
        if entry["id"] == entry_id:
            return entry
    raise SystemExit(f"No entry {entry_id} in the Plan.")


def unmet(entry: dict, target: str, shorts_dir: Path) -> str:
    """Why the entry may not yet move to `target`, or an empty string if it may."""
    short = shorts_dir / entry["short"] if entry.get("short") else None
    if target in ("scripted", "animatic_approved", "final_approved") and short is None:
        return f"{entry['id']} has no Short yet: add one with --short."
    if target == "scripted":
        return approval_stop(short)
    if target == "animatic_approved" and not (short / "animatic_approval.json").is_file():
        return f"Approval Stop 2: no animatic approval in {short}."
    if target == "final_approved" and not (short / "final_approval.json").is_file():
        return f"Approval Stop 3: no final approval in {short}."
    if target == "measured":
        metrics = entry.get("metrics", {})
        if "watch_through" not in metrics or "views_7d" not in metrics:
            return f"{entry['id']} has no metrics yet: add them with the metrics command."
    return ""


def stamp(entry: dict, status: str) -> None:
    entry["status"] = status
    entry["history"].append({"status": status, "on": date.today().isoformat()})


def command_add(plan: dict, args) -> str:
    entry_id = args.id or "".join(c if c.isalnum() else "_" for c in args.title.lower()).strip("_")[:40]
    if any(e["id"] == entry_id for e in plan["entries"]):
        raise SystemExit(f"{entry_id} is already in the Plan.")
    entry = {"id": entry_id, "title": args.title, "niche": args.niche, "status": "idea", "history": []}
    if args.short:
        entry["short"] = args.short
    stamp(entry, "idea")
    plan["entries"].append(entry)
    return f"Added {entry_id} as idea."


def command_move(plan: dict, args) -> str:
    entry = find(plan, args.id)
    if entry["status"] == REJECTED or entry["status"] == LADDER[-1]:
        raise SystemExit(f"{args.id} is {entry['status']} and has no next status.")
    target = LADDER[LADDER.index(entry["status"]) + 1]
    problem = unmet(entry, target, args.shorts_dir)
    if problem:
        raise SystemExit(f"Not moved to {target}: {problem}")
    stamp(entry, target)
    return f"{args.id} is now {target}."


def command_reject(plan: dict, args) -> str:
    entry = find(plan, args.id)
    if entry["status"] not in REJECTABLE:
        raise SystemExit(f"{args.id} is {entry['status']}; only an idea, shortlisted or chosen entry can be rejected.")
    if not args.reason.strip():
        raise SystemExit("A rejected entry needs a reason.")
    entry["reason"] = args.reason.strip()
    stamp(entry, REJECTED)
    return f"{args.id} rejected: {entry['reason']}"


def command_metrics(plan: dict, args) -> str:
    entry = find(plan, args.id)
    if not 0 <= args.watch_through <= 1:
        raise SystemExit("--watch-through is a fraction between 0 and 1.")
    if args.views_7d < 0:
        raise SystemExit("--views-7d cannot be negative.")
    entry["metrics"] = {"watch_through": args.watch_through, "views_7d": args.views_7d}
    return f"Metrics saved for {args.id}."


def command_niche(plan: dict, args) -> str:
    niches = plan.setdefault("niches", [])
    if args.action == "list":
        return "\n".join(f"{n['id']:<20}{n['shorts']} Shorts  {n['name']}" for n in niches) or "No niches."
    if not args.id or not args.name or not 3 <= args.shorts <= 4:
        raise SystemExit("A niche needs an id, a --name and --shorts of 3 or 4.")
    if any(n["id"] == args.id for n in niches):
        raise SystemExit(f"{args.id} is already a niche.")
    niches.append({"id": args.id, "name": args.name, "shorts": args.shorts})
    return f"Added niche {args.id}: {args.shorts} Shorts to test."


def command_list(plan: dict, args) -> str:
    rows = [e for e in plan["entries"] if not args.status or e["status"] == args.status]
    lines = [f"{e['id']:<28}{e['status']:<20}{e['niche']:<20}{e['title']}"
             + (f"  [rejected: {e['reason']}]" if e["status"] == REJECTED else "") for e in rows]
    return "\n".join(lines) or "No entries."


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="The Channel Plan.")
    parser.add_argument("--plan-file", type=Path, default=PLAN_FILE)
    parser.add_argument("--shorts-dir", type=Path, default=SHORTS_DIR)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("list")
    p.add_argument("--status", choices=LADDER + (REJECTED,))
    p = sub.add_parser("add")
    p.add_argument("--title", required=True)
    p.add_argument("--niche", required=True)
    p.add_argument("--id")
    p.add_argument("--short")
    sub.add_parser("move").add_argument("id")
    p = sub.add_parser("reject")
    p.add_argument("id")
    p.add_argument("--reason", required=True)
    p = sub.add_parser("metrics")
    p.add_argument("id")
    p.add_argument("--watch-through", type=float, required=True)
    p.add_argument("--views-7d", type=int, required=True)
    p = sub.add_parser("niche")
    p.add_argument("action", choices=("add", "list"))
    p.add_argument("id", nargs="?")
    p.add_argument("--name")
    p.add_argument("--shorts", type=int, default=0, help="how many Shorts to test the niche with, 3 or 4")
    args = parser.parse_args(argv)

    plan = load(args.plan_file)
    handler = {"list": command_list, "add": command_add, "move": command_move,
               "reject": command_reject, "metrics": command_metrics, "niche": command_niche}[args.command]
    message = handler(plan, args)
    if args.command != "list" and not (args.command == "niche" and args.action == "list"):
        save(args.plan_file, plan)
    print(message)
    return 0


if __name__ == "__main__":
    sys.exit(main())
