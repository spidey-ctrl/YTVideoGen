"""The pond as one painted picture (opt-in: clapham_pond with a `painted` setting).

Every pixel of the frame is worked out from the camera's ray: sky, the far wood, grass, an irregular shore, the water,
what the calm water mirrors, reeds, oaks and leaves. So the pond has no drawn ellipse, its reflections are sharp at the
frame's full size and no card ends in the picture. The painting is shown on one glass_water.Sheet in front of the camera.

The `painted` setting (metres; a number may be keys over the Shot's clock):

    shore   [[x, y], ...] the water's edge, clockwise or not, smoothed into one closed curve with a small wobble
    calm    a list of smooth areas that mirror the sky: {"oval": [cx, cy, rx, ry]}, {"left_of": x}, {"right_of": x},
            {"beyond": y}, {"short_of": y} or {"crescent": [width, from x]} (along the shore); the rest of the water is rough
    ripples {"gap": 0.3, "size": 1.0, "speed": 1.0}: the strokes on the rough water
    oaks    [{"at": [x, y], "w": 3, "h": 4, "file": 0, "sway": degrees, "mirror": true}]: painted_oak_<file>.png,
            standing
    reeds   [{"x": [a, b], "y": [c, d], "n": 60, "h": 0.6, "lean": 0.3, "seed": 1, "head": true}]
            "mirror": true (opt-in) hangs a darker reflection of the bed in the water below it
    tufts   {"n": 500, "x": [a, b], "y": [c, d], "h": 0.12, "seed": 2}: grass tufts scattered on the land
    stones  [[x, y, radius], ...]
    path    [[x, y], ...] a dirt path's middle line; path_width
    leaves  [{"from": [x, y, z], "to": [x, y, z], "start": s, "time": s, "size": m, "spin": turns, "arc": m}]
    glints  [[x, y, pixels], ...] on the calm water
    clouds  [[bearing, height, half width, half depth], ...] in degrees; they are mirrored too
    cloud_wave  (opt-in) degrees: how far the water draws the reflected clouds out sideways, with soft broken edges
    cloud_speed  (opt-in) degrees a second the clouds drift toward the right (default 0.25)

Opt-in (a Shot without them is unchanged):
    rainbow {"at": keys [u, v], "size": [ru, rv], "strength"}: a very faint rainbow tint on the water that fades away with
            no edge, in frame pixels
    sprites [{"file": texture name, "at": keys [u, v], "width": frame pixels, "angle": keys degrees, "squash": 0..1 (foreshortened, lying flat), "float": true (it lies
            on the water: a thin waterline and a soft reflection joined to its lower edge)}], drawn over the painting
            "float": "flat" is a thing with no thickness to speak of (a leaf): a thin dark contact line along its whole
            edge and a short soft smear of its colour below, joined to it, with no mirrored copy
    mirror_long  an oak's own setting (with "mirror": false): {"to": v, "grow": 1.3, "soft": pixels}: its reflection
            drawn long, from its foot down to frame row v, wider and softer toward the viewer, and still
    sparks  [{"at": keys [u, v], "size": keys pixels}]: four-pointed glints over the sprites
            (a sprite's "width" and "squash" may be keys too)
    sky, mirror  [[degrees of elevation, [r, g, b]], ...] in place of the day sky and what the calm water shows of it
    tone    [r, g, b] multiplies the far wood, the land, the bank and the grass: the colour of the light
    near_shade  [frame row, share]: darkens toward the foot of the frame, to that share of the light
    sprite_zoom  {"about": [u, v], "by": keys}: the sprites and sparks grow about that point, as under a push-in
    dusk    keys 0..1 (in the place, not in `painted`): a warm amber light over everything in front of the camera too
"""

import math

import numpy as np

import common as c
import glass_water as gw
import water_surface_cutaway as ws

FAR = 42.0  # metres: where the grass ends and the far wood stands
SKY = ((-90, (232, 234, 222)), (0, (232, 234, 222)), (4, (206, 224, 230)), (11, (160, 197, 226)), (30, (110, 160, 208)),
       (90, (78, 128, 186)))
# What the calm water shows, by the height in degrees of the mirrored ray: deeper and richer than the sky itself.
MIRROR = ((0, (206, 220, 214)), (5, (170, 204, 220)), (11, (122, 176, 212)), (18, (78, 140, 190)), (28, (48, 104, 158)),
          (45, (30, 76, 122)), (90, (18, 48, 88)))


def _ramp(value, stops):
    at = [s[0] for s in stops]
    return np.stack([np.interp(value, at, [s[1][i] for s in stops]) for i in range(3)], axis=-1)


def _noise(x, y, size, seed):
    """Smooth value noise, 0..1, with cells `size` metres across."""
    table = np.random.default_rng(seed).random((256, 256))
    gx, gy = x / size, y / size
    ix, iy = np.floor(gx).astype(int), np.floor(gy).astype(int)
    fx, fy = gx - ix, gy - iy
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b = table[ix % 256, iy % 256], table[(ix + 1) % 256, iy % 256]
    d, e = table[ix % 256, (iy + 1) % 256], table[(ix + 1) % 256, (iy + 1) % 256]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (d * (1 - fx) + e * fx) * fy


def _closed_curve(points, per=24):
    """A smooth closed curve (Catmull-Rom) through the points."""
    p = np.asarray(points, dtype=float)
    u = np.linspace(0, 1, per, endpoint=False)[:, None]
    out = []
    for i in range(len(p)):
        a, b, d, e = (p[(i + k - 1) % len(p)] for k in range(4))
        out.append(0.5 * (2 * b + (d - a) * u + (2 * a - 5 * b + 4 * d - e) * u ** 2 + (3 * b - a - 3 * d + e) * u ** 3))
    return np.concatenate(out)


