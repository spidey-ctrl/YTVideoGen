# Each entry: "real" (what goes in shots_part_people.json) and "scratch" (adds a stand-in set where none exists).
def add(sid, assets, cam, look, f, fs, place, standin=None):
    fr = next(s for s in plan if s['id'] == sid)['from']
    real = {"id": sid, "from": fr, "assets": assets, "focal_mm": f, "f_stop": fs, "cam": cam, "look": look, "place": place}
    scratch = dict(real)
    if standin:
        scratch["assets"] = assets + ["magdeburg_field"]
        scratch["place"] = [FIELD] + place
    mine[sid] = {"real": real, "scratch": scratch}

def hd(to, pose, angle=None, elbow=None):
    d = {"to": to, "pose": pose}
    if angle is not None: d["angle"] = angle
    if elbow: d["elbow"] = elbow
    return d

# ---- s06: scholar marches in, shakes his head and claps the book shut; Otto in the foreground ----
add("s06", ["otto", "scholar"],
    [[0.6, -3.7, 1.2], [0.3, -3.3, 1.15]], [[0.7, 0.3, 1.3], [0.1, -0.4, 1.15]], 30, 2.8,
    [{"asset": "otto", "name": "otto", "expressions": ["neutral"], "at": [0.1, -0.8, 0],
      "cues": [[0.0, "neutral"], [1.2, "raised_eyebrow"], [1.55, "surprised"]],
      "facing": "right",
      "hands": {"left": [[0, body(0.25, 0.9, "grip", 20, [0.1, 0.0])]], "right": [[0, body(0.4, 0.9, "open")], [1.2, body(0.5, 1.05, "open")]]}},
     {"asset": "scholar", "name": "scholar", "expressions": ["neutral"],
      "at": [[0, [1.9, 1.2, 0]], [1.1, [0.85, 0.3, 0]]], "march": [[0, 1], [1.0, 1], [1.2, 0]],
      "cues": [[0, "neutral"], [0.47, "scoff"], [1.0, "indignant"]],
      "facing": [[0, "left"], [1.2, "front"]],
      "tilt": [[0.0, 0.0], [0.5, 0.08], [0.7, -0.08], [0.9, 0.06], [1.1, -0.04], [1.3, 0.0]],
      "hands": {"left": [[0, body(0.2, 0.92, "cup", 10, [0.14, -0.1])]],
                "right": [[0, body(0.28, 0.7, "fist")], [0.9, body(0.28, 0.7, "fist")],
                          [1.15, {"to": "@book", "pose": "open", "angle": 80}], [1.3, {"to": "@book", "pose": "open", "angle": 80}],
                          [1.6, body(0.45, 0.7, "open")]]},
      "book": {"hand": "left", "at": [-0.1, 0.03, 0.15], "open": [[0, 1.0], [0.9, 1.0], [1.15, 0.0]]}}], standin=True)

# ---- s07: close-up, raised finger on 'never', slaps the book on 'it' ----
add("s07", ["scholar"],
    [[0.4, -2.4, 0.9], [0.2, -1.9, 0.95]], [[0.0, 0.0, 1.3], [0.0, 0.0, 1.3]], 62, 2.8,
    [{"asset": "scholar", "name": "scholar", "expressions": ["indignant"], "at": [0, 0, 0],
      "cues": [[0, "scoff"], [0.35, "indignant"], [0.95, "astonished"], [1.25, "indignant"]],
      "tilt": [[0.0, 0.0], [0.55, -0.06], [0.7, 0.05], [1.3, -0.05], [1.45, 0.0]],
      "lean": [[0.0, 0.0], [0.6, -0.04], [0.8, 0.0], [1.3, 0.06], [1.45, 0.0]],
      "hands": {"left": [[0, body(0.18, 0.9, "cup", 10, [0.14, -0.1])]],
                "right": [[0, body(0.4, 1.0, "fist")], [0.3, body(0.28, 1.72, "point", 88, [0.1, 0.1])],
                          [0.75, body(0.28, 1.72, "point", 88, [0.1, 0.1])], [1.1, {"to": "@book", "pose": "open", "angle": 70}],
                          [1.3, {"to": "@book", "pose": "open", "angle": 70}], [1.6, body(0.4, 1.0, "open")]]},
      "book": {"hand": "left", "at": [-0.1, 0.03, 0.15], "tilt": 10}}], standin=True)

