"""Writes shorts/story_01/shots_part_horses.json and the scratch story's shots.json."""
import json, math
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
plan = json.loads((ROOT / "shorts/story_01/shot_plan.json").read_text(encoding="utf-8"))["shots"]

def ball(centre, yaw, **kw):
    e = {"asset": "copper_hemispheres", "name": "ball", "centre": centre, "yaw": yaw, "ropes": ROPE}
    e.update(kw); return e

ROPE = 2.5
FIELD = {"asset": "magdeburg_field", "name": "field"}
BZ = 1.17

def teams(bx, by, yaw, act, stagger=0.1, count=8, spacing=2.0, rope=None, sides=("left", "right"), **kw):
    """Left and right teams along the axis through the ball at angle yaw."""
    a = math.radians(yaw)
    ax, ay = math.cos(a), math.sin(a)
    rope = ROPE if rope is None else rope
    reach = 0.348 + rope + 1.1
    out = []
    for side, sgn in (("left", -1), ("right", 1)):
        if side not in sides:
            continue
        team = {"count": count, "start": [round(bx + sgn * ax * reach, 3), round(by + sgn * ay * reach, 3)],
                "heading": yaw + (180 if sgn < 0 else 0), "spacing": spacing, "act": act, "stagger": stagger}
        team.update(kw)
        out.append({"asset": "horse", "name": f"{side}_team", "team": team,
                    "rope": {"ball": "ball", "side": side, "length": rope, "slack": kw.get("slack", 0.0)}})
    return out

def cam(c0, c1, l0, l1, f, fs):
    if c1 is None:
        return {"cam": c0, "look": l0, "focal_mm": f, "f_stop": fs}
    return {"cam": [c0, c1], "look": [l0, l1], "focal_mm": f, "f_stop": fs}

SHOTS = {}
def polar(b, bearing, dist, z):
    a = math.radians(bearing)
    return [round(b[0] + dist * math.cos(a), 2), round(b[1] + dist * math.sin(a), 2), z]
def otto(**kw):
    return {"asset": "otto", "name": "otto", **kw}

# s03: raked diagonally along the rope from beside the near team; both teams run back into depth
act3 = [[0, "toss"], [0.45, "stamp"], [1.0, "strain"]]
B3 = (0, 0)
SHOTS["s03"] = {**cam([polar(B3, 213, 15.5, 2.6), polar(B3, 213, 18.5, 4.2)], None, [[-0.8, 0.2, 1.0], [-1.2, 0.2, 1.1]], None, 40, 5.6),
    "place": [FIELD, ball([0, 0, BZ], 20), *teams(0, 0, 20, act3, 0.09, spacing=1.3, sway=0.7, slack=[[0, 0.5], [1.2, 0]])]}
# s04: low, ball lower middle, Otto behind it
SHOTS["s04"] = {**cam([-1.6, -1.4, 0.3], [-1.5, -1.4, 0.4], [-0.6, 0.3, 0.8], [0.4, 1.6, 1.5], 28, 3.2),
    "place": [FIELD, ball([-0.9, 0.3, 0.95], 30, knock=0.55),
              *teams(-0.9, 0.3, 30, [[0, "heave"]], 0.0, spacing=1.8),
              otto(at=[1.5, 3.0, 0], expressions=["determined"], cues=[[0, "determined"], [0.7, "proud_grin"]],
                   hands={"left": [[0, {"to": "@hip"}]], "right": [[0, {"to": "@rest"}], [0.8, {"to": "@point"}]]})]}
# s18: Otto carries the ball in, horses walked in behind
SHOTS["s18"] = {**cam([0.6, -3.0, 1.1], [0.4, -1.8, 1.1], [0, 1.2, 1.0], [0, 1.4, 1.0], 28, 3.2),
    "place": [FIELD, ball([[0, [0, 0.5, 0.7]], [2.0, [0, 1.3, 0.7]]], 0, ropes=1.0),
              otto(at=[0, 2.0, 0], expressions=["determined", "effort"], cues=[[0, "effort"], [1.2, "proud_grin"]],
                   hands={"left": [[0, {"to": "ball.hold_left", "pose": "grip", "angle": 180}]],
                          "right": [[0, {"to": "ball.hold_right", "pose": "grip", "angle": 0}]]}),
              {"asset": "horse", "name": "walkers", "team": {"count": 4, "start": [-5.5, 5.0], "heading": 0,
               "spacing": 2.2, "act": "walk", "walk": [1.2, 0, 2.1], "stagger": 0.0, "dust": False}}]}
