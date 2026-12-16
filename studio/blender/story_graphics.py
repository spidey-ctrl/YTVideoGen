"""Asset: story_graphics, 2.5D graphic inserts and callouts: 1914 patent blueprint,
animated 20-minute brass stopwatch, Lake Erie map + July 24 1916 date plaque,
cutaway mechanism callout badges with ink pointers, and museum finale plaque.
"""

import math
from mathutils import Matrix, Vector
import bpy

import common as c
import workshop_parts as w


def _point(value):
    if isinstance(value, str):
        obj = bpy.data.objects.get(value)
        return obj.matrix_world.translation.copy() if obj is not None else Vector((0, 0, 0))
    return Vector(value)


def _panel(name, tex_path, width, height, loc, rot, parent, border_col="3a261a"):
    root = c.empty(name, loc, parent)
    root.rotation_euler = tuple(math.radians(a) for a in rot)
    # Inked wooden/brass backing frame + clean unlit crisp art card on front (-Y)
    frame_mat = w.lit(f"{name}_mat", border_col, rough=0.72, glow=0.22)
    w.inked_box(f"{name}_back", (width + 0.05, 0.032, height + 0.05), (0.0, 0.018, 0.0),
                frame_mat, root, bevel=0.008, ink=0.006)
    art = c.card(f"{name}_art", width, height, w.flat(f"{name}_tex", tex_path, blended=True),
                 root, location=(0.0, -0.002, 0.0))
    art.visible_shadow = False
    return root


def _build_stopwatch(name, textures, cfg, parent):
    scale = float(cfg.get("scale", 1.0))
    at = cfg.get("at", [-0.55, -1.65, 1.48])
    root = c.empty(f"{name}_watch", at, parent)
    root.scale = (scale, scale, scale)
    brass = w.lit(f"{name}_brass", "d6a846", rough=0.32, glow=0.35)
    dark = w.lit(f"{name}_hand_dark", "1a1412", rough=0.6, glow=0.1)
    red_mat = w.lit(f"{name}_hand_red", "c83424", rough=0.45, glow=0.25)

    # Turned brass bezel backing oriented toward -Y camera
    case = c.cylinder(f"{name}_case", 0.34, 0.075, (0.0, 0.038, 0.0), brass, root,
                      rotation=(math.pi / 2, 0, 0), segments=32)
    c.hull(case, 0.008)
    crown = c.cylinder(f"{name}_crown", 0.052, 0.085, (0.0, 0.02, 0.37), brass, root, segments=16)
    c.hull(crown, 0.005)
    ring = c.cylinder(f"{name}_ring", 0.075, 0.025, (0.0, 0.02, 0.43), brass, root,
                      rotation=(math.pi / 2, 0, 0), segments=18)
    c.hull(ring, 0.004)

    dial = c.card(f"{name}_dial", 0.58, 0.58, w.flat(f"{name}_dial_mat", textures / "story_graphics_stopwatch_face.png", blended=True),
                  root, location=(0.0, -0.002, 0.0))
    dial.visible_shadow = False

    # Animated hands on front (-Y) pivoting cleanly around (0, -0.01, 0)
    min_piv = c.empty(f"{name}_min_hand_piv", (0.0, -0.012, 0.0), root)
    m_arm = w.inked_box(f"{name}_min_arm", (0.022, 0.008, 0.165), (0.0, 0.0, 0.075), dark, min_piv, bevel=0.002, ink=0.003)
    m_arm.visible_shadow = False
    sec_piv = c.empty(f"{name}_sec_hand_piv", (0.0, -0.020, 0.0), root)
    s_arm = w.inked_box(f"{name}_sec_arm", (0.012, 0.006, 0.215), (0.0, 0.0, 0.095), red_mat, sec_piv, bevel=0.001, ink=0.002)
    s_arm.visible_shadow = False
    cap = c.cylinder(f"{name}_cap", 0.024, 0.024, (0.0, -0.018, 0.0), brass, root, rotation=(math.pi / 2, 0, 0), segments=12)
    c.hull(cap, 0.003)

    start_min = float(cfg.get("start_min", 0.0))
    end_min = float(cfg.get("end_min", 20.0))
    t_end = float(cfg.get("t_end", 1.85))
    return root, min_piv, sec_piv, start_min, end_min, t_end


