"""Asset: a wooden water barrel with a brass hand pump on its lid, and a framed cut-away window in
its front that shows the stave wall in section (outside air at the left, the wall with three
cracks through it, the water inside at the right).

Standing on the floor at "at", the window faces -y (the camera's side), the pump's handle reaches to
screen left and its spout to screen right. Place settings (times are seconds from the start of the
Shot; "keys" means one value or [[seconds, value], ...]):

    at       keys: [x, y, z] where the middle of the barrel's foot stands on the floor
    yaw      keys: degrees the whole barrel is turned about its upright axis
    pump     keys: 0 handle raised, 1 handle pulled down. Water runs from the spout on each downstroke
    pour_to  point or object name the water falls to (default: 0.7 m below the spout)
    window   false leaves off the cut-away window
    level    keys: where the water's surface stands in the window, as a share of the window's inner height
             from its top (default 0.2, the drawn level; larger is lower). Moves <name>.water_top too

It publishes empties, updated every frame, for hands and for air_marks (the window is 0.46 m wide
and 0.60 m tall, centred on <name>.window):
    <name>.window         the middle of the cut-away window
    <name>.crack_1_out .. crack_3_out   where each crack opens on the outside face of the wall
    <name>.crack_1_in  .. crack_3_in    where it opens on the inside face
    <name>.inside         the middle of the water seen through the window
    <name>.water_top      the water's surface in the window
    <name>.handle         where Otto grips the pump handle
    <name>.spout          the tip of the spout
"""

import math

import bpy
from mathutils import Matrix, Vector

import common as c
import workshop_parts as w

HEIGHT, BELLY, ENDS, WALL = 0.85, 0.345, 0.30, 0.03
WIN_W, WIN_H, WIN_Z = 0.46, 0.60, 0.46
WIN_Y = -(BELLY + 0.045)
PIXELS = (460, 600)
INNER = (22, 22, 438, 578)  # the picture's inner area, in pixels
OUTSIDE, WALL_END, WATER_TOP = 0.27, 0.55, 0.20  # shares of the inner area
CRACKS = (0.3, 0.52, 0.74)
PUMP_TOP, PIVOT_Z, LEVER_ARM, LEVER_SHORT = 1.12, 1.2, 0.62, 0.14
SWING = math.radians(17)
SPOUT = Vector((0.34, 0.0, 0.99))


def _radius(z):
    return ENDS + (BELLY - ENDS) * math.sin(math.pi * z / HEIGHT)


def _px(x_px, y_px):
    """A point of the window picture, as metres in the barrel's frame."""
    return Vector(((x_px / PIXELS[0] - 0.5) * WIN_W, WIN_Y - 0.01, WIN_Z + (0.5 - y_px / PIXELS[1]) * WIN_H))


