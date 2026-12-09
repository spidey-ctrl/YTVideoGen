"""Generate high-resolution painted textures for the Fort Courtyard set.

Run with system Python (requires Pillow and NumPy):
    python assets/sets/fort_textures.py

Outputs into ``assets/sets/fort_tex/``:
  - ``banner_tiger.png`` (512x1536 RGBA): royal blue cloth banner with double
    gold border, upward yellow chevron, stylized white rampant tiger crest,
    woven fabric micro-texture, and alpha-cutout gold fringe.
  - ``ground_mask.png`` (1024x1024 RGBA): courtyard terrain mask matching the
    world mapping ``x in [-10, 10]``, ``y in [-6, 14]``:
      R = dirt path mask (archway (-2.35, 4.35) curving past (-0.8, 0.5))
      G = vibrant grass emitter density (around craftsman (-0.4, 0.1) & board)
      B = stone threshold pavers through the archway tunnel
"""

from __future__ import annotations

import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

TEX_DIR = Path(__file__).resolve().parent / "fort_tex"

# Shared world-to-UV bounds for the courtyard ground mesh
GROUND_MIN_X = -10.0
GROUND_MAX_X = 10.0
GROUND_MIN_Y = -6.0
GROUND_MAX_Y = 14.0


def _fbm_2d(h: int, w: int, seed: int = 42) -> np.ndarray:
    """Fast deterministic multi-octave value noise in [0, 1] using numpy."""
    rng = np.random.default_rng(seed)
    acc = np.zeros((h, w), dtype=np.float32)
    amp = 1.0
    norm = 0.0
    for grid_sz in (8, 16, 32, 64, 128):
        low = rng.random((grid_sz, grid_sz), dtype=np.float32)
        im = Image.fromarray((low * 255.0).astype(np.uint8), mode="L").resize(
            (w, h), resample=Image.Resampling.BICUBIC
        )
        acc += (np.asarray(im, dtype=np.float32) / 255.0) * amp
        norm += amp
        amp *= 0.5
    return np.clip(acc / norm, 0.0, 1.0)


def _catmull_rom_closed(
    pts: list[tuple[float, float]], samples_per_seg: int = 12
) -> list[tuple[float, float]]:
    """Return smooth closed spline points through control polygon ``pts``."""
    n = len(pts)
    out: list[tuple[float, float]] = []
    for i in range(n):
        p0 = pts[(i - 1) % n]
        p1 = pts[i]
        p2 = pts[(i + 1) % n]
        p3 = pts[(i + 2) % n]
        for s in range(samples_per_seg):
            t = s / samples_per_seg
            t2 = t * t
            t3 = t2 * t
            x = 0.5 * (
                (2.0 * p1[0])
                + (-p0[0] + p2[0]) * t
                + (2.0 * p0[0] - 5.0 * p1[0] + 4.0 * p2[0] - p3[0]) * t2
                + (-p0[0] + 3.0 * p1[0] - 3.0 * p2[0] + p3[0]) * t3
            )
            y = 0.5 * (
                (2.0 * p1[1])
                + (-p0[1] + p2[1]) * t
                + (2.0 * p0[1] - 5.0 * p1[1] + 4.0 * p2[1] - p3[1]) * t2
                + (-p0[1] + 3.0 * p1[1] - 3.0 * p2[1] + p3[1]) * t3
            )
            out.append((x, y))
    return out


