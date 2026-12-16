"""Asset: smoke_gas, flat hand-drawn 2.5D effect cards complementing pale-blue air_marks:
heavy charcoal-brown smoke plumes, swirling yellow-grey natural gas wisps, dark soot/dust
flecks, and radial orange spark + explosion flash cards.

Every card faces the camera, fades smoothly in and out via alpha, and never casts shadows.
A point is [x, y, z] or the name of a published empty (e.g. "hood.sponge_cup", "tent.brazier");
list smoke_gas after the assets it follows.

Place settings (all lists, all optional):

    plumes   [{"box": [x0, y0, z0, x1, y1, z1], "at": point (optional single source),
               "count": 8, "size": 0.65, "start": 0, "end": 99, "seed": 1,
               "drift": 0.08, "rise": 0.14, "opacity": 0.86, "spin": 10}]
    gas      [{"box": [x0, y0, z0, x1, y1, z1], "count": 7, "size": 0.55,
               "start": 0, "end": 99, "seed": 1, "drift": 0.10, "rise": 0.07, "opacity": 0.84}]
    specks   [{"box": [...], "count": 14, "size": 0.045, "start": 0, "end": 99, "seed": 1,
               "jitter": keys, "to": point (optional sink), "stick_at": 0.7,
               "stagger": 0.18, "travel": 0.9}]
    streams  [{"kind": "plume"|"gas"|"speck", "path": [points], "count": 8, "size": 0.05,
               "start": 0, "end": 99, "period": 1.6, "stick_at": None, "bounce": None,
               "opacity": 0.9}]
    flashes  [{"at": point, "to": point (optional), "start": 0.5, "duration": 0.6,
               "size": 0.35, "peak_size": 1.5, "spin": 25, "opacity": 1.0}]
"""

import math
import random

import bpy
from mathutils import Matrix, Vector

import common as c

CARD_RATIO = {
    "plume": 384 / 512,
    "gas": 256 / 512,
    "speck": 1.0,
    "flash": 1.0,
    "glow": 1.0,
    "fireball": 1.0,
    "shockwave": 1.0,
    "debris": 1.0,
    "white_flash": 1.0,
}


def _material(textures, file):
    mat = bpy.data.materials.new(file)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    picture = nodes.new("ShaderNodeTexImage")
    picture.image = bpy.data.images.load(str(textures / f"smoke_gas_{file}.png"))
    picture.extension = "CLIP"
    emission = nodes.new("ShaderNodeEmission")
    clear = nodes.new("ShaderNodeBsdfTransparent")
    mix = nodes.new("ShaderNodeMixShader")
    fade = nodes.new("ShaderNodeMath")
    fade.name, fade.operation = "fade", "MULTIPLY"
    fade.inputs[1].default_value = 1.0
    links.new(picture.outputs["Color"], emission.inputs["Color"])
    links.new(picture.outputs["Alpha"], fade.inputs[0])
    links.new(fade.outputs[0], mix.inputs["Fac"])
    links.new(clear.outputs[0], mix.inputs[1])
    links.new(emission.outputs[0], mix.inputs[2])
    links.new(mix.outputs[0], nodes["Material Output"].inputs["Surface"])
    mat.surface_render_method = "BLENDED"
    return mat, fade


class _Card:
    def __init__(self, textures, name, kind, file):
        mat, self.fade = _material(textures, file)
        self.kind = kind
        self.card = c.card(name, 1.0, CARD_RATIO[kind], mat)
        self.card.visible_shadow = False
        self.card.hide_render = True

    def show(self, camera_axes, position, size, opacity, roll=0.0, flip=1.0):
        card = self.card
        if opacity <= 0.01 or size <= 0.0:
            card.hide_render = True
            return
        card.hide_render = False
        self.fade.inputs[1].default_value = min(1.0, opacity)
        right, above, ahead = camera_axes
        a = math.radians(roll)
        along = (right * math.cos(a) + above * math.sin(a)) * flip
        across = -right * math.sin(a) + above * math.cos(a)
        card.matrix_world = (Matrix.Translation(position) @ Matrix((along, ahead, across)).transposed().to_4x4()
                             @ Matrix.Scale(size, 4))


