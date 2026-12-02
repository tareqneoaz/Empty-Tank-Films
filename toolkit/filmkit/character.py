"""The character: round cream head, oversized sweater, stray curl. Staged in profile.

Facing right (+1) means moving forward. The NEAR arm (closest to camera) is drawn in
front of the body; raise the FAR arm so the face stays visible, hold props at hip height.

Every hand/foot target goes through two-bone IK. Any target the limb cannot reach is
written to the frame log (gap in px) — that log powers qa.py's CONTACT check.
"""
import math
from dataclasses import dataclass, field

import skia

from . import config as C
from .draw import paint
from .ease import clamp
from .rng import hash01

# ----------------------------------------------------------------- expressions
# brow: + = inner ends DOWN (anger / determination), - = inner ends UP (sad / worry)
# lid: 0 open .. 1 closed. mouth: + smile, - frown. open: 0..1
EXPRESSIONS = {
    "neutral":    dict(brow=0.0,  raise_=0.0,  lid=0.05, mouth=0.0,  open=0.0, bags=0.0, slump=0.0),
    "sad":        dict(brow=-0.9, raise_=0.15, lid=0.30, mouth=-0.6, open=0.0, bags=0.0, slump=0.5),
    "determined": dict(brow=0.9,  raise_=-0.1, lid=0.25, mouth=-0.15, open=0.0, bags=0.0, slump=-0.2),
    "shocked":    dict(brow=-0.3, raise_=0.6,  lid=0.0,  mouth=0.0,  open=0.85, bags=0.0, slump=-0.1),
    "happy":      dict(brow=-0.15, raise_=0.2, lid=0.15, mouth=0.75, open=0.0, bags=0.0, slump=-0.1),
    "tired":      dict(brow=-0.35, raise_=-0.10, lid=0.68, mouth=-0.2, open=0.0, bags=1.0, slump=0.8),
    "worried":    dict(brow=-0.7, raise_=0.25, lid=0.10, mouth=-0.3, open=0.0, bags=0.0, slump=0.3),
    "relieved":   dict(brow=-0.45, raise_=0.35, lid=1.0, mouth=0.55, open=0.0, bags=0.0, slump=0.0),  # eyes closed: the exhale
}


def blend_expr(a, b, u):
    ea, eb = EXPRESSIONS[a] if isinstance(a, str) else a, EXPRESSIONS[b] if isinstance(b, str) else b
    return {k: ea[k] + (eb[k] - ea[k]) * u for k in ea}


# ----------------------------------------------------------------- IK
def two_bone(root, target, l1, l2, bend):
    """Return (joint, end, gap). bend = +1/-1 picks which side the joint goes."""
    dx, dy = target[0] - root[0], target[1] - root[1]
    d = math.hypot(dx, dy)
    gap = 0.0
    reach = l1 + l2 - 1e-3
    if d > reach:
        gap = d - reach
        dx, dy = dx / d * reach, dy / d * reach
        d = reach
    d = max(d, abs(l1 - l2) + 1e-3)
    a = math.atan2(dy, dx)
    cos_j = clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1)
    ang = a + bend * math.acos(cos_j)
    joint = (root[0] + l1 * math.cos(ang), root[1] + l1 * math.sin(ang))
    end = (root[0] + dx, root[1] + dy)
    return joint, end, gap


@dataclass
class Pose:
    hip: tuple = (960, 760)
    facing: int = 1                 # +1 right (forward), -1 left
    lean: float = 0.0               # radians, + leans toward facing
    head_tilt: float = 0.0          # radians
    head_drop: float = 0.0          # px the head sinks (slump)
    expr: object = "neutral"        # name or dict
    look: tuple = (1.0, 0.0)        # gaze direction
    hand_near: tuple = None         # absolute targets; None = rest
    hand_far: tuple = None
    foot_near: tuple = None
    foot_far: tuple = None
    breathe: float = 1.0            # idle breathing amount
    tear: float = 0.0               # 0..1 progress of the one tear
    sweat: float = 0.0
    screen_glow: float = 0.0        # glow reflected in eyes
    scale: float = 1.0
    sitting: bool = False
    hood: float = 0.0               # hoodie only: 0 down (collar roll) .. 1 up
    hood_tight: float = 0.0         # 0 loose .. 1 pulled tight round the face (drawstrings)
    pockets: float = 0.0            # hoodie only: 0 hands free .. 1 hands in the front pocket
    drained: float = 0.0            # 0 normal .. 1 ash-grey outline and colours
    ember: float = 0.0              # first light in the chest (gold: after the turn only)
    glow_tint: float = 0.0          # eye reflection: 0 cool screen .. 1 screen mixed with villain violet
    extras: dict = field(default_factory=dict)