class Field:
    """Signed distance to a closed outline (negative inside), worked out once on a grid and read smoothly."""

    def __init__(self, curve, pad=3.0, step=0.035):
        lo, hi = curve.min(axis=0) - pad, curve.max(axis=0) + pad
        self.lo, self.step = lo, step
        nx, ny = (np.ceil((hi - lo) / step).astype(int) + 1)
        x, y = np.meshgrid(lo[0] + np.arange(nx) * step, lo[1] + np.arange(ny) * step)
        dist = np.full(x.shape, 1e9)
        inside = np.zeros(x.shape, dtype=bool)
        for (ax, ay), (bx, by) in zip(curve, np.roll(curve, -1, axis=0)):
            ex, ey = bx - ax, by - ay
            u = np.clip(((x - ax) * ex + (y - ay) * ey) / max(ex * ex + ey * ey, 1e-12), 0, 1)
            dist = np.minimum(dist, (x - ax - u * ex) ** 2 + (y - ay - u * ey) ** 2)
            cross = (ay > y) != (by > y)
            inside ^= cross & (x < ax + ex * (y - ay) / (ey if ey else 1e-12))
        self.d = np.sqrt(dist) * np.where(inside, -1.0, 1.0)

    def __call__(self, x, y):
        ny, nx = self.d.shape
        gx = np.clip((x - self.lo[0]) / self.step, 0, nx - 1.001)
        gy = np.clip((y - self.lo[1]) / self.step, 0, ny - 1.001)
        ix, iy = gx.astype(int), gy.astype(int)
        fx, fy = gx - ix, gy - iy
        near = (self.d[iy, ix] * (1 - fx) + self.d[iy, ix + 1] * fx) * (1 - fy) + (
            self.d[iy + 1, ix] * (1 - fx) + self.d[iy + 1, ix + 1] * fx) * fy
        # beyond the grid it is far outside the water
        out = (x < self.lo[0]) | (y < self.lo[1]) | (x > self.lo[0] + nx * self.step) | (y > self.lo[1] + ny * self.step)
        return np.where(out, 9.0, near)


class Wood:
    """The far bank's wood and the hills behind, as a picture over bearing and height in degrees, so that it is the
    same seen directly and mirrored."""

    def __init__(self, seed=9):
        rng = np.random.default_rng(seed)
        az = np.arange(-70, 70.01, 0.06)
        el = np.arange(-0.6, 9.0, 0.06)
        a, e = np.meshgrid(az, el)
        rgb = np.zeros(a.shape + (3,))
        alpha = np.zeros(a.shape)

        def lay(mask, colour):
            nonlocal rgb, alpha
            rgb, alpha = gw.add(rgb, alpha, colour, mask)

        def soft(d):  # d in degrees, negative inside
            return np.clip(0.5 - d / 0.07, 0, 1)

        for colour, base, amp, k in (((158, 184, 196), 3.1, 1.2, 0.07), ((134, 164, 168), 1.9, 0.9, 0.13)):  # hills
            ridge = base + amp * (0.6 * np.sin(a * k + base) + 0.4 * np.sin(a * k * 2.7 + 2 * base))
            lay(soft(e - ridge), colour)

        def crown(x, y, wide, tall, colour, lit):
            cols = slice(*np.searchsorted(az, (x - wide * 1.3, x + wide * 1.3)))
            rows = slice(*np.searchsorted(el, (y - tall * 1.3, y + tall * 1.3)))
            if cols.start == cols.stop or rows.start == rows.stop:
                return
            u, v = (a[rows, cols] - x) / wide, (e[rows, cols] - y) / tall
            lump = 1 + 0.13 * np.sin(7 * np.arctan2(v, u) + x * 3.0)
            d = (np.hypot(u, v) - lump) * min(wide, tall)
            for part, col, mask in ((0, (78, 74, 70), soft(d - 0.07)), (1, colour, soft(d)),
                                    (2, lit, soft(np.maximum(d, (np.hypot(u + 0.25, v - 0.35) - 0.55) * tall)))):
                rgb[rows, cols], alpha[rows, cols] = gw.add(rgb[rows, cols], alpha[rows, cols], col, mask * (0.55 if part == 0 else 1))

        tones = (((128, 112, 100), (146, 130, 114)), ((116, 112, 90), (136, 132, 104)), ((140, 116, 92), (160, 136, 108)),
                 ((100, 118, 86), (120, 138, 98)))
        x = -70.0
        while x < 70:  # the back row of bare winter crowns
            tall = rng.uniform(0.55, 1.7)
            crown(x, 0.5 + tall * 0.55, tall * rng.uniform(0.75, 1.15), tall, *tones[rng.integers(4)])
            x += rng.uniform(0.7, 2.0)
        x = -70.0
        while x < 70:  # trunks and a few twigs under the crowns
            top = rng.uniform(0.5, 1.1)
            lay(soft(np.maximum(np.abs(a - x - (e - 0.2) * rng.uniform(-0.15, 0.15)) - 0.05, np.abs(e - top / 2) - top / 2)), (92, 78, 70))
            x += rng.uniform(1.0, 2.6)
        x = -70.0
        while x < 70:  # the hedge in front
            tall = rng.uniform(0.22, 0.55)
            crown(x, tall * 0.35, tall * rng.uniform(1.4, 2.4), tall, (92, 112, 66), (116, 136, 78))
            x += rng.uniform(0.5, 1.2)
        lay(soft(np.maximum(e - 0.12, -0.6 - e)), (96, 120, 64))
        rgb = gw.over(rgb, (200, 214, 218), 0.14)
        self.picture = np.concatenate([rgb / 255.0, alpha[..., None]], axis=-1).astype(np.float32)
        self.span = (az[0], az[-1] - az[0], el[0], el[-1] - el[0])

    def __call__(self, az, el):
        a0, aw, e0, eh = self.span
        return gw.sample(self.picture, (az - a0) / aw, (el - e0) / eh)


def _shrink(pixels, width):
    """Halve a picture until it is near `width` pixels wide, so that a small oak does not sparkle."""
    while pixels.shape[1] >= max(2.0 * width, 64):
        p = pixels * np.concatenate([pixels[..., 3:]] * 3 + [np.ones_like(pixels[..., 3:])], axis=-1)
        p = (p[0::2, 0::2] + p[1::2, 0::2] + p[0::2, 1::2] + p[1::2, 1::2]) / 4
        p[..., :3] /= np.maximum(p[..., 3:], 1e-6)
        pixels = p
    return pixels


def _box(a, r):
    """Box blur of a 2-d array by r cells each way, in both directions (0 outside)."""
    for axis in (0, 1):
        pad = [(r + 1, r) if i == axis else (0, 0) for i in range(a.ndim)]
        total = np.cumsum(np.pad(a, pad), axis=axis)
        n = a.shape[axis]
        a = (np.take(total, range(2 * r + 1, 2 * r + 1 + n), axis=axis) - np.take(total, range(0, n), axis=axis)) / (2 * r + 1)
    return a


def _blur(pixels, radius):
    """A soft copy of an RGBA picture, blurred without dark fringes (two box passes over premultiplied colour)."""
    r = int(round(radius))
    if r < 1:
        return pixels
    p = np.dstack([pixels[..., :3] * pixels[..., 3:], pixels[..., 3]]).astype(np.float64)
    for _ in range(2):
        p = np.dstack([_box(p[..., i], r) for i in range(4)])
    p[..., :3] /= np.maximum(p[..., 3:], 1e-6)
    return p.astype(np.float32)


