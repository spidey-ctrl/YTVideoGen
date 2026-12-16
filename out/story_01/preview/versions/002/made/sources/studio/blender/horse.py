"""Asset: draught horses, drawn puppets with jointed legs, a collar, a trace strap and a rope.

One entry places one horse, a list of horses or a whole team. Place the Hero Object's entry before
this one when a rope runs to the ball. Times are seconds from the start of the Shot; "keys" means one
value or [[seconds, value], ...].

Either:
    horses   [{...}, ...]   one dict per horse, with the settings below
    team     {...}          a line of horses, made for you (see Team)
Or the settings of one horse, written straight into the entry:

    at        keys: [x, y] on the ground, where the middle of the barrel is (z is the ground)
    heading   keys: degrees, the way it faces: 0 toward +x, 90 toward +y
    coat      bay | chestnut | grey
    act       keys of: stand, walk, strain, dig, heave, stamp, skid, toss, tired (a name, or [[seconds, name], ...])
              walk follows the distance travelled when "at" moves; strain leans into the harness with
              the head low; stamp lifts a fore hoof and slams it down; skid slides the hooves back;
              dig paws the ground with a fore hoof, raising dust; heave surges against the rope over and over;
              toss throws the head up and back; tired lets the head hang. Changes blend over 0.3 s.
    delay     seconds this horse acts later than the Shot clock (its acts start then)
    scale     1.0 is a 1.7 m horse at the withers
    view      auto | side | rear: auto shows the rear view when the camera is behind it
    dust      false leaves out the puffs the hooves raise (default true)
    tint      0.85 to 1.0, how bright its drawing is (default 1)
    seed      shifts how its tail swings and where in the stride it starts

Team (the settings of every horse are copied unless a horse says otherwise):
    count     number of horses (default 8)
    start     [x, y]: where the first horse stands
    heading   degrees, where the line faces; the others stand behind the first, away from it
    spacing   metres between horses (default 2.1)
    sway      metres each alternate horse stands to the side of the line (default 0.3)
    coats     coats in the order they are dealt (default bay, chestnut, grey, chestnut, bay, grey)
    walk      [dx, dy, seconds]: every horse walks that far over that time (use with act walk)
    stagger   seconds between one horse's act and the next one's, down the line (default 0)
    act, view, dust, scale as for one horse

Rope (optional) ties every horse of this entry to a line that runs from an anchor along their trace
straps:
    rope      {"ball": "ball", "side": "left"|"right", "length": metres of rope the ball is given,
               "from": [x, y, z] instead of a ball, "slack": keys metres of sag, "radius": 0.02}
The anchor is the end of the Hero Object's rope on that side (its "ropes" setting is `length`).
Hang the ball about 1.17 m up so that the rope runs level with the horses' trace straps.
"""

import math
import random

import bpy
from mathutils import Matrix, Vector

import common as c

PPM = 500
# name: (x of the left edge, z of the top edge, width, height) in metres. studio/drawings/horse.py has the same.
PARTS = {
    "body": (-1.4, 1.85, 2.4, 1.2),
    "neck": (-0.5, 1.1, 1.5, 1.55),
    "upper_fore": (-0.24, 0.14, 0.48, 0.74),
    "lower_fore": (-0.3, 0.1, 0.56, 0.8),
    "upper_hind": (-0.34, 0.22, 0.66, 0.86),
    "lower_hind": (-0.34, 0.12, 0.6, 0.82),
    "tail": (-0.3, 0.12, 0.56, 1.16),
    "collar": (-0.12, 1.84, 1.14, 1.06),
    "buckle": (-0.1, 0.11, 0.2, 0.22),
    "shadow": (-1.8, 0.5, 3.6, 1.0),
    "rear_up": (-0.75, 2.12, 1.7, 1.7),
    "rear_low": (-0.75, 2.12, 1.7, 1.7),
    "rear_leg": (-0.3, 0.2, 0.6, 1.4),
}
COATS = ["bay", "chestnut", "grey"]
FORE, HIND = (0.52, 0.6), (0.56, 0.6)  # upper and lower leg lengths
SHOULDER = {"n": Vector((0.40, 1.10)), "f": Vector((0.36, 1.10))}
HIP = {"n": Vector((-0.80, 1.12)), "f": Vector((-0.70, 1.12))}
NECK_AT = Vector((0.48, 1.38))
TAIL_AT = Vector((-1.24, 1.46))
TRACE_END = Vector((0.03, 1.17))
BUCKLE_AT = Vector((0.36, 1.17))
STAND = {"nf": (0.5, 0.0), "ff": (0.34, 0.0), "nh": (-0.88, 0.0), "fh": (-0.62, 0.0)}
STRIDE = 1.17  # metres walked per step cycle
CYCLE = 1.2
LEG_DEPTH = {"n": -0.06, "f": 0.07}


