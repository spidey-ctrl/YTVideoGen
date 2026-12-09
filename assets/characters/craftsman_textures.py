"""Generate 4x-supersampled 2.5D RGBA textures for the Craftsman character.

Draws at 4096x4096 (or 2048x2048 configurable, default 4x = 4096 -> 1024)
and downsamples with LANCZOS plus nearest-opaque-color alpha bleeding so
there is zero white or black halo under EEVEE bilinear texture filtering.

Run with system Python (requires Pillow, NumPy, SciPy):
    python assets/characters/craftsman_textures.py
"""

from __future__ import annotations

import argparse
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt

TEX_DIR = Path(__file__).resolve().parent / "craftsman_tex"
OUT_SIZE = 1024
SCALE = 4
HI_SIZE = OUT_SIZE * SCALE  # 4096x4096

INK_RGB = (26, 18, 25)  # #1a1219 dark charcoal-plum
INK_RGBA = (26, 18, 25, 255)


def alpha_bleed_and_downsample(hi_img: Image.Image, out_size: int = OUT_SIZE) -> Image.Image:
    """Bleed nearest opaque pixel RGB into transparent regions before & after LANCZOS."""
    arr = np.array(hi_img, dtype=np.uint8)
    alpha = arr[:, :, 3]
    opaque = alpha > 96
    if np.any(opaque) and not np.all(opaque):
        _, indices = distance_transform_edt(~opaque, return_indices=True)
        bled_rgb = arr[indices[0], indices[1], :3]
        # Keep true RGB where alpha > 0, bleed RGB into zero-alpha pixels
        zero = alpha == 0
        arr[zero, :3] = bled_rgb[zero]
        # Clean semi-transparent fringes where alpha <= 96 by replacing RGB with nearest opaque
        fringe = (alpha > 0) & (~opaque)
        arr[fringe, :3] = bled_rgb[fringe]

    rgb_hi = Image.fromarray(arr[:, :, :3], mode="RGB")
    a_hi = Image.fromarray(arr[:, :, 3], mode="L")

    rgb_lo = rgb_hi.resize((out_size, out_size), Image.Resampling.LANCZOS)
    a_lo = a_hi.resize((out_size, out_size), Image.Resampling.LANCZOS)

    out_arr = np.zeros((out_size, out_size, 4), dtype=np.uint8)
    out_arr[:, :, :3] = np.array(rgb_lo, dtype=np.uint8)
    out_arr[:, :, 3] = np.array(a_lo, dtype=np.uint8)

    # Final safety alpha-bleed at 1024x1024 on zero-alpha pixels
    a_out = out_arr[:, :, 3]
    op_out = a_out > 32
    if np.any(op_out) and not np.all(op_out):
        _, idx2 = distance_transform_edt(~op_out, return_indices=True)
        z2 = a_out == 0
        out_arr[z2, :3] = out_arr[idx2[0], idx2[1], :3][z2]

    return Image.fromarray(out_arr, mode="RGBA")


def _apply_uniform_ink_outline(
    fill_rgb: np.ndarray,
    interior_mask: np.ndarray,
    outline_px: float,
) -> Image.Image:
    """Wrap an interior boolean mask in a crisp, uniform, AA ink outline."""
    dist_out = distance_transform_edt(~interior_mask)
    # Anti-aliased outer edge over ~1.5 px at 4x
    outer_alpha = np.clip(1.0 - (dist_out - outline_px) / 1.5, 0.0, 1.0)
    alpha_u8 = (outer_alpha * 255.0).astype(np.uint8)

    out = np.zeros((fill_rgb.shape[0], fill_rgb.shape[1], 4), dtype=np.uint8)
    # Paint dark ink across the entire outline band + bleed region
    out[:, :, 0] = INK_RGB[0]
    out[:, :, 1] = INK_RGB[1]
    out[:, :, 2] = INK_RGB[2]
    # Composite interior RGB smoothly onto ink (using slight 1.5 px AA inside mask)
    dist_in = distance_transform_edt(interior_mask)
    in_blend = np.clip(dist_in / 1.5, 0.0, 1.0)[:, :, None]
    ink_arr = np.array(INK_RGB, dtype=np.float32)[None, None, :]
    comp_rgb = fill_rgb.astype(np.float32) * in_blend + ink_arr * (1.0 - in_blend)
    out[:, :, :3] = np.clip(comp_rgb, 0, 255).astype(np.uint8)
    out[:, :, 3] = alpha_u8
    return Image.fromarray(out, mode="RGBA")


def _bean_polygon(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    cheek_bulge: float = 0.045,
    jaw_flat: float = 0.03,
    n_pts: int = 256,
) -> list[tuple[float, float]]:
    pts = []
    for i in range(n_pts):
        t = 2.0 * np.pi * i / n_pts
        ct, st = np.cos(t), np.sin(t)
        x = cx + rx * ct * (1.0 + cheek_bulge * st)
        y = cy + ry * st * (1.0 - jaw_flat * max(0.0, st))
        pts.append((float(x), float(y)))
    return pts


