"""Writes shorts/story_01/shots_part_workshop.json from the descriptions below."""
import json, math, pathlib, sys
root = pathlib.Path(__file__).resolve().parents[2]

def rnd(v):
    if isinstance(v, float): return round(v, 3)
    if isinstance(v, (list, tuple)): return [rnd(x) for x in v]
    if isinstance(v, dict): return {k: rnd(x) for k, x in v.items()}
    return v

def orbit(look, dist, az, up):
    a = math.radians(az)
    return [look[0] + dist * math.sin(a), look[1] - dist * math.cos(a), look[2] + up]

def shot(id, frm, assets, f, stop, cams, looks, place):
    return {"id": id, "from": frm, "assets": assets, "cam": cams, "look": looks, "focal_mm": f, "f_stop": stop, "place": place}

BALL_DIR = (0.6218, -0.1805, 0.7621)
def tap_point(centre, reach=0.296):
    return [centre[i] + BALL_DIR[i] * reach for i in range(3)]

def hand(to, pose="grip", angle=0, elbow=(0.12, -0.1)):
    return {"to": to, "pose": pose, "angle": angle, "elbow": list(elbow)}

shots = []
OTTO_ONLY = ["otto_workshop", "otto"]

# ================================================================= s05
shots.append(shot("s05", ["n2", 3], ["otto_workshop", "otto", "copper_hemispheres", "vacuum_pump"], 42, 5.6,
    [orbit((0.0, 0.7, 1.1), 3.4, -15, 0.25), orbit((0.0, 0.7, 1.1), 3.4, 8, 0.25)],
    [[0.0, 0.7, 1.1], [0.0, 0.7, 1.1]],
    [{"asset": "otto_workshop", "name": "shop", "bench": [1.0, 1.0],
      "flask": [[0, [0.38, 1.0, 0.92]], [0.75, [0.38, 1.0, 0.92]], [1.15, [0.28, 0.6, 1.35]], [1.9, [0.3, 0.58, 1.42]]],
      "flask_tilt": [[0, 0], [1.2, 0], [1.5, 15], [1.7, -5], [1.9, 15]]},
     {"asset": "copper_hemispheres", "name": "ball", "centre": [1.5, 1.0, 1.17], "gap": 0.3, "show": 60, "bare": True},
     {"asset": "vacuum_pump", "name": "pump", "at": [-1.1, 1.3, 0], "stroke": 0.0},
     {"asset": "otto", "name": "otto", "at": [-0.1, 0.5, 0], "expressions": ["neutral", "raised_eyebrow"],
      "cues": [[0, "neutral"], [0.8, "determined"], [1.4, "raised_eyebrow"]], "facing": "right",
      "hands": {"left": [[0, hand([-0.2, 0.4, 1.12], "open", 160, (-0.1, 0.1))], [0.7, hand([-0.2, 0.4, 1.12], "open", 160, (-0.1, 0.1))],
                         [1.0, hand("@hip", "fist")]],
                "right": [[0, hand("@rest", "fist")], [0.7, hand("@rest", "fist")], [1.1, hand("shop.flask_body", "grip", 170, (0.12, -0.1))]]}}]))

# ================================================================= s06
shots.append(shot("s06", ["n2", 9], ["otto_workshop", "otto", "copper_hemispheres", "vacuum_pump"], 40, 3.2,
    [orbit((-0.05, 0.5, 1.05), 3.9, -10, 0.3), orbit((-0.05, 0.5, 1.05), 3.3, -3, 0.3)],
    [[-0.05, 0.5, 1.05], [-0.05, 0.5, 1.05]],
    [{"asset": "otto_workshop", "name": "shop", "bench": [-1.6, 1.6],
      "flask": [[0, [-0.1, 0.1, 1.25]], [0.4, [-0.1, 0.1, 1.25]]], "flask_tilt": [[0, 0], [0.9, 0], [1.5, 180]]},
     {"asset": "copper_hemispheres", "name": "ball", "centre": [-1.9, 1.6, 1.17], "gap": 0.3, "show": 60, "bare": True},
     {"asset": "vacuum_pump", "name": "pump", "at": [1.6, 1.8, 0], "stroke": 0.0},
     {"asset": "otto", "name": "otto", "at": [-0.45, 0.25, 0], "expressions": ["frown", "raised_eyebrow", "neutral"],
      "cues": [[0, "frown"], [1.1, "raised_eyebrow"], [1.7, "calm_smile"]], "facing": "right",
      "hands": {"left": [[0, hand("@hip", "fist")], [1.5, hand("@hip", "fist")], [1.9, hand("@shrug", "open")]],
                "right": hand("shop.flask_body", "grip", 190, (0.12, 0.0))}}]))

