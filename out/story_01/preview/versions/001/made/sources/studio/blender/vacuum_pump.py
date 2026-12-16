"""Asset: Otto's vacuum pump, a brass cylinder with a piston on a wooden stand, a lever, two leather
flap valves in side pipes, and a hose. The front of the cylinder and of both pipes is cut away, so
the piston, the flaps and the air in front of them can be seen from the front.

Standing on the floor at "at", the lever points to screen right, the hose to the left. Place
settings (times are seconds from the start of the Shot; "keys" means one value or
[[seconds, value], ...]):

    at       keys: [x, y, z] where the middle of the base stands on the floor
    yaw      keys: degrees the whole pump is turned about its upright axis
    stroke   keys: 0 handle raised and piston high, 1 handle pulled down and piston low. The flaps
             follow on their own: on a downstroke the left (inlet) flap swings open and the right
             (exhaust) one shuts, on an upstroke the right one opens and the left one slaps shut
    section  true (default) cuts the front of the cylinder and pipes away; false closes them
    hose_to  keys: point or object name where the hose's free end lies (default: on the floor to
             its left). The hose sags between
    sag      metres the hose hangs below the straight line (default 0.18)
    hose_radius  metres (default 0.026)
    hose_via  four points the hose passes through, in world space, between its start and hose_to
              (so it can loop behind the ball); the sag is then not used

It publishes empties, updated every frame, for hands and for air_marks:
    <name>.handle      where Otto grips the lever
    <name>.piston      the middle of the piston's top face
    <name>.chamber     the middle of the air above the piston
    <name>.inlet_out   the open end of the left pipe, where the hose joins
    <name>.inlet_flap  the left flap          <name>.exhaust_flap  the right flap
    <name>.exhaust_out the mouth of the right pipe
    <name>.hose_start  the hose where it leaves the pump, then <name>.hose_1, hose_2, hose_3 along it
                       and <name>.hose_end where it meets the ball (a path for air_marks to follow)
"""

import math

import bpy
from mathutils import Matrix, Vector

import common as c
import workshop_parts as w

R, WALL = 0.11, 0.014          # cylinder radius and wall
CYL_BOTTOM, CYL_TOP = 0.12, 0.72
PORT_Z, PIPE_R, PIPE_WALL = 0.61, 0.05, 0.01
PIPE_END = 0.40                # how far the pipes reach left and right
PIVOT = Vector((-0.45, -0.10, 0.98))
LEVER_LENGTH, ATTACH, GRIP = 1.30, 0.45, 1.12
SWING = math.radians(15.5)
PISTON_FROM_ROD_TOP = 0.64
FLAP_X = 0.22


def _hose_path(start, end, sag):
    mid = start.lerp(end, 0.5) + Vector((0, 0, -sag))
    pts = [start, start + Vector((-0.05, 0, -0.03)), start.lerp(mid, 0.5) + Vector((-0.02, 0, -sag * 0.2)), mid,
           mid.lerp(end, 0.5) + Vector((0, 0, -sag * 0.2)), end]
    return pts