def _torso_polygon(cx: float, cy: float, rx_top: float, rx_bot: float, ry: float, n_pts: int = 256):
    pts = []
    for i in range(n_pts):
        t = 2.0 * np.pi * i / n_pts
        ct, st = np.cos(t), np.sin(t)
        # Blend width smoothly from shoulder (st = -1) to rounded hip/hem (st = +1)
        u = 0.5 * (st + 1.0)
        rx = rx_top * (1.0 - u) + rx_bot * u
        # Slight bean curve toward the right (+x) near waist
        lean_curve = 0.04 * rx * (1.0 - st * st)
        x = cx + rx * ct + lean_curve
        # Slightly fuller capsule vertical profile
        y_norm = np.sign(st) * (abs(st) ** 0.88)
        y = cy + ry * y_norm
        pts.append((float(x), float(y)))
    return pts


def generate_head_base(out_path: Path) -> None:
    """Generate head_base.png matching the Reference Video craftsman head."""
    S = SCALE
    W = HI_SIZE
    cx, cy = 512 * S, 548 * S
    rx, ry = 415 * S, 385 * S

    # 1. Build interior silhouette mask (bean head + spiky crown hair + left temple hair)
    mask_img = Image.new("L", (W, W), 0)
    mdraw = ImageDraw.Draw(mask_img)
    head_pts = _bean_polygon(cx, cy, rx, ry, cheek_bulge=0.055, jaw_flat=0.035)
    mdraw.polygon(head_pts, fill=255)

    # Spiky ragged hair silhouette tufts along top crown and left temple
    tuft_pts = [
        (100 * S, 458 * S),
        (78 * S, 430 * S),
        (106 * S, 412 * S),
        (84 * S, 382 * S),
        (114 * S, 365 * S),
        (98 * S, 332 * S),
        (134 * S, 318 * S),
        (124 * S, 282 * S),
        (165 * S, 274 * S),
        (165 * S, 238 * S),
        (210 * S, 235 * S),
        (218 * S, 198 * S),
        (264 * S, 200 * S),
        (285 * S, 162 * S),
        (334 * S, 166 * S),
        (366 * S, 134 * S),
        (414 * S, 148 * S),
        (456 * S, 118 * S),
        (506 * S, 142 * S),
        (556 * S, 122 * S),
        (602 * S, 152 * S),
        (654 * S, 140 * S),
        (688 * S, 174 * S),
        (742 * S, 174 * S),
        (766 * S, 214 * S),
        (816 * S, 224 * S),
        (830 * S, 268 * S),
        (874 * S, 286 * S),
        (878 * S, 330 * S),
        (912 * S, 354 * S),
        (904 * S, 396 * S),
        (926 * S, 424 * S),
        (916 * S, 480 * S),
        (520 * S, 450 * S),
    ]
    mdraw.polygon(tuft_pts, fill=255)
    interior_mask = np.array(mask_img) > 127

    # 2. Paint face base (warm off-white + soft crescent rim shade on lower-right)
    yy, xx = np.mgrid[0:W, 0:W]
    nx = (xx - cx) / float(rx)
    ny = (yy - cy) / float(ry)
    # Soft crescent shadow toward bottom-right (+nx, +ny)
    light_dir = 0.62 * nx + 0.78 * ny
    shade = np.clip((light_dir - 0.35) / 0.65, 0.0, 1.0) ** 1.35
    skin_hi = np.array([250.0, 246.0, 243.0])  # #faf6f3
    skin_lo = np.array([224.0, 219.0, 227.0])  # #e0dbe3 subtle soft lavender-grey rim
    rgb = skin_hi[None, None, :] * (1.0 - shade[:, :, None] * 0.85) + skin_lo[None, None, :] * (
        shade[:, :, None] * 0.85
    )
    canvas = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), mode="RGB")
    draw = ImageDraw.Draw(canvas)

    # 3. Left temple ragged brown hair (#654026) and right stepped sideburn (#442818)
    left_hair = [
        (70 * S, 220 * S),
        (360 * S, 240 * S),
        (338 * S, 336 * S),
        (292 * S, 334 * S),
        (264 * S, 370 * S),
        (232 * S, 358 * S),
        (206 * S, 398 * S),
        (182 * S, 384 * S),
        (158 * S, 434 * S),
        (134 * S, 422 * S),
        (106 * S, 468 * S),
        (70 * S, 468 * S),
    ]
    draw.polygon(left_hair, fill=(102, 65, 39))

    right_hair = [
        (740 * S, 260 * S),
        (960 * S, 260 * S),
        (960 * S, 535 * S),
        (850 * S, 535 * S),
        (845 * S, 468 * S),
        (824 * S, 468 * S),
        (818 * S, 405 * S),
        (788 * S, 376 * S),
        (748 * S, 335 * S),
    ]
    draw.polygon(right_hair, fill=(68, 40, 24))

    # 4. Crown dark brown hair above headband + signature golden-amber rim highlight
    crown_hair = [
        (60 * S, 100 * S),
        (960 * S, 100 * S),
        (960 * S, 390 * S),
        (80 * S, 290 * S),
    ]
    draw.polygon(crown_hair, fill=(74, 45, 27))

    # Signature warm golden-amber hair highlight wave (#c4964f) right above headband
    wave_pts = []
    for i in range(48):
        u = i / 47.0
        px = (175 + u * 675) * S
        # Follow headband curve upward by ~46 px + cute jagged wave
        base_y = (232 + 95 * u - 26 * np.sin(np.pi * u)) * S
        jag = (9 * np.sin(u * np.pi * 11.0)) * S
        wave_pts.append((float(px), float(base_y + jag)))
    draw.line(wave_pts, fill=(198, 152, 78), width=16 * S, joint="curve")

    # Small spiky dark-brown hair tufts overlapping slightly over the gold wave
    for u_t in [0.18, 0.34, 0.50, 0.66, 0.80]:
        tx = (175 + u_t * 675) * S
        ty = (224 + 95 * u_t - 26 * np.sin(np.pi * u_t)) * S
        draw.polygon(
            [
                (tx - 16 * S, ty - 14 * S),
                (tx + 16 * S, ty - 14 * S),
                (tx + 2 * S, ty + 14 * S),
            ],
            fill=(62, 37, 22),
        )

    # 5. Cream cloth headband (#efe6cf) sweeping cleanly across forehead
    hb_top = []
    hb_bot = []
    for i in range(64):
        u = i / 63.0
        px = (90 + u * 860) * S
        arc = -26 * np.sin(np.pi * u) * S
        y_center = (264 + 102 * u) * S + arc
        half_h = 31 * S
        hb_top.append((float(px), float(y_center - half_h)))
        hb_bot.append((float(px), float(y_center + half_h)))

    hb_poly = hb_top + list(reversed(hb_bot))
    draw.polygon(hb_poly, fill=(241, 232, 210))

    # Subtle shaded bottom edge along headband for cloth volume
    shade_poly = []
    for i in range(64):
        u = i / 63.0
        px = (90 + u * 860) * S
        arc = -26 * np.sin(np.pi * u) * S
        y_center = (264 + 102 * u) * S + arc
        shade_poly.append((float(px), float(y_center + 11 * S)))
    shade_poly_full = shade_poly + list(reversed(hb_bot))
    draw.polygon(shade_poly_full, fill=(219, 207, 181))

    # Crisp dark ink borders on headband top and bottom
    draw.line(hb_top, fill=INK_RGB, width=11 * S, joint="curve")
    draw.line(hb_bot, fill=INK_RGB, width=12 * S, joint="curve")

    # Apply uniform thick ink outline around entire head silhouette
    hi_rgba = _apply_uniform_ink_outline(np.array(canvas), interior_mask, outline_px=34 * S)
    lo_rgba = alpha_bleed_and_downsample(hi_rgba, OUT_SIZE)
    lo_rgba.save(out_path, "PNG")