# ---- s22: peering over the ball; jaw drops, lifts his spectacles, starts to ask ----
add("s22", ["scholar", "copper_hemispheres"],
    [[-0.45, -2.6, 0.75], [-0.1, -1.55, 0.95]], [[-0.2, -0.2, 0.85], [0.1, 0.3, 1.3]], 50, 2.8,
    [{"asset": "copper_hemispheres", "name": "ball", "centre": [-0.25, -0.1, 0.8], "gap": [[0, 0.0], [0.3, 0.003], [0.5, 0.0], [0.8, 0.003], [1.0, 0.0]],
      "yaw": -50, "bare": True},
     {"asset": "scholar", "name": "scholar", "expressions": ["astonished"], "at": [0.15, 0.55, 0],
      "cues": [[0, "neutral"], [0.3, "astonished"], [0.85, "peering"], [1.3, "baffled"]],
      "tilt": [[0, 0.0], [0.5, 0.07], [1.2, -0.05]], "lean": [[0, 0.0], [0.5, -0.06], [1.2, -0.03]],
      "bob": [[0, 0.0], [0.4, -0.05], [1.0, 0.0]],
      "hands": {"left": [[0, body(0.3, 0.8, "fist")]],
                "right": [[0, body(0.4, 0.9, "fist")], [0.6, body(0.3, 1.5, "point", 110, [0.1, 0.0])],
                          [1.0, body(0.3, 1.5, "point", 110, [0.1, 0.0])], [1.3, body(0.4, 1.0, "open")]]}}], standin=True)

# ---- s23: baffled close-up, points back at the ball, scratches his head under his cap ----
add("s23", ["scholar", "copper_hemispheres"],
    [[-1.1, -2.0, 1.2], [1.0, -2.1, 1.3]], [[0.0, 0.0, 1.25], [0.0, 0.0, 1.25]], 62, 2.8,
    [{"asset": "copper_hemispheres", "name": "ball", "centre": [-0.35, 1.0, 0.8], "bare": True, "yaw": -50},
     {"asset": "scholar", "name": "scholar", "expressions": ["baffled"], "at": [0, 0, 0],
      "cues": [[0, "baffled"], [0.7, "neutral"], [1.0, "baffled"]],
      "facing": [[0, "left"], [0.7, "front"], [1.1, "right"]],
      "tilt": [[0.0, 0.14], [0.7, -0.14], [1.0, 0.12], [1.5, -0.1]],
      "hands": {"left": [[0, body(0.45, 1.3, "point", 150, [0.15, 0.1])], [0.65, body(0.45, 1.3, "point", 150, [0.15, 0.1])], [0.95, body(0.2, 1.0, "fist")]],
                "right": [[0, body(0.25, 0.9, "fist")], [0.6, body(0.3, 1.6, "open", 120, [0.1, 0.0])], [0.8, body(0.34, 1.72, "open", 130, [0.12, 0.0])],
                          [1.0, body(0.3, 1.64, "open", 120, [0.1, 0.0])], [1.3, body(0.34, 1.72, "open", 130, [0.12, 0.0])]]}}], standin=True)

# ---- s24: whole field; scholar turns on the spot to look at the air (Otto spreads his arms) ----
add("s24", ["magdeburg_field", "otto", "scholar", "copper_hemispheres"],
    [[0.2, -5.8, 3.0], [0.2, -8.2, 5.0]], [[0.0, 0.4, 1.0], [0.0, 0.4, 0.9]], 32, 5.6,
    [FIELD,
     {"asset": "copper_hemispheres", "name": "ball", "centre": [0.0, 0.5, 0.8], "bare": True, "yaw": -50},
     {"asset": "otto", "name": "otto", "expressions": ["proud_grin"], "at": [-1.2, 0.0, 0],
      "cues": [[0, "neutral"], [0.7, "delight"]],
      "hands": {"left": [[0, body(0.3, 0.7, "fist")], [0.6, body(0.8, 1.45, "open", 150)]], "right": [[0, body(0.3, 0.7, "fist")], [0.6, body(0.8, 1.45, "open", 30)]]}},
     {"asset": "scholar", "name": "scholar", "expressions": ["astonished"], "at": [1.2, 0.4, 0],
      "cues": [[0, "baffled"], [0.9, "astonished"]],
      "facing": [[0, "left"], [0.5, "front"], [1.0, "right"]],
      "hands": {"left": [[0, body(0.2, 0.9, "fist")]], "right": [[0, body(0.2, 0.9, "fist")], [0.8, body(0.5, 1.5, "point", 70)]]}}], standin=None)