def build(textures, place):
    name = place["name"]
    staves = w.picture(f"{name}_staves", textures / "water_barrel_staves.png", rough=0.8, glow=0.18)
    iron = w.lit(f"{name}_iron", "3d424d", rough=0.5, glow=0.2)
    frame_wood = w.lit(f"{name}_frame", "5b3b25", rough=0.8, glow=0.25)
    brass = w.lit(f"{name}_brass", "d9a431", rough=0.35, glow=0.3)
    handle_wood = w.lit(f"{name}_handle", "8a5a34", rough=0.8, glow=0.25)
    water = c.flat_material(f"{name}_water", "5aa8ee")
    water_light = c.flat_material(f"{name}_water_light", "bfe2ff")

    root = c.empty(name)
    shade = w.flat(f"{name}_shade", textures / "water_barrel_shadow.png", blended=True)
    ground = c.card(f"{name}_ground", 1.5, 1.5, shade, root, (0, 0, 0.012))
    ground.rotation_euler = (math.pi / 2, 0, 0)

    # The barrel: a bulging stave body, closed at the top, with iron hoops.
    steps = [i / 14 * HEIGHT for i in range(15)]
    body = [(_radius(z), z, 0) for z in steps] + [(0.0, HEIGHT, 0)]
    w.lathe(f"{name}_body", body, [staves], root, segments=60, outline=0.007, height=HEIGHT)
    for z in (0.10, 0.27, 0.60, 0.76):
        r = _radius(z) + 0.011
        w.lathe(f"{name}_hoop", [(r, z - 0.025, 0), (r, z + 0.025, 0), (r - 0.006, z + 0.025, 0),
                                 (r - 0.006, z - 0.025, 0)], [iron], root, segments=60, outline=0.004)

    # The hand pump on the lid.
    w.lathe(f"{name}_pump_foot", [(0.0, HEIGHT, 0), (0.11, HEIGHT, 0), (0.11, HEIGHT + 0.035, 0),
                                  (0.07, HEIGHT + 0.05, 0), (0.0, HEIGHT + 0.05, 0)], [brass], root, outline=0.005)
    w.lathe(f"{name}_pump_body", [(0.0, HEIGHT + 0.04, 0), (0.052, HEIGHT + 0.04, 0), (0.052, PUMP_TOP, 0),
                                  (0.07, PUMP_TOP, 0), (0.07, PUMP_TOP + 0.04, 0), (0.0, PUMP_TOP + 0.04, 0)],
            [brass], root, outline=0.005)
    spout_points = [Vector((0.03, 0, 0.97)), Vector((0.2, 0, 0.99)), SPOUT - Vector((0.03, 0, 0.0)), SPOUT]
    w.inked_tube(f"{name}_spout", spout_points, 0.026, brass, root, ink=0.005)
    c.hull(c.cylinder(f"{name}_nozzle", 0.036, 0.05, SPOUT, brass, root, rotation=(0, math.pi / 2, 0)), 0.004)
    # Lever: a post on the pump top, and a wooden arm turning on a pin.
    w.inked_box(f"{name}_post", (0.06, 0.05, 0.12), (0, 0, PIVOT_Z - 0.04), frame_wood, root, bevel=0.01)
    lever = c.empty(f"{name}_lever", (0, -0.045, PIVOT_Z), root)
    w.inked_box(f"{name}_arm", (LEVER_ARM + LEVER_SHORT, 0.04, 0.05), (-(LEVER_ARM - LEVER_SHORT) / 2, 0, 0),
                handle_wood, lever, bevel=0.012)
    w.inked_box(f"{name}_grip", (0.15, 0.06, 0.07), (-LEVER_ARM, 0, 0), frame_wood, lever, bevel=0.022)
    c.hull(c.cylinder(f"{name}_pin", 0.022, 0.09, (0, 0, 0), brass, lever, rotation=(math.pi / 2, 0, 0)), 0.004)

    # The cut-away window: a framed picture standing proud of the wall, with its frame running back to the staves.
    if place.get("window", True):
        panel = c.card(f"{name}_window", WIN_W, WIN_H, w.flat(f"{name}_window", textures / "water_barrel_window.png",
                                                              blended=True), root, (0, WIN_Y, WIN_Z))
        t_frame = 0.04
        depth = 0.14
        for label, size, at in (("top", (WIN_W + 2 * t_frame, depth, t_frame), (0, 0, WIN_H / 2 + t_frame / 2)),
                                ("bottom", (WIN_W + 2 * t_frame, depth, t_frame), (0, 0, -WIN_H / 2 - t_frame / 2)),
                                ("left", (t_frame, depth, WIN_H), (-WIN_W / 2 - t_frame / 2, 0, 0)),
                                ("right", (t_frame, depth, WIN_H), (WIN_W / 2 + t_frame / 2, 0, 0))):
            w.inked_box(f"{name}_frame_{label}", size, (at[0], WIN_Y + depth / 2 - 0.012, WIN_Z + at[2]), frame_wood,
                        root, bevel=0.008, ink=0.005)

    # Marks for hands and air_marks, kept in world coordinates.
    labels = ["window", "inside", "water_top", "handle", "spout"]
    labels += [f"crack_{k}_{side}" for k in (1, 2, 3) for side in ("out", "in")]
    marks = {label: c.empty(f"{name}.{label}") for label in labels}
    x0, y0, x1, y1 = INNER
    spread = x1 - x0
    local = {"window": Vector((0, WIN_Y - 0.01, WIN_Z)),
             "inside": _px(x0 + spread * (WALL_END + 1) / 2, (y0 + y1) / 2 + 60),
             "water_top": _px(x0 + spread * (WALL_END + 1) / 2, y0 + (y1 - y0) * WATER_TOP)}
    for k, frac in enumerate(CRACKS, 1):
        local[f"crack_{k}_out"] = _px(x0 + spread * OUTSIDE, y0 + (y1 - y0) * frac)
        local[f"crack_{k}_in"] = _px(x0 + spread * WALL_END, y0 + (y1 - y0) * frac + 12)

    # The water level: the drawn water is covered from its top down to the level by a card of the empty colour.
    air = c.flat_material(f"{name}_air", "f6ecd2")
    air_card = c.card(f"{name}_air", 1.0, 1.0, air, root, (0, WIN_Y - 0.02, WIN_Z))
    surface = c.card(f"{name}_surface", 1.0, 1.0, water_light, root, (0, WIN_Y - 0.021, WIN_Z))
    cover_px = (257, 427)
    top_px = y0 + (y1 - y0) * WATER_TOP - 6

    stream = w.inked_tube(f"{name}_stream", [Vector((0, 0, 0))] * 4, 0.016, water, None, ink=0.004)
    jet = c.tube(f"{name}_jet", [Vector((0, 0, 0))] * 4, 0.007, water_light)
    w.no_shadows(f"{name}_")

    def animate(view):
        t = view["t"]
        at = Vector(c.track(place.get("at", (0, 0, 0)), t))
        yaw = math.radians(c.track(place.get("yaw", 0.0), t))
        root.location = at
        root.rotation_euler = (0, 0, yaw)
        turn = Matrix.Translation(at) @ Matrix.Rotation(yaw, 4, "Z")

        def world(point):
            return turn @ Vector(point)

        s = min(1.0, max(0.0, c.track(place.get("pump", 0.0), t)))
        # Handle end is on screen left: raised when s is 0, so it swings down as s grows.
        lever.rotation_euler = (0, SWING * (1 - 2 * s), 0)
        up = SWING * (1 - 2 * s)
        grip_world = Vector((0, -0.045, PIVOT_Z)) + Vector((-LEVER_ARM * math.cos(up), 0, LEVER_ARM * math.sin(up)))
        marks["handle"].location = world(grip_world)
        for label, point in local.items():
            marks[label].location = world(point)
        marks["spout"].location = world(SPOUT)
        level_px = y0 + (y1 - y0) * max(WATER_TOP, c.track(place.get("level", WATER_TOP), t))
        a, b = _px(cover_px[0], top_px), _px(cover_px[1], level_px)
        air_card.hide_render = surface.hide_render = level_px <= top_px + 8
        air_card.location = (0, WIN_Y - 0.02, (a.z + b.z) / 2)
        air_card.scale = (b.x - a.x, 1, max(a.z - b.z, 0.001))
        air_card.location.x = (a.x + b.x) / 2
        surface.location = ((a.x + b.x) / 2, WIN_Y - 0.021, b.z)
        surface.scale = (b.x - a.x, 1, 0.012)
        marks["water_top"].location = world(_px(x0 + spread * (WALL_END + 1) / 2, level_px))

        before = c.track(place.get("pump", 0.0), t - 0.05)
        after = c.track(place.get("pump", 0.0), t + 0.05)
        flow = max(0.0, min(1.0, (after - before) / 0.1 * 1.4))
        pour = place.get("pour_to")
        if pour is None:
            down = world(SPOUT + Vector((0.05, 0, -0.7)))
        else:
            pour = c.track(pour, t)
            down = bpy.data.objects[pour].location.copy() if isinstance(pour, str) else Vector(pour)
        tip = world(SPOUT)
        reach = flow
        # A little arc: the water leaves sideways and then falls.
        points = [Vector((tip.x + (down.x - tip.x) * (u ** 0.6), tip.y + (down.y - tip.y) * u,
                          tip.z + (down.z - tip.z) * (u * u * 0.7 + u * 0.3)))
                  for u in (k / 3 * reach for k in range(4))]
        for pair_obj in (stream[0], stream[1], jet):
            pair_obj.hide_render = flow < 0.04
            c.set_tube(pair_obj, points)
        width = 0.012 + 0.008 * flow
        stream[0].data.bevel_depth = width
        stream[1].data.bevel_depth = width + 0.005
        jet.data.bevel_depth = width * 0.4
        return None

    return animate