def _draw_thick_curve(
    draw: ImageDraw.ImageDraw,
    pts: list[tuple[float, float]],
    fill: tuple[int, ...],
    width: int,
) -> None:
    if len(pts) >= 2:
        draw.line(pts, fill=fill, width=width, joint="curve")
    r = width / 2.0
    for px, py in (pts[0], pts[-1]):
        draw.ellipse((px - r, py - r, px + r, py + r), fill=fill)


def _rotated_ellipse_pts(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    angle_deg: float,
    t_start: float = 0.0,
    t_end: float = 2.0 * np.pi,
    n_pts: int = 64,
) -> list[tuple[float, float]]:
    ang = np.radians(angle_deg)
    ca, sa = np.cos(ang), np.sin(ang)
    ts = np.linspace(t_start, t_end, n_pts)
    pts = []
    for t in ts:
        ex = rx * np.cos(t)
        ey = ry * np.sin(t)
        px = cx + ex * ca - ey * sa
        py = cy + ex * sa + ey * ca
        pts.append((float(px), float(py)))
    return pts


def _quad_bezier(
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    n_pts: int = 32,
) -> list[tuple[float, float]]:
    ts = np.linspace(0.0, 1.0, n_pts)
    pts = []
    for t in ts:
        u = 1.0 - t
        x = u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0]
        y = u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1]
        pts.append((float(x), float(y)))
    return pts