# ---- s25: medium wide, ball between the two men, air pressing from every side ----
add("s25", ["magdeburg_field", "otto", "scholar", "copper_hemispheres"],
    [[-1.6, -4.4, 1.2], [1.4, -4.4, 1.3]], [[0.0, 0.3, 1.0], [0.0, 0.3, 1.0]], 32, 5.6,
    [FIELD,
     {"asset": "copper_hemispheres", "name": "ball", "centre": [0.0, 0.3, 0.8], "bare": True, "yaw": -50},
     {"asset": "otto", "name": "otto", "expressions": ["neutral"], "at": [-0.9, 0.2, 0],
      "cues": [[0, "neutral"], [1.0, "determined"], [1.5, "surprised"]],
      "bob": [[0, 0], [1.0, 0.0], [1.15, -0.05], [1.4, 0.0]], "facing": "right",
      "hands": {"left": [[0, body(0.3, 0.7, "fist")]], "right": [[0, body(0.3, 0.7, "fist")], [1.0, body(0.3, 1.8, "open", 100)]]}},
     {"asset": "scholar", "name": "scholar", "expressions": ["baffled"], "at": [0.9, 0.3, 0], "facing": "left",
      "cues": [[0, "baffled"], [1.2, "astonished"]],
      "lean": [[0, 0.0], [1.2, 0.0], [1.4, 0.07], [1.8, 0.0]],
      "hands": {"left": [[0, body(0.3, 0.9, "fist")]], "right": [[0, body(0.2, 0.9, "fist")]]}}], standin=None)

# ---- s31: "Can I try?" She tugs off her cap and points at the tap ----
TAP = [-0.276, -0.145, 0.84]
add("s31", ["magdeburg_field", "child", "copper_hemispheres"],
    [[0.1, -2.3, 0.75], [0.12, -2.2, 0.8]], [[0.05, 0.0, 0.58], [0.1, 0.0, 0.64]], 62, 2.8,
    [FIELD, {"asset": "copper_hemispheres", "name": "ball", "centre": [-0.34, 0.1, 0.65], "yaw": -50},
     {"asset": "child", "name": "child", "expressions": ["curious"], "at": [0.22, -0.1, 0],
      "cues": [[0, "curious"], [0.5, "neutral"], [0.7, "curious"], [1.1, "beaming"]],
      "cap": [[0, "on"], [0.3, "right"], [1.3, "right"]],
      "facing": [[0, "left"], [0.6, "front"]],
      "tilt": [[0, 0.0], [0.4, 0.1], [0.8, -0.08], [1.2, 0.05]],
      "bob": [[0, 0], [0.4, 0.03], [0.8, 0.0]],
      "hands": {"right": [[0, body(0.2, 0.55, "fist")], [0.2, body(0.25, 1.0, "grip", 100)], [0.5, body(0.3, 0.9, "grip", 60)]],
                "left": [[0, body(0.2, 0.5, "fist")], [0.7, body(0.3, 0.55, "fist")], [0.9, hd(TAP, "point", 170, [0.05, 0.05])]]}}])