# ================================================================= s07 (the scholar is another Builder's asset)
shots.append(shot("s07", ["d1", 0], ["otto_workshop", "copper_hemispheres"], 65, 3.0,
    [orbit((0.2, 1.0, 1.3), 3.3, 5, 0.1), orbit((0.2, 1.0, 1.3), 2.7, -2, 0.1)],
    [[0.2, 1.0, 1.3], [0.2, 1.0, 1.3]],
    [{"asset": "otto_workshop", "name": "shop", "bench": [0.1, 1.5]},
     {"asset": "copper_hemispheres", "name": "ball", "centre": [0.1, 1.5, 1.17], "gap": 0.3, "show": 70, "bare": True}]))

# ================================================================= s08
# copper_hemispheres cannot show one half alone, so Otto stands beside the open ball: one hand cups
# the near half's lower rim, the other taps its upper rim.
shots.append(shot("s08", ["d2", 0], ["otto_workshop", "otto", "copper_hemispheres"], 40, 8.0,
    [[0.9, -2.4, 1.45], [0.6, -2.3, 1.4]],
    [[0.15, 0.4, 1.2], [0.15, 0.4, 1.2]],
    [{"asset": "otto_workshop", "name": "shop", "bench": [0.9, 0.5], "flask": [1.6, 0.4, 0.92]},
     {"asset": "copper_hemispheres", "name": "ball", "centre": [0.78, 0.5, 1.17], "gap": 0.3, "show": 75, "bare": True},
     {"asset": "otto", "name": "otto", "at": [-0.1, 0.3, 0], "expressions": ["calm_smile", "raised_eyebrow"],
      "cues": [[0, "calm_smile"], [0.7, "raised_eyebrow"]], "facing": "right",
      "hands": {"left": hand([0.26, 0.4, 1.0], "cup", 20, (0.0, -0.1)),
                "right": [[0, hand([0.36, 0.4, 1.38], "open", 30)], [0.8, hand([0.46, 0.4, 1.40], "point", 40)],
                          [0.95, hand([0.50, 0.4, 1.34], "point", 40)], [1.1, hand([0.46, 0.4, 1.40], "point", 40)]]}}]))

# ================================================================= s09
shots.append(shot("s09", ["n3", 0], ["otto_workshop", "otto", "water_barrel", "copper_hemispheres"], 34, 3.2,
    [[0.3, -3.3, 1.4], [0.5, -3.0, 1.3]],
    [[0.45, 1.0, 0.95], [0.55, 1.0, 0.95]],
    [{"asset": "otto_workshop", "name": "shop", "bench": [-1.8, 1.7], "bucket": [1.35, 0.95],
      "water": [[0, 0], [0.5, 0.0], [1.0, 0.25], [1.6, 0.5], [2.0, 0.6]]},
     {"asset": "copper_hemispheres", "name": "ball", "centre": [-1.9, 1.7, 2.1], "gap": 0.3, "show": 70, "bare": True},
     {"asset": "water_barrel", "name": "barrel", "at": [0.7, 1.2, 0], "pour_to": [1.35, 0.95, 0.3],
      "pump": [[0, 0], [0.45, 1], [0.85, 0], [1.3, 1], [1.7, 0], [2.1, 1]]},
     {"asset": "otto", "name": "otto", "at": [-0.15, 0.55, 0], "expressions": ["determined", "effort"],
      "cues": [[0, "determined"], [0.45, "effort"], [1.3, "determined"]],
      "bob": [[0, 0], [0.45, -0.05], [0.85, 0], [1.3, -0.05], [1.7, 0]], "facing": "right",
      "hands": {"left": hand("barrel.handle", "grip", 15, (0.0, -0.1)), "right": hand("barrel.handle", "grip", 15, (0.0, -0.1))}}]))