PALETTES = {
    "hero": dict(top=C.SWEATER, top_shade=C.SWEATER_SHADE, pants=C.PANTS, shoes=C.SHOES,
                 skin=C.SKIN, skin_shade=C.SKIN_SHADE, outline=C.OUTLINE),
    # noir look: stark white body and hoodie, crisp black folds and under-eye circles
    "noir": dict(top=C.NOIR_WHITE, top_shade=C.NOIR_SHADE, pants=C.NOIR_PANTS, shoes=C.NOIR_WHITE,
                 skin=C.NOIR_WHITE, skin_shade=C.NOIR_SHADE, outline=C.NOIR_INK, bags=C.NOIR_INK, folds=C.NOIR_INK),
    # Tomorrow-Me (the channel villain from 2026-11-09): the hero in a crimson hoodie; drained = he greys
    "habit": dict(top=C.mix(C.DEMON_GLOW, C.NOIR_BG, 0.25), top_shade=C.mix(C.DEMON_GLOW, C.NOIR_BG, 0.55),
                  pants=C.NOIR_PANTS, shoes=C.NOIR_WHITE, skin=C.NOIR_WHITE, skin_shade=C.NOIR_SHADE, outline=C.NOIR_INK,
                  bags=C.NOIR_INK, folds=C.NOIR_INK),
    "girl": dict(top=C.GIRL_COAT, top_shade=C.GIRL_COAT_SHADE, pants=C.GIRL_PANTS, shoes=C.SHOES,
                 skin=C.SKIN, skin_shade=C.SKIN_SHADE, outline=C.OUTLINE),
}
DRAINED = dict(top=C.ASH, top_shade=C.ASH_SHADE, pants=C.ASH_SHADE, shoes=C.ASH,
               skin=C.ASH_SKIN, skin_shade=C.ASH, outline=C.ASH_LINE)


