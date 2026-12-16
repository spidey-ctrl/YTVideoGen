"""Writes shorts/story_01/shots_part_people.json (my Shots) and the scratch shots.json (fillers + mine)."""
import json, sys
plan = json.load(open('shorts/story_01/shot_plan.json'))['shots']
mine = {}

def P(**k): return k
FIELD = {"asset": "magdeburg_field", "name": "field"}
def ball(**k): return {"asset": "copper_hemispheres", "name": "ball", **k}
def hold(to, pose, angle=None, elbow=None, **k):
    d = {"to": to, "pose": pose}
    if angle is not None: d["angle"] = angle
    if elbow: d["elbow"] = elbow
    d.update(k); return d
def body(x, z, pose, angle=None, elbow=None):
    d = {"body": [x, z], "pose": pose}
    if angle is not None: d["angle"] = angle
    if elbow: d["elbow"] = elbow
    return d
exec(open('out/builder_people/shot_defs.py', encoding='utf-8').read())

json.dump({"shots": [mine[k]["real"] for k in sorted(mine)]}, open('shorts/story_01/shots_part_people.json', 'w'), indent=1)
fill = []
for s in plan:
    if s['id'] in mine:
        sh = dict(mine[s['id']]["scratch"]); sh['id'] = s['id']; fill.append(sh)
    else:
        fill.append({"id": s['id'], "from": s['from'], "assets": ["otto", "scholar", "child"], "focal_mm": 50, "f_stop": 4,
                     "cam": [[0, -4, 1.2], [0, -4, 1.2]], "look": [[0, 0, 1.2], [0, 0, 1.2]],
                     "place": [{"asset": a, "name": a, "expressions": ["neutral"]} for a in ("otto", "scholar", "child")]})
json.dump({"characters": {"mayor": "otto", "scholar": "scholar", "child": "child"}, "shots": fill},
          open('out/builder_people/story_01/shots.json', 'w'), indent=1)
print("ok", sorted(mine))