# ================================================================= s10
shots.append(shot("s10", ["n4", 0], ["otto_workshop", "otto", "water_barrel", "air_marks"], 32, 8.0,
    [orbit((1.05, 1.3, 1.0), 2.6, 6, 0.1), orbit((1.05, 1.3, 1.0), 2.4, 3, 0.1)],
    [[1.05, 1.3, 1.0], [1.05, 1.3, 1.0]],
    [{"asset": "otto_workshop", "name": "shop", "bench": [-1.8, 1.7]},
     {"asset": "water_barrel", "name": "barrel", "at": [0.6, 1.3, 0]},
     {"asset": "air_marks", "name": "marks",
      "drops": [{"at": f"barrel.crack_{k}_out", "to": f"barrel.crack_{k}_in", "start": 0.2 + 0.3 * k, "swell": 0.5, "fall": 0.8, "size": 0.06}
                for k in (1, 2, 3)],
      "bubbles": [{"at": f"barrel.crack_{k}_in", "rise": 0.3, "start": 0.7 + 0.25 * k, "count": 3, "stagger": 0.35, "size": 0.06, "life": 1.3, "seed": k}
                  for k in (1, 2, 3)]},
     {"asset": "otto", "name": "otto", "at": [1.55, 0.9, 0], "expressions": ["determined", "frown"],
      "cues": [[0, "determined"], [1.0, "frown"]], "facing": "left", "lean": [[0, -0.05], [1.0, -0.2]],
      "hands": {"left": hand("@hip", "fist"), "right": hand("@hip", "fist")}}]))

# ================================================================= s11
pump_keys = [[0, [2.2, 1.0, 0]], [0.9, [0.5, 0.8, 0]]]
shots.append(shot("s11", ["n6", 0], ["otto_workshop", "otto", "water_barrel", "vacuum_pump", "copper_hemispheres", "air_marks"], 40, 3.2,
    [orbit((0.7, 0.9, 1.0), 3.4, -8, -0.2), orbit((0.5, 0.9, 1.0), 3.2, 4, -0.2)],
    [[0.7, 0.9, 1.0], [0.5, 0.9, 1.0]],
    [{"asset": "otto_workshop", "name": "shop", "bench": [-1.6, 1.7]},
     {"asset": "copper_hemispheres", "name": "ball", "centre": [-1.7, 1.7, 2.0], "gap": 0.3, "show": 70, "bare": True},
     {"asset": "water_barrel", "name": "barrel", "at": [[0, [0.3, 0.9, 0]], [0.7, [-0.9, 1.3, 0]]]},
     {"asset": "vacuum_pump", "name": "pump", "at": [[0, [2.0, 1.0, 0]], [0.9, [0.55, 0.85, 0]]],
      "stroke": [[0, 0], [1.2, 0], [1.5, 1], [1.9, 0]]},
     {"asset": "air_marks", "name": "marks",
      "streams": [{"path": ["pump.exhaust_flap", "pump.exhaust_out", [1.35, 0.4, 0.85]], "count": 3, "size": 0.05, "start": 1.45, "end": 1.95, "period": 0.6}],
      "wisps": [{"box": [0.9, 0.5, 0.6, 1.4, 0.9, 0.95], "count": 3, "start": 1.4, "end": 2.2, "size": 0.3, "seed": 3, "drift": 0.3}]},
     {"asset": "otto", "name": "otto", "at": [0.0, 0.1, 0], "expressions": ["determined", "effort"],
      "cues": [[0, "determined"], [1.2, "effort"]], "facing": "right",
      "hands": {"left": [[0, hand("barrel.window", "open", 0, (0.0, 0.1))], [0.6, hand("barrel.window", "open", 0, (0.0, 0.1))], [0.9, hand("@hip", "fist")]],
                "right": [[0, hand("@hip", "fist")], [0.6, hand("@hip", "fist")], [0.95, hand("pump.handle", "grip", 0, (0.0, -0.1))]]}}]))
print("part 1")

# ================================================================= s12
shots.append(shot("s12", ["n7", 0], ["otto_workshop", "vacuum_pump", "air_marks", "otto"], 34, 3.5,
    [[0.45, -3.1, 1.1], [0.45, -3.1, 0.95]], [[0.45, 0.7, 1.0], [0.45, 0.7, 0.85]],
    [{"asset": "otto_workshop", "name": "shop", "bench": [-1.6, 1.7]},
     {"asset": "vacuum_pump", "name": "pump", "at": [0, 0.7, 0], "stroke": [[0, 0], [0.8, 1], [1.4, 1], [2.3, 0]]},
     {"asset": "air_marks", "name": "marks",
      "streams": [{"path": ["pump.inlet_out", "pump.inlet_flap", "pump.chamber"], "count": 4, "size": 0.05, "start": 0.1, "end": 0.95, "period": 0.7},
                  {"path": ["pump.chamber", "pump.exhaust_flap", "pump.exhaust_out"], "count": 4, "size": 0.05, "start": 1.5, "end": 2.4, "period": 0.7}]},
     {"asset": "otto", "name": "otto", "at": [0.95, 0.2, 0], "expressions": ["determined", "effort"],
      "cues": [[0, "determined"], [0.8, "effort"], [1.6, "determined"]], "facing": "left",
      "hands": {"left": hand("pump.handle", "grip", 180, (0.0, 0.0)), "right": hand("pump.handle", "grip", 180, (0.0, 0.0))}}]))