def _draw_rampant_tiger(
    draw: ImageDraw.ImageDraw, W: int, H: int, blue_col: tuple[int, int, int, int]
) -> None:
    """Draw a fierce stylized rampant white tiger crest matching the Reference Video."""
    white = (245, 248, 255, 255)

    def pt(nx: float, ny: float) -> tuple[float, float]:
        cx0, cx1 = W * 0.13, W * 0.87
        cy0, cy1 = H * 0.10, H * 0.67
        return (cx0 + nx * (cx1 - cx0), cy0 + ny * (cy1 - cy0))

    # 1) Flowing S-curved tail curling upright on the left
    tail_pts = _catmull_rom_closed(
        [
            pt(0.39, 0.72),
            pt(0.24, 0.68),
            pt(0.15, 0.54),
            pt(0.12, 0.37),
            pt(0.15, 0.25),
            pt(0.24, 0.22),
            pt(0.28, 0.28),
            pt(0.23, 0.31),
            pt(0.19, 0.28),
            pt(0.18, 0.40),
            pt(0.22, 0.56),
            pt(0.33, 0.65),
            pt(0.43, 0.67),
        ],
        samples_per_seg=10,
    )
    draw.polygon(tail_pts, fill=white)

    # 2) Sleek muscular S-curved torso + standing hind leg
    body_pts = _catmull_rom_closed(
        [
            pt(0.48, 0.20),  # neck front
            pt(0.60, 0.27),  # deep chest
            pt(0.61, 0.39),  # lower chest
            pt(0.55, 0.51),  # slender waist front
            pt(0.57, 0.65),  # hip front
            pt(0.51, 0.76),  # thigh front
            pt(0.47, 0.87),  # ankle front
            pt(0.53, 0.93),  # hind paw toes
            pt(0.44, 0.96),  # hind paw sole
            pt(0.37, 0.92),  # heel
            pt(0.41, 0.82),  # hock
            pt(0.35, 0.72),  # haunch back
            pt(0.34, 0.57),  # lower spine curve
            pt(0.36, 0.41),  # arched mid-back
            pt(0.41, 0.27),  # shoulder hump
        ],
        samples_per_seg=10,
    )
    draw.polygon(body_pts, fill=white)

    # 3) Kicking raised right hind leg
    kick_leg = _catmull_rom_closed(
        [
            pt(0.49, 0.65),
            pt(0.64, 0.67),
            pt(0.75, 0.75),
            pt(0.81, 0.81),
            pt(0.76, 0.86),
            pt(0.67, 0.81),
            pt(0.58, 0.75),
            pt(0.46, 0.73),
        ],
        samples_per_seg=8,
    )
    draw.polygon(kick_leg, fill=white)

    # 4) Raised upper foreleg reaching up-right
    fore_up = _catmull_rom_closed(
        [
            pt(0.55, 0.25),
            pt(0.69, 0.24),
            pt(0.82, 0.22),
            pt(0.86, 0.27),
            pt(0.80, 0.32),
            pt(0.69, 0.32),
            pt(0.55, 0.34),
        ],
        samples_per_seg=8,
    )
    draw.polygon(fore_up, fill=white)

    # 5) Lower foreleg reaching forward-down
    fore_low = _catmull_rom_closed(
        [
            pt(0.55, 0.36),
            pt(0.69, 0.40),
            pt(0.79, 0.46),
            pt(0.81, 0.52),
            pt(0.73, 0.53),
            pt(0.63, 0.47),
            pt(0.51, 0.43),
        ],
        samples_per_seg=8,
    )
    draw.polygon(fore_low, fill=white)

    # 6) Roaring feline head with pointed ears, ruff & open snarling jaws
    head_pts = _catmull_rom_closed(
        [
            pt(0.41, 0.19),  # nape
            pt(0.40, 0.11),  # cheek back
            pt(0.44, 0.05),  # back ear tip
            pt(0.50, 0.09),  # crown
            pt(0.56, 0.04),  # front ear tip
            pt(0.61, 0.09),  # forehead
            pt(0.71, 0.10),  # bridge of nose
            pt(0.77, 0.13),  # nose tip
            pt(0.74, 0.165), # upper fang tip
            pt(0.63, 0.165), # mouth corner
            pt(0.72, 0.195), # lower jaw tip
            pt(0.66, 0.225), # chin
            pt(0.54, 0.225), # neck ruff
        ],
        samples_per_seg=8,
    )
    draw.polygon(head_pts, fill=white)

    # 7) Sharp heraldic claws & mane tufts
    claw_specs = [
        [(0.84, 0.225), (0.92, 0.20), (0.85, 0.255)],
        [(0.85, 0.260), (0.93, 0.26), (0.85, 0.290)],
        [(0.82, 0.295), (0.89, 0.32), (0.79, 0.325)],
        [(0.79, 0.470), (0.87, 0.47), (0.80, 0.500)],
        [(0.78, 0.500), (0.86, 0.53), (0.76, 0.535)],
        [(0.79, 0.785), (0.87, 0.78), (0.80, 0.818)],
        [(0.77, 0.818), (0.85, 0.85), (0.75, 0.855)],
        [(0.51, 0.915), (0.58, 0.94), (0.51, 0.952)],
        # Back-of-neck fur ruff spikes
        [(0.40, 0.21), (0.35, 0.23), (0.39, 0.25)],
        [(0.39, 0.26), (0.34, 0.28), (0.38, 0.30)],
    ]
    for tri in claw_specs:
        draw.polygon([pt(x, y) for x, y in tri], fill=white)

    # 8) Dynamic tapering royal-blue tiger stripes
    stripes = [
        # Torso & back stripes (tapered wedges)
        [(0.38, 0.30), (0.50, 0.27), (0.48, 0.305), (0.37, 0.335)],
        [(0.35, 0.39), (0.50, 0.36), (0.48, 0.395), (0.35, 0.425)],
        [(0.34, 0.48), (0.49, 0.45), (0.48, 0.485), (0.34, 0.515)],
        [(0.33, 0.57), (0.48, 0.54), (0.47, 0.575), (0.33, 0.605)],
        [(0.34, 0.66), (0.47, 0.63), (0.45, 0.665), (0.35, 0.690)],
        # Chest & belly accents
        [(0.53, 0.30), (0.61, 0.29), (0.60, 0.325), (0.52, 0.33)],
        [(0.53, 0.42), (0.60, 0.415), (0.59, 0.445), (0.52, 0.445)],
        # Forelegs
        [(0.66, 0.25), (0.70, 0.24), (0.69, 0.31), (0.65, 0.31)],
        [(0.74, 0.24), (0.78, 0.24), (0.77, 0.30), (0.73, 0.30)],
        [(0.65, 0.41), (0.70, 0.42), (0.68, 0.47), (0.63, 0.45)],
        # Hind legs
        [(0.39, 0.76), (0.49, 0.74), (0.48, 0.775), (0.38, 0.795)],
        [(0.39, 0.84), (0.47, 0.83), (0.47, 0.86), (0.39, 0.87)],
        [(0.59, 0.69), (0.65, 0.69), (0.63, 0.73), (0.57, 0.73)],
        [(0.68, 0.74), (0.74, 0.75), (0.71, 0.79), (0.66, 0.77)],
        # Tail bands
        [(0.23, 0.61), (0.30, 0.58), (0.32, 0.605), (0.25, 0.635)],
        [(0.15, 0.50), (0.22, 0.48), (0.23, 0.508), (0.16, 0.530)],
        [(0.12, 0.39), (0.19, 0.39), (0.19, 0.418), (0.12, 0.418)],
        [(0.14, 0.29), (0.20, 0.30), (0.19, 0.328), (0.13, 0.318)],
        # Fierce eye, brow & cheek stripes
        [(0.61, 0.110), (0.67, 0.105), (0.66, 0.128), (0.60, 0.128)],
        [(0.48, 0.115), (0.55, 0.105), (0.54, 0.128), (0.47, 0.138)],
        [(0.49, 0.165), (0.57, 0.160), (0.55, 0.184), (0.48, 0.190)],
    ]
    for poly in stripes:
        draw.polygon([pt(x, y) for x, y in poly], fill=blue_col)


