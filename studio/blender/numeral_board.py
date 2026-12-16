"""Asset: numeral_board, an ink-outlined wooden board on a post with a big painted numeral, and the red painted cross that
is this Story's "didn't" mark, which stamps on with a thump and a puff of dust. A drawn card that always faces the camera.

Place settings (times in seconds from the start of the Shot; "keys" is one value or [[seconds, value], ...]):

    item     keys: "1", "2" or "3" (a big white numeral on a dark board), "squares" (three empty painted squares in a row)
             or "slate" (a slate in a frame with a chalked 1890, no post). Default "1"
    at       keys: [x, y, z], where the foot of the post stands (the middle of the slate's bottom edge); default [0, 0, 0]
    size     scale (default 1): the board is 0.82 m wide on a post 1.5 m tall in all, the slate 0.8 m wide
    crosses  a list of {"at": second, "u": 0..1 across the board face, "v": 0..1 up it, "size": 1.0}: a red cross
             stamped there at that second (it lands with a thump, the board jolts and dust puffs). With "squares",
             "u" is 0.2, 0.5 and 0.8 for the three squares
    tall     true (numerals only): a tall board with a much bigger numeral, on a short post
    tilt     degrees: lean the whole board, clockwise in the picture (default 0)

It publishes empties updated every frame: <name>.board (the middle of the face), <name>.edge_left and <name>.edge_right
(the middle of each side of the board, where a fist can rest on it) and <name>.foot (the post's foot).
"""

import math

import bpy  # noqa: F401  (the rig runs inside Blender)
from mathutils import Matrix, Vector

import common as c

PER_METRE = 1000.0
CARD = (900, 1500)
BOARD = (40, 50, 860, 700)  # the framed board in the card's pixels (left, top, right, bottom); y down
FACE = (84, 94, 816, 656)   # its painted face
TALL_BOARD = (40, 40, 860, 1280)
TALL_FACE = (84, 84, 816, 1236)
SLATE = (800, 560)
SLATE_FACE = (52, 50, 748, 510)
STAMP_SECONDS = 0.12
DUST_SECONDS = 0.45


def build(textures, place):
    name = place.get("name", "board")
    materials = {}

    def drawn(file):
        if file not in materials:
            materials[file] = c.image_material(f"{name}_{file}", textures / f"numeral_board_{file}.png", flat=True)
        return materials[file]

    root = c.empty(f"{name}_root")
    card = c.card(f"{name}_card", 1.0, 1.0, drawn("board_1"), root)
    card.visible_shadow = False
    crosses = place.get("crosses") or []
    stamps = []
    for k, spec in enumerate(crosses):
        mark = c.card(f"{name}_cross{k}", 0.4, 0.4, drawn("cross"), root)
        mark.visible_shadow = False
        puffs = []
        for j in range(3):
            puff = c.card(f"{name}_dust{k}{j}", 0.3, 0.3, drawn("dust"), root)
            puff.visible_shadow = False
            puffs.append(puff)
        stamps.append((spec, mark, puffs))
    labels = ("board", "edge_left", "edge_right", "foot")
    marks = {label: c.empty(f"{name}.{label}") for label in labels}

    def animate(view):
        t, camera = view["t"], view["camera"]
        item = str(c.track(place.get("item", "1"), t))
        slate = item == "slate"
        size = float(place.get("size", 1.0))
        px, py = SLATE if slate else CARD
        w, h = px / PER_METRE * size, py / PER_METRE * size
        tall = bool(place.get("tall"))
        card.data.materials[0] = drawn("slate" if slate else f"board_{item}_tall" if tall else f"board_{item}")
        for vertex, (u, v) in zip(card.data.vertices, ((0, 0), (1, 0), (1, 1), (0, 1))):
            vertex.co = ((u - 0.5) * w, 0, v * h)  # the foot is at the root's origin
        card.data.update()

        at = Vector(c.track(place.get("at", (0, 0, 0)), t))
        yaw = math.atan2(camera.x - at.x, -(camera.y - at.y))
        # The thump of a stamp: the board dips and shivers.
        jolt = 0.0
        for spec, _, _ in stamps:
            dt = t - spec["at"] - STAMP_SECONDS
            if 0 <= dt < 0.4:
                jolt += math.exp(-dt * 14) * math.sin(dt * 55)
        tilt = math.radians(float(place.get("tilt", 0.0)))
        root.matrix_world = (Matrix.Translation(at + Vector((0, 0, -0.006 * abs(jolt) * size))) @ Matrix.Rotation(yaw, 4, "Z")
                             @ Matrix.Rotation(tilt + 0.012 * jolt, 4, "Y"))

        def on_card(x, y):
            return Vector(((x / px - 0.5) * w, -0.01, (1 - y / py) * h))

        l, t_, r, b = SLATE_FACE if slate else TALL_FACE if tall else FACE
        fl, ft, fr, fb = (0, 0, SLATE[0], SLATE[1]) if slate else TALL_BOARD if tall else BOARD
        marks["board"].location = root.matrix_world @ on_card((fl + fr) / 2, (ft + fb) / 2)
        marks["edge_left"].location = root.matrix_world @ on_card(fl, (ft + fb) / 2)
        marks["edge_right"].location = root.matrix_world @ on_card(fr, (ft + fb) / 2)
        marks["foot"].location = at

        for spec, mark, puffs in stamps:
            dt = t - spec["at"]
            u, v = spec.get("u", 0.5), spec.get("v", 0.5)
            spot = on_card(l + (r - l) * u, t_ + (b - t_) * (1 - v))
            if dt < 0:
                mark.hide_render = True
                for puff in puffs:
                    puff.hide_render = True
                continue
            mark.hide_render = False
            grow = c.ease(min(1.0, dt / STAMP_SECONDS))
            scale = spec.get("size", 1.0) * size * (1.0 + 0.9 * (1 - grow))
            mark.location = spot + Vector((0, -0.01, 0))
            mark.scale = (scale, scale, scale)
            for j, puff in enumerate(puffs):
                after = dt - STAMP_SECONDS
                if after < 0 or after > DUST_SECONDS:
                    puff.hide_render = True
                    continue
                puff.hide_render = False
                q = after / DUST_SECONDS
                side = (-1, 0, 1)[j]
                s = spec.get("size", 1.0) * size * (0.22 + 0.4 * q) * (1.0 - 0.6 * q * q)
                puff.location = spot + Vector((side * (0.1 + 0.18 * q) * spec.get("size", 1.0) * size, -0.02 - 0.01 * j,
                                               -0.05 * size + 0.08 * q * size))
                puff.scale = (s, s, s)
        return None

    return animate