def build(textures, place):
    name = place["name"]
    root = c.empty(f"{name}_root")
    anim_hooks = []

    if "patent" in place:
        p = place["patent"]
        w_sz = float(p.get("width", 0.64))
        _panel(f"{name}_patent", textures / "story_graphics_patent.png", w_sz, w_sz * (1024 / 768),
               p.get("at", [0.0, 0.0, 1.0]), p.get("rot", [0.0, 0.0, 0.0]), root)

    if "stopwatch" in place:
        watch = _build_stopwatch(name, textures, place["stopwatch"], root)
        anim_hooks.append(("watch", watch))

    if "date_map" in place:
        d = place["date_map"]
        w_sz = float(d.get("width", 1.8))
        map_root = _panel(f"{name}_date_map", textures / "story_graphics_date_map.png", w_sz, w_sz * (640 / 896),
                          d.get("at", [0.0, 1.2, 2.2]), d.get("rot", [0.0, 0.0, 0.0]), root)
        anim_hooks.append(("date_map", map_root, d))

    if "museum_plaque" in place:
        m = place["museum_plaque"]
        w_sz = float(m.get("width", 0.92))
        _panel(f"{name}_plaque", textures / "story_graphics_museum_plaque.png", w_sz, w_sz * (288 / 768),
               m.get("at", [0.0, -0.3, 0.45]), m.get("rot", [-8.0, 0.0, 0.0]), root, border_col="4a301e")

    labels = []
    ptr_mat = w.lit(f"{name}_ptr_brass", "f2ca62", rough=0.35, glow=0.45)
    for k, entry in enumerate(place.get("labels", [])):
        key = entry["label"]
        card = c.card(f"{name}_lbl_{k}", 1.0, 112 / 384,
                      w.flat(f"{name}_lbl_mat_{k}", textures / f"story_graphics_lbl_{key}.png", blended=True),
                      root)
        card.visible_shadow = False
        card.hide_render = True
        ptr = None
        if "point_to" in entry:
            ptr = c.cylinder(f"{name}_ptr_{k}", 0.008, 1.0, (0, 0, 0), ptr_mat, root, segments=8)
            c.hull(ptr, 0.003)
            ptr.hide_render = True
        labels.append((entry, card, ptr))

    def animate(view):
        bpy.context.view_layer.update()
        t = view["t"]
        axes = bpy.context.scene.camera.rotation_euler.to_matrix()
        right, above, ahead = axes.col[0].copy(), axes.col[1].copy(), -axes.col[2]

        for item in anim_hooks:
            if item[0] == "watch":
                _, min_piv, sec_piv, s_m, e_m, t_e = item[1]
                u = c.ease(min(1.0, max(0.0, t / max(0.2, t_e))))
                mins = s_m + (e_m - s_m) * u
                # Clockwise rotation around camera-facing Y (-Y normal)
                min_piv.rotation_euler = (0.0, -(mins / 20.0) * math.tau, 0.0)
                sec_piv.rotation_euler = (0.0, -(t * 2.2) * math.tau, 0.0)
            elif item[0] == "date_map":
                _, map_root, d_cfg = item
                scale = float(c.track(d_cfg.get("scale", 1.0), t))
                map_root.scale = (scale, scale, scale)
                map_root.hide_render = scale <= 0.02

        for entry, card, ptr in labels:
            start = entry.get("start", 0.0)
            end = entry.get("end", 99.0)
            if t < start or t > end:
                card.hide_render = True
                if ptr is not None:
                    ptr.hide_render = True
                continue
            card.hide_render = False
            pop = min(1.0, (t - start) / 0.16) if start > 0.0 else 1.0
            base_s = float(entry.get("scale", 0.42)) * (0.85 + 0.15 * c.ease(pop))
            pos = _point(entry["at"]) + Vector(entry.get("offset", [0.0, 0.0, 0.0]))
            card.matrix_world = (Matrix.Translation(pos)
                                 @ Matrix((right, ahead, above)).transposed().to_4x4()
                                 @ Matrix.Scale(base_s, 4))
            if ptr is not None:
                tgt = _point(entry["point_to"])
                start_pt = pos + ahead * 0.032
                span = tgt - start_pt
                dist = span.length
                if dist > 0.04:
                    ptr.hide_render = False
                    mid = start_pt.lerp(tgt, 0.5)
                    q = span.normalized().to_track_quat("Z", "Y")
                    ptr.matrix_world = Matrix.Translation(mid) @ q.to_matrix().to_4x4() @ Matrix.Diagonal((1.0, 1.0, dist, 1.0))
                else:
                    ptr.hide_render = True

        return None

    return animate