def build_banner_texture(out_path: Path) -> Path:
    """Paint ``banner_tiger.png`` (512x1536 RGBA) with woven cloth & alpha fringe."""
    final_w, final_h = 512, 1536
    scale = 2
    W, H = final_w * scale, final_h * scale

    blue_rgb = (27, 70, 184)       # #1b46b8
    blue_dark = (20, 52, 146)
    gold_rgb = (230, 190, 58)      # #e6be3a
    gold_bright = (246, 212, 84)
    gold_dark = (182, 142, 34)

    img = Image.new("RGBA", (W, H), (*blue_rgb, 255))
    draw = ImageDraw.Draw(img)

    # Top sleeve hem & shadow crease
    draw.rectangle([0, 0, W, 34 * scale], fill=(*blue_dark, 255))
    draw.rectangle([0, 32 * scale, W, 38 * scale], fill=(*gold_dark, 255))

    # Double gold border
    draw.rectangle(
        [20 * scale, 40 * scale, W - 20 * scale, 1466 * scale],
        outline=(*gold_rgb, 255),
        width=9 * scale,
    )
    draw.rectangle(
        [38 * scale, 58 * scale, W - 38 * scale, 1448 * scale],
        outline=(*gold_bright, 255),
        width=5 * scale,
    )

    # Stylized white rampant tiger crest in center
    _draw_rampant_tiger(draw, W, H, (*blue_rgb, 255))

    # Upward yellow chevron near bottom
    chev_outer = [
        (W * 0.50, H * 0.735),
        (W * 0.77, H * 0.835),
        (W * 0.73, H * 0.858),
        (W * 0.50, H * 0.773),
        (W * 0.27, H * 0.858),
        (W * 0.23, H * 0.835),
    ]
    draw.polygon(chev_outer, fill=(*gold_bright, 255))

    # Bottom gold band above fringe
    draw.rectangle([0, 1458 * scale, W, 1474 * scale], fill=(*gold_rgb, 255))
    draw.rectangle([0, 1472 * scale, W, H], fill=(0, 0, 0, 0))

    # Crisp golden tassels with alpha cutouts along bottom edge
    tassel_count = 46
    margin = 10 * scale
    usable_w = W - 2 * margin
    step = usable_w / tassel_count
    tassel_w = max(2, step * 0.52)
    for i in range(tassel_count):
        tx0 = margin + i * step + (step - tassel_w) * 0.5
        tx1 = tx0 + tassel_w
        tip_y = H - (4 * scale if (i % 2 == 0) else 8 * scale)
        col = gold_bright if (i % 3 != 0) else gold_rgb
        draw.rectangle([tx0, 1472 * scale, tx1, tip_y], fill=(*col, 255))
        draw.rectangle([tx0, 1472 * scale, tx0 + tassel_w * 0.35, tip_y], fill=(*gold_dark, 255))

    # Downsample 2x -> 1x with LANCZOS for crisp anti-aliased silhouettes
    img = img.resize((final_w, final_h), resample=Image.Resampling.LANCZOS)

    # Apply subtle woven linen fabric micro-texture + soft vertical drape shading
    arr = np.asarray(img, dtype=np.float32)
    yy, xx = np.mgrid[0:final_h, 0:final_w]
    weave_x = np.sin(xx * (2.0 * math.pi / 4.0)) * 3.5
    weave_y = np.sin(yy * (2.0 * math.pi / 4.0)) * 3.5
    noise = (_fbm_2d(final_h, final_w, seed=77) - 0.5) * 14.0
    fold = np.sin(xx / final_w * math.pi * 3.0) * 5.0
    delta = weave_x + weave_y + noise + fold

    alpha_mask = arr[:, :, 3] > 20
    for c in range(3):
        ch = arr[:, :, c]
        ch[alpha_mask] = np.clip(ch[alpha_mask] + delta[alpha_mask], 0.0, 255.0)
        arr[:, :, c] = ch

    out_path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(arr.astype(np.uint8), mode="RGBA").save(out_path)
    return out_path