# ================================================================= s13
shots.append(shot("s13", ["n7", 10], ["otto_workshop", "vacuum_pump", "air_marks"], 50, 4.0,
    [[0.0, -1.2, 0.64], [0.03, -1.0, 0.64]], [[0.0, 0.7, 0.62], [0.0, 0.7, 0.62]],
    [{"asset": "otto_workshop", "name": "shop", "bench": [-1.6, 1.7]},
     {"asset": "vacuum_pump", "name": "pump", "at": [0, 0.7, 0], "stroke": [[0, 1], [0.8, 0], [1.4, 0], [1.9, 0.3]]},
     {"asset": "air_marks", "name": "marks",
      "streams": [{"path": ["pump.inlet_out", "pump.inlet_flap", "pump.chamber"], "count": 4, "size": 0.05, "start": 0.0, "end": 2.2, "period": 1.0, "bounce": 0.5},
                  {"path": ["pump.chamber", "pump.exhaust_flap", "pump.exhaust_out"], "count": 4, "size": 0.05, "start": 0.2, "end": 2.2, "period": 0.9}]}]))

# ================================================================= s14
# Over the shoulder and high: Otto at the left in profile, the big sheet and compass in the middle.
shots.append(shot("s14", ["n8", 0], ["otto_workshop", "otto", "vacuum_pump", "copper_hemispheres"], 35, 5.6,
    [[-0.3, -2.5, 2.1], [-0.4, -2.3, 2.0]],
    [[-0.3, 0.9, 0.98], [-0.35, 0.9, 0.98]],
    [{"asset": "otto_workshop", "name": "shop", "bench": [-0.2, 0.95], "sheet_at": [-0.05, 0.85],
      "sheet": [[0, "blank"], [1.0, "arc_1"], [1.17, "arc_2"], [1.31, "arc_3"], [1.6, "circle"], [1.9, "split"]],
      "compass": [[0, 0], [0.7, 0], [1.6, 340]]},
     {"asset": "vacuum_pump", "name": "pump", "at": [1.2, 1.7, 0], "stroke": 0.2},
     {"asset": "copper_hemispheres", "name": "ball", "centre": [-0.85, 1.2, 1.17], "gap": 0.1, "show": 60, "bare": True},
     {"asset": "otto", "name": "otto", "at": [-0.7, 0.35, 0], "expressions": ["proud_grin", "determined", "delight"],
      "cues": [[0, "proud_grin"], [0.7, "determined"], [1.9, "delight"]], "facing": "right", "lean": [[0, 0], [0.7, 0.1], [1.9, 0.0]],
      "hands": {"left": hand("@hip", "fist"),
                "right": [[0, hand("shop.compass_top", "grip", 20, (0.1, 0.1))], [1.6, hand("shop.compass_top", "grip", 20, (0.1, 0.1))],
                          [1.9, hand("shop.sheet", "point", 10, (0.1, 0.1))]]}}],
    ))
shots[-1]["place"][0]["contacts"] = [[-0.85, 1.2, 0.92, 0.7]]

# ================================================================= s15
shots.append(shot("s15", ["n8", 11], ["otto_workshop", "otto", "copper_hemispheres"], 45, 5.6,
    [orbit((0.0, 1.5, 1.2), 2.6, 0, 0.1), orbit((0.0, 1.5, 1.2), 3.4, 0, 0.1)],
    [[0.0, 1.5, 1.2], [0.0, 1.5, 1.2]],
    [{"asset": "otto_workshop", "name": "shop", "bench": [0.0, 1.3],
      "cord": {"a": [[0, [-0.4, 1.8, 0.95]], [1.1, [-0.4, 1.8, 0.95]], [1.5, [-0.28, 0.98, 1.17]]],
               "b": [[0, [-0.2, 1.8, 0.95]], [1.1, [-0.2, 1.8, 0.95]], [1.5, [0.28, 0.98, 1.17]]], "sag": 0.03}},
     {"asset": "copper_hemispheres", "name": "ball", "centre": [0.0, 1.3, 1.17], "gap": [[0, 0.5], [0.8, 0.5], [1.1, 0.0]], "show": [[0, 60], [0.8, 60], [1.1, 0]], "bare": True},
     {"asset": "otto", "name": "otto", "at": [0.0, 2.0, 0], "expressions": ["proud_grin", "eager"],
      "cues": [[0, "proud_grin"], [1.1, "eager"]], "facing": "front",
      "hands": {"left": [[0, hand("@hip", "fist")], [0.9, hand("@hip", "fist")], [1.4, hand("shop.cord_a", "grip", 0)]],
                "right": [[0, hand("@hip", "fist")], [0.9, hand("@hip", "fist")], [1.4, hand("shop.cord_b", "grip", 180)]]}}]))