# s19: both teams walk into line, whip pan, pull back
act19 = [[0, "walk"], [1.2, "stand"], [1.7, "stamp"]]
SHOTS["s19"] = {**cam([[-16, -3.2, 2.2], [16, -3.2, 2.2], polar((0, 1), 214, 16, 4.2)], None,
                      [[-2, 3.3, 1.0], [2, 3.3, 1.0], [2.0, 1.0, 1.0]], None, 36, 5.6),
    "place": [FIELD, ball([0, 1, BZ], 0), *teams(0, 1, 0, act19, 0.07, spacing=1.3, sway=0.7)]}
# s20: Otto calls "pull"; the near horse digs in, dust
SHOTS["s20"] = {**cam([[0.3, -3.4, 1.4], [-0.1, -3.3, 0.95]], None, [[-2.1, 0.5, 1.2], [-2.2, 0.5, 0.7]], None, 30, 3.2),
    "place": [FIELD, ball([2.5, 1.5, BZ], 0), *teams(2.5, 1.5, 0, [[0, "stand"], [0.3, "dig"]], 0.1, spacing=1.9),
              otto(at=[-0.55, -1.4, 0], expressions=["effort", "determined"], cues=[[0, "determined"], [0.3, "effort"]],
                   hands={"left": [[0, {"to": "@hip"}]],
                          "right": [[0, {"to": "@chop_up"}], [0.3, {"to": "@chop_down"}]]})]}
# s21: close-up of collar, strap and buckle, the ball far down the rope
SHOTS["s21"] = {**cam([[5.0, -3.6, 0.6], [4.2, -3.3, 0.6]], None, [[2.75, 1.0, 1.7], [2.45, 1.0, 1.6]], None, 25, 2.8),
    "place": [FIELD, ball([0, 1, BZ], 0),
              {"asset": "horse", "name": "right_team", "team": {"count": 1, "start": [2.9, 1.0], "heading": 0,
               "spacing": 2.3, "act": [[0, "strain"], [0.7, "skid"], [1.2, "strain"]], "stagger": 0.0},
               "rope": {"ball": "ball", "side": "right", "length": ROPE}}]}
# s22: scholar peers over the ball; horses behind
TREM = [[0, [0, -0.5, 0.8]], [0.12, [0.012, -0.5, 0.806]], [0.24, [-0.01, -0.5, 0.795]], [0.36, [0.012, -0.5, 0.808]],
        [0.48, [-0.012, -0.5, 0.796]], [0.6, [0.01, -0.5, 0.806]], [0.72, [-0.01, -0.5, 0.796]], [0.84, [0.012, -0.5, 0.806]],
        [0.96, [-0.012, -0.5, 0.797]], [1.08, [0.01, -0.5, 0.806]], [1.2, [-0.01, -0.5, 0.797]], [1.32, [0.012, -0.5, 0.806]],
        [1.44, [-0.01, -0.5, 0.797]], [1.56, [0.01, -0.5, 0.805]], [1.7, [0, -0.5, 0.8]]]
SLK = [[0, 0.0], [0.15, 0.1], [0.3, 0.0], [0.45, 0.1], [0.6, 0.0], [0.75, 0.1], [0.9, 0.0], [1.05, 0.1], [1.2, 0.0], [1.35, 0.1], [1.5, 0.0], [1.7, 0.08]]
SHOTS["s22"] = {**cam([0, -2.4, 0.7], [0, -1.5, 1.0], [0, 0, 1.0], [0, 0.2, 1.4], 32, 3.2),
    "place": [FIELD, ball(TREM, 80), *teams(0, -0.5, 80, [[0, "heave"]], 0.1, spacing=1.8, slack=SLK)]}