def _smoothstep(edge0: float, edge1: float, x: np.ndarray) -> np.ndarray:
    t = np.clip((x - edge0) / (edge1 - edge0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def _polyline_distance(wx: np.ndarray, wy: np.ndarray, poly: list[tuple[float, float]]) -> np.ndarray:
    """Compute minimum Euclidean distance from grid points ``(wx, wy)`` to polyline."""
    min_d2 = np.full_like(wx, 1e9, dtype=np.float32)
    for (ax, ay), (bx, by) in zip(poly[:-1], poly[1:]):
        abx = bx - ax
        aby = by - ay
        len2 = abx * abx + aby * aby + 1e-8
        t = np.clip(((wx - ax) * abx + (wy - ay) * aby) / len2, 0.0, 1.0)
        cx = ax + t * abx
        cy = ay + t * aby
        d2 = (wx - cx) ** 2 + (wy - cy) ** 2
        min_d2 = np.minimum(min_d2, d2)
    return np.sqrt(min_d2)


def build_ground_mask(out_path: Path) -> Path:
    """Paint ``ground_mask.png`` (1024x1024 RGBA) encoding dirt path, grass, and pavers."""
    size = 1024
    u = np.linspace(0.0, 1.0, size, dtype=np.float32)
    v = np.linspace(1.0, 0.0, size, dtype=np.float32)
    uu, vv = np.meshgrid(u, v)
    wx = GROUND_MIN_X + uu * (GROUND_MAX_X - GROUND_MIN_X)
    wy = GROUND_MIN_Y + vv * (GROUND_MAX_Y - GROUND_MIN_Y)

    # Smooth dirt path curving from archway (-2.35, 4.35) down-right past (-0.8, 0.5)
    # while leaving (-0.42, 0.12) craftsman and (0.45, 0.22) hero board in grass.
    path_centerline = [
        (-2.35, 11.5),
        (-2.35, 6.2),
        (-2.35, 4.35),
        (-2.08, 3.25),
        (-1.55, 2.30),
        (-1.12, 1.40),
        (-0.86, 0.50),
        (-0.88, -0.75),
        (-1.02, -2.50),
        (-1.20, -5.50),
    ]
    dist_path = _polyline_distance(wx, wy, path_centerline)

    # Smooth continuous width taper from 0.94m at archway down to 0.42m past (-0.8, 0.5)
    t_w = _smoothstep(0.0, 4.1, wy)
    half_w = 0.42 + (0.94 - 0.42) * t_w

    fbm = _fbm_2d(size, size, seed=108)
    fbm_fine = _fbm_2d(size, size, seed=219)
    noisy_dist = dist_path + (fbm - 0.5) * 0.24 + (fbm_fine - 0.5) * 0.09

    # Dirt path weight R: 1.0 inside path, smooth 0.30m organic border blend
    dirt_mask = np.clip(1.0 - (noisy_dist - half_w) / 0.30, 0.0, 1.0)

    # Stone threshold pavers inside the archway tunnel & immediate apron
    paver_x = np.clip(1.0 - (np.abs(wx - (-2.35)) - 0.92) / 0.20, 0.0, 1.0)
    paver_mask = np.where(
        np.abs(wx - (-2.35)) < 1.15,
        paver_x * np.clip((wy - 3.85) / 0.35, 0.0, 1.0) * np.clip((8.1 - wy) / 0.45, 0.0, 1.0),
        0.0,
    )
    paver_mask = np.clip(paver_mask, 0.0, 1.0)

    # Wall footprint exclusion (covers left wing, recessed niche, corner pier & right wing cleanly)
    wall_left = (wx < -0.35) & (wy > 4.25) & (wy < 7.45) & (np.abs(wx - (-2.35)) > 1.05)
    wall_recess = (wx >= -0.55) & (wx <= 0.35) & (wy > 4.55) & (wy < 6.60)
    wall_corner_pier = (wx >= -0.05) & (wx <= 0.45) & (wy >= 3.80) & (wy <= 4.75)

    dx_r = 6.5 - 0.15
    dy_r = 2.2 - 3.85
    len_r = math.hypot(dx_r, dy_r)
    ux_r, uy_r = dx_r / len_r, dy_r / len_r
    nx_r, ny_r = -uy_r, ux_r
    along_r = (wx - 0.15) * ux_r + (wy - 3.85) * uy_r
    perp_r = (wx - 0.15) * nx_r + (wy - 3.85) * ny_r
    wall_right = (along_r > -0.15) & (along_r < len_r + 1.5) & (perp_r > -0.05) & (perp_r < 2.2)

    inside_wall = wall_left | wall_recess | wall_corner_pier | wall_right | ((wy > 4.25) & (np.abs(wx - (-2.35)) <= 1.05))

    # Grass density weight G: uniformly lush outside dirt path, pavers, and wall footprints
    grass_mask = (1.0 - dirt_mask) * (1.0 - paver_mask)
    grass_mask = np.where(inside_wall, 0.0, grass_mask)
    grass_mask = np.where(dirt_mask > 0.60, 0.0, grass_mask)

    rgba = np.zeros((size, size, 4), dtype=np.uint8)
    rgba[:, :, 0] = np.clip(dirt_mask * 255.0, 0, 255).astype(np.uint8)
    rgba[:, :, 1] = np.clip(grass_mask * 255.0, 0, 255).astype(np.uint8)
    rgba[:, :, 2] = np.clip(paver_mask * 255.0, 0, 255).astype(np.uint8)
    rgba[:, :, 3] = 255

    out_path.parent.mkdir(parents=True, exist_ok=True)
    im = Image.fromarray(rgba, mode="RGBA").filter(ImageFilter.GaussianBlur(radius=1.0))
    im.save(out_path)
    return out_path


def ensure_textures(force: bool = False) -> dict[str, Path]:
    """Ensure ``banner_tiger.png`` and ``ground_mask.png`` exist and return paths."""
    TEX_DIR.mkdir(parents=True, exist_ok=True)
    banner_path = TEX_DIR / "banner_tiger.png"
    ground_path = TEX_DIR / "ground_mask.png"
    if force or not banner_path.exists():
        build_banner_texture(banner_path)
    if force or not ground_path.exists():
        build_ground_mask(ground_path)
    return {"banner_tiger": banner_path, "ground_mask": ground_path}


if __name__ == "__main__":
    paths = ensure_textures(force=True)
    for k, p in paths.items():
        print(f"Generated {k}: {p}")