def generate_expression(expr_name: str, out_path: Path) -> None:
    """Generate one 1024x1024 transparent RGBA expression overlay aligned to head_base.png."""
    S = SCALE
    W = HI_SIZE
    # Draw RGB and Alpha cleanly at 4x onto ink-colored RGB background + L mask?
    # Better: draw directly on RGBA at 4096x4096, then alpha-bleed and LANCZOS downsample!
    # Wait: to prevent ANY black-fringe from AA onto (0,0,0,0), initialize transparent canvas RGB with INK_RGB + A=0
    # and draw on RGBA; since all outer strokes of features are INK_RGB, AA edges match INK_RGB!
    canvas = Image.new("RGBA", (W, W), (INK_RGB[0], INK_RGB[1], INK_RGB[2], 0))
    draw = ImageDraw.Draw(canvas)

    # Consistent face anchor coordinates (matching 3/4-right head tilt ~8 deg)
    le_x, le_y = 438 * S, 540 * S  # left eye center
    re_x, re_y = 618 * S, 565 * S  # right eye center
    lb_x, lb_y = 434 * S, 444 * S  # left brow center
    rb_x, rb_y = 626 * S, 470 * S  # right brow center
    m_x, m_y = 516 * S, 706 * S    # mouth center

    brow_w = 18 * S

    if expr_name == "focused_squint":
        # Angled inward thick dark brows (f5_006.png)
        _draw_thick_curve(
            draw,
            _quad_bezier((lb_x - 56 * S, lb_y - 16 * S), (lb_x + 4 * S, lb_y - 4 * S), (lb_x + 54 * S, lb_y + 20 * S)),
            INK_RGBA,
            brow_w,
        )
        _draw_thick_curve(
            draw,
            _quad_bezier((rb_x - 50 * S, rb_y + 12 * S), (rb_x + 2 * S, rb_y - 4 * S), (rb_x + 48 * S, rb_y - 6 * S)),
            INK_RGBA,
            brow_w,
        )
        # Half-lidded flat-top black eyes looking down-right (f5_006.png)
        for ex, ey, erx, ery, tilt in [
            (le_x, le_y, 44 * S, 36 * S, 10.0),
            (re_x, re_y, 38 * S, 32 * S, 12.0),
        ]:
            # Lower half-ellipse filled ink
            poly = _rotated_ellipse_pts(ex, ey - 2 * S, erx, ery, tilt, 0.0, np.pi, 48)
            draw.polygon(poly, fill=INK_RGBA)
            # Crisp upper flat lid stroke extending slightly
            lid_l = _rotated_ellipse_pts(ex, ey - 2 * S, erx * 1.12, ery, tilt, np.pi, np.pi, 2)[0]
            lid_r = _rotated_ellipse_pts(ex, ey - 2 * S, erx * 1.12, ery, tilt, 0.0, 0.0, 2)[0]
            _draw_thick_curve(draw, [lid_l, lid_r], INK_RGBA, 12 * S)

        # Small open focused mouth with coral-red tongue (f5_006.png)
        mouth_outer = _rotated_ellipse_pts(m_x, m_y, 32 * S, 38 * S, -22.0)
        draw.polygon(mouth_outer, fill=INK_RGBA)
        mouth_in = _rotated_ellipse_pts(m_x, m_y + 2 * S, 18 * S, 24 * S, -22.0)
        draw.polygon(mouth_in, fill=(44, 20, 28, 255))
        tongue = _rotated_ellipse_pts(m_x + 2 * S, m_y + 12 * S, 14 * S, 13 * S, -15.0)
        draw.polygon(tongue, fill=(214, 78, 92, 255))
        # Re-stroke mouth rim cleanly so tongue stays inside ink outline
        _draw_thick_curve(draw, mouth_outer + [mouth_outer[0]], INK_RGBA, 11 * S)

    elif expr_name == "effort_grit":
        # Tighter furrowed V-brows
        _draw_thick_curve(
            draw,
            _quad_bezier((lb_x - 58 * S, lb_y - 4 * S), (lb_x + 4 * S, lb_y + 12 * S), (lb_x + 52 * S, lb_y + 38 * S)),
            INK_RGBA,
            20 * S,
        )
        _draw_thick_curve(
            draw,
            _quad_bezier((rb_x - 48 * S, rb_y + 32 * S), (rb_x + 2 * S, rb_y + 10 * S), (rb_x + 48 * S, rb_y + 4 * S)),
            INK_RGBA,
            20 * S,
        )
        # Narrower intense squinted eyes
        for ex, ey, erx, ery, tilt in [
            (le_x, le_y + 4 * S, 44 * S, 22 * S, 10.0),
            (re_x, re_y + 4 * S, 38 * S, 20 * S, 12.0),
        ]:
            poly = _rotated_ellipse_pts(ex, ey, erx, ery, tilt, 0.0, np.pi, 48)
            draw.polygon(poly, fill=INK_RGBA)
            lid_l = _rotated_ellipse_pts(ex, ey, erx * 1.15, ery, tilt, np.pi, np.pi, 2)[0]
            lid_r = _rotated_ellipse_pts(ex, ey, erx * 1.15, ery, tilt, 0.0, 0.0, 2)[0]
            _draw_thick_curve(draw, [lid_l, lid_r], INK_RGBA, 13 * S)

        # Clenched teeth grimace pill shape
        grim_outer = _rotated_ellipse_pts(m_x + 6 * S, m_y + 4 * S, 68 * S, 32 * S, 6.0)
        draw.polygon(grim_outer, fill=(250, 248, 245, 255))
        # Teeth grid lines inside
        p_l = (m_x - 56 * S, m_y - 2 * S)
        p_r = (m_x + 68 * S, m_y + 10 * S)
        draw.line([p_l, p_r], fill=INK_RGBA, width=7 * S)
        for u in [0.22, 0.40, 0.58, 0.76]:
            tx = m_x - 54 * S + u * 120 * S
            ty = m_y + 4 * S + (u - 0.5) * 10 * S
            draw.line([(tx, ty - 22 * S), (tx - 2 * S, ty + 22 * S)], fill=INK_RGBA, width=5 * S)
        _draw_thick_curve(draw, grim_outer + [grim_outer[0]], INK_RGBA, 12 * S)

    elif expr_name == "blink":
        # Relaxed higher brows + closed curved ink eyelid lines (f5_055.png)
        _draw_thick_curve(
            draw,
            _quad_bezier((lb_x - 52 * S, lb_y - 12 * S), (lb_x, lb_y - 22 * S), (lb_x + 48 * S, lb_y - 6 * S)),
            INK_RGBA,
            17 * S,
        )
        _draw_thick_curve(
            draw,
            _quad_bezier((rb_x - 44 * S, rb_y - 8 * S), (rb_x + 4 * S, rb_y - 20 * S), (rb_x + 46 * S, rb_y - 4 * S)),
            INK_RGBA,
            17 * S,
        )
        # Closed curved eyelid strokes (gentle downward curve)
        _draw_thick_curve(
            draw,
            _quad_bezier((le_x - 46 * S, le_y - 4 * S), (le_x, le_y + 14 * S), (le_x + 44 * S, le_y + 6 * S)),
            INK_RGBA,
            15 * S,
        )
        _draw_thick_curve(
            draw,
            _quad_bezier((re_x - 38 * S, re_y + 2 * S), (re_x + 2 * S, re_y + 16 * S), (re_x + 40 * S, re_y + 8 * S)),
            INK_RGBA,
            15 * S,
        )
        # Calm neutral small mouth
        _draw_thick_curve(
            draw,
            _quad_bezier((m_x - 24 * S, m_y + 2 * S), (m_x + 2 * S, m_y + 8 * S), (m_x + 26 * S, m_y)),
            INK_RGBA,
            12 * S,
        )

    elif expr_name == "surprised_wide":
        # Raised high arched brows
        _draw_thick_curve(
            draw,
            _quad_bezier((lb_x - 52 * S, lb_y - 26 * S), (lb_x, lb_y - 54 * S), (lb_x + 48 * S, lb_y - 26 * S)),
            INK_RGBA,
            17 * S,
        )
        _draw_thick_curve(
            draw,
            _quad_bezier((rb_x - 44 * S, rb_y - 24 * S), (rb_x + 4 * S, rb_y - 50 * S), (rb_x + 44 * S, rb_y - 20 * S)),
            INK_RGBA,
            17 * S,
        )
        # Wide white circular sclera with crisp black outline & crisp pupils
        for ex, ey, erx, ery, tilt, pr in [
            (le_x, le_y - 4 * S, 48 * S, 54 * S, 6.0, 17 * S),
            (re_x, re_y - 2 * S, 42 * S, 48 * S, 8.0, 15 * S),
        ]:
            sclera = _rotated_ellipse_pts(ex, ey, erx, ery, tilt)
            draw.polygon(sclera, fill=(255, 255, 255, 255))
            _draw_thick_curve(draw, sclera + [sclera[0]], INK_RGBA, 11 * S)
            # Crisp black pupil + tiny specular catchlight
            px, py = ex + 4 * S, ey + 2 * S
            draw.ellipse((px - pr, py - pr, px + pr, py + pr), fill=INK_RGBA)
            cr = pr * 0.32
            draw.ellipse((px - pr * 0.45 - cr, py - pr * 0.45 - cr, px - pr * 0.45 + cr, py - pr * 0.45 + cr), fill=(255, 255, 255, 255))

        # Small surprised 'o' mouth
        o_outer = _rotated_ellipse_pts(m_x + 2 * S, m_y + 8 * S, 26 * S, 34 * S, 5.0)
        draw.polygon(o_outer, fill=(46, 20, 28, 255))
        tongue = _rotated_ellipse_pts(m_x + 2 * S, m_y + 22 * S, 13 * S, 10 * S, 5.0)
        draw.polygon(tongue, fill=(208, 76, 90, 255))
        _draw_thick_curve(draw, o_outer + [o_outer[0]], INK_RGBA, 11 * S)

    elif expr_name == "proud_grin":
        # Left brow raised/cocked confidently, right brow relaxed arched
        _draw_thick_curve(
            draw,
            _quad_bezier((lb_x - 54 * S, lb_y - 20 * S), (lb_x, lb_y - 46 * S), (lb_x + 48 * S, lb_y - 24 * S)),
            INK_RGBA,
            18 * S,
        )
        _draw_thick_curve(
            draw,
            _quad_bezier((rb_x - 44 * S, rb_y - 4 * S), (rb_x + 4 * S, rb_y - 16 * S), (rb_x + 46 * S, rb_y - 2 * S)),
            INK_RGBA,
            17 * S,
        )
        # Bright alert eyes looking forward/slightly right with subtle catchlight
        for ex, ey, erx, ery, tilt in [
            (le_x, le_y, 34 * S, 38 * S, 5.0),
            (re_x, re_y, 30 * S, 34 * S, 7.0),
        ]:
            eye_poly = _rotated_ellipse_pts(ex, ey, erx, ery, tilt)
            draw.polygon(eye_poly, fill=INK_RGBA)
            cr = 7 * S
            draw.ellipse((ex - 11 * S - cr, ey - 12 * S - cr, ex - 11 * S + cr, ey - 12 * S + cr), fill=(255, 255, 255, 255))

        # Wide confident D-shaped toothy grin with tongue (f5_040.png spirit)
        gx, gy = m_x + 8 * S, m_y - 6 * S
        top_lip = _quad_bezier((gx - 78 * S, gy - 6 * S), (gx + 4 * S, gy - 2 * S), (gx + 78 * S, gy + 4 * S), 32)
        bot_lip = _quad_bezier((gx + 78 * S, gy + 4 * S), (gx + 4 * S, gy + 94 * S), (gx - 78 * S, gy - 6 * S), 32)
        grin_poly = top_lip + bot_lip[1:]
        draw.polygon(grin_poly, fill=(44, 18, 26, 255))

        # Upper crisp white teeth row along top edge of grin
        teeth_bot = _quad_bezier((gx - 74 * S, gy + 18 * S), (gx + 4 * S, gy + 26 * S), (gx + 74 * S, gy + 24 * S), 32)
        teeth_poly = top_lip + list(reversed(teeth_bot))
        draw.polygon(teeth_poly, fill=(252, 250, 247, 255))

        # Warm red tongue at lower half of grin
        tongue_poly = _rotated_ellipse_pts(gx + 2 * S, gy + 44 * S, 42 * S, 20 * S, 4.0)
        draw.polygon(tongue_poly, fill=(216, 78, 92, 255))

        # Re-mask outer edge cleanly: clip interior and draw bold grin ink outline
        # Mask out anything bleeding outside grin_poly by intersecting with grin mask
        gmask = Image.new("L", (W, W), 0)
        ImageDraw.Draw(gmask).polygon(grin_poly, fill=255)
        # Re-stroke grin border sharply on top
        _draw_thick_curve(draw, grin_poly + [grin_poly[0]], INK_RGBA, 12 * S)
        # Subtle tooth separation ticks
        for u in [0.28, 0.50, 0.72]:
            tx = gx - 58 * S + u * 120 * S
            draw.line([(tx, gy + 2 * S), (tx, gy + 22 * S)], fill=INK_RGBA, width=4 * S)

    elif expr_name == "side_glance":
        # Skeptical uneven brows
        _draw_thick_curve(
            draw,
            _quad_bezier((lb_x - 54 * S, lb_y + 4 * S), (lb_x, lb_y - 2 * S), (lb_x + 48 * S, lb_y + 2 * S)),
            INK_RGBA,
            18 * S,
        )
        _draw_thick_curve(
            draw,
            _quad_bezier((rb_x - 44 * S, rb_y - 12 * S), (rb_x + 4 * S, rb_y - 26 * S), (rb_x + 46 * S, rb_y - 14 * S)),
            INK_RGBA,
            17 * S,
        )
        # Half-moon sclera looking sharply left/up
        for ex, ey, erx, ery, tilt in [
            (le_x, le_y, 44 * S, 36 * S, 5.0),
            (re_x, re_y, 38 * S, 32 * S, 6.0),
        ]:
            sclera = _rotated_ellipse_pts(ex, ey, erx, ery, tilt)
            draw.polygon(sclera, fill=(255, 255, 255, 255))
            # Pupil shifted sharply LEFT and slightly UP
            px, py = ex - 18 * S, ey - 5 * S
            pr = 16 * S
            draw.ellipse((px - pr, py - pr, px + pr, py + pr), fill=INK_RGBA)
            _draw_thick_curve(draw, sclera + [sclera[0]], INK_RGBA, 10 * S)
            # Upper flat lid line for side-eye attitude
            lid = _quad_bezier((ex - erx * 1.1, ey - 10 * S), (ex, ey - 18 * S), (ex + erx * 1.1, ey - 8 * S), 16)
            _draw_thick_curve(draw, lid, INK_RGBA, 11 * S)

        # Small asymmetric curved smirk
        _draw_thick_curve(
            draw,
            _quad_bezier((m_x - 24 * S, m_y + 8 * S), (m_x + 10 * S, m_y + 10 * S), (m_x + 36 * S, m_y - 6 * S)),
            INK_RGBA,
            12 * S,
        )
    else:
        raise ValueError(f"Unknown expression: {expr_name}")

    lo = alpha_bleed_and_downsample(canvas, OUT_SIZE)
    lo.save(out_path, "PNG")