class Painting:
    """Paints one frame after another; `view` is a glass_water.View of the camera."""

    def __init__(self, spec, pictures):
        self.spec, self.pictures = spec, pictures
        curve = _closed_curve(spec["shore"])
        x, y = curve[:, 0], curve[:, 1]
        wob = float(spec.get("wobble", 0.06))
        nx = x + wob * (np.sin(y * 4.1 + x * 1.3) + 0.6 * np.sin(y * 9.7 - x * 4.3))
        ny = y + wob * (np.sin(x * 3.7 - y * 1.1 + 2) + 0.6 * np.sin(x * 8.9 + y * 5.1))
        self.shore = Field(np.stack([nx, ny], axis=1))
        self.path = None
        if spec.get("path"):
            line = np.asarray(spec["path"], dtype=float)
            self.path = line
        self.wood = Wood()
        rng = np.random.default_rng(12)
        ripple = spec.get("ripples", {})
        gap = float(ripple.get("gap", 0.34))
        lo, hi = curve.min(axis=0), curve.max(axis=0)
        homes = []
        for j, gy in enumerate(np.arange(lo[1], hi[1], gap * 0.75)):
            for gx in np.arange(lo[0], hi[0], gap * 1.25):
                homes.append((gx + rng.uniform(-0.4, 0.4) * gap + (j % 2) * gap * 0.6, gy + rng.uniform(-0.3, 0.3) * gap,
                              rng.uniform(0.55, 1.25), rng.random()))
        homes = np.array(homes)
        homes = homes[self.shore(homes[:, 0], homes[:, 1]) < -0.1]
        self.homes = homes[np.argsort(-homes[:, 1])]

    def at(self, value, t):
        return float(c.track(value, t))

    def calm(self, x, y, t):
        """Distance outside the smooth water, in metres (negative on the mirror), and an angle for its ragged edge."""
        field = np.full(np.shape(x), 99.0)
        theta = np.zeros(np.shape(x))
        for shape in self.spec.get("calm", ()):
            if "oval" in shape:
                cx, cy, rx, ry = (self.at(v, t) for v in shape["oval"])
                if min(rx, ry) < 0.03:
                    continue
                one = (np.hypot((x - cx) / rx, (y - cy) / ry) - 1) * min(rx, ry)
                angle = np.arctan2((y - cy) / ry, (x - cx) / rx)
            elif "crescent" in shape:  # the water within `wide` of the shore, right of x
                wide, x0 = (self.at(v, t) for v in shape["crescent"])
                taper = np.clip((x - x0) / max(1e-3, 0.9), 0, 1)
                one = np.maximum(-self.shore(x, y) - wide * taper, x0 - x)
                angle = y * 1.6
            elif "short_of" in shape:
                one, angle = y - self.at(shape["short_of"], t) - 0.14 * np.sin(x * 1.7), x * 1.4
            elif "left_of" in shape:
                one, angle = x - self.at(shape["left_of"], t) - 0.16 * np.sin(y * 1.3 + 0.5), y * 0.9
            elif "right_of" in shape:
                one, angle = self.at(shape["right_of"], t) - x - 0.1 * np.sin(y * 2.3 + 0.5), y * 1.4
            else:
                one, angle = self.at(shape["beyond"], t) - y - 0.1 * np.sin(x * 1.9), x * 1.4
            theta = np.where(one < field, angle, theta)
            field = np.minimum(field, one)
        return field, theta

    def frame(self, view, t):
        self.view, self.t = view, t
        spec, eye = self.spec, view.eye
        az, el = view.angles()
        u, v = view.u, view.v

        # sky, clouds, the far wood
        rgb = _ramp(el, spec.get("sky", SKY))
        clouds = [(x + float(spec.get("cloud_speed", 0.25)) * t, y, w, d) for x, y, w, d in spec.get("clouds", ())]
        if clouds:
            body, base = gw.puffs(view, az, el, clouds)
            rgb = gw.over(rgb, (250, 250, 244), body * 0.95)
            rgb = gw.over(rgb, (214, 226, 234), base * 0.9)
        base_el = -math.degrees(math.atan2(eye[2], FAR))
        wood, cover = self.wood(az, el - base_el)
        tone = np.array(spec.get("tone", (1.0, 1.0, 1.0)), dtype=float)  # opt-in: the colour of the light on the land
        rgb = gw.over(rgb, wood * tone, cover)
        sky_part = rgb

        # the ground
        x, y, hit = view.on_level(0.0)
        dist = np.hypot(x - eye[0], y - eye[1])
        ground = hit & (dist < FAR) & (el < base_el + 0.05)
        grass = self._grass(x, y, dist)
        if self.path is not None:
            grass = self._path(grass, x, y)
        grass = gw.over(grass, (168, 188, 172), np.clip((dist - 14) / 50, 0, 0.45))
        rgb = np.where(ground[..., None], grass * tone, rgb)

        # shore and water
        s = self.shore(x, y)
        s_px = view.pixels_from(np.where(ground, s, 9.0))
        s_px = np.where(ground, s_px, 99.0)
        earth_w = 0.2 + 0.11 * (_noise(x, y, 0.55, 3) - 0.5) * 2

        def band(upto):  # everything inside `upto` metres out from the water's edge
            return view.cover(view.pixels_from(np.where(ground, s - upto, 9.0))) * ground

        for colour, upto in (((88, 118, 52), earth_w + 0.09), ((172, 146, 98), earth_w), ((146, 120, 80), earth_w * 0.55),
                             ((92, 76, 50), 0.05)):
            rgb = gw.over(rgb, tone * colour, band(upto))
        water_a = view.cover(s_px) * ground
        rows = water_a.max(axis=1) > 0
        if rows.any():
            water = self._water(x, y, s, water_a, az, el, base_el, clouds)
            rgb = gw.over(rgb, water, water_a)

        rgb = self._stones(rgb)
        rgb = self._things(rgb)
        rgb = self._leaves(rgb)
        shade = spec.get("near_shade")  # opt-in: [frame row where it starts, share of light left at the foot]
        if shade:
            fall = np.clip((v - shade[0]) / (960 - shade[0]), 0, 1)
            rgb = rgb * (1 - (1 - shade[1]) * fall)[..., None]
        rgb = self._sprites(rgb)
        return rgb

    def _rainbow(self, water):
        spec = self.spec.get("rainbow")
        if not spec:
            return water
        view = self.view
        u0, v0 = c.track(spec["at"], self.t)
        ru, rv = spec["size"]
        du, dv = (view.u - u0) / ru, (view.v - v0) / rv
        r = np.hypot(du, dv) * (1 + 0.16 * np.sin(3 * np.arctan2(dv, du) + 0.8 * self.t) + 0.1 * np.sin(du * 4 + dv * 3))
        fade = np.clip(1 - r, 0, 1) ** 1.3 * float(spec.get("strength", 0.3))
        phase = (du * 0.55 + dv * 1.1 + 0.25 * np.sin(du * 2.3 + self.t * 0.6)) * 6.5 + self.t * 0.5
        tint = np.stack([178 + 62 * np.sin(phase + shift) for shift in (0.0, 2.1, 4.2)], axis=-1)
        return water * (1 - fade[..., None]) + tint * fade[..., None]

    def _sprites(self, rgb):
        view, t = self.view, self.t
        push = self.spec.get("sprite_zoom")  # opt-in: the sprites and sparks grow about a point, as a camera pushing in
        cu, cv = push["about"] if push else (0.0, 0.0)
        zoom = float(c.track(push["by"], t)) if push else 1.0
        for item in self.spec.get("sprites", ()):
            picture = self.pictures[item["file"]]
            u0, v0 = c.track(item["at"], t)
            u0, v0 = cu + (u0 - cu) * zoom, cv + (v0 - cv) * zoom
            wide = float(c.track(item["width"], t)) * zoom
            tall = wide * picture.shape[0] / picture.shape[1]
            turn = math.radians(float(c.track(item.get("angle", 0.0), t)))
            small = _shrink(picture, wide * view.k)
            du, dv = view.u - u0, (view.v - v0) / float(c.track(item.get("squash", 1.0), t))  # flat things are seen foreshortened
            x = (du * math.cos(turn) + dv * math.sin(turn)) / wide + 0.5
            y = 0.5 - (-du * math.sin(turn) + dv * math.cos(turn)) / tall
            colour, cover = gw.sample(small, x, y)
            if item.get("float") == "flat":  # opt-in: lies flat, so no mirrored copy
                rgb = self._flat_float(rgb, colour, cover)
            elif item.get("float"):
                # the reflection hangs from the lower edge of the thing, column by column, so nothing gaps between them
                solid = cover > 0.5
                has = solid.any(axis=0)
                low = np.where(has, solid.shape[0] - 1 - np.argmax(solid[::-1], axis=0), 0)
                rows = np.arange(solid.shape[0])[:, None]
                below = rows - low[None, :]
                wave = np.round(2.2 * view.k * np.sin(below / (3.5 * view.k) + 2.4 * t)).astype(int)
                source = np.clip(low[None, :] - below, 0, solid.shape[0] - 1)
                cols = np.clip(np.arange(solid.shape[1])[None, :] + wave * (below > 4), 0, solid.shape[1] - 1)
                mirrored, m_cover = colour[source, cols], cover[source, cols]
                fade = np.clip(1 - below / (tall * item.get("squash", 1.0) * 0.5 * view.k), 0, 1) * (below > 0) * has[None, :]
                rgb = gw.over(rgb, mirrored * 0.45 + np.array((24, 54, 84)) * 0.55, m_cover * fade * 0.75)
                # the thin line where it touches the water
                line = np.zeros_like(cover)
                for step, weight in ((2, 0.9), (4, 0.7), (6, 0.35)):
                    n = max(1, int(round(step * view.k)))
                    moved = np.roll(cover, n, axis=0)
                    moved[:n] = 0
                    line = np.maximum(line, np.clip(moved - cover, 0, 1) * weight)
                rgb = gw.over(rgb, (26, 44, 60), line)
            rgb = gw.over(rgb, colour, cover)
        for i, spark in enumerate(self.spec.get("sparks", ())):
            (u0, v0), size = c.track(spark["at"], t), float(c.track(spark["size"], t))
            if size <= 0.5:
                continue
            u0, v0, size = cu + (u0 - cu) * zoom, cv + (v0 - cv) * zoom, size * zoom
            du, dv = np.abs(view.u - u0), np.abs(view.v - v0)
            star = np.sqrt(du / size) + np.sqrt(dv / size) - 1.0
            rgb = gw.over(rgb, (255, 255, 246), np.clip(0.5 - view.pixels_from(star) * view.k, 0, 1))
        return rgb

    def _grass(self, x, y, dist):
        n1, n2 = _noise(x, y, 1.7, 1), _noise(x, y * 1.6, 0.42, 2)
        rgb = np.zeros(x.shape + (3,)) + (112, 148, 62)
        rgb = gw.over(rgb, (98, 134, 54), np.clip((n1 - 0.52) * 14, 0, 1))
        rgb = gw.over(rgb, (130, 162, 68), np.clip((0.42 - n1) * 14, 0, 1))
        rgb = gw.over(rgb, (122, 156, 66), np.clip((n2 - 0.66) * 16, 0, 1) * np.clip(1.6 - dist / 14, 0, 1))
        rgb = gw.over(rgb, (146, 140, 78), np.clip((_noise(x, y, 0.9, 5) - 0.72) * 10, 0, 1) * 0.6)
        return rgb

    def _path(self, rgb, x, y):
        d = np.full(x.shape, 99.0)
        for (ax, ay), (bx, by) in zip(self.path[:-1], self.path[1:]):
            ex, ey = bx - ax, by - ay
            k = np.clip(((x - ax) * ex + (y - ay) * ey) / (ex * ex + ey * ey), 0, 1)
            d = np.minimum(d, np.hypot(x - ax - k * ex, y - ay - k * ey))
        d = d - float(self.spec.get("path_width", 0.55)) - 0.1 * (_noise(x, y, 0.5, 8) - 0.5)
        view = self.view
        rgb = gw.over(rgb, (132, 118, 74), view.cover(view.pixels_from(d - 0.09)))
        rgb = gw.over(rgb, (188, 162, 116), view.cover(view.pixels_from(d)))
        return gw.over(rgb, (172, 146, 102), view.cover(view.pixels_from(d)) * np.clip((_noise(x, y, 0.28, 9) - 0.6) * 12, 0, 1))

    def _water(self, x, y, s, water_a, az, el, base_el, clouds):
        view, t, spec = self.view, self.t, self.spec
        eye = view.eye
        u, v = view.u, view.v
        down = np.maximum(-el, 0.05)

        # rough water: darker and greener near, hazier far, with soft lighter and darker drifts
        dist = np.hypot(x - eye[0], y - eye[1])
        rough = _ramp(dist, ((2, (44, 82, 96)), (6, (56, 96, 112)), (13, (74, 116, 130)), (30, (112, 150, 160))))
        drift = _noise(x + 0.25 * t, y * 2.6, 0.7, 14)
        rough = gw.over(rough, (40, 82, 106), np.clip((drift - 0.6) * 7, 0, 1) * 0.55)
        rough = gw.over(rough, (132, 176, 194), np.clip((0.36 - drift) * 7, 0, 1) * 0.45)
        field, theta = self.calm(x, y, t)
        rough = self._strokes(rough, t)

        # the mirror
        waver = (np.sin(v * 0.23 + 2.1 * t) * 0.6 + np.sin(v * 0.67 - 1.4 * t + u * 0.011) * 0.4)
        maz = az + 0.16 * waver
        high = down * float(spec.get("lift", 1.0)) + 0.07 * np.sin(u * 0.043 + v * 0.02 + 1.7 * t)
        glass = _ramp(high, spec.get("mirror", MIRROR))
        if clouds:
            shine = float(spec.get("cloud_shine", 0.5))
            wave = float(spec.get("cloud_wave", 0.0))
            if wave:  # opt-in: the reflected clouds are drawn out in level slivers, with soft broken edges
                ripple = np.sin(v * 0.29 + 2.0 * t) + 0.6 * np.sin(v * 0.71 - 1.3 * t + u * 0.012)
                body = sum(gw.puffs(view, maz + wave * (ripple + shift), high + 0.25 * wave * shift, clouds)[0]
                           for shift in (-1.2, -0.4, 0.4, 1.2)) / 4
            else:
                body = gw.puffs(view, maz, high, clouds)[0]
            glass = gw.over(glass, (196, 220, 234), body * shine)
        # light drawn out in level strokes: the sky's clouds as the water stretches them
        for az0, el0, half, thick, strength in spec.get("streaks", ()):
            d = np.maximum(np.abs(high - el0 - 0.3 * np.sin(maz * 0.4 + az0)) - thick * np.clip(1 - ((maz - az0 - 0.3 * t) / half) ** 2, 0, 1),
                           np.abs(maz - az0 - 0.3 * t) - half)
            glass = gw.over(glass, (206, 228, 238), np.clip(0.5 - view.pixels_from(d) / 6.0, 0, 1) * strength)
        wood, cover = self.wood(maz, down + base_el)
        glass = gw.over(glass, wood * 0.72 + np.array((30, 66, 96)) * 0.28, cover)
        for oak in sorted((o for o in spec.get("oaks", ()) if o.get("mirror", True)), key=lambda o: -o["at"][1]):
            glass = self._oak(glass, oak, mirrored=True)

        for oak in spec.get("oaks", ()):
            if oak.get("mirror_long"):  # opt-in
                glass = self._oak_long(glass, oak)

        out = view.pixels_from(field)
        inside, edge = self._edge(np.where(water_a > 0, out, 99.0), theta, t, float(spec.get("edge", 60.0)))
        water = rough * (1 - inside[..., None]) + glass * inside[..., None]

        # the bank in the water: a dark reflected strip under each far edge, and shallows along the sides
        shallow = np.clip(1 + s / 0.3, 0, 1) * water_a
        water = gw.over(water, (108, 122, 92), shallow * 0.5)
        k = view.k
        under = np.zeros_like(water_a)
        for px, weight in ((5, 0.75), (11, 0.55), (18, 0.3)):
            n = max(1, int(round(px * k)))
            moved = np.roll(1 - water_a, n, axis=0)
            moved[:n] = 0
            wig = int(round(2 * k))
            aside = np.roll(moved, wig, axis=1)
            aside[:, :wig] = moved[:, :wig]  # nothing comes round from the other side of the frame
            moved = np.where((np.sin(v * 1.1 + 3 * t + u * 0.05) > 0), aside, moved)
            under = np.maximum(under, moved * weight)
        water = gw.over(water, (52, 62, 40), under * water_a)

        for gx, gy, size in spec.get("glints", ()):
            u0, v0 = view.project((gx, gy, 0.0))
            water = gw.glints(water, view, [(u0, v0, size)], t + gx, inside)
        return self._rainbow(water)

    def _edge(self, out, theta, t, width):
        """The smooth water's edge, with no line round it: it breaks up into short level flecks of uneven length that
        thin out into the ripples. `out` is the distance outside the smooth outline in frame pixels. Returns the
        mirror's cover and how far toward the edge each pixel is."""
        u, v = self.view.u, self.view.v
        out = out - width * (0.22 * np.sin(3 * theta + 0.7) + 0.14 * np.sin(5 * theta + 2.1 - 0.3 * t))
        flecks = 0.65 * _noise(u + 14 * t + 9 * np.sin(v * 0.05), v * 7.0, 34.0, 21) + 0.35 * _noise(u - 9 * t, v * 4.0, 15.0, 22)
        flecks = np.clip((flecks - 0.5) * 1.9 + 0.5, 0, 1)
        gone = np.clip((out + 0.6 * width) / width, 0, 1)
        cover = np.clip((flecks - gone) * 7 + 0.5, 0, 1)
        cover = np.where(gone <= 0, 1.0, np.where(gone >= 1, 0.0, cover))
        return cover, np.clip((out + width) / (1.3 * width), 0, 1)

    def _strokes(self, rgb, t):
        """Curved ripple strokes, each a dark hollow with a pale crest, smaller with distance, wiped out on the mirror."""
        view, ripple = self.view, self.spec.get("ripples", {})
        homes = self.homes
        speed, size = float(ripple.get("speed", 1.0)), float(ripple.get("size", 1.0))
        phase = (t * 0.6 * speed + homes[:, 3]) % 1.0
        xs = homes[:, 0] + (phase - 0.5) * 0.3 * speed
        ys = homes[:, 1]
        half = 0.085 * homes[:, 2] * size
        keep = (self.calm(xs - half, ys, t)[0] > 0.02) & (self.calm(xs + half, ys, t)[0] > 0.02) & (
            self.shore(xs, ys) < -0.08) & (self.shore(xs + half, ys) < -0.02) & (self.shore(xs - half, ys) < -0.02)
        k = view.k
        for x, y, h, p in zip(xs[keep], ys[keep], half[keep], phase[keep]):
            local = view.rot.T @ (np.array((x, y, 0.0)) - view.eye)
            if local[2] > -0.3:
                continue
            u0, v0 = 270 + view.f * local[0] / -local[2], 480 - view.f * local[1] / -local[2]
            wide = view.f * h / -local[2] * (0.65 + 0.35 * math.sin(math.pi * p))
            if not (-wide < u0 < 540 + wide and -20 < v0 < 980) or wide < 2.5:
                continue
            cols = slice(max(0, int((u0 - wide - 3) * k)), max(0, int((u0 + wide + 3) * k)))
            rows = slice(max(0, int((v0 - wide * 0.5 - 4) * k)), max(0, int((v0 + wide * 0.4 + 4) * k)))
            u, v = view.u[rows, cols], view.v[rows, cols]
            if not u.size:
                continue
            a = np.clip((u - u0) / wide, -1, 1)
            bow = 1 - a * a
            for colour, shift, thick, strength in (((30, 68, 96), 0.11, 0.07, 0.9), ((184, 214, 226), 0.0, 0.042, 1.0)):
                d = np.maximum(np.abs(v - (v0 + wide * (shift - 0.24 * bow))) - wide * thick * np.sqrt(bow), np.abs(u - u0) - wide)
                far = min(1.0, 0.35 + max(0.0, wide - 3) / 10)  # faint far off, so that the distance does not speckle
                rgb[rows, cols] = gw.over(rgb[rows, cols], colour, view.cover(d) * strength * far)
        return rgb

    # ---- upright things, far to near ----

    def _oak(self, rgb, oak, mirrored=False):
        view, t = self.view, self.t
        eye = view.eye
        x0, y0 = oak["at"]
        w, h = float(oak["w"]), float(oak["h"])
        d = view.dir
        dy = d[..., 1]
        dz = -d[..., 2] if mirrored else d[..., 2]
        # a mirrored ray is the ray from the eye's image below the water
        ez = -eye[2] if mirrored else eye[2]
        if mirrored:
            dz = -d[..., 2]
        ahead = np.where(dy > 1e-3, (y0 - eye[1]) / np.where(dy > 1e-3, dy, 1.0), -1.0)
        x = eye[0] + ahead * d[..., 0]
        z = ez + ahead * dz
        lean = math.radians(float(oak.get("sway", 0.0))) * (0.6 + 0.4 * math.sin(t * 4.3 + x0))
        x = x - x0 - z * lean
        if mirrored:
            x = x + 0.0035 * np.sin(view.v * 0.31 + 2.6 * t) * np.abs(z)
        pixels = self.pictures[f"oak{int(oak.get('file', 0))}"]
        top, bottom = view.project((x0, y0, h))[1], view.project((x0, y0, 0))[1]
        pixels = _shrink(pixels, abs(bottom - top) * view.k)
        picture, cover = gw.sample(pixels, x / w + 0.5, z / h)
        cover = cover * (ahead > 0)
        if mirrored:
            picture = picture * 0.72 + np.array((26, 60, 92)) * 0.28
        return gw.over(rgb, picture, cover)

    def _oak_long(self, rgb, oak):
        """An oak's reflection as a painter draws it: upside down from its foot to a chosen frame row, growing wider
        and softer toward the viewer, with no sway."""
        view, long = self.view, oak["mirror_long"]
        x0, y0 = oak["at"]
        w, h = float(oak["w"]), float(oak["h"])
        u0, foot = view.project((x0, y0, 0.0))
        wide = view.f * w / np.linalg.norm(np.array((x0, y0, 0.0)) - view.eye)
        # the picture's crown ends at 0.82 of its height: that is what reaches the chosen row
        deep = (float(long["to"]) - foot) / 0.82
        down = (view.v - foot) / deep
        spread = 1 + (float(long.get("grow", 1.3)) - 1) * np.clip(down, 0, 1)
        # less of the length goes to the bare trunk than to the crown, so that the crown is large and reads as an oak's
        a, b = (view.u - u0) / (wide * spread) + 0.5, 0.82 * np.clip(down / 0.82, 0, 1.3) ** 0.7
        pixels = _shrink(self.pictures[f"oak{int(oak.get('file', 0))}"], wide * view.k)
        levels = [pixels] + [_blur(pixels, float(long.get("soft", 6.0)) * part * pixels.shape[1] / wide)
                             for part in (0.5, 1.0)]
        near = np.clip(down / 0.82, 0, 1) * 2  # 0 sharp at the bank, 2 softest at the crown's tip
        picture, cover = np.zeros(view.u.shape + (3,)), np.zeros(view.u.shape)
        for n, level in enumerate(levels):
            share = np.clip(1 - np.abs(near - n), 0, 1)
            colour, alpha = gw.sample(level, a, b)
            cover += alpha * share
            picture += colour * (alpha * share)[..., None]
        picture /= np.maximum(cover, 1e-6)[..., None]
        blue = 0.12 + 0.2 * np.clip(down, 0, 1)
        picture = picture * (1 - blue[..., None]) + np.array((34, 84, 128)) * blue[..., None]
        cover = cover * (down > 0) * (down < 1) * (1.0 - 0.14 * np.clip(down, 0, 1))
        return gw.over(rgb, picture, cover)

    def _flat_float(self, rgb, colour, cover):
        """What a leaf lying on water shows where they meet: a short soft smear of itself below, joined to its lower
        edge, and a thin dark line round the whole of it."""
        view = self.view
        step = lambda px: max(1, int(round(px * view.k)))
        deep = step(16)
        smear, tone = np.zeros_like(cover), np.zeros_like(colour)
        for n in range(1, deep + 1):
            moved = np.roll(cover, n, axis=0)
            moved[:n] = 0
            new = moved * (1 - 0.8 * (n - 1) / deep)
            better = new > smear
            smear = np.where(better, new, smear)
            tone = np.where(better[..., None], np.roll(colour, n, axis=0), tone)
        smear = _box(smear, step(2))
        flat = (tone * (smear > 0)[..., None]).sum(axis=(0, 1)) / max((smear > 0).sum(), 1)  # one even colour, no veins
        rgb = gw.over(rgb, flat * 0.4 + np.array((22, 46, 72)) * 0.6, smear * 0.7)
        line = np.zeros_like(cover)
        r = step(3.5)
        for turn in np.linspace(0, math.tau, 24, endpoint=False):
            dy, dx = int(round(r * math.sin(turn))), int(round(r * math.cos(turn)))
            line = np.maximum(line, np.roll(np.roll(cover, dy, axis=0), dx, axis=1))
        return gw.over(rgb, (16, 34, 54), line * 0.9)

    def _stones(self, rgb):
        view = self.view
        for x, y, r in self.spec.get("stones", ()):
            u0, v0 = view.project((x, y, 0.0))
            wide = view.f * r / max(np.linalg.norm(np.array((x, y, 0.0)) - view.eye), 0.3)
            if not (-wide < u0 < 540 + wide and -wide < v0 < 960 + wide):
                continue
            rgb = self._blob(rgb, u0, v0 + wide * 0.2, wide * 1.15, wide * 0.4, (70, 92, 46), 0.8)
            rgb = self._blob(rgb, u0, v0 - wide * 0.2, wide + 1.6, wide * 0.62 + 1.6, (50, 40, 30))
            rgb = self._blob(rgb, u0, v0 - wide * 0.2, wide, wide * 0.62, (156, 148, 128))
            rgb = self._blob(rgb, u0 - wide * 0.18, v0 - wide * 0.4, wide * 0.6, wide * 0.32, (188, 180, 156))
        return rgb

    def _window(self, u0, u1, v0, v1):
        k = self.view.k
        cols = slice(max(0, int(u0 * k) - 1), max(0, int(u1 * k) + 2))
        rows = slice(max(0, int(v0 * k) - 1), max(0, int(v1 * k) + 2))
        return rows, cols

    def _blob(self, rgb, u0, v0, ru, rv, colour, alpha=1.0):
        view = self.view
        rows, cols = self._window(u0 - ru, u0 + ru, v0 - rv, v0 + rv)
        u, v = view.u[rows, cols], view.v[rows, cols]
        if u.size:
            d = (np.hypot((u - u0) / ru, (v - v0) / rv) - 1) * min(ru, rv)
            rgb[rows, cols] = gw.over(rgb[rows, cols], colour, view.cover(d) * alpha)
        return rgb

    def _blades(self, rgb, blades, colours):
        """Tapered curved blades: each (base, middle, tip, width) in frame pixels. All ink first, then the fills."""
        view = self.view
        for ink in (True, False):
            for i, (p0, p1, p2, width) in enumerate(blades):
                lo = np.minimum(np.minimum(p0, p1), p2) - width - 3
                hi = np.maximum(np.maximum(p0, p1), p2) + width + 3
                if hi[0] < 0 or lo[0] > 540 or hi[1] < 0 or lo[1] > 960:
                    continue
                rows, cols = self._window(lo[0], hi[0], lo[1], hi[1])
                u, v = view.u[rows, cols], view.v[rows, cols]
                if not u.size:
                    continue
                d = np.full(u.shape, 1e9)
                last = p0
                for n in range(1, 6):
                    q = n / 5
                    nxt = (1 - q) ** 2 * p0 + 2 * q * (1 - q) * p1 + q * q * p2
                    ex, ey = nxt - last
                    k = np.clip(((u - last[0]) * ex + (v - last[1]) * ey) / max(ex * ex + ey * ey, 1e-9), 0, 1)
                    thick = width * (1 - (n - 1 + k) / 5.0 * 0.93)
                    d = np.minimum(d, np.hypot(u - last[0] - k * ex, v - last[1] - k * ey) - thick)
                    last = nxt
                if ink:
                    rgb[rows, cols] = gw.over(rgb[rows, cols], (44, 50, 26), view.cover(d - min(1.3, width * 0.4)) * 0.9)
                else:
                    rgb[rows, cols] = gw.over(rgb[rows, cols], colours[i % len(colours)], view.cover(d))
        return rgb

    def _clump(self, rgb, x, y, height, count, rng, lean, sway, colours, width=0.014, spread=0.07, head=False,
               down=1.0):
        view, t = self.view, self.t
        blades, heads = [], []
        phase = rng.uniform(0, 6.3)
        gust = sway * (math.sin(t * 5.0 + x * 2.0) + 0.4 * math.sin(t * 8.3 + phase))
        for i in range(count):
            off = rng.uniform(-1, 1)
            tall = height * rng.uniform(0.55, 1.0)
            tip = off * 0.35 * tall + (lean + gust) * tall
            base = np.array(view.project((x + off * spread, y, 0.0)))
            mid = np.array(view.project((x + off * spread + tip * 0.3, y, down * tall * 0.72)))
            end = np.array(view.project((x + off * spread + tip, y, down * tall * (1 - 0.35 * min(abs(lean), 1.0)))))
            px = max(1.0, view.f * width / max(np.linalg.norm(np.array((x, y, 0.0)) - view.eye), 0.3))
            blades.append((base, mid, end, px))
            if head and i % 3 == 0:
                heads.append((end, px))
        rgb = self._blades(rgb, blades, colours)
        for end, px in heads:  # the seed heads of the reeds
            rgb = self._blob(rgb, end[0], end[1], px * 1.3 + 1.2, px * 3.4 + 1.2, (44, 34, 24))
            rgb = self._blob(rgb, end[0], end[1], px * 1.3, px * 3.4, (132, 88, 48))
        return rgb

    def _things(self, rgb):
        """Tufts, reeds and oaks, painted from the farthest to the nearest."""
        spec, view = self.spec, self.view
        items = []
        for k, oak in enumerate(spec.get("oaks", ())):
            items.append((oak["at"][1], 0, k, oak))
        for k, bed in enumerate(spec.get("reeds", ())):
            rng = np.random.default_rng(int(bed.get("seed", k + 4)))
            for i in range(int(bed.get("n", 30))):
                x, y = rng.uniform(*bed["x"]), rng.uniform(*bed["y"])
                if bed.get("dry", True) and self.shore(np.float64(x), np.float64(y)) < float(bed.get("wade", 0.0)):
                    continue
                items.append((y, 1, (int(bed.get("seed", k + 4)) * 1000 + i), (x, bed)))
        tufts = spec.get("tufts")
        if tufts:
            rng = np.random.default_rng(int(tufts.get("seed", 2)))
            xs = rng.uniform(*tufts["x"], int(tufts["n"]))
            ys = rng.uniform(*tufts["y"], int(tufts["n"]))
            keep = self.shore(xs, ys) > 0.16
            for i in np.nonzero(keep)[0]:
                items.append((ys[i], 2, int(i), (xs[i], tufts)))
        # the fringe of grass along the water's edge
        rng = np.random.default_rng(23)
        lo = self.shore.lo
        ny, nx = self.shore.d.shape
        xs = rng.uniform(lo[0], lo[0] + nx * self.shore.step, 40000)
        ys = rng.uniform(lo[1], lo[1] + ny * self.shore.step, 40000)
        d = self.shore(xs, ys)
        keep = np.nonzero((d > 0.2) & (d < 0.3))[0][:int(spec.get("fringe", 700))]
        for i in keep:
            items.append((ys[i], 3, int(i), (xs[i], {"h": float(spec.get("fringe_h", 0.11))})))
        tone = np.array(spec.get("tone", (1.0, 1.0, 1.0)), dtype=float)
        shaded = lambda colours: tuple(tuple(np.array(colour) * tone) for colour in colours)
        greens = shaded(((106, 142, 54), (132, 164, 66), (90, 124, 48)))
        reed_greens = shaded(((128, 140, 62), (158, 160, 80), (176, 148, 82), (104, 122, 52)))
        for y, kind, seed, data in sorted(items, key=lambda it: (-it[0], it[1], it[2])):
            if kind == 0:
                u0, v0 = view.project((data["at"][0], data["at"][1], 0.0))
                wide = view.f * data["w"] * 0.24 / max(data["at"][1] - view.eye[1], 0.5)
                rgb = self._blob(rgb, u0, v0, wide * 1.25, wide * 0.24, (66, 88, 42), 0.75)
                rgb = self._oak(rgb, data)
                continue
            x, bed = data
            rng = np.random.default_rng(seed + 11)
            if view.eye[1] > y - 0.35:
                continue
            height = float(bed.get("h", 0.12))
            u0, v0 = view.project((x, y, 0.0))
            reach = view.f * height * 2.2 / max(y - view.eye[1], 0.3)
            if not (-reach < u0 < 540 + reach and -reach < v0 < 960 + reach):
                continue
            if kind == 1:
                if bed.get("mirror"):  # opt-in: the clump hangs upside down in smooth water, darker and bluer
                    dim = tuple(tuple(int(0.5 * a + 0.5 * b) for a, b in zip(green, (26, 56, 90))) for green in reed_greens)
                    rgb = self._clump(rgb, x, y, height, int(bed.get("blades", 7)), np.random.default_rng(seed + 11),
                                      float(bed.get("lean", 0.12)), float(bed.get("sway", 0.03)), dim,
                                      float(bed.get("width", 0.014)), 0.08, down=-1.0)
                rgb = self._clump(rgb, x, y, height, int(bed.get("blades", 7)), rng, float(bed.get("lean", 0.12)),
                                  float(bed.get("sway", 0.03)), reed_greens, float(bed.get("width", 0.014)), 0.08,
                                  bed.get("head", False) and rng.random() < 0.28)
            else:
                lean = float(spec.get("wind_lean", 0.0))
                rgb = self._clump(rgb, x, y, height * rng.uniform(0.7, 1.3), 5, rng, lean, 0.04, greens[rng.integers(3):] or greens,
                                  0.011, 0.045)
        return rgb

    def _leaves(self, rgb):
        view, t = self.view, self.t
        picture = self.pictures["leaf"]
        for k, leaf in enumerate(self.spec.get("leaves", ())):
            a, b = np.array(leaf["from"], float), np.array(leaf["to"], float)
            q = min(max((t - leaf.get("start", 0.0)) / leaf.get("time", 1.0), 0.0), 1.0)
            if leaf.get("loop"):
                q = ((t - leaf.get("start", 0.0)) / leaf.get("time", 1.0)) % 1.0
            at = a + (b - a) * q
            at[2] += leaf.get("arc", 0.0) * math.sin(math.pi * q) + 0.03 * math.sin(q * 17 + k) * (1 - q)
            local = view.rot.T @ (at - view.eye)
            if local[2] > -0.3:
                continue
            u0, v0 = 270 + view.f * local[0] / -local[2], 480 - view.f * local[1] / -local[2]
            size = view.f * leaf.get("size", 0.16) / -local[2]
            turn = k * 2.2 + leaf.get("spin", 1.0) * math.tau * q
            flying = at[2] > 0.06
            squash = 1.0 if flying else 0.55
            if at[2] > 0.05:  # its shadow on the ground or water
                su, sv = view.project((at[0], at[1], 0.0))
                rgb = self._blob(rgb, su, sv, size * 0.3, size * 0.1, (30, 46, 40), 0.3)
            rows, cols = self._window(u0 - size * 0.75, u0 + size * 0.75, v0 - size * 0.75, v0 + size * 0.75)
            u, v = view.u[rows, cols], view.v[rows, cols]
            if not u.size or size < 3:
                continue
            du, dv = (u - u0) / size, (v - v0) / (size * squash)
            lu = du * math.cos(turn) + dv * math.sin(turn)
            lv = -du * math.sin(turn) + dv * math.cos(turn)
            colour, cover = gw.sample(_shrink(picture, size * view.k), lu + 0.5, 0.5 - lv)
            rgb[rows, cols] = gw.over(rgb[rows, cols], colour, cover)
        return rgb