# ================================================================= s16
SEAL = [[0, 0.15], [0.9, 0.15], [1.5, 0.0]]  # each half stands this far from the middle
shots.append(shot("s16", ["n9", 0], ["otto_workshop", "otto", "copper_hemispheres"], 38, 5.6,
    [[-0.6, -0.9, 2.3], [-0.1, -0.9, 2.3]],
    [[-0.15, 1.25, 1.2], [-0.15, 1.25, 1.2]],
    [{"asset": "otto_workshop", "name": "shop", "bench": [0.0, 1.0], "candle": [0.75, 1.1, 0.92], "sheet": "none",
      "flask": [-0.85, 1.0, 0.92], "contacts": [[0.0, 1.0, 0.92, 0.75]]},
     {"asset": "copper_hemispheres", "name": "ball", "centre": [[0, [0.0, 1.0, 1.32]], [0.9, [0.0, 1.0, 1.32]], [1.5, [0.0, 1.0, 1.17]]],
      "gap": SEAL, "roll": 90, "seal": True, "bare": True},
     {"asset": "otto", "name": "otto", "at": [-0.4, 1.9, 0], "expressions": ["determined", "calm_smile"],
      "cues": [[0, "determined"], [1.2, "calm_smile"]], "facing": "right", "lean": 0.03,
      "hands": {"left": [[0, hand([-0.27, 1.0, 1.2], "open", 0, (-0.05, -0.1))], [0.6, hand([-0.27, 1.0, 1.2], "open", 0, (-0.05, -0.1))],
                         [0.9, hand([-0.27, 1.0, 1.52], "grip", 0, (-0.05, -0.1))], [1.5, hand([-0.28, 1.0, 1.2], "grip", 0, (-0.05, -0.1))]],
                "right": [[0, hand([0.14, 0.8, 1.2], "point", 200, (0.1, -0.1))], [0.4, hand([0.12, 0.78, 1.2], "point", 200, (0.1, -0.1))],
                          [0.8, hand([-0.1, 0.78, 1.2], "point", 200, (0.1, -0.1))], [1.0, hand([0.27, 1.0, 1.52], "grip", 180, (0.1, -0.1))],
                          [1.5, hand([0.28, 1.0, 1.2], "grip", 180, (0.1, -0.1))]]}}]))

# ================================================================= s17
# The ball stands on a bench behind the pump, right over the lever's end, so that the hand that
# pumps can reach the tap without a stretched arm.
BALL17 = [0.2, 1.2, 1.17]
TAP17 = tap_point(BALL17, 0.338)
shots.append(shot("s17", ["n9", 7], ["otto_workshop", "otto", "copper_hemispheres", "vacuum_pump", "air_marks"], 40, 5.6,
    [[0.4, -3.4, 1.35], [0.4, -3.2, 1.3]],
    [[0.4, 0.9, 1.1], [0.4, 0.9, 1.1]],
    [{"asset": "otto_workshop", "name": "shop", "bench": [0.0, 1.25], "flask": [-0.65, 1.3, 0.92]},
     {"asset": "copper_hemispheres", "name": "ball", "centre": BALL17},
     {"asset": "vacuum_pump", "name": "pump", "at": [0.0, 0.55, 0], "hose_to": TAP17, "hose_radius": 0.05, "sag": 0.22,
      "stroke": [[0, 0], [0.3, 1], [0.7, 0], [1.1, 1], [1.5, 0]]},
     {"asset": "air_marks", "name": "marks",
      "streams": [{"path": ["pump.hose_end", "pump.hose_3", "pump.hose_2", "pump.hose_1", "pump.hose_start"], "count": 5, "size": 0.055, "start": 0.2, "end": 1.6, "period": 0.8}]},
     {"asset": "otto", "name": "otto", "at": [0.9, 0.15, 0], "expressions": ["effort", "delight"],
      "cues": [[0, "effort"], [1.5, "delight"]], "facing": "left",
      "bob": [[0, 0], [0.3, -0.05], [0.7, 0], [1.1, -0.05], [1.5, 0]],
      "hands": {"left": [[0, hand("pump.handle", "grip", 180, (0, 0))], [1.3, hand("pump.handle", "grip", 180, (0, 0))], [1.6, hand(TAP17, "grip", 180)]],
                "right": [[0, hand("pump.handle", "grip", 180)], [1.4, hand("pump.handle", "grip", 180)], [1.8, hand("@chop_up", "open", 90)]]}}]))