class Character:
    """Rig sizes are at scale 1 (standing height ~ CHAR_HEIGHT of frame)."""

    TORSO = 150
    NECK = 70
    UPPER_ARM = 74
    FORE_ARM = 70
    THIGH = 92
    SHIN = 90
    HAND_R = 13
    SLEEVE_W = 27
    LEG_W = 30

    def __init__(self, name="hero", design=None, hoodie=False):
        """design: 'hero' (round cream head, sweater, curl) or 'girl' (same head language, a bob
        of hair, a warm coat). hoodie: the hero's sweater gets a hood and a front pocket."""
        self.name = name
        self.design = design or ("girl" if name == "girl" else "hero")
        self.hoodie = hoodie

    def palette(self, p):
        base = PALETTES[self.design]
        if p.drained <= 0:
            return dict(base)
        return {k: C.mix(v, DRAINED.get(k, v), p.drained) for k, v in base.items()}

    def pocket_point(self, p, side=1, t=0.0):
        """World point inside the hoodie's front pocket (side +1 near hand, -1 far hand)."""
        k = self.skeleton(p, t)
        s, f, lean = k["s"], k["f"], k["lean"]
        return self._at(k, self.TORSO * 0.22 * s, (10 + 8 * side) * s)

    @staticmethod
    def _at(k, along, across):
        """Point on the body: `along` up the spine from the hip, `across` toward the facing side."""
        f, lean, hip = k["f"], k["lean"], k["hip"]
        ux, uy = f * math.sin(lean), -math.cos(lean)
        px, py = -uy, ux
        if f < 0:
            px, py = -px, -py
        return (hip[0] + ux * along + px * across, hip[1] + uy * along + py * across)

    # ------------------------------------------------------------ skeleton
    def skeleton(self, p: Pose, t=0.0):
        s, f = p.scale, p.facing
        e = EXPRESSIONS[p.expr] if isinstance(p.expr, str) else p.expr
        slump = e["slump"]
        breath = math.sin(t * 2 * math.pi / (4.2 if slump > 0.5 else 3.4)) * 2.2 * p.breathe * s
        lean = p.lean + slump * 0.18
        hip = p.hip
        sh = (hip[0] + f * math.sin(lean) * self.TORSO * s,
              hip[1] - math.cos(lean) * self.TORSO * s + breath * 0.5)
        head = (sh[0] + f * (math.sin(lean) * 40 + 6) * s,
                sh[1] - self.NECK * s + (slump * 14 + p.head_drop) * s + breath)
        return dict(hip=hip, sh=sh, head=head, lean=lean, s=s, f=f, e=e)

    def rest_targets(self, p, k):
        s, f = p.scale, p.facing
        sh, hip = k["sh"], k["hip"]
        hn = (sh[0] + f * 22 * s, hip[1] + 6 * s)
        hf = (sh[0] - f * 14 * s, hip[1] + 4 * s)
        if p.pockets > 0:
            pn, pf = self.pocket_point(p, 1), self.pocket_point(p, -1)
            u = clamp(p.pockets)
            hn = (hn[0] + (pn[0] - hn[0]) * u, hn[1] + (pn[1] - hn[1]) * u)
            hf = (hf[0] + (pf[0] - hf[0]) * u, hf[1] + (pf[1] - hf[1]) * u)
        if p.sitting:
            # knee bent: thigh forward, shin straight down (use seated() when the floor is known)
            fn = (hip[0] + f * (self.THIGH + 4) * s, hip[1] + (self.SHIN + 8) * s)
            ff = (hip[0] + f * (self.THIGH - 14) * s, hip[1] + (self.SHIN + 8) * s)
        else:
            fn = (hip[0] + f * 10 * s, hip[1] + (self.THIGH + self.SHIN - 6) * s)
            ff = (hip[0] - f * 8 * s, hip[1] + (self.THIGH + self.SHIN - 6) * s)
        return hn, hf, fn, ff

    # ------------------------------------------------------------ draw
    def draw(self, pen, p: Pose, t=0.0, log=None, sway=0.0, silhouette=False, key=None):
        """Draw the character. `sway` = secondary-motion lag in px (from spring_follow)."""
        key = key or self.name
        k = self.skeleton(p, t)
        s, f = k["s"], k["f"]
        hn, hf, fn, ff = self.rest_targets(p, k)
        hn = p.hand_near or hn
        hf = p.hand_far or hf
        fn = p.foot_near or fn
        ff = p.foot_far or ff
        hip, sh = k["hip"], k["sh"]
        sh_near = (sh[0] + f * 6 * s, sh[1] + 16 * s)
        sh_far = (sh[0] - f * 10 * s, sh[1] + 14 * s)
        hip_near = (hip[0] + f * 8 * s, hip[1] - 4 * s)
        hip_far = (hip[0] - f * 8 * s, hip[1] - 6 * s)

        limbs = {}
        # arms: elbow bends down/back; legs: knee bends toward facing
        for name, root, tgt, l1, l2, bend in (
                ("hand_near", sh_near, hn, self.UPPER_ARM * s, self.FORE_ARM * s, f),
                ("hand_far", sh_far, hf, self.UPPER_ARM * s, self.FORE_ARM * s, f),
                ("foot_near", hip_near, fn, self.THIGH * s, self.SHIN * s, -f),
                ("foot_far", hip_far, ff, self.THIGH * s, self.SHIN * s, -f)):
            j, end, gap = two_bone(root, tgt, l1, l2, bend)
            limbs[name] = (root, j, end, gap, tgt)
            if log is not None and gap > 0.5:
                log.setdefault("ik_miss", []).append(
                    {"who": self.name, "limb": name, "gap_px": round(gap, 1)})

        sil = C.OUTLINE if silhouette else None
        col = lambda c: sil or c  # noqa: E731
        pal = self.palette(p)
        ol = col(pal["outline"])
        tucked = self.hoodie and p.pockets > 0.5     # hands hidden inside the front pocket

        # far side first
        self._leg(pen, limbs["foot_far"], f, s, key + "lf", col(pal["pants"]), col(pal["shoes"]), ol, shade=0.8)
        hand_front = p.extras.get("far_hand_front") and not tucked     # a far hand resting on his own face
        self._arm(pen, limbs["hand_far"], s, key + "af", col(pal["top_shade"]), col(pal["skin_shade"]), ol,
                  hand=not tucked and not hand_front)
        self._leg(pen, limbs["foot_near"], f, s, key + "ln", col(pal["pants"]), col(pal["shoes"]), ol)
        torso_path = self._sweater(pen, k, sway, key, col(pal["top"]), col(pal["top_shade"]), ol,
                                   folds=None if silhouette else pal.get("folds"))
        if self.hoodie and p.hood < 0.5:
            # hood down: a rolled collar behind the neck
            pen.ellipse(sh[0] - f * 14 * s, sh[1] - 6 * s, 46 * s, 20 * s, key + "collar", fill=col(pal["top_shade"]),
                        stroke=ol, width=2.0 * s, rot=-f * 0.25)
        head_r = C.HEAD_R * s
        head = k["head"]
        pen.circle(head[0], head[1], head_r, key + "head", fill=col(pal["skin"]),
                   stroke=ol, width=2.2 * s, alpha=1.0)
        if self.design == "girl":
            self._hair(pen, head, head_r, f, key, col(C.GIRL_HAIR), ol)
        hood_up = self.hoodie and p.hood >= 0.5
        if not hood_up and self.design == "hero":
            self._curl(pen, head, head_r, f, sway, key, col(C.INK))
        if not silhouette:
            self._face(pen, p, k, head, head_r, t)
        if hood_up:
            opening = self._hood(pen, head, head_r, f, p, key, col(pal["top"]), col(pal["top_shade"]), ol)
            # the stray curl pokes out at the top edge of the hood opening
            self._curl(pen, (opening[0], opening[1] - opening[3] * 0.92 + head_r * 0.96), head_r * 0.7, f,
                       sway, key + "hc", col(C.INK))
        if hand_front:
            # the arm runs behind the head; the hand comes round in front of the cheek it rests on
            e = limbs["hand_far"][2]
            pen.circle(e[0], e[1], self.HAND_R * s, key + "afh", fill=col(pal["skin_shade"]), stroke=ol,
                       width=1.5 * s, alpha=1.0)
        if p.ember > 0 and not silhouette:
            chest = self._at(k, self.TORSO * 0.66 * s, 18 * s)
            pen.glow(chest[0], chest[1], 46 * s * (0.6 + 0.4 * p.ember), C.FIRST_LIGHT, alpha=0.6 * p.ember)
            pen.c.drawCircle(chest[0], chest[1], 6.0 * s, paint(fill=C.FIRST_LIGHT, alpha=p.ember))
        self._arm(pen, limbs["hand_near"], s, key + "an", col(pal["top"]), col(pal["skin"]), ol, hand=not tucked)
        if self.hoodie:
            self._pocket(pen, k, key, col(pal["top"]), col(pal["top_shade"]), ol, over_hands=tucked)

        # bookkeeping for QA: protected boxes (captions must avoid) + silhouette check
        if log is not None:
            log.setdefault("protect", []).append(
                {"what": "face", "box": [head[0] - head_r, head[1] - head_r, 2 * head_r, 2 * head_r]})
            for nm in ("hand_near", "hand_far"):
                e = limbs[nm][2]
                log["protect"].append({"what": nm, "box": [e[0] - 30, e[1] - 30, 60, 60]})
            e = limbs["hand_near"][2]
            lost = torso_path.contains(e[0], e[1]) and not p.hand_near
            if math.hypot(e[0] - head[0], e[1] - head[1]) < head_r * 0.8:
                log.setdefault("face_covered", []).append({"who": self.name})
            if lost and p.extras.get("check_silhouette") and not tucked:
                log.setdefault("silhouette", []).append({"who": self.name, "limb": "hand_near"})
        return dict(limbs={n: limbs[n][2] for n in limbs}, joints={n: limbs[n][1] for n in limbs},
                    head=head, head_r=head_r, sh=sh, hip=hip)

    # ------------------------------------------------------------ parts
    def _arm(self, pen, limb, s, key, sleeve, skin, outline=C.OUTLINE, hand=True):
        root, j, end, gap, tgt = limb
        pen.limb([root, j, end], key, sleeve, self.SLEEVE_W * s, outline=outline)
        # cuff: the oversized sweater sleeve covers the wrist
        if hand:
            pen.circle(end[0], end[1], self.HAND_R * s, key + "h", fill=skin,
                       stroke=outline, width=1.5 * s, alpha=1.0)

    def _leg(self, pen, limb, f, s, key, pants, shoes, outline=C.OUTLINE, shade=1.0):
        root, j, end, gap, tgt = limb
        pen.limb([root, j, end], key, pants, self.LEG_W * s, outline=outline)
        pen.ellipse(end[0] + f * 12 * s, end[1] + 2 * s, 25 * s, 12 * s, key + "shoe", fill=shoes,
                    stroke=outline, width=1.5 * s, alpha=shade)

    def _hood(self, pen, head, r, f, p, key, fill, shade, outline):
        """Hood up: a rim round the head with a face opening that shrinks as it is pulled tight.
        Returns the opening as (cx, cy, rx, ry)."""
        tight = clamp(p.hood_tight)
        outer = pen.ellipse(head[0] - f * r * 0.10, head[1] - r * 0.02, r * 1.18, r * 1.14, key + "hood")
        ox, oy = head[0] + f * r * 0.27, head[1] + r * 0.06
        rx, ry = r * (0.80 - 0.16 * tight), r * (0.86 - 0.18 * tight)
        inner = pen.ellipse(ox, oy, rx, ry, key + "hoodin")
        rim = skia.Op(outer, inner, skia.PathOp.kDifference_PathOp)
        pen.c.drawPath(rim, paint(fill=fill))
        pen.c.drawPath(inner, paint(stroke=shade, width=r * 0.09))      # the hem round the opening
        pen.c.drawPath(rim, paint(stroke=outline, width=2.2 * r / C.HEAD_R))
        # drawstrings hang from the bottom of the opening; longer when pulled tight
        for side in (-0.35, 0.35):
            x0 = ox + side * rx
            y0 = oy + ry * (1.05 if p.extras.get("strings_on_rim") else 0.9)   # on the rim: never over the face
            pen.line(x0, y0, x0 + f * r * 0.04, y0 + r * (0.30 + 0.25 * tight), key + f"str{side}",
                     stroke=C.SHOES, width=r * 0.045)
        return (ox, oy, rx, ry)

    def _pocket(self, pen, k, key, fill, shade, outline, over_hands=False):
        """The hoodie's front pocket. With hands in it, it bulges a little and covers them."""
        s = k["s"]
        a = self._at
        bulge = 5 * s if over_hands else 0
        pts = [a(k, self.TORSO * 0.42 * s, -22 * s), a(k, self.TORSO * 0.42 * s, 30 * s + bulge),
               a(k, self.TORSO * 0.04 * s, 40 * s + bulge), a(k, self.TORSO * 0.04 * s, -26 * s)]
        if over_hands:
            pen.poly(pts, key + "pocket", fill=fill, stroke=outline, width=2.0 * s)
        else:
            pen.poly(pts[:3], key + "pocket", stroke=shade, width=2.5 * s, closed=False)

    def _hair(self, pen, head, r, f, key, hair, outline):
        """Her bob: a cap of hair down to the jaw at the back, the face left open at the front."""
        cap = pen.ellipse(head[0] - f * r * 0.12, head[1] - r * 0.04, r * 1.10, r * 1.06, key + "hair")
        face = pen.ellipse(head[0] + f * r * 0.30, head[1] + r * 0.24, r * 0.80, r * 0.84, key + "hairface")
        bob = skia.Op(cap, face, skia.PathOp.kDifference_PathOp)
        pen.c.drawPath(bob, paint(fill=hair))
        pen.c.drawPath(bob, paint(stroke=outline, width=2.0 * r / C.HEAD_R))

    def _sweater(self, pen, k, sway, key, fill, shade, outline=C.OUTLINE, folds=None):
        s, f = k["s"], k["f"]
        hip, sh, lean = k["hip"], k["sh"], k["lean"]
        ux, uy = f * math.sin(lean), -math.cos(lean)       # up the spine
        px, py = -uy, ux                                    # across (toward facing when f=1)
        if f < 0:
            px, py = -px, -py

        def at(along, across):
            return (hip[0] + ux * along + px * across, hip[1] + uy * along + py * across)

        hem = 18 * s
        sw = sway * 0.6
        pts = [at(self.TORSO * s - 4 * s, -38 * s), at(self.TORSO * s + 6 * s, 0),
               at(self.TORSO * s - 4 * s, 40 * s), at(self.TORSO * s * 0.55, 62 * s),
               at(-hem, 64 * s + sw), at(-hem - 6 * s, 10 * s + sw), at(-hem, -58 * s + sw),
               at(self.TORSO * s * 0.5, -56 * s)]
        path = pen.curve(pts, key + "torso", stroke=outline, width=2.0 * s, fill=fill, closed=True)
        # hem rib
        pen.curve([at(-hem + 10 * s, -54 * s + sw), at(-hem + 6 * s, 60 * s + sw)],
                  key + "rib", stroke=folds or shade, width=4 * s)
        if folds:                                       # crisp interior fabric folds (noir look)
            for a0, a1, b0, b1 in ((0.78, 18, 0.42, 30), (0.62, -30, 0.20, -18), (0.50, 44, 0.10, 52)):
                pen.curve([at(self.TORSO * s * a0, a1 * s), at(self.TORSO * s * (a0 + b0) / 2, (a1 + b1) / 2 * s + 6 * s),
                           at(self.TORSO * s * b0, b1 * s)], key + f"fold{a0}", stroke=folds, width=3.2 * s)
        return path

    def _curl(self, pen, head, r, f, sway, key, ink):
        """The stray curl: a small spiral that lags behind head motion."""
        base = (head[0] - f * r * 0.15, head[1] - r * 0.96)
        lag = -sway * 0.5
        pts = []
        for i in range(9):
            a = i / 8 * math.pi * 1.6
            rad = r * 0.20 * (1 - i / 11)
            pts.append((base[0] + lag * i / 8 - f * math.sin(a) * rad,
                        base[1] - r * 0.02 * i - math.cos(a) * rad * 0.8 + rad * 0.8))
        pen.curve(pts, key + "curl", stroke=ink, width=3.2 * r / C.HEAD_R)

    def _face(self, pen, p, k, head, r, t):
        e = dict(EXPRESSIONS[p.expr]) if isinstance(p.expr, str) else dict(p.expr)
        f = k["f"]
        c = pen.c
        # face sits toward the facing direction (profile staging, both eyes visible)
        fx = head[0] + f * r * 0.26
        fy = head[1] + r * 0.06 + math.sin(p.head_tilt) * r * 0.2
        ink = C.INK
        skin = self.palette(p)["skin"]
        # blink on a natural, deterministic timer
        slot = math.floor(t / 3.3)
        blink_at = slot * 3.3 + 0.4 + hash01(self.name, "blink", slot) * 2.2
        blink = 1.0 if 0 <= t - blink_at < 0.12 else 0.0
        if p.extras.get("no_blink"):            # a held stare: he does not blink
            blink = 0.0
        lid = max(e["lid"], blink)
        lx, ly = p.look
        for side in (-1, 1):
            ex = fx + side * r * 0.29
            ey = fy - r * 0.08
            er = r * 0.085
            big = p.extras.get("big_eyes", 0.0)     # poster eyes (thumbnails): a white with the pupil inside
            R = er * (1 + 1.25 * big)               # the eye's outer radius (= er without whites)
            if lid > 0.92:
                pen.curve([(ex - er * 1.4, ey), (ex, ey + er * 0.6), (ex + er * 1.4, ey)],
                          f"eyeclosed{side}", stroke=ink, width=r * 0.05)
            else:
                ox, oy = lx * er * 0.35, ly * er * 0.35
                if big:
                    ox, oy = lx * (R - er) * 0.55, ly * (R - er) * 0.55
                    c.drawCircle(ex, ey, R, paint(fill=C.TEXT))
                    c.drawCircle(ex, ey, R, paint(stroke=ink, width=r * 0.035))
                c.drawCircle(ex + ox, ey + oy, er * (1.15 if e["open"] > 0.5 else 1.0), paint(fill=ink))
                if big:
                    c.drawCircle(ex + ox - er * 0.35, ey + oy - er * 0.4, er * 0.28, paint(fill=C.TEXT))
                if p.screen_glow > 0:
                    # the screen is never shown: only its light, as pixels in the pupils
                    glow = C.mix(C.SCREEN_GLOW, C.VILLAIN, 0.6 * p.glow_tint)
                    c.drawCircle(ex + ox + er * 0.35, ey + oy - er * 0.35, er * 0.32,
                                 paint(fill=glow, alpha=p.screen_glow))
                    if p.screen_glow > 0.5:
                        px = er * 0.22
                        c.drawRect(skia.Rect.MakeXYWH(ex + ox - er * 0.45, ey + oy + er * 0.05, px, px),
                                   paint(fill=glow, alpha=p.screen_glow))
                        c.drawRect(skia.Rect.MakeXYWH(ex + ox - er * 0.12, ey + oy + er * 0.30, px, px),
                                   paint(fill=C.mix(glow, C.SKIN, 0.3), alpha=p.screen_glow * 0.8))
                if lid > 0.02:
                    # upper lid: skin rectangle over the top of the eye + lid line
                    top = ey - R * 1.3
                    cut = ey - R + 2 * R * lid
                    if big:                      # a lid inside each eye's circle (never a bar across the face)
                        c.save()
                        clip = skia.Path()
                        clip.addCircle(ex, ey, R * 1.02)
                        c.clipPath(clip, doAntiAlias=True)
                        c.drawRect(skia.Rect.MakeLTRB(ex - R * 1.5, top, ex + R * 1.5, cut), paint(fill=skin))
                        c.restore()
                        half = math.sqrt(max(0.0, R * R - (cut - ey) ** 2))
                        pen.line(ex - half, cut, ex + half, cut, f"lid{side}", stroke=ink, width=r * 0.04)
                        c.drawCircle(ex, ey, R, paint(stroke=ink, width=r * 0.035))
                    else:
                        c.drawRect(skia.Rect.MakeLTRB(ex - R * 1.5, top, ex + R * 1.5, cut), paint(fill=skin))
                        pen.line(ex - R * 1.45, cut, ex + R * 1.45, cut, f"lid{side}", stroke=ink,
                                 width=r * 0.04)
            if e["bags"] > 0:
                bag = self.palette(p).get("bags", C.SKIN_SHADE)
                heavy = bag != C.SKIN_SHADE                 # noir: dark exhaustion circles, not a faint line
                pen.curve([(ex - er * 1.3, ey + er * 1.8), (ex, ey + er * 2.4), (ex + er * 1.3, ey + er * 1.8)],
                          f"bag{side}", stroke=bag, width=r * (0.06 if heavy else 0.035), alpha=e["bags"])
                if heavy:
                    pen.curve([(ex - er * 1.0, ey + er * 2.5), (ex, ey + er * 3.0), (ex + er * 1.0, ey + er * 2.5)],
                              f"bag2{side}", stroke=bag, width=r * 0.035, alpha=0.6 * e["bags"])
            # eyebrow: inner end is the end nearer the face centre
            by = ey - r * (0.27 + 0.10 * e["raise_"])
            half = r * 0.15
            tilt = e["brow"] * r * 0.09
            inner = (ex - side * half, by + tilt)
            outer = (ex + side * half, by - tilt)
            pen.line(*outer, *inner, f"brow{side}", stroke=ink, width=r * 0.055)
        # mouth
        my = fy + r * 0.34
        mw = r * 0.22
        if e["open"] > 0.05:
            c.drawOval(skia.Rect.MakeXYWH(fx - mw * 0.45, my - r * 0.08 * e["open"],
                                          mw * 0.9, r * 0.2 * e["open"]), paint(fill=ink))
        else:
            curve = e["mouth"] * r * 0.10
            pen.curve([(fx - mw, my - curve * 0.6), (fx, my + curve), (fx + mw, my - curve * 0.6)],
                      "mouth", stroke=ink, width=r * 0.05)
        # extras
        if p.sweat > 0:
            sx, sy = head[0] - f * r * 0.55, head[1] - r * 0.35 + p.sweat * r * 0.3
            pen.curve([(sx, sy - r * 0.16), (sx + r * 0.07, sy), (sx, sy + r * 0.06), (sx - r * 0.07, sy)],
                      "sweat", stroke=C.SCREEN_GLOW, width=2, fill=C.SCREEN_GLOW, closed=True)
        if p.tear > 0:
            tx = fx + f * r * 0.29
            ty = fy + r * 0.05 + p.tear * r * 0.5
            c.drawCircle(tx, ty, r * 0.045, paint(fill=C.SCREEN_GLOW, alpha=1 - max(0, p.tear - 0.8) * 5))


