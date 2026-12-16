"""Asset: gentleman, a generic 18th-century man in franklin's ink-outlined style, on the same puppet rig
(scholar.rig), in costumes chosen per Shot:

    pringle     plain green coat, powdered white wig with side rolls, long face (not brown: Franklin wears brown)
    brownrigg   dark blue coat, round black hat, broad ruddy face
    grey        slate coat and a grey wig, for the seated men of the Royal Society
    minister    long pale face under a plain black hat, white side hair, heavy white brows, black coat
    bishop      plain long plum robe, cream stole, small chest cross, plain round cap over white side hair (no mitre)
    dutch_captain  dark navy coat, red waistcoat, broad flat black hat, weathered ruddy face
    rayleigh    Lord Rayleigh in 1890: plain dark suit, high stiff white collar and cuffs, full moustache, short dark hair, no wig
    judge_a, judge_b, judge_c, judge_d   four different Royal Society men: round/white wig/burgundy, long/brown wig/green,
                ruddy/grey wig/spectacles/charcoal, ginger wig/mustard

Place settings are franklin's (times in seconds from the start of the Shot; "keys" means one value or
[[seconds, value], ...]):

    costume     "pringle" (default), "brownrigg" or "grey"
    seated      true: he sits (hips at 0.53 m instead of 0.66), his legs and shoes are left out, so something in
                front of him (a desk, a bench, a lectern) has to hide his lap. "at" is the floor under the seat
    at, march, facing, lean, bob, tilt, cues   as franklin; facing also takes profile_right / profile_left
    hands       {"left": keys, "right": keys}: {"to": point | object name (e.g. "letter.edge_left") | "@preset",
                "pose": grip|cup|point|open|fist, "angle", "elbow", "body"}; presets @rest @hip @point @chop_up
                @chop_down @wide @folded @shrug @chest @chin @brow (lowered with him when he sits)

Expressions: neutral, listening (eyes to the side, brows up), intent (brows pulled down, eyes narrowed), surprised
(wide eyes, brows high, mouth open), reading (eyes down), smile, blink. Nobody speaks in his Shots.
"""

import bpy  # noqa: F401  (the rig runs inside Blender)

import franklin
import scholar

SLEEVES = {"pringle": "3e624e", "brownrigg": "283c7e", "grey": "4c4c5c", "minister": "24222c", "judge_a": "742a36",
           "bishop": "5c3a68", "dutch_captain": "1e2840", "judge_b": "365844", "judge_c": "2c2c36", "judge_d": "806428", "rayleigh": "26262e"}
SIT_DROP = 0.13


def build(textures, place):
    costume = place.get("costume", "pringle")
    spec = {**franklin.FRANKLIN, "prefix": f"gentleman_{costume}", "sleeve_color": SLEEVES[costume]}
    extras = None
    if place.get("seated"):
        spec["hips"] = franklin.FRANKLIN["hips"] - SIT_DROP
        spec["legs"] = None
        spec["presets"] = {k: (x, z - SIT_DROP) for k, (x, z) in franklin.FRANKLIN["presets"].items()}
        name = place["name"]

        def extras(ctx):
            for i in range(2):  # shoes belong to a standing man
                bpy.data.objects[f"{name}_shoe{i}"].hide_render = True
            return None, None

    return scholar.rig(textures, {**place}, spec, extras)