def build(textures, place):
    name = place["name"]
    section = place.get("section", True)
    sweep, start = (math.pi, 0.0) if section else (math.tau, 0.0)

    brass = w.lit(f"{name}_brass", "d9a431", rough=0.35, glow=0.3)
    brass_cut = w.lit(f"{name}_brass_cut", "f0c85a", rough=0.5, glow=0.5)
    iron = w.lit(f"{name}_iron", "545a66", rough=0.5, glow=0.2)
    iron_cut = w.lit(f"{name}_iron_cut", "8a91a0", rough=0.5, glow=0.5)
    leather = w.lit(f"{name}_leather", "6a3d22", rough=0.8, glow=0.3)
    wood = w.picture(f"{name}_wood", textures / "vacuum_pump_wood.png")
    inside = w.flat(f"{name}_inside", textures / "vacuum_pump_inside.png")
    rubber = w.lit(f"{name}_hose", "6f86a8", rough=0.7, glow=0.4)
    flap_leather = w.lit(f"{name}_flap_leather", "b8793f", rough=0.8, glow=0.45)

    root = c.empty(name)
    shade = w.flat(f"{name}_shade", textures / "vacuum_pump_shadow.png", blended=True)
    ground = c.card(f"{name}_ground", 1.5, 0.9, shade, root, (0, -0.02, 0.012))
    ground.rotation_euler = (math.pi / 2, 0, 0)

    # Stand: a plank base and an upright post for the lever, in front so the cylinder stays open to view.
    w.inked_box(f"{name}_base", (0.78, 0.40, 0.10), (0, 0, 0.05), wood, root, bevel=0.012)
    w.inked_box(f"{name}_post", (0.07, 0.07, 0.92), (PIVOT.x, PIVOT.y, 0.5), wood, root, bevel=0.01)
    w.inked_box(f"{name}_brace", (0.05, 0.05, 0.42), (PIVOT.x + 0.1, PIVOT.y, 0.28), wood, root, bevel=0.008,
                rotation=(0, math.radians(-38), 0))

    # Cylinder: outer brass, pale inside, cut faces in a lighter brass.
    cyl = c.empty(f"{name}_cylinder", parent=root)
    ri = R - WALL
    w.lathe(f"{name}_shell", [(R, CYL_BOTTOM, 0), (R, CYL_TOP, 0), (ri, CYL_TOP, 1), (ri, CYL_BOTTOM + WALL, 1),
                              (R - 0.0, CYL_BOTTOM, 1)],
            [brass, inside], cyl, start=start, sweep=sweep, outline=0.006, cut_mat=1, height=CYL_TOP)
    # The cut faces and caps: the shell as seen in section is a lighter brass band down each side.
    for z0, z1, extra in ((CYL_BOTTOM - 0.012, CYL_BOTTOM + 0.04, 0.02), (CYL_TOP - 0.04, CYL_TOP + 0.03, 0.025)):
        w.lathe(f"{name}_flange", [(R + extra, z0, 0), (R + extra, z1, 0), (R - 0.001, z1, 0), (R - 0.001, z0, 0),
                                   (R + extra, z0, 0)], [brass], cyl, start=start, sweep=sweep, outline=0.005,
                cut_mat=0)

    # Pipes left and right: cut-away tubes along x.
    def pipe(side):
        holder = c.empty(f"{name}_pipe_{side}", (0, 0, PORT_Z), cyl)
        holder.rotation_euler = (0, math.radians(-90 if side == "left" else 90), 0)
        for a, b in ((R * 0.9, PIPE_END),):
            w.lathe(f"{name}_tube_{side}", [(PIPE_R, a, 0), (PIPE_R, b, 0), (PIPE_R - PIPE_WALL, b, 1),
                                                  (PIPE_R - PIPE_WALL, a, 1), (PIPE_R, a, 0)], [brass, inside],
                          holder, start=start, sweep=sweep, outline=0.005, cut_mat=1, height=PIPE_END)
        # The end ring: a collar for the hose on the left, a flared mouth on the right.
        if side == "left":
            w.lathe(f"{name}_collar", [(PIPE_R + 0.012, PIPE_END - 0.05, 0), (PIPE_R + 0.012, PIPE_END + 0.02, 0),
                                       (PIPE_R - PIPE_WALL, PIPE_END + 0.02, 0), (PIPE_R - PIPE_WALL, PIPE_END - 0.05, 0),
                                       (PIPE_R + 0.012, PIPE_END - 0.05, 0)], [brass], holder, start=start,
                    sweep=sweep, outline=0.005, cut_mat=0, height=PIPE_END)
        else:
            w.lathe(f"{name}_mouth", [(PIPE_R, PIPE_END - 0.04, 0), (PIPE_R + 0.035, PIPE_END + 0.04, 0),
                                      (PIPE_R + 0.03, PIPE_END + 0.04, 1), (PIPE_R - PIPE_WALL, PIPE_END - 0.04, 1),
                                      (PIPE_R, PIPE_END - 0.04, 0)], [brass, inside], holder, start=start,
                    sweep=sweep, outline=0.005, cut_mat=0, height=PIPE_END)

    pipe("left")
    pipe("right")
    # A plain cap for the top of the cylinder, with the rod coming through it.
    w.lathe(f"{name}_cap", [(0.0, CYL_TOP + 0.03, 0), (R + 0.02, CYL_TOP + 0.03, 0), (R + 0.02, CYL_TOP - 0.03, 0),
                            (0.0, CYL_TOP - 0.03, 0)], [brass], cyl, start=start, sweep=sweep, outline=0.006,
            cut_mat=0)

    # Piston: an iron core with a leather rim, and the rod up to the lever.
    piston = c.empty(f"{name}_piston", parent=root)
    half = 0.045
    w.lathe(f"{name}_core", [(0.0, -half, 0), (ri - 0.012, -half, 0), (ri - 0.012, half, 0), (0.0, half, 0)],
            [iron], piston, start=start, sweep=sweep, outline=0.005, cut_mat=0, height=1.0)
    w.lathe(f"{name}_rim", [(ri - 0.016, -half - 0.012, 0), (ri + 0.0005, -half - 0.012, 0), (ri + 0.0005, half + 0.012, 0),
                            (ri - 0.016, half + 0.012, 0)], [leather], piston, start=start, sweep=sweep,
            outline=0.004, cut_mat=0, height=1.0)
    rod = c.cylinder(f"{name}_rod", 0.014, PISTON_FROM_ROD_TOP, (0, 0, PISTON_FROM_ROD_TOP / 2), iron, piston)
    c.hull(rod, 0.004)
    link = w.inked_tube(f"{name}_link", [(0, 0, 0), (0, -0.05, 0.1)], 0.012, iron, root, ink=0.004)

    # The lever, turning about a brass pin in the post.
    lever = c.empty(f"{name}_lever", PIVOT, root)
    w.inked_box(f"{name}_beam", (LEVER_LENGTH, 0.05, 0.055), (LEVER_LENGTH / 2 - 0.1, 0, 0), wood, lever,
                bevel=0.012)
    c.hull(c.cylinder(f"{name}_pin", 0.026, 0.1, (0, 0, 0), brass, lever, rotation=(math.pi / 2, 0, 0)), 0.005)
    knob = w.inked_box(f"{name}_grip", (0.16, 0.065, 0.075), (GRIP + 0.05, 0, 0), leather, lever, bevel=0.025)

    # Flaps: thin leather plates hung from a hinge at the top of each pipe.
    flaps = []
    for side, x in (("inlet", -FLAP_X), ("exhaust", FLAP_X)):
        hinge = c.empty(f"{name}_hinge_{side}", (x, 0.0, PORT_Z + PIPE_R - PIPE_WALL - 0.004), cyl)
        plate = w.inked_box(f"{name}_flap_{side}", (0.032, 0.075, 2 * (PIPE_R - PIPE_WALL) - 0.002),
                            (0, 0, -(PIPE_R - PIPE_WALL) + 0.001), flap_leather, hinge, bevel=0.006, ink=0.005)
        c.hull(c.cylinder(f"{name}_hinge_pin_{side}", 0.017, 0.085, (0, 0, 0.0), brass, hinge,
                          rotation=(math.pi / 2, 0, 0)), 0.003)
        flaps.append(hinge)

    hose = w.inked_tube(f"{name}_hose", [(0, 0, 0)] * 6, 0.022, rubber, None, ink=0.005)
    end_cap = c.cylinder(f"{name}_hose_end", 0.03, 0.05, (0, 0, 0), brass)
    c.hull(end_cap, 0.004)

    names = ("handle", "piston", "chamber", "inlet_out", "inlet_flap", "exhaust_flap", "exhaust_out", "hose_start",
             "hose_1", "hose_2", "hose_3", "hose_end")
    marks = {label: c.empty(f"{name}.{label}") for label in names}
    w.no_shadows(f"{name}_")

    def animate(view):
        t = view["t"]
        at = Vector(c.track(place.get("at", (0, 0, 0)), t))
        yaw = math.radians(c.track(place.get("yaw", 0.0), t))
        root.location = at
        root.rotation_euler = (0, 0, yaw)
        turn = Matrix.Translation(at) @ Matrix.Rotation(yaw, 4, "Z")

        def world(local):
            return turn @ Vector(local)

        s = min(1.0, max(0.0, c.track(place.get("stroke", 0.0), t)))
        phi = SWING * (1 - 2 * s)                      # beam angle above level
        lever.rotation_euler = (0, -phi, 0)
        direction = Vector((math.cos(phi), 0, math.sin(phi)))
        pin = PIVOT + direction * ATTACH
        rod_top = Vector((0, 0, pin.z))
        piston.location = (0, 0, rod_top.z - PISTON_FROM_ROD_TOP)
        c.set_tube(link[0], [pin + Vector((0, 0, 0.02)), rod_top + Vector((0, -0.02, 0.0))])
        c.set_tube(link[1], [pin + Vector((0, 0, 0.02)), rod_top + Vector((0, -0.02, 0.0))])

        # Flaps follow the piston: a downstroke draws air in through the left, an upstroke drives it out.
        before = min(1.0, max(0.0, c.track(place.get("stroke", 0.0), t - 0.06)))
        after = min(1.0, max(0.0, c.track(place.get("stroke", 0.0), t + 0.06)))
        speed = (after - before) / 0.12
        open_in = max(0.0, min(1.0, speed * 1.2))
        open_out = max(0.0, min(1.0, -speed * 1.2))
        for hinge, amount in zip(flaps, (open_in, open_out)):
            hinge.rotation_euler = (0, math.radians(-72) * amount, 0)

        piston_top = piston.location.z + half
        marks["piston"].location = world((0, 0.03, piston_top))
        marks["chamber"].location = world((0, 0.04, (piston_top + CYL_TOP - 0.03) / 2))
        marks["inlet_out"].location = world((-PIPE_END, 0.0, PORT_Z))
        marks["exhaust_out"].location = world((PIPE_END + 0.04, 0.0, PORT_Z))
        marks["inlet_flap"].location = world((-FLAP_X, 0.0, PORT_Z))
        marks["exhaust_flap"].location = world((FLAP_X, 0.0, PORT_Z))
        marks["handle"].location = world(PIVOT + direction * GRIP)
        start_point = world((-PIPE_END - 0.02, 0.0, PORT_Z))
        marks["hose_start"].location = start_point

        target = place.get("hose_to")
        if target is None:
            end = world((-0.95, -0.35, 0.05))
        else:
            target = c.track(target, t)
            end = bpy.data.objects[target].location.copy() if isinstance(target, str) else Vector(target)
        via = place.get("hose_via")
        if via:
            path = [start_point, *(Vector(p) for p in via), end]
        else:
            path = _hose_path(start_point, end, place.get("sag", 0.18))
        w.set_inked_tube(hose, path)
        radius = place.get("hose_radius", 0.026)
        hose[0].data.bevel_depth, hose[1].data.bevel_depth = radius, radius + 0.005
        for label, point in zip(("hose_1", "hose_2", "hose_3"), (path[2], path[3], path[4])):
            marks[label].location = point
        marks["hose_end"].location = path[-1]
        end_cap.location = path[-1]
        # The brass collar lies along the hose's last stretch and is a little wider than the hose.
        along = (path[-1] - path[-2]).normalized()
        end_cap.rotation_euler = along.to_track_quat("Z", "Y").to_euler()
        grow = (radius + 0.012) / 0.03
        end_cap.scale = (grow, grow, 1.0)
        return None

    return animate