# ---- s32: both hands twist the tap, tongue out; air rushes in and her hair blows toward it ----
add("s32", ["magdeburg_field", "child", "copper_hemispheres"],
    [[-1.1, -2.9, 0.8], [-0.9, -2.5, 0.82]], [[-0.15, 0.0, 0.66], [-0.15, 0.0, 0.7]], 62, 2.8,
    [FIELD, {"asset": "copper_hemispheres", "name": "ball", "centre": [-0.34, 0.1, 0.65], "yaw": -50,
             "tap": [[0, 0.0], [0.9, 0.0], [1.2, 1.0]]},
     {"asset": "child", "name": "child", "expressions": ["concentrating"], "at": [-0.05, -0.3, 0],
      "cues": [[0, "concentrating"], [1.1, "curious"]],
      "facing": "right", "wind": [[0, 0.0], [1.1, 0.0], [1.3, 1.0]], "wind_dir": "left",
      "tilt": [[0, -0.05], [0.8, 0.06]], "bob": [[0, 0], [0.5, -0.02]],
      "hands": {"left": [[0, hd(TAP, "grip", 20, [0.08, -0.05])]], "right": [[0, hd([-0.22, -0.145, 0.76], "grip", 10, [0.1, -0.1])]]}}])

# ---- s33: the seam cracks; tired horses (not here), Otto folds his arms, the scholar's book slips ----
add("s33", ["magdeburg_field", "child", "copper_hemispheres", "otto", "scholar"],
    [[0.9, -3.0, 0.35], [0.3, -2.4, 0.5]], [[0.4, 2.0, 1.3], [-0.1, 0.0, 0.7]], 32, 4.0,
    [FIELD, {"asset": "copper_hemispheres", "name": "ball", "centre": [-0.34, 0.1, 0.65], "yaw": -50,
             "gap": [[0, 0.0], [0.3, 0.0], [0.6, 0.012]], "tap": 1.0},
     {"asset": "child", "name": "child", "expressions": ["beaming"], "at": [0.1, -0.4, 0],
      "cues": [[0, "concentrating"], [0.5, "beaming"]], "facing": "left", "wind": [[0, 1.0], [0.8, 0.0]], "wind_dir": "left",
      "hands": {"left": [[0, hd(TAP, "grip", 20, [0.08, -0.05])], [0.8, body(0.3, 0.55, "open")]], "right": [[0, hd([-0.22, -0.145, 0.76], "grip", 10, [0.1, -0.1])], [0.8, body(0.3, 0.55, "open")]]}},
     {"asset": "otto", "name": "otto", "expressions": ["proud_grin"], "at": [-0.8, 0.8, 0],
      "cues": [[0, "calm_smile"], [0.7, "proud_grin"]],
      "hands": {"left": [[0, {"to": "@folded", "pose": "fist"}]], "right": [[0, {"to": "@folded", "pose": "fist"}]]}},
     {"asset": "scholar", "name": "scholar", "expressions": ["baffled"], "at": [0.95, 0.8, 0],
      "cues": [[0, "baffled"], [0.7, "astonished"]],
      "hands": {"left": [[0, body(0.2, 0.95, "cup", 10, [0.14, -0.1])], [0.9, body(0.35, 0.8, "open", 20)]],
                "right": [[0, body(0.28, 0.7, "fist")], [0.9, body(0.4, 1.0, "open", 60)]]},
      "book": {"hand": "left", "at": [-0.1, 0.03, 0.15], "drop": 0.9}}])

# ---- s34: she lifts the halves apart and beams, then peeks into one bowl ----
G = 0.42
add("s34", ["magdeburg_field", "child", "copper_hemispheres"],
    [[0.0, -3.2, 1.0], [0.0, -3.9, 1.05]], [[0.0, -0.5, 0.88], [0.0, -0.5, 0.9]], 40, 2.8,
    [FIELD, {"asset": "copper_hemispheres", "name": "ball", "centre": [0.0, -0.45, 0.9], "bare": True,
             "gap": [[0, 0.1], [0.5, G], [1.5, G], [1.8, 0.3]], "show": [[0, 40], [0.5, 90]]},
     {"asset": "child", "name": "child", "expressions": ["beaming"], "at": [0.0, -0.5, 0],
      "cues": [[0, "curious"], [0.5, "beaming"], [1.4, "curious"]],
      "tilt": [[0, 0.0], [0.8, 0.05], [1.4, -0.05], [1.8, 0.1]],
      "hands": {"left": [[0, body(0.3, 0.7, "cup", 170)], [0.5, body(0.52, 0.85, "cup", 120, [0.1, 0.0])]],
                "right": [[0, body(0.3, 0.7, "cup", 10)], [0.5, body(0.52, 0.85, "cup", 60, [0.1, 0.0])]]}}])
