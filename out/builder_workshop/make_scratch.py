"""Builds the scratch Short: my Shots from shots_part_workshop.json, with the other Shots as
placeholders so that every Shot keeps its planned start time."""
import json, pathlib
root = pathlib.Path(__file__).resolve().parents[2]
plan = json.loads((root / "shorts/story_01/shot_plan.json").read_text(encoding="utf-8"))["shots"]
part = json.loads((root / "shorts/story_01/shots_part_workshop.json").read_text(encoding="utf-8"))["shots"]
mine = {s["id"]: s for s in part}
out = []
for shot in plan:
    if shot["id"] in mine:
        entry = dict(mine[shot["id"]])
        if shot["id"] == "s07":  # the scholar speaks here; he is not built yet, so Otto stands far off as a stand-in
            entry["assets"] = entry["assets"] + ["otto"]
            entry["place"] = entry["place"] + [{"asset": "otto", "name": "otto", "expressions": ["neutral"], "at": [50, 0, 0]}]
        out.append(entry)
    else:
        out.append({"id": shot["id"], "from": shot["from"], "assets": ["magdeburg_field", "otto"],
                    "focal_mm": 50, "f_stop": 4, "cam": [[0, -4, 1.2], [0, -4, 1.2]], "look": [[0, 0, 1.2], [0, 0, 1.2]],
                    "place": [{"asset": "magdeburg_field", "name": "field"},
                              {"asset": "otto", "name": "otto", "expressions": ["neutral"], "at": [50, 0, 0]}]})
characters = {"mayor": "otto", "scholar": "otto", "child": "otto"}
(root / "out/builder_workshop/story_01/shots.json").write_text(json.dumps({"characters": characters, "shots": out}), encoding="utf-8")
print(len(out), "shots")