# ================================================================= field shots
FIELD = {"asset": "magdeburg_field", "name": "field"}
FA = ["magdeburg_field", "otto", "copper_hemispheres", "air_marks"]
def ring(centre, radius, count, y_off, inward=True, size=0.2, start=0.0, step=0.0, **extra):
    out = []
    for k in range(count):
        th = math.tau * k / count + math.pi / count
        at = [centre[0] + radius * math.cos(th), centre[1] + y_off, centre[2] + radius * math.sin(th)]
        ang = math.degrees(th) + (180 if inward else 0)
        out.append({"at": at, "angle": ang, "size": size, "start": start + step * k, **extra})
    return out

# s24
shots.append(shot("s24", ["n13", 2], FA, 35, 5.6,
    [orbit((0.0, 0.5, 1.1), 5.0, 0, 1.0), orbit((0.0, 0.5, 1.3), 7.0, 0, 3.0)], [[0.0, 0.5, 1.2], [0.0, 0.5, 1.2]],
    [{**FIELD, "trestle": [0.9, 0.6, 0.62]},
     {"asset": "copper_hemispheres", "name": "ball", "centre": [0.9, 0.6, 0.8]},
     {"asset": "air_marks", "name": "marks", "wisps": [{"box": [-3.0, -0.3, 0.2, 3.2, 3.5, 2.6], "count": 22, "start": 0.0, "size": 0.7, "seed": 4, "drift": 0.2}]},
     {"asset": "otto", "name": "otto", "at": [-0.8, 0.1, 0], "expressions": ["calm_smile", "delight"],
      "cues": [[0, "calm_smile"], [0.7, "delight"]], "facing": "front",
      "hands": {"left": [[0, hand("@rest", "fist")], [0.5, hand("@rest", "fist")], [0.9, hand("@wide", "open", 160, (-0.1, 0.1))]],
                "right": [[0, hand("@rest", "fist")], [0.5, hand("@rest", "fist")], [0.9, hand("@wide", "open", 20, (0.1, 0.1))]]}}]))

# s25
shots.append(shot("s25", ["n14", 3], FA, 38, 5.6,
    [orbit((-0.1, 0.3, 1.1), 5.0, -12, 0.4), orbit((-0.1, 0.3, 1.1), 5.0, 40, 0.4)], [[-0.1, 0.3, 1.1], [-0.1, 0.3, 1.1]],
    [{**FIELD, "trestle": [0.8, 0.5, 0.62]},
     {"asset": "copper_hemispheres", "name": "ball", "centre": [0.8, 0.5, 0.8]},
     {"asset": "air_marks", "name": "marks", "arrows": [
        {"at": [-0.05, 0.0, 2.2], "angle": -40, "size": 0.55, "start": 0.2, "from": [-0.65, 0.0, 2.8], "arrive": [0.2, 0.5]},
        {"at": [-1.45, 0.0, 1.0], "angle": 0, "size": 0.5, "start": 0.5, "from": [-2.1, 0.0, 1.0], "arrive": [0.5, 0.8]},
        {"at": [0.8, 0.0, 1.5], "angle": -90, "size": 0.45, "start": 0.8, "from": [0.8, 0.0, 2.2], "arrive": [0.8, 1.1]},
        {"at": [0.0, 0.0, 0.8], "angle": 0, "size": 0.4, "start": 1.1, "from": [-0.6, 0.0, 0.8], "arrive": [1.1, 1.4]},
        {"at": [1.6, 0.0, 0.8], "angle": 180, "size": 0.4, "start": 1.3, "from": [2.2, 0.0, 0.8], "arrive": [1.3, 1.6]},
        {"at": [0.8, 0.0, 0.15], "angle": 90, "size": 0.4, "start": 1.5, "from": [0.8, 0.0, -0.4], "arrive": [1.5, 1.8]}]},
     {"asset": "otto", "name": "otto", "at": [-0.8, 0.1, 0], "expressions": ["surprised", "determined"],
      "cues": [[0, "neutral"], [0.5, "frown"], [1.2, "determined"]], "facing": "front",
      "bob": [[0, 0], [0.4, 0], [0.6, -0.06], [1.0, 0]], "hands": {"left": hand("@hip", "fist"), "right": hand("@hip", "fist")}}]))