# ----------------------------------------------------------------- walk cycle
def walk(x0, x_now, ground_y, facing=1, step=96, lift=26, scale=1.0, hip_h=None):
    """Foot targets from DISTANCE travelled, so stride always matches ground speed.

    Returns (hip, foot_near, foot_far, swing) for a hip that has moved from x0 to x_now.
    The stance foot is fixed on the ground while the hip moves: no moonwalking.
    """
    step *= scale
    # hip low enough that a full stride stays inside leg reach (an over-reach is an IK miss)
    hip_h = hip_h or (Character.THIGH + Character.SHIN - 24) * scale
    s = facing * (x_now - x0) / step
    feet = []
    for o in (0, 1):
        u = (s + o) / 2
        kk = math.floor(u)
        fr = u - kk
        plant = (2 * kk - o + 0.5) * step
        if fr < 0.5:
            fx, fy = plant, 0.0
        else:
            w = (fr - 0.5) * 2
            w = w * w * (3 - 2 * w)
            fx = plant + 2 * step * w
            fy = -math.sin(math.pi * w) * lift * scale
        feet.append((x0 + facing * fx, ground_y + fy))
    bob = abs(math.sin(math.pi * s)) * 6 * scale
    hip = (x_now, ground_y - hip_h + bob - 6 * scale)
    swing = math.sin(math.pi * s)
    return hip, feet[0], feet[1], swing