def build(textures, place):
    """The asset hook: called by clapham_pond when its place has a `painted` setting."""
    import bpy
    from mathutils import Matrix

    spec = place["painted"]
    name = place.get("name", "pond")
    camera = bpy.context.scene.camera.data
    camera.clip_start, camera.clip_end = 0.1, 600.0
    pictures = {f"oak{k}": gw.texture(textures / f"clapham_pond_painted_oak_{k}.png") for k in range(2)}
    pictures["leaf"] = gw.texture(textures / "clapham_pond_leaf.png")
    for item in spec.get("sprites", ()):
        pictures[item["file"]] = gw.texture(textures / f"{item['file']}.png")
    painting = Painting(spec, pictures)
    sheet = gw.Sheet(f"{name}_painted", [(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)])
    c.empty(f"{name}.patch")
    c.empty(f"{name}.pond")

    now = {}

    def paint(*_):  # only for a frame that is rendered: a still asks for one frame but walks through them all
        rgb = painting.frame(now["view"], now["t"])
        sheet.paint(rgb, np.ones(rgb.shape[:2]))

    bpy.app.handlers.render_pre.append(paint)

    dusk_mat = dusk_card = None
    if place.get("dusk") is not None:  # the same amber glass before the lens as the unpainted pond
        dusk_mat = ws.glass_material(f"{name}_dusk", 0.0, "ff9a3c")
        dusk_card = c.card(f"{name}_dusk", 3.0, 5.5, dusk_mat)
        dusk_card.visible_shadow = False

    def animate(view):
        t = view["p"] * place["span"] if "span" in place else view["t"]
        bpy.context.view_layer.update()
        world = bpy.context.scene.camera.matrix_world
        eye = gw.View(sheet)
        sheet.place([tuple((world @ type(world.translation)((sx * 6.0, sy * 9.0, -10.0))))
                     for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        now.update(view=eye, t=t)
        if dusk_card is not None:
            amount = float(c.track(place["dusk"], t))
            next(n for n in dusk_mat.node_tree.nodes if n.type == "MIX_SHADER").inputs["Fac"].default_value = 0.34 * amount
            rot = world.to_3x3()
            columns = (rot.col[0], -rot.col[2], rot.col[1])
            frame = Matrix([[columns[k][i] for k in range(3)] for i in range(3)]).to_4x4()
            frame.translation = world.translation + (-rot.col[2]) * 0.5
            dusk_card.matrix_world = frame
        return None

    return animate