# s26
C26 = [0.12, -0.3, 1.0]
inner = [{**a, "size": [[0, 0.05], [0.5, 0.05], [1.2, 0.17]], "end": 99} for a in ring([C26[0], C26[1], C26[2]], 0.12, 6, 0.1, inward=False, size=0.1)]
outer = [a for a in ring(C26, 0.52, 6, -0.12, inward=True, size=0.2, start=0.1, step=0.1) if not (abs(a['at'][0] - C26[0]) < 0.2 and a['at'][2] > 1.2)]  # none over Otto's face
shots.append(shot("s26", ["n15", 0], FA, 45, 5.6,
    [orbit((0.1, -0.2, 1.15), 2.5, 0, 0.0), orbit((0.1, -0.2, 1.15), 1.9, 0, 0.0)], [[0.1, -0.2, 1.15], [0.1, -0.2, 1.15]],
    [FIELD,
     {"asset": "copper_hemispheres", "name": "ball", "centre": C26, "section": True},
     {"asset": "air_marks", "name": "marks",
      "dots": [{"box": [C26[0] - 0.14, C26[1] + 0.03, C26[2] - 0.14, C26[0] + 0.14, C26[1] + 0.17, C26[2] + 0.14], "count": 16, "size": 0.05, "seed": 2,
                "bump": [[0, 0], [0.5, 0], [0.8, 1], [1.7, 1]]}],
      "arrows": inner + outer},
     {"asset": "otto", "name": "otto", "at": [0.0, 0.0, 0], "expressions": ["eager", "raised_eyebrow"],
      "cues": [[0, "eager"], [0.9, "determined"]], "facing": "front",
      "hands": {"left": hand("ball.hold_left", "grip", 8, (0.11, 0.08)), "right": hand("ball.hold_right", "grip", 172, (0.11, 0.08))}}]))

# s27
C27 = [0.12, -0.3, 1.0]
inner27 = ring(C27, 0.12, 6, 0.1, inward=False, size=0.15)
outer27 = ring(C27, 0.45, 6, -0.12, inward=True, size=0.15)
shots.append(shot("s27", ["n15", 6], FA, 45, 5.6,
    [orbit((0.1, -0.2, 1.1), 2.8, 18, 0.05), orbit((0.1, -0.2, 1.1), 3.4, 14, 0.05)], [[0.1, -0.2, 1.1], [0.1, -0.2, 1.1]],
    [FIELD,
     {"asset": "copper_hemispheres", "name": "ball", "centre": C27, "section": True, "gap": [[0, 0], [0.5, 0.0], [0.8, 0.06], [1.2, 0.06], [1.45, 0]]},
     {"asset": "air_marks", "name": "marks",
      "dots": [{"box": [C27[0] - 0.14, C27[1] + 0.03, C27[2] - 0.14, C27[0] + 0.14, C27[1] + 0.17, C27[2] + 0.14], "count": 14, "size": 0.05, "seed": 5}],
      "arrows": inner27 + outer27},
     {"asset": "otto", "name": "otto", "at": [0.0, 0.0, 0], "expressions": ["calm_smile", "raised_eyebrow"],
      "cues": [[0, "calm_smile"], [0.8, "raised_eyebrow"], [1.2, "calm_smile"]], "facing": "front",
      "hands": {"left": hand("ball.hold_left", "grip", 8, (0.11, 0.08)),
                "right": [[0, hand("ball.hold_right", "grip", 172, (0.11, 0.08))], [0.8, hand("@shrug", "open")], [1.2, hand("@shrug", "open")], [1.45, hand("ball.hold_right", "grip", 172, (0.11, 0.08))]]}}]))