def _pose(lean=0.0, bob=0.0, neck=0.0, tail=0.0, face="calm", feet=None, shift=0.0, buckle=0.0):
    return {"lean": lean, "bob": bob, "neck": neck, "tail": tail, "shift": shift, "buckle": buckle,
            "face": face, "feet": {**STAND, **(feet or {})}}


def _blend(a, b, w):
    if w <= 0:
        return a
    if w >= 1:
        return b
    mix = {k: a[k] + (b[k] - a[k]) * w for k in ("lean", "bob", "neck", "tail", "shift", "buckle")}
    mix["face"] = b["face"] if w > 0.5 else a["face"]
    mix["feet"] = {k: (a["feet"][k][0] + (b["feet"][k][0] - a["feet"][k][0]) * w,
                       a["feet"][k][1] + (b["feet"][k][1] - a["feet"][k][1]) * w) for k in a["feet"]}
    return mix


def _act_pose(name, u, t, phase, seed):
    """The pose of one act, u seconds after it began, at Shot time t; phase is the step cycle (0..1)."""
    swish = math.sin(t * 1.7 + seed * 3.0)
    if name == "walk":
        feet = {}
        for leg, offset in (("nh", 0.0), ("nf", 0.25), ("fh", 0.5), ("ff", 0.75)):
            home, psi, reach = STAND[leg][0], (phase + offset) % 1.0, 0.35
            if psi < 0.6:
                feet[leg] = (home + reach * (1 - 2 * psi / 0.6), 0.0)
            else:
                s = (psi - 0.6) / 0.4
                feet[leg] = (home - reach + 2 * reach * c.ease(s), 0.17 * math.sin(math.pi * s))
        return _pose(0.015, 0.02 * abs(math.sin(math.tau * phase)) - 0.01, 0.1 + 0.07 * math.sin(math.tau * phase),
                     0.2 * math.sin(math.tau * phase + 1.0), feet=feet)
    if name == "strain":
        tremble = math.sin(t * 34 + seed) * 0.01
        feet = {"nf": (0.72, 0.0), "ff": (0.58, 0.0), "nh": (-1.08, 0.0), "fh": (-0.9, 0.0)}
        return _pose(0.17 + tremble, -0.07 + 0.008 * math.sin(t * 41 + seed), 0.5 + 0.04 * math.sin(t * 9), 0.35,
                     "strain", feet, buckle=0.1)
    if name == "dig":
        # Lunge into the harness with the fore hoof pawing: lifted forward, then dragged back through the dirt.
        v = (u % 0.6) / 0.6
        if v < 0.45:
            s = v / 0.45
            paw = (0.62 + 0.36 * c.ease(s), 0.28 * math.sin(math.pi * s))
        else:
            paw = (0.98 - 0.4 * c.ease((v - 0.45) / 0.55), 0.0)
        feet = {"nf": paw, "ff": (0.58, 0.0), "nh": (-1.12, 0.0), "fh": (-0.94, 0.0)}
        return _pose(0.21 + math.sin(t * 38 + seed) * 0.008, -0.1 + 0.015 * math.sin(math.tau * v), 0.55, 0.4, "strain",
                     feet, buckle=0.12)
    if name == "heave":
        # Surges against the rope again and again, the hooves shuffling back and the head rocking.
        v = (u % 0.7) / 0.7
        surge = math.sin(math.pi * min(1.0, v / 0.6)) ** 2 if v < 0.6 else 0.0
        feet = {"nf": (0.72 - 0.1 * surge, 0.0), "ff": (0.58 - 0.1 * surge, 0.0), "nh": (-1.08 - 0.1 * surge, 0.0),
                "fh": (-0.9 - 0.1 * surge, 0.0)}
        return _pose(0.15 + 0.09 * surge, -0.07 - 0.04 * surge, 0.5 + 0.25 * surge - 0.15 * math.sin(math.tau * v), 0.35,
                     "strain", feet, buckle=0.1 + 0.08 * surge)
    if name == "skid":
        slide = c.ease(min(1.0, u / 0.3))
        feet = {"nf": (0.72 - 0.4 * slide, 0.0), "ff": (0.58 - 0.4 * slide, 0.0), "nh": (-1.08 - 0.05 * slide, 0.0),
                "fh": (-0.9 - 0.05 * slide, 0.0)}
        return _pose(0.17 - 0.07 * slide, -0.07 - 0.04 * slide, 0.5 + 0.35 * slide, 0.45, "strain", feet,
                     buckle=0.1 + 0.1 * slide)
    if name == "stamp":
        v = (u % CYCLE) / CYCLE
        if v < 0.4:
            up = c.ease(v / 0.4)
        elif v < 0.56:
            up = 1.0
        elif v < 0.66:
            up = 1.0 - c.ease((v - 0.56) / 0.1)
        else:
            up = 0.0
        hit = max(0.0, 1.0 - abs(v - 0.68) / 0.1)
        return _pose(0.03 * up, -0.03 * hit, 0.12 + 0.18 * hit - 0.1 * up, 0.1 * swish, "strain" if hit else "calm",
                     {"nf": (0.5 + 0.22 * up, 0.55 * up)})
    if name == "toss":
        v = (u % 0.75) / 0.75
        s = math.sin(math.pi * v) ** 2
        return _pose(-0.05 * s, 0.03 * s, -0.5 * s + 0.05, 0.25 * s, "calm", {"nf": (0.5, 0.06 * s)})
    if name == "tired":
        breath = math.sin(t * 5.6 + seed)
        return _pose(-0.03, -0.035 + 0.012 * breath, 1.0 + 0.05 * breath, 0.0, "tired",
                     {"nf": (0.54, 0.0), "ff": (0.36, 0.0), "nh": (-0.98, 0.0), "fh": (-0.68, 0.0)})
    # stand
    breath = math.sin(t * 4.4 + seed)
    return _pose(0.0, 0.006 * breath, 0.06 + 0.04 * math.sin(t * 1.3 + seed), 0.12 * swish)


