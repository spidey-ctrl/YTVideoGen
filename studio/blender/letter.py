"""Asset: letter, paper and pen props drawn as cards, big and bold so that they read at a glance:
a folded sheet with a red wax seal, the same sheet half unfolded, fully open with lines of unreadable
squiggled handwriting, a printed page of dark type lines, a goose quill, and an ink pot with a quill in it.

Every entry places one item. Place settings (times in seconds from the start of the Shot; "keys" is one
value or [[seconds, value], ...]; items switch at their key):

    item     keys: "folded", "half", "open", "printed", "quill", "inkpot", "inkpot_empty" (no quill in it) or "inkwell" (a clear glass
             well of black ink with a brass neck). Keys unfold a letter in place.
             "pen" with `pen` (keys 0..1): three lines written left to right; <name>.nib follows the writing.
             A "quill" with "point": true stands its point at `at` (e.g. "page.nib") and publishes
             <name>.grip `grip_at` (0.3) of the way up it, for a writing hand
             "page_a" / "page_b" (6 or 7 big lines) and "write_1" .. "write_14" (that many half lines: keys make the
             writing appear line by line)
    at       keys: [x, y, z], where the held spot of the item is (default 0, 0, 0). A hand that holds it goes
             to <name>.grip, so give `at` the same points as the hand's keys
    hold     which spot of a sheet `at` is: "left" (the middle of its left edge, default), "right", "top",
             "bottom" or "centre". A quill is held a quarter up from its point and a pot at its base
    size     scale (default 1): sheets are 0.34 m by 0.44 m open, a quill 0.46 m, the pot 0.35 m
    roll     keys: degrees clockwise in the picture (0 upright)
    lean     keys: degrees its top leans away from the camera: 0 stands facing the camera, 90 lies flat
             on a table (the bottom edge toward the viewer), about 55 sits on a reading stand
    turn     keys: degrees it is turned about the upright axis, as seen from above (default 0)

It publishes empties, updated every frame, for hands and for other assets: <name>.grip (the held spot),
<name>.edge_left, <name>.edge_right, <name>.top, <name>.bottom (the middle of each edge), <name>.centre, and
<name>.seal (the wax seal of a folded sheet). Two hands can hold one sheet by edge_left and edge_right
with the hands at "angle": 0. A hand that holds a sheet closes on its edge, as on a stick.
"""

import math

import bpy  # noqa: F401
from mathutils import Matrix, Vector

import common as c

# Pixels in each drawing, and 2000 px to the metre.
SIZES = {"folded": (520, 360), "half": (680, 600), "open": (680, 880), "printed": (680, 880), "quill": (200, 920),
         "inkpot": (320, 700), "inkpot_empty": (320, 700), "inkwell": (400, 400), "page_a": (680, 880), "page_b": (680, 880),
         **{f"write_{n}": (680, 880) for n in range(1, 15)}, "pen": (680, 880)}
PEN_STEPS, PEN_LINES = 48, 3
PER_METRE = 2000.0
# Fractions of the card (from the left, from the bottom) where each held spot is.
SPOTS = {"left": (0.0, 0.5), "right": (1.0, 0.5), "top": (0.5, 1.0), "bottom": (0.5, 0.0), "centre": (0.5, 0.5)}
ITEM_SCALE = {"inkpot": 0.5, "inkpot_empty": 0.5, "inkwell": 0.5}


def build(textures, place):
    name = place.get("name", "letter")
    materials = {}

    def drawn(item):
        if item not in materials:
            materials[item] = c.image_material(f"{name}_{item}", textures / f"letter_{item}.png", flat=True)
        return materials[item]

    root = c.empty(f"{name}_root")
    card = c.card(f"{name}_card", 1.0, 1.0, drawn("open"), root)
    card.visible_shadow = False
    labels = ("grip", "edge_left", "edge_right", "top", "bottom", "centre", "seal", "nib")
    marks = {label: c.empty(f"{name}.{label}") for label in labels}

    def animate(view):
        t, camera = view["t"], view["camera"]
        item = c.track(place.get("item", "open"), t)
        written = min(1.0, max(0.0, c.track(place.get("pen", 0.0), t)))
        px, py = SIZES[item]
        size = place.get("size", 1.0) * ITEM_SCALE.get(item, 1.0)
        w, h = px / PER_METRE * size, py / PER_METRE * size
        card.data.materials[0] = drawn(f"pen_{round(written * PEN_STEPS):02d}" if item == "pen" else item)
        for vertex, (u, v) in zip(card.data.vertices, ((0, 0), (1, 0), (1, 1), (0, 1))):
            vertex.co = ((u - 0.5) * w, 0, (v - 0.5) * h)
        card.data.update()

        spec_at = place.get("at", (0, 0, 0))
        # opt-in: the name of another entry's empty, e.g. "page.nib" (that entry is placed first)
        at = bpy.data.objects[spec_at].location.copy() if isinstance(spec_at, str) else Vector(c.track(spec_at, t))
        if item == "quill":
            spot = (0.5, 0.022 if place.get("point") else 0.22)  # point: `at` is where the nib touches
        elif item in ("inkpot", "inkpot_empty", "inkwell"):
            spot = (0.5, 0.06)
        else:
            spot = SPOTS[place.get("hold", "left")]
        anchor = Vector(((spot[0] - 0.5) * w, 0, (spot[1] - 0.5) * h))
        yaw = math.atan2(camera.x - at.x, -(camera.y - at.y)) + math.radians(c.track(place.get("turn", 0.0), t))
        lean = math.radians(c.track(place.get("lean", 0.0), t))
        roll = math.radians(c.track(place.get("roll", 0.0), t))
        local = Matrix.Rotation(-lean, 4, "X") @ Matrix.Rotation(roll, 4, "Y")
        root.matrix_world = Matrix.Translation(at) @ Matrix.Rotation(yaw, 4, "Z") @ local @ Matrix.Translation(-anchor)

        def where(u, v):
            return root.matrix_world @ Vector(((u - 0.5) * w, 0, (v - 0.5) * h))

        marks["grip"].location = where(0.5, place.get("grip_at", 0.3)) if item == "quill" and place.get("point") else at
        if item == "pen":  # where the nib is now: the end of what is written
            done = written * PEN_LINES
            line_no = min(PEN_LINES - 1, int(done))
            x = 80 + 520 * min(1.0, done - line_no)
            y = 190 + 170 * line_no + 22 * math.sin(x * 0.09)
            marks["nib"].location = where(x / 680, 1 - y / 880) + Vector((0, 0, 0.004))
        for label, (u, v) in (("edge_left", (0.0, 0.5)), ("edge_right", (1.0, 0.5)), ("top", (0.5, 1.0)),
                              ("bottom", (0.5, 0.0)), ("centre", (0.5, 0.5))):
            marks[label].location = where(u, v)
        marks["seal"].location = where(0.5, 0.38 if item == "folded" else 0.77)
        return None

    return animate