SHOTS["s23"] = {**cam([[0.9, -2.4, 1.6], [-0.9, -2.4, 1.6]], None, [[0, 0.5, 1.5], [0, 0.5, 1.5]], None, 45, 2.8),
    "place": [FIELD, ball(TREM, 80), *teams(0, -0.5, 80, [[0, "heave"], [0.7, "toss"], [1.2, "strain"]], 0.1, spacing=1.8, slack=SLK)]}
# s24: the whole field, raked along the teams
B24 = (0, 0)
SHOTS["s24"] = {**cam([polar(B24, 6, 15.0, 2.8), polar(B24, 6, 18.0, 5.0)], None, [[-3.0, 0.0, 1.0], [-2.5, 0.0, 1.1]], None, 38, 5.6),
    "place": [FIELD, ball([0, 0, BZ], 20), *teams(0, 0, 20, [[0, "tired"]], 0.0, spacing=1.3, sway=0.7),
              otto(at=[6.0, -2.0, 0], expressions=["calm_smile"],
                   hands={"left": [[0, {"to": "@rest"}], [0.5, {"to": "@wide"}]], "right": [[0, {"to": "@rest"}], [0.5, {"to": "@wide"}]]})]}
# s30: raked along the rope from behind the near team, ropes taut both ways to the ball
SHOTS["s30"] = {**cam([polar((0, 0), 212, 14.5, 2.4), polar((0, 0), 212, 18.5, 3.2)], None, [[-0.3, 0.0, 1.1], [-0.3, 0.0, 1.1]], None, 48, 4.0),
    "place": [FIELD, ball([0, 0, BZ], 20, gap=[[0, 0.0], [0.6, 0.0]]), *teams(0, 0, 20, [[0, "heave"]], 0.12, count=6, spacing=1.6, sway=0.7, slack=SLK)]}
# s33: tired horses on the rope, Otto watching
SHOTS["s33"] = {**cam([[3.2, -4.6, 1.5], [1.4, -3.4, 0.9]], None, [[-1.5, 0.0, 1.3], [0.0, -0.3, 1.0]], None, 24, 3.2),
    "place": [FIELD, ball([0, -0.3, BZ - 0.1], 20, gap=[[0, 0.0], [0.5, 0.01]], ropes=0),
              *teams(0, -0.3, 20, "tired", 0.2, count=5, spacing=1.9, rope=0, sides=("left",)),
              otto(at=[0.9, -1.3, 0], expressions=["calm_smile"],
                   hands={"left": [[0, {"to": "@folded"}]], "right": [[0, {"to": "@folded"}]]})]}

def write():
    part = {"shots": []}
    for s in plan:
        if s["id"] in SHOTS:
            e = {"id": s["id"], "from": s["from"], "assets": [a for a in s["assets"] if a in
                 ("magdeburg_field", "horse", "copper_hemispheres", "otto")], **SHOTS[s["id"]]}
            part["shots"].append(e)
    (ROOT / "shorts/story_01/shots_part_horses.json").write_text(json.dumps(part, indent=1), encoding="utf-8")
    scratch = {"characters": {"mayor": "otto", "scholar": "scholar", "child": "child"}, "shots": []}
    real = {e["id"]: e for e in part["shots"]}
    for s in plan:
        if s["id"] in real:
            e = dict(real[s["id"]])
            extra = []
            if s["id"] in ("s22", "s23"):
                extra = [{"asset": "otto", "name": "scholar", "expressions": ["neutral"], "at": [0.0, 0.3, 0]}]
                e["assets"] = e["assets"] + ["otto"]
            e["place"] = e["place"] + extra
        else:
            names = {"s07": "scholar", "s08": "otto", "s31": "child"}
            e = {"id": s["id"], "from": s["from"], "assets": ["magdeburg_field", "otto"], "focal_mm": 40, "f_stop": 4,
                 "cam": [[0, -4, 1], [0, -4, 1]], "look": [[0, 0, 1], [0, 0, 1]], "place": [FIELD]}
            for n in ("scholar", "otto", "child"):
                e["place"].append({"asset": "otto", "name": n, "expressions": ["neutral"]})
        scratch["shots"].append(e)
    Path(ROOT / "out/builder_horses/story_01/shots.json").write_text(json.dumps(scratch), encoding="utf-8")

if __name__ == "__main__":
    write()