def _point(value):
    if isinstance(value, str):
        obj = bpy.data.objects.get(value)
        return obj.matrix_world.translation.copy() if obj is not None else Vector((0, 0, 0))
    return Vector(value)


def _along(points, u):
    if len(points) == 1:
        return points[0].copy()
    lengths = [(b - a).length for a, b in zip(points, points[1:])]
    at = min(max(u, 0.0), 1.0) * sum(lengths)
    for a, b, length in zip(points, points[1:], lengths):
        if at <= length or b is points[-1]:
            return a.lerp(b, at / length if length else 0.0)
        at -= length
    return points[-1].copy()


def _window(t, start, end, lead=0.45, tail=0.45):
    if t < start or t > end:
        return 0.0
    fade_in = (t - start) / lead if lead > 0.0 else 1.0
    fade_out = (end - t) / tail if tail > 0.0 else 1.0
    return min(1.0, fade_in, fade_out)


def build(textures, place):
    name = place["name"]
    counter = 0

    def new(kind, file):
        nonlocal counter
        counter += 1
        return _Card(textures, f"{name}_{kind}_{counter}", kind, file)

    plumes = []
    for entry in place.get("plumes", []):
        rng = random.Random(entry.get("seed", 1))
        for i in range(entry.get("count", 8)):
            plumes.append((entry, new("plume", f"thick_smoke_plume_{rng.randrange(3)}"),
                           rng.random(), rng.random(), [rng.random() for _ in range(4)], rng.choice((-1, 1))))

    gas = []
    for entry in place.get("gas", []):
        rng = random.Random(entry.get("seed", 1))
        for i in range(entry.get("count", 7)):
            gas.append((entry, new("gas", f"natural_gas_wisp_{rng.randrange(3)}"),
                        rng.random(), rng.random(), [rng.random() for _ in range(4)], rng.choice((-1, 1))))

    specks = []
    for entry in place.get("specks", []):
        rng = random.Random(entry.get("seed", 1))
        x0, y0, z0, x1, y1, z1 = entry["box"]
        homes = [Vector((rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(z0, z1)))
                 for _ in range(entry.get("count", 14))]
        for k, home in enumerate(homes):
            specks.append((entry, new("speck", f"soot_dust_speck_{rng.randrange(2)}"),
                           home, [rng.random() for _ in range(4)], k))

    streams = []
    kind_files = {
        "plume": ("thick_smoke_plume_0", "thick_smoke_plume_1", "thick_smoke_plume_2"),
        "gas": ("natural_gas_wisp_0", "natural_gas_wisp_1", "natural_gas_wisp_2"),
        "speck": ("soot_dust_speck_0", "soot_dust_speck_1"),
    }
    for entry in place.get("streams", []):
        kind = entry.get("kind", "speck")
        files = kind_files[kind]
        rng = random.Random(entry.get("seed", 1))
        cards = [(new(kind, files[k % len(files)]), rng.choice((-1, 1)), rng.random())
                 for k in range(entry.get("count", 8))]
        streams.append((entry, cards))

    flashes = []
    for entry in place.get("flashes", []):
        flashes.append((entry, new("glow", "spark_glow"), new("flash", "spark_flash")))

    fireballs = []
    for entry in place.get("fireballs", []):
        rng = random.Random(entry.get("seed", 1))
        cards = [(new("fireball", f"fireball_{k % 3}"), rng.uniform(-1, 1), rng.uniform(-1, 1),
                  rng.uniform(-1, 1), rng.uniform(0.7, 1.3), rng.choice((-1, 1)))
                 for k in range(entry.get("count", 6))]
        fireballs.append((entry, cards))

    shockwaves = []
    for entry in place.get("shockwaves", []):
        shockwaves.append((entry, new("shockwave", "shockwave")))

    debris_list = []
    for entry in place.get("debris", []):
        rng = random.Random(entry.get("seed", 1))
        items = []
        for k in range(entry.get("count", 18)):
            a = rng.uniform(0.0, math.tau)
            elev = rng.uniform(-0.35, 0.95)
            spd = entry.get("speed", 3.2) * rng.uniform(0.55, 1.35)
            vel = Vector((math.cos(a) * spd, rng.uniform(-1.6, 0.5), elev * spd))
            items.append((new("debris", f"debris_{k % 3}"), vel, rng.uniform(-380, 380), rng.uniform(0.6, 1.4)))
        debris_list.append((entry, items))

    blast_lights = []
    for k, entry in enumerate(place.get("blast_lights", [])):
        lt = bpy.data.lights.new(f"{name}_blast_lt_{k}", "POINT")
        col = entry.get("color", [1.0, 0.54, 0.16])
        lt.color = (col[0], col[1], col[2])
        lt.shadow_soft_size = 0.35
        lt.use_shadow = False
        lt_obj = c.link(bpy.data.objects.new(f"{name}_blast_lt_{k}", lt))
        blast_lights.append((entry, lt, lt_obj))

    screen_flashes = []
    for entry in place.get("screen_flash", []):
        screen_flashes.append((entry, new("white_flash", "white_flash")))

    def animate(view):
        bpy.context.view_layer.update()
        t = view["t"]
        axes = bpy.context.scene.camera.rotation_euler.to_matrix()
        camera_axes = (axes.col[0].copy(), axes.col[1].copy(), -axes.col[2])

        for items, default_size, default_rise, default_op in (
            (plumes, 0.65, 0.14, 0.86),
            (gas, 0.55, 0.07, 0.84),
        ):
            for entry, card, a, b, noise, flip in items:
                start, end = entry.get("start", 0.0), entry.get("end", 1e9)
                cycle = entry.get("cycle", 3.6)
                phase = (t - start + a * cycle) / cycle
                if t < start or t > end:
                    card.show(camera_axes, Vector((0, 0, 0)), 0.0, 0.0)
                    continue
                if "box" in entry:
                    x0, y0, z0, x1, y1, z1 = entry["box"]
                    home = Vector((x0 + (x1 - x0) * b, y0 + (y1 - y0) * noise[0], z0 + (z1 - z0) * noise[1]))
                else:
                    home = _point(entry["at"]) + Vector(((b - 0.5) * 0.18, (noise[0] - 0.5) * 0.12, 0.0))
                u = phase % 1.0
                lead = entry.get("lead", 0.0 if start <= 0.0 else 0.5)
                tail = entry.get("tail", 0.5)
                life = _window(t, start, end, lead, tail) * min(1.0, u / 0.18, (1.0 - u) / 0.22)
                drift = entry.get("drift", 0.08)
                rise = entry.get("rise", default_rise)
                move = Vector((
                    drift * u + 0.05 * math.sin(t * 1.4 + noise[2] * 6),
                    0.03 * math.cos(t * 1.1 + noise[0] * 6),
                    rise * u + 0.03 * math.sin(t * 1.6 + noise[3] * 6),
                ))
                size = entry.get("size", default_size) * (0.68 + 0.55 * noise[3]) * (0.85 + 0.35 * u)
                spin = entry.get("spin", 10.0) * math.sin(t * 0.85 + noise[1] * 6)
                card.show(camera_axes, home + move, size, life * entry.get("opacity", default_op),
                          roll=spin, flip=flip)

        for entry, card, home, noise, rank in specks:
            start, end = entry.get("start", 0.0), entry.get("end", 1e9)
            seen = _window(t, start, end, entry.get("lead", 0.0 if start <= 0.0 else 0.25), entry.get("tail", 0.25))
            size = entry.get("size", 0.045) * (0.8 + 0.4 * noise[0])
            shake = c.track(entry.get("jitter", 1.0), t) * 0.012
            here = home + Vector((
                shake * math.sin(t * (5.0 + noise[0] * 4.0) + noise[1] * 6.0),
                0.0,
                shake * math.sin(t * (4.0 + noise[2] * 4.0) + noise[3] * 6.0),
            ))
            to = entry.get("to")
            if to is not None:
                go = start + rank * entry.get("stagger", 0.16)
                travel = entry.get("travel", 0.9)
                stick_at = entry.get("stick_at", 0.82)
                prog = (t - go) / travel
                if prog > 0.0:
                    target = _point(to) + Vector(((noise[1] - 0.5) * 0.045, (noise[2] - 0.5) * 0.02, 0.0))
                    u = min(stick_at, prog)
                    here = here.lerp(target, c.ease(min(1.0, u / stick_at)) * stick_at)
                    if prog >= stick_at:
                        # Stuck fast on the wet sponge fibers with tiny tremor
                        here += Vector((0.002 * math.sin(t * 9 + rank), 0.0, 0.002 * math.cos(t * 7 + rank)))
            card.show(camera_axes, here, size, seen, roll=noise[3] * 360.0)

        for entry, cards in streams:
            path = [_point(p) for p in entry["path"]]
            period = entry.get("period", 1.6)
            size = entry.get("size", 0.05)
            start, end = entry.get("start", 0.0), entry.get("end", 1e9)
            stick_at = entry.get("stick_at")
            bounce = entry.get("bounce")
            opacity = entry.get("opacity", 0.9)
            for k, (card, flip, r_seed) in enumerate(cards):
                if not start <= t <= end:
                    card.show(camera_axes, path[0], size, 0.0)
                    continue
                u = ((t - start) / period + k / len(cards)) % 1.0
                if stick_at is not None:
                    # Travel smoothly up to stick_at, then cling fast before fading at end of cycle
                    move_u = min(stick_at, u * 1.45)
                    fade = min(1.0, u / 0.1, (1.0 - u) / 0.14)
                    pos = _along(path, move_u)
                    if u * 1.45 >= stick_at:
                        pos += Vector(((r_seed - 0.5) * 0.035, 0.0, (k % 3 - 1) * 0.008))
                elif bounce:
                    move_u = bounce * (1.0 - abs(2.0 * u - 1.0) ** 1.6)
                    fade = min(1.0, move_u / 0.08)
                    pos = _along(path, move_u)
                else:
                    fade = min(1.0, u / 0.12, (1.0 - u) / 0.15)
                    pos = _along(path, u)
                card.show(camera_axes, pos, size * (0.85 + 0.3 * r_seed),
                          max(0.0, fade * opacity), roll=r_seed * 45.0, flip=flip)

        for entry, glow_card, flash_card in flashes:
            start = entry.get("start", 0.0)
            dur = entry.get("duration", 0.55)
            u = (t - start) / dur
            if not 0.0 <= u <= 1.0:
                glow_card.show(camera_axes, Vector((0, 0, 0)), 0.0, 0.0)
                flash_card.show(camera_axes, Vector((0, 0, 0)), 0.0, 0.0)
                continue
            at = _point(entry["at"])
            if "to" in entry:
                at = at.lerp(_point(entry["to"]), c.ease(min(1.0, u * 1.6)))
            base_s = entry.get("size", 0.35)
            peak_s = entry.get("peak_size", base_s * 3.2)
            # Snap open rapidly, expand, then dissolve
            grow = min(1.0, u / 0.22)
            cur_s = base_s + (peak_s - base_s) * c.ease(u)
            alpha = min(1.0, grow) * (1.0 - max(0.0, (u - 0.35) / 0.65)) * entry.get("opacity", 1.0)
            spin = entry.get("spin", 25.0) * u
            glow_card.show(camera_axes, at + camera_axes[2] * 0.015, cur_s * 1.55, alpha * 0.88, roll=-spin * 0.5)
            flash_card.show(camera_axes, at, cur_s, alpha, roll=spin)

        for entry, cards in fireballs:
            start = entry.get("start", 0.0)
            dur = entry.get("duration", 1.5)
            u = (t - start) / dur
            if not 0.0 <= u <= 1.0:
                for card, *_ in cards:
                    card.show(camera_axes, Vector((0, 0, 0)), 0.0, 0.0)
                continue
            at = _point(entry["at"])
            spread = entry.get("spread", 0.85)
            base_s = entry.get("size", 1.15)
            for k, (card, ox, oy, oz, scale_k, flip) in enumerate(cards):
                lag = (k / max(1, len(cards))) * 0.14
                uk = min(1.0, max(0.0, (u - lag) / max(0.2, 1.0 - lag)))
                if uk <= 0.0:
                    card.show(camera_axes, Vector((0, 0, 0)), 0.0, 0.0)
                    continue
                e = 1.0 - (1.0 - uk) ** 3
                pos = at + Vector((ox * spread * e, oy * spread * 0.45 * e, (abs(oz) * 0.75 + 0.25) * spread * e))
                sz = base_s * scale_k * (0.35 + 1.25 * e)
                alpha = min(1.0, uk / 0.10) * (1.0 - max(0.0, (uk - 0.55) / 0.45)) * entry.get("opacity", 1.0)
                card.show(camera_axes, pos, sz, alpha, roll=entry.get("spin", 22.0) * uk * flip, flip=flip)

        for entry, card in shockwaves:
            start = entry.get("start", 0.0)
            dur = entry.get("duration", 0.45)
            u = (t - start) / dur
            if not 0.0 <= u <= 1.0:
                card.show(camera_axes, Vector((0, 0, 0)), 0.0, 0.0)
                continue
            at = _point(entry["at"])
            e = 1.0 - (1.0 - u) ** 3
            sz = entry.get("start_size", 0.3) + (entry.get("peak_size", 3.8) - entry.get("start_size", 0.3)) * e
            alpha = (1.0 - u) ** 0.7 * entry.get("opacity", 0.95)
            card.show(camera_axes, at - camera_axes[2] * 0.08, sz, alpha)

        for entry, items in debris_list:
            start = entry.get("start", 0.0)
            dur = entry.get("duration", 1.6)
            dt = t - start
            if dt < 0.0 or dt > dur:
                for card, *_ in items:
                    card.show(camera_axes, Vector((0, 0, 0)), 0.0, 0.0)
                continue
            at = _point(entry["at"])
            grav = entry.get("gravity", 2.2)
            base_s = entry.get("size", 0.14)
            fade = min(1.0, dt / 0.05) * (1.0 - max(0.0, (dt / dur - 0.65) / 0.35))
            for card, vel, spin_rate, s_mul in items:
                pos = at + vel * dt + Vector((0.0, 0.0, -0.5 * grav * dt * dt))
                pos.z = max(0.04, pos.z)
                card.show(camera_axes, pos, base_s * s_mul, fade, roll=spin_rate * dt)

        for entry, lt, lt_obj in blast_lights:
            start = entry.get("start", 0.0)
            dur = entry.get("duration", 1.6)
            u = (t - start) / dur
            if 0.0 <= u <= 1.0:
                lt_obj.location = _point(entry["at"])
                lt.energy = entry.get("peak_energy", 1800.0) * math.exp(-3.2 * u) * min(1.0, u / 0.06)
            else:
                lt.energy = 0.0

        for entry, card in screen_flashes:
            start = entry.get("start", 0.0)
            dur = entry.get("duration", 0.22)
            u = (t - start) / dur
            if 0.0 <= u <= 1.0:
                cam_pos = bpy.context.scene.camera.matrix_world.translation
                alpha = (1.0 - u) ** 1.4 * entry.get("opacity", 0.96)
                card.show(camera_axes, cam_pos + camera_axes[2] * 0.45, 2.4, alpha)
            else:
                card.show(camera_axes, Vector((0, 0, 0)), 0.0, 0.0)

        return None

    return animate