def walk_arms(hip, swing, facing=1, scale=1.0, amp=42):
    """Hand targets for a walk: each arm swings opposite its leg, a little higher at the ends.
    Use with walk(): hand_near, hand_far = walk_arms(hip, swing). Pass sway=4*swing to draw()
    for the sweater and curl."""
    a = amp * scale
    lift = 8 * scale * abs(swing)
    # hands hang just above hip level: inside the arm's reach at full swing (no IK miss)
    near = (hip[0] - facing * a * swing, hip[1] - 2 * scale - lift)
    far = (hip[0] + facing * a * swing, hip[1] - 2 * scale - lift)
    return near, far


def seated(hip, floor_y, facing=1, scale=1.0, foot_dx=None, spread=16):
    """Foot targets for sitting with a bent knee: the shin drops straight to the floor under the
    knee (on a chair or a bed edge), or, on the floor itself, the feet slide forward and the knees
    come up. Returns (foot_near, foot_far). A floor out of reach shows up as an IK miss."""
    T, S = Character.THIGH * scale, Character.SHIN * scale
    ground = floor_y - 8 * scale                    # the shoe sits on the floor line
    drop = ground - hip[1]
    if foot_dx is None:
        ky = drop - S
        foot_dx = math.sqrt(max(0.0, T * T - ky * ky)) if abs(ky) <= T else T * 0.5
        if drop < S * 0.5:                          # on the floor: legs out, knees up
            foot_dx = 150 * scale
    near = (hip[0] + facing * foot_dx, ground)
    far = (hip[0] + facing * (foot_dx - spread * scale), ground)
    return near, far