def generate_torso(out_path: Path) -> None:
    """Generate torso.png matching the Reference Video quilted crimson tunic + belt + mallet."""
    S = SCALE
    W = HI_SIZE
    cx, cy = 512 * S, 512 * S
    rx_top, rx_bot, ry = 236 * S, 294 * S, 412 * S

    # 1. Silhouette mask
    mask_img = Image.new("L", (W, W), 0)
    mdraw = ImageDraw.Draw(mask_img)
    torso_pts = _torso_polygon(cx, cy, rx_top, rx_bot, ry)
    mdraw.polygon(torso_pts, fill=255)
    interior_mask = np.array(mask_img) > 127

    # 2. Vectorized quilted crimson gambeson fill with puffy diamond shading
    yy, xx = np.mgrid[0:W, 0:W].astype(np.float32)
    # Cylindrical warp across torso width for realistic 3D wrap
    u_norm = (xx - cx) / float(rx_bot)
    v_norm = (yy - cy) / float(ry)
    x_cyl = np.arcsin(np.clip(u_norm * 0.85, -0.98, 0.98)) * 310.0 * S
    y_cyl = (yy - cy) - 22.0 * S * (1.0 - np.clip(u_norm * u_norm, 0.0, 1.0))

    # Diagonal diamond grid coordinates (scaled cleanly to ~6 diamonds across)
    q_pitch = 104.0 * S
    d1 = (x_cyl + y_cyl * 0.86) / q_pitch
    d2 = (x_cyl - y_cyl * 0.86) / q_pitch
    f1 = np.abs(d1 - np.round(d1)) * 2.0  # 0 at seam, 1 at diamond center
    f2 = np.abs(d2 - np.round(d2)) * 2.0
    seam_dist = np.minimum(f1, f2)  # 0 on quilted seam lines, 1 at diamond center

    # Puffy pillow dome inside each diamond
    puff = np.clip(seam_dist / 0.85, 0.0, 1.0) ** 0.65
    # Crisp stitched seam line mask
    seam_mask = np.clip(1.0 - seam_dist / 0.11, 0.0, 1.0)

    # Global 3D cylinder light gradient (warm top-left highlight, richer deep maroon lower-right)
    cyl_light = np.clip(0.86 - 0.34 * u_norm - 0.22 * np.maximum(0.0, v_norm), 0.35, 1.05)

    c_mid = np.array([170.0, 44.0, 74.0])     # #aa2c4a crimson
    c_hi = np.array([204.0, 68.0, 100.0])     # #cc4464 puffy diamond center
    c_seam = np.array([82.0, 18.0, 38.0])     # #521226 quilted seam line

    base_rgb = (
        c_mid[None, None, :] * (1.0 - 0.55 * puff[:, :, None])
        + c_hi[None, None, :] * (0.55 * puff[:, :, None])
    ) * cyl_light[:, :, None]
    rgb = base_rgb * (1.0 - seam_mask[:, :, None] * 0.88) + c_seam[None, None, :] * (
        seam_mask[:, :, None] * 0.88
    )

    canvas = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), mode="RGB")
    draw = ImageDraw.Draw(canvas)

    # 3. Stitched center-right placket (3/4 view down right side of chest)
    placket_pts = []
    for i in range(48):
        t = i / 47.0
        y_p = (90 + t * 835) * S
        v = (y_p - cy) / float(ry)
        u_edge = 0.58 * (rx_top * (1 - 0.5 * (v + 1)) + rx_bot * (0.5 * (v + 1)))
        x_p = cx + u_edge + 12 * S * (1 - v * v)
        placket_pts.append((float(x_p), float(y_p)))

    draw.line(placket_pts, fill=(98, 22, 44), width=14 * S, joint="curve")
    # Dashed pale-rose stitching ticks along placket
    for idx in range(1, len(placket_pts) - 1, 2):
        p0 = placket_pts[idx]
        p1 = placket_pts[idx + 1]
        draw.line([p0, p1], fill=(235, 194, 202), width=4 * S)

    # 4. Tucked Carpenter's Mallet HANDLE (drawn UNDER the waist belt)
    # Center near left hip (cx - 155*S), tilted ~18 deg
    ang = np.radians(20.0)
    dx_m, dy_m = -np.sin(ang), np.cos(ang)  # handle down-left axis
    px_m, py_m = np.cos(ang), np.sin(ang)    # mallet head axis
    hx0, hy0 = 352 * S, 588 * S
    # Handle extends from head down-left past belt
    h_len = 250 * S
    h_w = 13 * S
    h_poly = [
        (hx0 - h_w * px_m, hy0 - h_w * py_m),
        (hx0 + h_w * px_m, hy0 + h_w * py_m),
        (hx0 + h_len * dx_m + h_w * 0.88 * px_m, hy0 + h_len * dy_m + h_w * 0.88 * py_m),
        (hx0 + h_len * dx_m - h_w * 0.88 * px_m, hy0 + h_len * dy_m - h_w * 0.88 * py_m),
    ]
    draw.polygon(h_poly, fill=(198, 148, 74))
    # Subtle wood highlight stripe on left edge of handle
    draw.line(
        [
            (hx0 - h_w * 0.45 * px_m, hy0 - h_w * 0.45 * py_m),
            (hx0 + h_len * dx_m - h_w * 0.45 * px_m, hy0 + h_len * dy_m - h_w * 0.45 * py_m),
        ],
        fill=(228, 186, 114),
        width=6 * S,
    )
    _draw_thick_curve(draw, h_poly + [h_poly[0]], INK_RGB, 8 * S)

    # 5. Brown leather waist belt (#6e492e) with curved smile arc + dashed amber stitching
    belt_top = []
    belt_bot = []
    belt_mid = []
    for i in range(64):
        u = i / 63.0
        bx = (180 + u * 670) * S
        sag = 32 * S * np.sin(np.pi * u)
        by_c = 640 * S + sag
        bh = 28 * S
        belt_top.append((float(bx), float(by_c - bh)))
        belt_bot.append((float(bx), float(by_c + bh)))
        belt_mid.append((float(bx), float(by_c)))

    belt_poly = belt_top + list(reversed(belt_bot))
    draw.polygon(belt_poly, fill=(110, 73, 46))
    # Upper highlight strip & lower shadow strip on leather belt
    belt_hi = belt_top + list(reversed([(x, y + 12 * S) for x, y in belt_top]))
    draw.polygon(belt_hi, fill=(138, 95, 62))
    belt_sh = [(x, y - 12 * S) for x, y in belt_bot] + list(reversed(belt_bot))
    draw.polygon(belt_sh, fill=(76, 48, 29))

    # Dashed amber stitching down middle of belt
    for idx in range(0, len(belt_mid) - 1, 2):
        draw.line([belt_mid[idx], belt_mid[idx + 1]], fill=(224, 174, 92), width=5 * S)

    draw.line(belt_top, fill=INK_RGB, width=9 * S, joint="curve")
    draw.line(belt_bot, fill=INK_RGB, width=10 * S, joint="curve")

    # 6. Tucked Carpenter's Mallet HEAD (drawn ABOVE belt!)
    mh_len = 86 * S   # half-length
    mh_rad = 38 * S   # half-height
    # Draw mallet cylinder body + wood shading bands
    body_pts = [
        (hx0 - mh_len * px_m - mh_rad * dx_m, hy0 - mh_len * py_m - mh_rad * dy_m),
        (hx0 + mh_len * px_m - mh_rad * dx_m, hy0 + mh_len * py_m - mh_rad * dy_m),
        (hx0 + mh_len * px_m + mh_rad * dx_m, hy0 + mh_len * py_m + mh_rad * dy_m),
        (hx0 - mh_len * px_m + mh_rad * dx_m, hy0 - mh_len * py_m + mh_rad * dy_m),
    ]
    draw.polygon(body_pts, fill=(208, 156, 76))
    # Upper highlight band along mallet cylinder
    hi_pts = [
        (hx0 - mh_len * px_m - mh_rad * 0.72 * dx_m, hy0 - mh_len * py_m - mh_rad * 0.72 * dy_m),
        (hx0 + mh_len * px_m - mh_rad * 0.72 * dx_m, hy0 + mh_len * py_m - mh_rad * 0.72 * dy_m),
        (hx0 + mh_len * px_m - mh_rad * 0.25 * dx_m, hy0 + mh_len * py_m - mh_rad * 0.25 * dy_m),
        (hx0 - mh_len * px_m - mh_rad * 0.25 * dx_m, hy0 - mh_len * py_m - mh_rad * 0.25 * dy_m),
    ]
    draw.polygon(hi_pts, fill=(236, 196, 122))
    # Lower shadow band
    sh_pts = [
        (hx0 - mh_len * px_m + mh_rad * 0.45 * dx_m, hy0 - mh_len * py_m + mh_rad * 0.45 * dy_m),
        (hx0 + mh_len * px_m + mh_rad * 0.45 * dx_m, hy0 + mh_len * py_m + mh_rad * 0.45 * dy_m),
        (hx0 + mh_len * px_m + mh_rad * dx_m, hy0 + mh_len * py_m + mh_rad * dy_m),
        (hx0 - mh_len * px_m + mh_rad * dx_m, hy0 - mh_len * py_m + mh_rad * dy_m),
    ]
    draw.polygon(sh_pts, fill=(148, 101, 41))

    # Decorative groove lines on mallet head + right end-grain oval
    for off in (-0.65 * mh_len, 0.0, 0.58 * mh_len):
        p_top = (hx0 + off * px_m - mh_rad * dx_m, hy0 + off * py_m - mh_rad * dy_m)
        p_bot = (hx0 + off * px_m + mh_rad * dx_m, hy0 + off * py_m + mh_rad * dy_m)
        draw.line([p_top, p_bot], fill=(116, 76, 30), width=5 * S)

    end_cx = hx0 + mh_len * px_m
    end_cy = hy0 + mh_len * py_m
    end_oval = _rotated_ellipse_pts(end_cx, end_cy, 15 * S, mh_rad, 20.0)
    draw.polygon(end_oval, fill=(156, 110, 48))
    _draw_thick_curve(draw, end_oval + [end_oval[0]], INK_RGB, 7 * S)
    _draw_thick_curve(draw, body_pts + [body_pts[0]], INK_RGB, 9 * S)

    # 7. Apply uniform thick ink outline around the entire torso silhouette
    hi_rgba = _apply_uniform_ink_outline(np.array(canvas), interior_mask, outline_px=30 * S)
    lo_rgba = alpha_bleed_and_downsample(hi_rgba, OUT_SIZE)
    lo_rgba.save(out_path, "PNG")