# s28
C28 = [-0.95, 0.3, 1.13]
T28 = tap_point(C28, 0.338)
shots.append(shot("s28", ["n16", 0], FA + ["vacuum_pump"], 31, 5.6,
    [orbit((-0.08, 0.3, 1.15), 4.0, 0, 0.1), orbit((-0.1, 0.3, 1.15), 3.6, 0, 0.1)], [[-0.08, 0.3, 1.15], [-0.1, 0.3, 1.15]],
    [{**FIELD, "trestle": [C28[0], C28[1], 0.95]},
     {"asset": "copper_hemispheres", "name": "ball", "centre": C28, "section": True},
     {"asset": "vacuum_pump", "name": "pump", "at": [-0.05, 0.35, 0], "hose_to": T28, "hose_radius": 0.03,
      "stroke": [[0, 0], [0.3, 1], [0.8, 0], [1.3, 1], [1.8, 0]]},
     {"asset": "air_marks", "name": "marks",
      "dots": [{"box": [C28[0] - 0.14, C28[1] + 0.03, C28[2] - 0.14, C28[0] + 0.14, C28[1] + 0.17, C28[2] + 0.14], "count": 13, "size": 0.05, "seed": 6,
                "leave": {"path": ["pump.hose_end", "pump.hose_3", "pump.hose_2", "pump.hose_1", "pump.hose_start"], "start": 0.3, "stagger": 0.12, "travel": 0.9, "keep": 3}}],
      "arrows": [{**a, "size": [[0, 0.16], [0.3, 0.16], [1.8, 0.0]]} for a in ring(C28, 0.12, 6, 0.1, inward=False, size=0.1)]},
     {"asset": "otto", "name": "otto", "at": [0.72, 0.15, 0], "expressions": ["determined", "effort"],
      "cues": [[0, "determined"], [0.3, "effort"], [1.5, "determined"]], "facing": "left",
      "bob": [[0, 0], [0.3, -0.05], [0.8, 0], [1.3, -0.05], [1.8, 0]],
      "hands": {"left": hand("pump.handle", "grip", 180), "right": hand("pump.handle", "grip", 180)}}]))

# s29
C29 = [0.0, 0.5, 1.1]
shots.append(shot("s29", ["n17", 0], ["magdeburg_field", "copper_hemispheres", "air_marks"], 50, 5.6,
    [orbit((0.0, 0.5, 1.1), 1.5, 4, 0.0), orbit((0.05, 0.5, 1.1), 1.2, -4, 0.0)], [[0.0, 0.5, 1.1], [0.0, 0.5, 1.1]],
    [{**FIELD, "trestle": [0.0, 0.5, 0.92]},
     {"asset": "copper_hemispheres", "name": "ball", "centre": C29, "section": True, "bare": True},
     {"asset": "air_marks", "name": "marks",
      "dots": [{"box": [C29[0] - 0.12, C29[1] + 0.05, C29[2] - 0.12, C29[0] + 0.12, C29[1] + 0.15, C29[2] + 0.12], "count": 3, "size": 0.06, "seed": 8, "jitter": 2.5,
                "bump": [[0, 0], [0.3, 1], [0.6, 0], [0.9, 1], [1.2, 0], [1.5, 1]]}],
      "arrows": [{**a, "size": 0.03} for a in ring(C29, 0.1, 3, 0.1, inward=False, size=0.03)] + ring(C29, 0.4, 5, -0.12, inward=True, size=0.3, start=0.0, step=0.1)}]))

# s30
C30 = [0.0, 0.5, 1.0]
arrows30 = []
for k, a in enumerate(ring(C30, 0.42, 8, -0.15, inward=True, size=0.3)):
    th = math.tau * k / 8 + math.pi / 8
    a["from"] = [C30[0] + 1.0 * math.cos(th), C30[1] - 0.15, C30[2] + 1.0 * math.sin(th)]
    a["arrive"] = [0.45, 0.68]
    arrows30.append(a)
shots.append(shot("s30", ["n17", 7], ["magdeburg_field", "copper_hemispheres", "air_marks"], 40, 5.6,
    [orbit((0.0, 0.5, 1.0), 3.0, 0, 0.0), orbit((0.0, 0.5, 1.0), 4.6, 0, 0.3)], [[0.0, 0.5, 1.0], [0.0, 0.5, 1.0]],
    [{**FIELD, "dust": [{"at": [0.0, 0.2, 0.75], "start": 0.62, "size": 0.9}]},
     {"asset": "copper_hemispheres", "name": "ball", "centre": C30, "ropes": 1.4, "gap": [[0, 0.012], [0.62, 0.0]], "knock": 0.65},
     {"asset": "air_marks", "name": "marks", "arrows": arrows30}]))
json.dump({"shots": rnd(shots)}, open(root / "shorts/story_01/shots_part_workshop.json", "w"), indent=1)