def _sorted_acts(spec):
    acts = spec.get("act", "stand")
    if isinstance(acts, str):
        return [(-1e9, acts)]
    return sorted(((float(k), v) for k, v in acts), key=lambda p: p[0])


def _solve(hip, foot, lengths, forward):
    """Two-link leg: where the joint goes. forward True bends it toward +x (a fore knee)."""
    a, b = lengths
    reach = foot - hip
    d = min(max(reach.length, abs(a - b) + 0.01), a + b - 0.002)
    along = reach.normalized() if reach.length > 1e-6 else Vector((0, -1))
    x = (a * a - b * b + d * d) / (2 * d)
    h = math.sqrt(max(a * a - x * x, 0.0))
    base = hip + along * x
    side = Vector((-along.y, along.x))
    one, two = base + side * h, base - side * h
    return one if (one.x > two.x) == forward else two


class Horse:
    def __init__(self, index, spec, textures_for, materials, entry_name):
        self.spec, self.index = spec, index
        rng = random.Random(index * 7919 + spec.get("seed", 0))
        self.seed = rng.random() * 6.28 + spec.get("seed", 0)
        self.coat = spec.get("coat", COATS[index % 3])
        self.scale = spec.get("scale", 1.0)
        self.tint = spec.get("tint", 1.0)
        self.delay = spec.get("delay", 0.0)
        self.acts = _sorted_acts(spec)
        self.name = f"{entry_name}_{index}"
        self.material = materials
        self.walked = 0.0
        self.last = None
        self.events = self._dust_events()
        self.puffs = []
        if spec.get("dust", True):
            for event in self.events:
                self.puffs.append({"event": event, "card": None})
        root = self.root = c.empty(f"{self.name}_root")
        self.torso = c.empty(f"{self.name}_torso", parent=root)
        far = {"strength": 0.8}

        def card(part, file, parent, depth=0.0, **kw):
            x0, z1, w, h = PARTS[part]
            mat = materials(file, kw.get("strength", 1.0) * self.tint)
            obj = c.mesh_object(f"{self.name}_{part}", [(x0, 0, z1 - h), (x0 + w, 0, z1 - h), (x0 + w, 0, z1), (x0, 0, z1)],
                                [(0, 1, 2, 3)], mat, parent, uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
            obj.location = (0, depth, 0)
            obj.visible_shadow = False
            return obj

        coat = self.coat
        self.tail = card("tail", f"horse_{coat}_tail", self.torso, 0.03)
        self.body = card("body", f"horse_{coat}_body", self.torso, 0.0)
        self.necks = {face: card("neck", f"horse_{coat}_neck_{face}", self.torso, -0.02) for face in ("calm", "strain", "tired")}
        self.collar = card("collar", "horse_collar", self.torso, -0.09)
        self.buckle = card("buckle", "horse_buckle", self.torso, -0.1)
        self.legs = {}
        for leg in ("nf", "ff", "nh", "fh"):
            kind = "fore" if leg.endswith("f") else "hind"
            side = leg[0]
            extra = far if side == "f" else {}
            self.legs[leg] = (card(f"upper_{kind}", f"horse_{coat}_upper_{kind}", root, LEG_DEPTH[side], **extra),
                              card(f"lower_{kind}", f"horse_{coat}_lower_{kind}", root, LEG_DEPTH[side] - 0.005, **extra))
        # The rear view: a body with its head up or low, two hind legs and a tail.
        self.rear_root = c.empty(f"{self.name}_rear", parent=root)
        self.rear_bodies = {kind: card(kind, f"horse_{coat}_{kind}", self.rear_root, 0.0) for kind in ("rear_up", "rear_low")}
        self.rear_legs = [card("rear_leg", f"horse_{coat}_rear_leg", self.rear_root, -0.03),
                          card("rear_leg", f"horse_{coat}_rear_leg", self.rear_root, -0.03)]
        self.rear_tail = card("tail", f"horse_{coat}_tail", self.rear_root, -0.05)
        self.ground = c.empty(f"{self.name}_ground")
        shade = materials("horse_shadow", 1.0)
        shade.surface_render_method = "BLENDED"
        x0, z1, w, h = PARTS["shadow"]
        self.shade = c.mesh_object(f"{self.name}_shade", [(x0, 0, z1 - h), (x0 + w, 0, z1 - h), (x0 + w, 0, z1), (x0, 0, z1)],
                                   [(0, 1, 2, 3)], shade, self.ground, uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
        self.shade.rotation_euler = (math.pi / 2, 0, 0)
        self.shade.location = (0, 0, 0.014)
        self.shade.visible_shadow = False
        self.view = None
        self.trace = Vector((0, 0, 1.0))

    # --- acts ----------------------------------------------------------------------------------

    def _dust_events(self):
        events, acts = [], self.acts
        for i, (start, name) in enumerate(acts):
            end = acts[i + 1][0] if i + 1 < len(acts) else start + 6.0
            start = max(start, 0.0)
            if name == "strain":
                events += [(start + self.delay + 0.1, leg) for leg in ("nf", "ff", "nh")]
            elif name == "dig":
                k = 0
                while start + self.delay + 0.55 * 0.6 + k * 0.6 < end + self.delay and k < 6:
                    events.append((start + self.delay + 0.55 * 0.6 + k * 0.6, "nf"))
                    k += 1
                events.append((start + self.delay + 0.1, "nh"))
            elif name == "skid":
                events += [(start + self.delay + 0.04, leg) for leg in ("nf", "ff", "nh", "fh")]
            elif name == "stamp":
                k = 0
                while start + 0.68 * CYCLE + k * CYCLE < end and k < 4:
                    events.append((start + self.delay + 0.68 * CYCLE + k * CYCLE, "nf"))
                    k += 1
        return events

    def pose(self, t):
        local = t - self.delay
        acts, k = self.acts, 0
        for i, (start, _) in enumerate(acts):
            if local >= start:
                k = i
        start, name = acts[k]
        phase = self.phase(t)
        now = _act_pose(name, local - max(start, 0.0), t, phase, self.seed)
        if k > 0:
            w = c.ease(min(1.0, (local - start) / 0.3))
            if w < 1.0:
                before = _act_pose(acts[k - 1][1], local - max(acts[k - 1][0], 0.0), t, phase, self.seed)
                return _blend(before, now, w)
        return now

    def position(self, t):
        at = c.track(self.spec["at"], t)
        return Vector((at[0], at[1], 0.0))

    def phase(self, t):
        """The step cycle: from the ground covered if the horse moves, otherwise from the clock."""
        if isinstance(self.spec["at"], list) and isinstance(self.spec["at"][0], list):
            steps = max(1, int(t * 30))
            walked, last = 0.0, self.position(0.0)
            for i in range(1, steps + 1):
                now = self.position(t * i / steps)
                walked += (now - last).length
                last = now
            return walked / STRIDE + self.seed * 0.15
        return t / CYCLE + self.seed * 0.15

    # --- one frame -----------------------------------------------------------------------------

    def place(self, t, camera):
        spec = self.spec
        pos = self.position(t)
        heading = math.radians(c.track(spec.get("heading", 0.0), t))
        h = Vector((math.cos(heading), math.sin(heading), 0.0))
        toward = camera - pos
        toward.z = 0.0
        d = toward.normalized() if toward.length > 1e-6 else Vector((0, -1, 0))
        right = Vector((-d.y, d.x, 0.0))
        front = h.dot(d)
        mode = spec.get("view", "auto")
        if mode == "auto":
            mode = "rear" if front < -0.62 else "side"
        sign = 1.0 if h.dot(right) >= 0 else -1.0
        squash = 1.0 if mode == "rear" else max(0.6, abs(h.x * d.y - h.y * d.x))
        yaw = math.atan2(toward.x, -toward.y)
        s = self.scale
        self.mode = mode
        self.root.location = pos
        self.root.rotation_euler = (0, 0, yaw)
        self.root.scale = (sign * squash * s, s, s)
        self.ground.location = pos
        self.ground.rotation_euler = (0, 0, heading)
        self.ground.scale = (s, s, s)
        self.matrix = Matrix.Translation(pos) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Diagonal((sign * squash * s, s, s, 1))

        pose = self.pose(t)
        lean, bob, shift = pose["lean"], pose["bob"], pose["shift"]
        torso = Matrix.Translation((shift, 0, bob)) @ Matrix.Rotation(lean, 4, "Y")
        self.torso.location = (shift, 0, bob)
        self.torso.rotation_euler = (0, lean, 0)

        side = mode == "side"
        for obj in (*self.rear_bodies.values(), *self.rear_legs, self.rear_tail):
            obj.hide_render = obj.hide_viewport = side
        for obj in (self.tail, self.body, self.collar, self.buckle, *self.legs_flat()):
            obj.hide_render = obj.hide_viewport = not side
        for face, obj in self.necks.items():
            obj.hide_render = obj.hide_viewport = not (side and face == pose["face"])
        self.shade.hide_render = False
        if side:
            self._side(pose, torso, lean, bob)
        else:
            self._rear(pose, bob, t)
        # Where the rope meets this horse, in the world.
        local = torso @ Vector((TRACE_END.x, 0.0, TRACE_END.y, 1.0)) if side else Vector((0, 0, 1.17 + bob, 1.0))
        self.trace = (self.matrix @ Vector((local.x, -0.1, local.z, 1.0))).xyz
        return pose

    def legs_flat(self):
        return [obj for pair in self.legs.values() for obj in pair]

    def _side(self, pose, torso, lean, bob):
        self.tail.location = (TAIL_AT.x, 0.03, TAIL_AT.y)
        self.tail.rotation_euler = (0, pose["tail"], 0)
        self.neck_obj = None
        for obj in self.necks.values():
            obj.location = (NECK_AT.x, -0.02, NECK_AT.y)
            obj.rotation_euler = (0, pose["neck"], 0)
        self.buckle.location = (BUCKLE_AT.x + pose["buckle"], -0.1, BUCKLE_AT.y)
        for leg, (upper, lower) in self.legs.items():
            kind_fore = leg.endswith("f")
            hip = (SHOULDER if kind_fore else HIP)[leg[0]]
            top = torso @ Vector((hip.x, 0.0, hip.y, 1.0))
            top = Vector((top.x, top.z))
            foot = Vector(pose["feet"][leg]) if False else Vector((pose["feet"][leg][0], pose["feet"][leg][1]))
            lengths = FORE if kind_fore else HIND
            joint = _solve(top, foot, lengths, kind_fore)
            first = math.atan2(joint.x - top.x, -(joint.y - top.y))
            second = math.atan2(foot.x - joint.x, -(foot.y - joint.y))
            depth = upper.location.y
            upper.location = (top.x, depth, top.y)
            upper.rotation_euler = (0, -first, 0)
            lower.location = (joint.x, lower.location.y, joint.y)
            lower.rotation_euler = (0, -second, 0)

    def _rear(self, pose, bob, t):
        low = pose["neck"] > 0.3
        for kind, obj in self.rear_bodies.items():
            obj.hide_render = obj.hide_viewport = kind != ("rear_low" if low else "rear_up")
        for obj in (*self.rear_legs, self.rear_tail):
            obj.hide_render = obj.hide_viewport = False
        sway = 0.025 * math.sin(t * 3.0 + self.seed) + (pose["lean"] * 0.2)
        self.rear_root.location = (0, 0, 0)
        self.rear_root.rotation_euler = (0, sway, 0)
        for obj in self.rear_bodies.values():
            obj.location = (0, obj.location.y, bob)
        lift_l = max(pose["feet"]["nh"][1], pose["feet"]["nf"][1] * 0.6)
        lift_r = pose["feet"]["fh"][1]
        for obj, x, lift in zip(self.rear_legs, (-0.2, 0.22), (lift_l, lift_r)):
            obj.location = (x, obj.location.y, 1.12 + bob * 0.5 + lift)
            obj.rotation_euler = (0, -0.5 * lift, 0)
        self.rear_tail.location = (0.0, -0.05, 1.62 + bob)
        self.rear_tail.rotation_euler = (0, pose["tail"] * 0.5, 0)


def _team(spec):
    count = spec.get("count", 8)
    heading = spec.get("heading", 0.0)
    start = spec["start"]
    spacing = spec.get("spacing", 2.1)
    sway = spec.get("sway", 0.3)
    coats = spec.get("coats", ["bay", "chestnut", "grey", "chestnut", "bay", "grey"])
    rng = random.Random(spec.get("seed", 5))
    ahead = Vector((math.cos(math.radians(heading)), math.sin(math.radians(heading))))
    beside = Vector((-ahead.y, ahead.x))
    horses = []
    for i in range(count):
        place = Vector(start) + ahead * spacing * i + beside * sway * (1 if i % 2 else -1) * 0.5 \
            + ahead * rng.uniform(-0.12, 0.12)
        one = {k: v for k, v in spec.items() if k not in ("count", "start", "spacing", "sway", "coats", "stagger", "walk")}
        walk = spec.get("walk")
        at = [place.x, place.y] if not walk else [[0.0, [place.x, place.y]],
                                                  [walk[2], [place.x + walk[0], place.y + walk[1]]]]
        one.update(at=at, heading=heading, coat=coats[i % len(coats)],
                   delay=spec.get("delay", 0.0) + spec.get("stagger", 0.0) * i,
                   scale=spec.get("scale", 1.0) * rng.uniform(0.95, 1.05), seed=i * 3 + spec.get("seed", 5))
        one.update(spec.get("horse", {}))
        horses.append(one)
    return horses


def build(textures, place):
    name = place["name"]
    materials_made = {}

    def materials(file, strength=1.0):
        key = (file, round(strength, 2))
        if key not in materials_made:
            materials_made[key] = c.image_material(f"{file}_{strength:.2f}", textures / f"{file}.png", flat=True,
                                                   strength=strength)
        return materials_made[key]

    if "team" in place:
        specs = _team(place["team"])
        shared = {k: v for k, v in place.items() if k in ("dust", "view")}
        specs = [{**shared, **s} for s in specs]
    elif "horses" in place:
        specs = place["horses"]
    else:
        specs = [place]
    horses = [Horse(i, spec, None, materials, name) for i, spec in enumerate(specs)]
    dust_mat = materials("horse_dust", 1.0)
    dust_mat.surface_render_method = "BLENDED"
    for horse in horses:
        for puff in horse.puffs:
            puff["card"] = c.card(f"{horse.name}_puff", 1.0, 1.0, dust_mat)
            puff["card"].visible_shadow = False
            puff["card"].hide_render = puff["card"].hide_viewport = True
            puff["at"] = None

    rope_spec = place.get("rope")
    rope = ink = None
    if rope_spec:
        count = (len(horses) + 1) * 5
        hemp = c.flat_material(f"{name}_hemp", "b98f52")
        radius = rope_spec.get("radius", 0.02)
        rope = c.tube(f"{name}_rope", [(i * 0.1, 0, 1.0) for i in range(count)], radius, hemp)
        ink = c.tube(f"{name}_rope_ink", [(i * 0.1, 0, 1.0) for i in range(count)], radius * 1.45, c.ink_hull_material())
        rope.visible_shadow = ink.visible_shadow = False

    def anchor_of():
        if "from" in rope_spec:
            return Vector(rope_spec["from"])
        ball = rope_spec["ball"]
        left, right = (bpy.data.objects[f"{ball}.hold_{s}"].location.copy() for s in ("left", "right"))
        outward = (right - left).normalized() * (1 if rope_spec.get("side", "left") == "right" else -1)
        hold = right if rope_spec.get("side", "left") == "right" else left
        return hold + outward * rope_spec.get("length", 0.0)

    def animate(view):
        t, camera = view["t"], view["camera"]
        for horse in horses:
            horse.place(t, camera)
            for puff in horse.puffs:
                te = puff["event"][0]
                card = puff["card"]
                age = (t - te) / 0.7
                if 0 <= age < 1:
                    if puff["at"] is None:
                        pose = horse.pose(te)
                        foot = pose["feet"][puff["event"][1]]
                        puff["at"] = horse.matrix @ Vector((foot[0], 0.0, 0.0, 1.0))
                        puff["at"] = Vector((puff["at"].x, puff["at"].y, 0.0))
                    card.hide_render = card.hide_viewport = False
                    size = 0.9 * horse.scale * (0.4 + 0.6 * math.sqrt(age))
                    toward = camera - puff["at"]
                    card.rotation_euler = (0, 0, math.atan2(toward.x, -toward.y))
                    card.scale = (size, size, size * (1 - 0.4 * age))
                    card.location = puff["at"] + Vector((0, 0, size * 0.3 + 0.35 * age * horse.scale * 0.3))
                else:
                    card.hide_render = card.hide_viewport = True
        if rope:
            start = anchor_of()
            slack = c.track(rope_spec.get("slack", 0.0), t)
            nodes = [start] + [horse.trace for horse in horses]
            points = []
            for n, (a, b) in enumerate(zip(nodes, nodes[1:])):
                sag = slack * min(1.0, (b - a).length / 4.0)
                # From one horse's ring to the next horse's, the rope runs behind the first horse's body
                # (away from the camera), so it ends at the ring instead of crossing the collar and face.
                away = a.lerp(b, 0.5) - camera
                away.z = 0.0
                away = away.normalized() if away.length > 1e-6 else Vector((0, 1, 0))
                for k in range(5):
                    u = k / 5
                    p = a.lerp(b, u)
                    p.z -= sag * 4 * u * (1 - u)
                    if n > 0:
                        p += away * (0.45 * min(1.0, u / 0.1, (1 - u) / 0.1) + 0.0)
                    points.append(p)
            points.append(nodes[-1])
            points = points[:len(rope.data.splines[0].bezier_points)]
            while len(points) < len(rope.data.splines[0].bezier_points):
                points.append(nodes[-1])
            c.set_tube(rope, points)
            c.set_tube(ink, points)
        return None

    return animate