EXPRESSION_NAMES = [
    "focused_squint",
    "effort_grit",
    "blink",
    "surprised_wide",
    "proud_grin",
    "side_glance",
]


def generate_all(out_dir: Path = TEX_DIR, force: bool = True) -> dict[str, Path]:
    """Generate all Craftsman RGBA textures and return mapping of key -> Path."""
    out_dir.mkdir(parents=True, exist_ok=True)
    paths: dict[str, Path] = {
        "torso": out_dir / "torso.png",
        "head_base": out_dir / "head_base.png",
    }
    for name in EXPRESSION_NAMES:
        paths[f"expr_{name}"] = out_dir / f"expr_{name}.png"

    if force or not paths["head_base"].exists():
        generate_head_base(paths["head_base"])
    if force or not paths["torso"].exists():
        generate_torso(paths["torso"])
    for name in EXPRESSION_NAMES:
        p = paths[f"expr_{name}"]
        if force or not p.exists():
            generate_expression(name, p)
    return paths


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate Craftsman 2.5D RGBA textures")
    parser.add_argument("--out-dir", type=Path, default=TEX_DIR)
    parser.add_argument("--skip-existing", action="store_true")
    args = parser.parse_args()
    paths = generate_all(args.out_dir, force=not args.skip_existing)
    for k, p in paths.items():
        print(f"Generated {k}: {p}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
