"""ONE MORE: scene code (LINE look). One bedroom, one night into one morning, 10 seconds.
Times and words live in timeline.json; this file only draws.

Cast (director 2026-12-02: "take the character shape from five more minutes"): TeeHero (cream head, bold face, cream
stick limbs, round hands, the plain blue tee) and Double (Tomorrow-Me as his exact double in the ghost's black with
a crimson glow, crimson slippers, sleepy lens eyes and a wide smirk), both copied from five-more-minutes/scenes.py.
The bed, the HUD and the camera helpers follow that film too.

Rules kept: crimson only for the habit (the countdown, the double); cyan only for the system (the sleep light);
gold only in Act IV (the sunrise, the thesis); every touch goes through f.character(..., touch=...); colours only
from config.
"""
import math

import skia

from filmkit import config as C
from filmkit.camera import Cam
from filmkit.character import EXPRESSIONS, Character, Pose, two_bone
from filmkit.draw import paint
from filmkit.ease import clamp, ease_in_out
from filmkit.line import rig, world
from filmkit.line.world import FLOOR, P, R, lined
from filmkit.rng import hash01

# Phone readability (as five-more-minutes): bold upright villain lines, a big thesis, a dark backing behind text.
C.FONT_VILLAIN = C.FONT
C.THESIS_SIZE = 84
C.TEXT_BACKING = 0.92


def lerp(a, b, u):
    return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)


# ----------------------------------------------------------------- the cast (from five-more-minutes, unchanged)
class TeeHero(rig.Stick):
    """The hero: cream head, bold face, cream stick limbs, round hands, dark edge, a plain blue short-sleeve tee."""

    def __init__(self, name="hero", tee=C.FMM_TEE):
        super().__init__(name)
        self.tee = tee

    def _arm(self, pen, limb, s, key, sleeve, skin, outline=None, hand=True):
        super()._arm(pen, limb, s, key, sleeve, skin, outline, hand)
        root, j = limb[0], limb[1]
        half = (root[0] + (j[0] - root[0]) * 0.55, root[1] + (j[1] - root[1]) * 0.55)
        col = self.tee if not key.endswith("af") else C.mix(self.tee, C.STICK_CONTOUR, 0.22)
        pen.limb([root, half], key + "slv", outline if self._sil else col, 24 * s, outline=None)

    def _sweater(self, pen, k, sway, key, fill, shade, outline=None, folds=None):
        super()._sweater(pen, k, sway, key, fill, shade, outline, folds)      # the cream spine and neck
        s, hip, sh = k["s"], k["hip"], k["sh"]
        dx, dy = sh[0] - hip[0], sh[1] - hip[1]
        ln = math.hypot(dx, dy) or 1
        nx, ny, ux, uy = -dy / ln, dx / ln, dx / ln, dy / ln
        wt, wb = 22 * s, 20 * s
        top = (sh[0] + ux * 4 * s, sh[1] + uy * 4 * s)
        bot = (hip[0] - ux * 14 * s, hip[1] - uy * 14 * s)
        body = skia.Path()
        body.moveTo(top[0] + nx * wt, top[1] + ny * wt)
        body.quadTo(top[0] + ux * 6 * s, top[1] + uy * 6 * s, top[0] - nx * wt, top[1] - ny * wt)
        body.lineTo(bot[0] - nx * wb, bot[1] - ny * wb)
        body.lineTo(bot[0] + nx * wb, bot[1] + ny * wb)
        body.close()
        pen.c.drawPath(body, paint(fill=outline if self._sil else self.tee))
        if not self._sil:
            pen.c.drawPath(body, paint(stroke=C.STICK_CONTOUR, width=2.6 * s))
        return body


class Double(TeeHero):
    """Tomorrow-Me as his exact double: the hero's rig, head, limbs and tee, all in the ghost's black; a soft crimson
    glow with a hot edge; crimson slippers; heavy sleepy lens eyes and a wide smirk, glowing."""
    size, lift, slippers = 1.0, 0.0, True

    def __init__(self):
        super().__init__("tomorrow-me", tee=C.FMM_GHOST)
        self.line_col = self.shade_col = C.FMM_GHOST

    def palette(self, p):
        pal = super().palette(p)
        pal.update(skin=C.FMM_GHOST, skin_shade=C.FMM_GHOST)
        return pal

    def _glow(self, pen, p, t, key, blur, alpha):
        c = pen.c
        box = rig._figure_bounds(p).makeOutset(3 * blur, 3 * blur)
        c.saveLayer(box, skia.Paint(ImageFilter=skia.ImageFilters.Blur(blur, blur), Alphaf=alpha))
        self._sil = True
        Character.draw(self, pen, p, t, silhouette=True, key=key)
        self._sil = False
        c.clipRect(box)
        c.drawColor(world.col(C.DEMON_GLOW), skia.BlendMode.kSrcIn)
        c.restore()

    def draw(self, pen, p, t=0.0, log=None, sway=0.0, silhouette=False, key=None):
        if not silhouette:
            self._glow(pen, p, t, key or self.name, 22, 0.7)            # the soft crimson glow
            self._glow(pen, p, t, key or self.name, 6, 0.95)            # its hot edge
        return super().draw(pen, p, t, log=log, sway=sway, silhouette=silhouette, key=key)

    def _arm(self, pen, limb, s, key, sleeve, skin, outline=None, hand=True):
        root, j, end = limb[0], limb[1], limb[2]
        col = outline if self._sil else C.FMM_GHOST
        pen.limb([root, j, end], key, col, rig.LINE_W * s, outline=None)
        if hand:
            pen.c.drawCircle(end[0], end[1], rig.HAND * s, paint(fill=col))
        half = lerp(root, j, 0.55)
        pen.limb([root, half], key + "slv", col, 24 * s, outline=None)

    def _sweater(self, pen, k, sway, key, fill, shade, outline=None, folds=None):
        body = super()._sweater(pen, k, sway, key, fill, shade, outline, folds)
        if not self._sil:                                              # a faint seam: his tee still reads as a tee
            pen.c.drawPath(body, paint(stroke=C.mix(C.FMM_GHOST, C.LINE_INK, 0.28), width=2.4 * k["s"]))
        return body

    def _face(self, pen, p, k, head, r, t):
        c, f = pen.c, k["f"]
        c.drawCircle(head[0], head[1], r, paint(fill=C.FMM_GHOST))
        cx, cy = head[0] + f * r * 0.10, head[1]

        def feats():
            for side in (-1, 1):                                       # sleepy lens eyes: a heavy flat lid, a round bottom
                ex, ey = cx + side * r * 0.34, cy - r * 0.08
                w, h = r * 0.22, r * 0.15
                eye = skia.Path()
                eye.moveTo(ex - w, ey)
                eye.quadTo(ex, ey - h * 0.18, ex + w, ey)
                eye.quadTo(ex, ey + h * 1.1, ex - w, ey)
                eye.close()
                c.drawPath(eye, paint(fill=C.DEMON_GLOW))
            mx, my, w = cx + f * r * 0.02, cy + r * 0.36, r * 0.36    # a wide crescent smirk, one corner higher
            sm = skia.Path()
            sm.moveTo(mx - w, my - r * 0.02)
            sm.quadTo(mx, my + r * 0.26, mx + w, my - r * 0.10)
            sm.quadTo(mx, my + r * 0.10, mx - w, my - r * 0.02)
            sm.close()
            c.drawPath(sm, paint(fill=C.DEMON_GLOW))

        c.saveLayer(paint=skia.Paint(ImageFilter=skia.ImageFilters.Blur(7, 7), Alphaf=0.85))   # the features glow
        feats()
        c.restore()
        feats()


HERO = TeeHero()
GHOST = Double()

# ----------------------------------------------------------------- expressions (five-more-minutes' set)
EYE = dict(brow=0.0, raise_=0.0, lid=0.05, mouth=0.0, open=0.0, bags=0.0, slump=0.0)


def X(**k):
    e = dict(EYE)
    e.update(k)
    return e


SLEEPY = X(lid=0.6, brow=-0.2, bags=0.6, slump=0.3)
GIVE_IN = X(lid=0.5, brow=-0.35, bags=0.6, mouth=0.15, slump=0.35)
SPENT = X(lid=0.55, brow=-0.45, bags=1.0, mouth=-0.25, slump=0.5)
SET = X(lid=0.2, brow=0.85, mouth=-0.2, bags=0.8)
ASLEEP = X(lid=1.0, brow=-0.1, mouth=0.15, slump=0.2)
CALM = X(brow=-0.25, raise_=0.15, lid=0.15, mouth=0.4)


def blend(a, b, u):
    u = clamp(u)
    return {k: a[k] + (b[k] - a[k]) * u for k in a}


# ----------------------------------------------------------------- timing helpers (as five-more-minutes)
def ev(f, key):
    for s in [f.scene] + f.film.tl["scenes"]:
        for e in s["new_info_events"]:
            if e["what"].startswith(key):
                return e["t"] - f.scene["start"]
    raise KeyError(f"{f.scene['id']}: no event starting '{key}'")


def shot(f):
    t = f.time()
    st = f.scene["start"]
    starts = [sh["start"] - st for sh in f.scene["shots"]] + [f.scene["end"] - st]
    i = max(k for k in range(len(starts) - 1) if starts[k] <= t + 1e-6)
    return i, t - starts[i], clamp((t - starts[i]) / (starts[i + 1] - starts[i]))


def cam(f, cx, cy, z, u, push=0.04, shake=0.0):
    t = f.time()
    sx = shake * math.sin(f.T * 83.0) if shake else 0.0
    sy = shake * math.sin(f.T * 61.0 + 1.3) if shake else 0.0
    f.cam = Cam(cx=cx + 5 * math.sin(t * 0.37) + sx, cy=cy + 3 * math.sin(t * 0.29) + sy,
                zoom=z * (1 + push * ease_in_out(u)))


def hud(f):
    """The counter top-left and the day bottom-right on soft dark backings; logged so captions keep clear."""
    h = f.scene.get("hud")
    if not h:
        return
    c = f.c
    c.drawRoundRect(R(36, 44, 400, 172), 26, 26, P(C.LINE_BG, 0.62, blur=18))
    world.text(c, h["label"], 70, 104, 44)
    world.text(c, h["value"], 70, 190, 76)
    boxes = [[36, 44, 400, 172]]
    if h.get("day"):
        w = skia.Font(world.FONT, 56).measureText(h["day"])
        c.drawRoundRect(R(C.W - 110 - w, C.H - 142, w + 76, 100), 26, 26, P(C.LINE_BG, 0.62, blur=18))
        world.text(c, h["day"], C.W - 72, C.H - 70, 56, align="right")
        boxes.append([C.W - 110 - w, C.H - 142, w + 76, 100])
    for b in boxes:
        f.log.setdefault("protect", []).append({"what": "HUD", "box": b})


# ----------------------------------------------------------------- the set (world space, floor at 860)
HIP_BED = (470, 735)               # his hip in bed (five-more-minutes' bed)
FEET_UP = (650, 744)               # knees up under the laptop
GHOST_HIP = (318, 688)             # the double stands at the head of the bed and leans to his ear
WINDOW = (860, 250, 220, 270)
STAND = (930, 700, 150, 160)       # the nightstand at the foot end, under the window
LID_OPEN = 1.85                    # radians the lid stands open from shut


def pool_of_light(c, centre, radius, col, a):
    g = skia.GradientShader.MakeRadial(skia.Point(*centre), radius, [world.col(col, a), world.col(col, a * 0.35),
                                                                      world.col(col, 0.0)], [0.0, 0.45, 1.0])
    c.drawRect(R(-400, -200, 2800, 1600), skia.Paint(AntiAlias=True, Shader=g))


def window(c, sun=0.0):
    x, y, w, h = WINDOW
    sky = skia.GradientShader.MakeLinear([skia.Point(x, y), skia.Point(x, y + h)],
                                         [world.col(C.mix(C.LINE_SKY_NIGHT, C.LINE_SKY_DAWN, sun)),
                                          world.col(C.mix(C.LINE_SKY_DUSK, C.SUNRISE, sun))])
    c.drawRoundRect(R(x, y, w, h), 6, 6, skia.Paint(AntiAlias=True, Shader=sky))
    if sun > 0:                                                    # the sun's rim on the sill
        c.drawCircle(x + w * 0.62, y + h - 10, 46, P(C.SUNRISE, 0.9 * sun, blur=6))
    c.drawRoundRect(R(x, y, w, h), 6, 6, P(C.LINE_INK, stroke=3))
    c.drawLine(x + w / 2, y, x + w / 2, y + h, P(C.LINE_INK, stroke=2.5))
    c.drawLine(x, y + h / 2, x + w, y + h / 2, P(C.LINE_INK, stroke=2.5))
    lined(c, R(x - 14, y + h, w + 28, 14), r=4)


def floor(c):
    c.drawRect(R(-400, FLOOR, 2800, 400), P(C.FMM_TILE_FILL))
    for j in range(1, 5):
        c.drawLine(-400, FLOOR + j * 70, 2400, FLOOR + j * 70, P(C.FMM_TILE, stroke=2))
    c.drawLine(-400, FLOOR, 2400, FLOOR, P(C.LINE_INK, 0.55, stroke=2.5))


def bed(c):
    lined(c, R(262, 560, 30, 300), r=12)                       # headboard
    lined(c, R(272, 742, 640, 58), r=10)                       # mattress
    for x in (290, 890):
        c.drawLine(x, 800, x, FLOOR, P(C.LINE_INK, stroke=5))
    lined(c, R(292, 698, 128, 46), r=20, fill=C.LINE_FILL_COOL)  # pillow


def duvet(c, t=0.0):
    """The duvet lies on the mattress under his legs (he sits on top of it, laptop on his knees)."""
    pth = skia.Path()
    pth.moveTo(430, 800)
    pth.lineTo(428, 744)
    pth.cubicTo(560, 728 + 2 * math.sin(t * 1.5), 760, 736, 905, 748)
    pth.lineTo(912, 800)
    pth.close()
    c.drawPath(pth, P(C.LINE_FILL_COOL))
    c.drawPath(pth, P(C.LINE_INK, stroke=3))


def nightstand(c, f, laptop_here=False, t=0.0):
    x, y, w, h = STAND
    lined(c, R(x, y, w, h), r=8)
    c.drawLine(x + 8, y + 70, x + w - 8, y + 70, P(C.LINE_INK, stroke=2.5))
    c.drawCircle(x + w / 2, y + 35, 4, P(C.LINE_INK))
    lined(c, R(x + w - 56, y - 44, 44, 44), r=10, fill=C.LINE_PROP)       # the small clock that ticks
    c.drawCircle(x + w - 34, y - 22, 14, P(C.LINE_INK, stroke=2))
    a = t * 2 * math.pi / 2.0
    c.drawLine(x + w - 34, y - 22, x + w - 34 + 10 * math.sin(a), y - 22 - 10 * math.cos(a), P(C.LINE_INK, stroke=2))
    if laptop_here:                                             # shut, on the nightstand, its sleep light breathing
        lined(c, R(x + 8, y - 16, 92, 16), r=4, fill=C.LINE_PROP_DARK)
        sleep_light(c, (x + 92, y - 8), t)
    f.solid("nightstand", (x, y, w, h))


def sleep_light(c, at, t, a=1.0):
    """The system: a small cyan light that breathes while the laptop sleeps."""
    k = a * (0.55 + 0.45 * math.sin(t * 2.6))
    c.drawCircle(at[0], at[1], 14, P(C.SYSTEM_CYAN, 0.35 * k, blur=8))
    c.drawCircle(at[0], at[1], 3.5, P(C.SYSTEM_CYAN, a))


def room(f, sun=0.0, screen=1.0, crimson=0.0, laptop_on_stand=False):
    c, t = f.c, f.time()
    c.drawColor(world.col(C.LINE_BG))
    glow_col = C.mix(C.LAMP_LIGHT, C.DEMON_GLOW, crimson)
    if screen > 0:                                              # the one practical light: the laptop screen
        pool_of_light(c, (600, 600), 760, glow_col, 0.20 * screen)
    if sun > 0:                                                 # Act IV: the sunrise through the window
        pool_of_light(c, (WINDOW[0] + 120, WINDOW[1] + 200), 1100, C.SUNRISE, 0.20 * sun)
        pool_of_light(c, (560, 640), 520, C.SUNRISE, 0.12 * sun)
    floor(c)
    window(c, sun)
    nightstand(c, f, laptop_on_stand, t)
    bed(c)
    duvet(c, t)
    f.solid("mattress", (272, 760, 640, 40))


# ----------------------------------------------------------------- the laptop (on his knees)
def knee_of(p):
    s, fdir = p.scale, p.facing
    hipn = (p.hip[0] + fdir * 8 * s, p.hip[1] - 4 * s)
    knee, _, _ = two_bone(hipn, p.foot_near, Character.THIGH * s, Character.SHIN * s, -fdir)
    return hipn, knee


class Laptop:
    """A laptop resting on his thigh and knee: the base along the thigh, the hinge at the knee end, the lid opening
    back toward his face. Grip points: 'keys' (near hand), 'palm' (far hand), 'lid' (the lid's top edge)."""
    L, LID, THICK = 120, 100, 12

    def __init__(self, p, open_=1.0):
        hipn, knee = knee_of(p)
        dx, dy = knee[0] - hipn[0], knee[1] - hipn[1]
        n = math.hypot(dx, dy)
        self.b = (dx / n, dy / n)
        self.n = (self.b[1], -self.b[0])                        # up, away from the thigh
        start = 0.30 * n
        lift = 10
        self.p0 = (hipn[0] + self.b[0] * start + self.n[0] * lift, hipn[1] + self.b[1] * start + self.n[1] * lift)
        self.p1 = (self.p0[0] + self.b[0] * self.L, self.p0[1] + self.b[1] * self.L)
        T = self.THICK
        self.top0 = (self.p0[0] + self.n[0] * T, self.p0[1] + self.n[1] * T)
        self.hinge = (self.p1[0] + self.n[0] * T, self.p1[1] + self.n[1] * T)
        phi = math.atan2(-self.b[1], -self.b[0]) + LID_OPEN * clamp(open_)
        self.d = (math.cos(phi), math.sin(phi))
        self.m = (-self.d[1], self.d[0])                         # the lid's back side
        self.top = (self.hinge[0] + self.d[0] * self.LID, self.hinge[1] + self.d[1] * self.LID)
        self.open_ = open_

    def grip(self, name):
        if name == "lid":
            return (self.top[0] + self.d[0] * 6 + self.m[0] * 3, self.top[1] + self.d[1] * 6 + self.m[1] * 3)
        u = {"keys": 0.62, "palm": 0.22}[name]
        x = self.top0[0] + (self.hinge[0] - self.top0[0]) * u
        y = self.top0[1] + (self.hinge[1] - self.top0[1]) * u
        return (x + self.n[0] * (rig.HAND + 1), y + self.n[1] * (rig.HAND + 1))

    def boxes(self, k=8):
        """The tilted slab as k thin axis-aligned pieces along its length (qa CLIPPING checks boxes, and one box
        round a tilted slab would swallow the air above it, where a resting hand really is)."""
        out = []
        for i in range(k):
            a = lerp(self.p0, self.p1, i / k)
            b = lerp(self.top0, self.hinge, (i + 1) / k)
            c = lerp(self.p0, self.p1, (i + 1) / k)
            d = lerp(self.top0, self.hinge, i / k)
            xs, ys = [a[0], b[0], c[0], d[0]], [a[1], b[1], c[1], d[1]]
            out.append((min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)))
        return out

    def draw(self, c, glow_col, glow=1.0):
        base = skia.Path()
        base.moveTo(*self.p0)
        base.lineTo(*self.p1)
        base.lineTo(*self.hinge)
        base.lineTo(*self.top0)
        base.close()
        c.drawPath(base, P(C.LINE_PROP))
        c.drawPath(base, P(C.LINE_INK, stroke=3))
        H, Tp, m = self.hinge, self.top, self.m
        lid = skia.Path()
        lid.moveTo(*H)
        lid.lineTo(*Tp)
        lid.lineTo(Tp[0] + m[0] * 9, Tp[1] + m[1] * 9)
        lid.lineTo(H[0] + m[0] * 9, H[1] + m[1] * 9)
        lid.close()
        c.drawPath(lid, P(C.LINE_PROP))
        c.drawPath(lid, P(C.LINE_INK, stroke=3))
        if glow > 0 and self.open_ > 0.15:                     # the screen face, toward him
            c.drawLine(H[0] - m[0] * 1.5, H[1] - m[1] * 1.5, Tp[0] - m[0] * 1.5, Tp[1] - m[1] * 1.5,
                       P(glow_col, glow, stroke=3.5))
            mid = lerp(H, Tp, 0.55)
            c.drawCircle(mid[0] - m[0] * 50, mid[1] - m[1] * 50, 120, P(glow_col, 0.22 * glow, blur=40))


def countdown_now(T):
    """NEXT EPISODE IN n: it reaches zero at 4.4 s (the relapse), counting from 5 at 0 s."""
    return 5.0 - (T + 0.6)


# ----------------------------------------------------------------- him in bed
def bed_pose(t, up=1.0, expr=SLEEPY, knees=True):
    """In bed. up 0 = lying back on the pillow .. 1 = sitting up (five-more-minutes' bed_pose)."""
    hip = (HIP_BED[0], HIP_BED[1] + 1.5 * math.sin(t * 0.8))
    lean = -1.05 + 1.17 * ease_in_out(clamp(up)) + 0.02 * math.sin(t * 0.9)
    p = Pose(hip=hip, facing=1, lean=lean, expr=expr, look=(1.0, 0.25), head_tilt=0.03 * math.sin(t * 1.1))
    if knees:
        p.foot_near = (FEET_UP[0] + 2 * math.sin(t * 0.6), FEET_UP[1])
        p.foot_far = (FEET_UP[0] - 10, FEET_UP[1] + 4)
    else:
        p.foot_near = (hip[0] + 176, 748)
        p.foot_far = (hip[0] + 168, 752)
    p.screen_glow = 0.0
    return p


def within_reach(fig, p, t, target, side="hand_near", margin=4.0):
    k = fig.skeleton(p, t)
    s, fd = k["s"], k["f"]
    sh = k["sh"]
    root = (sh[0] + fd * 6 * s, sh[1] + 16 * s) if side == "hand_near" else (sh[0] - fd * 10 * s, sh[1] + 14 * s)
    dx, dy = target[0] - root[0], target[1] - root[1]
    d = math.hypot(dx, dy) or 1.0
    reach = (fig.UPPER_ARM + fig.FORE_ARM) * s - margin
    if d <= reach:
        return target
    return (root[0] + dx / d * reach, root[1] + dy / d * reach)


def ghost(f, form, p_hero_sh, t):
    """Tomorrow-Me at the head of the bed, leaning to his ear, a hand on his shoulder. form 0..1 fades him in."""
    if form <= 0:
        return
    c = f.c
    S = GHOST.size
    p = Pose(hip=(GHOST_HIP[0] + 3 * math.sin(t * 0.8), GHOST_HIP[1] + 2 * math.sin(t * 1.1)), facing=1,
             lean=0.32 + 0.03 * math.sin(t * 0.7), expr="neutral", look=(1, 0.2), scale=S)
    p.foot_near = (p.hip[0] + 12 * S, FLOOR - 6)
    p.foot_far = (p.hip[0] - 15 * S, FLOOR - 4)
    k = GHOST.skeleton(p, t)
    p.hand_far = (k["sh"][0] + 18, k["sh"][1] + 64 * S)              # one hand rests on his own chest
    shoulder = (p_hero_sh[0] - 8, p_hero_sh[1] + 8)
    c.saveLayerAlpha(None, int(255 * clamp(form)))
    out = f.character(GHOST, p, touch={"hand_near": shoulder} if form >= 0.999 else {}) if form >= 0.999 else \
        f.character(GHOST, _with(p, hand_near=within_reach(GHOST, p, t, shoulder)))
    if GHOST.slippers:
        rig.slippers(c, {"limbs": {"foot_far": p.foot_far, "foot_near": p.foot_near}}, s=S)
    c.restore()
    head = out["head"]
    f.villain_anchor = (head[0] + 150, head[1] - 140)
    f.log.setdefault("protect", []).append(
        {"what": "villain", "box": f.box_to_screen((head[0] - 70 * S, head[1] - 70 * S, 140 * S, 140 * S))})


def _with(p, **kw):
    for k, v in kw.items():
        setattr(p, k, v)
    return p


def hero_with_laptop(f, p, open_=1.0, near=None, near_touch=None, glow_col=C.LAMP_LIGHT, glow=1.0):
    """Draws the laptop then him over it: his far hand on the palm rest, his near hand where asked (a 'touch' when
    it is on the laptop). Returns (him, laptop)."""
    t = f.time()
    lap = Laptop(p, open_)
    lap.draw(f.c, glow_col, glow)
    for b in lap.boxes():
        f.solid("laptop", b)
    touch = {"hand_far": lap.grip("palm")}
    if near_touch:
        touch["hand_near"] = lap.grip(near_touch)
    elif near:
        p.hand_near = near
    else:
        touch["hand_near"] = lap.grip("keys")
    out = f.character(HERO, p, touch=touch)
    return out, lap


# ----------------------------------------------------------------- the screen, face on (inserts)
def screen_insert(f, u, T):
    c = f.c
    c.drawColor(world.col(C.LINE_BG))
    z = 1.0 + 0.04 * ease_in_out(u)
    c.save()
    c.translate(C.W / 2, C.H / 2 + 40)
    c.scale(z, z)
    c.translate(-C.W / 2, -C.H / 2 - 40)
    pool_of_light(c, (960, 560), 900, C.LAMP_LIGHT, 0.16)
    lined(c, R(300, 170, 1320, 760), r=26, fill=C.LINE_PROP_DARK, width=3)       # the lid, face on
    c.drawRoundRect(R(340, 206, 1240, 690), 10, 10, P(C.mix(C.LINE_BG, C.LINE_SKY_DUSK, 0.45)))
    for k in range(5):                                          # the episode's end credits, dimmed behind
        y = 300 + k * 52 - (T * 30) % 52
        if 250 < y < 380:
            c.drawRoundRect(R(760, y, 400 - 60 * (k % 3), 14), 7, 7, P(C.LINE_INK, 0.35))
    world.text(c, "NEXT EPISODE IN", 960, 470, 76, h=C.LINE_TEXT, align="center")
    n = countdown_now(T)
    shown = max(0, math.ceil(n))
    cx, cy, r = 960, 650, 120
    c.drawCircle(cx, cy, r, P(C.LINE_INK, 0.35, stroke=10))
    arc = skia.Path()
    arc.addArc(R(cx - r, cy - r, 2 * r, 2 * r), -90, 360 * clamp(n / 5.0))
    c.drawPath(arc, P(C.DEMON_GLOW, stroke=12))
    c.drawCircle(cx, cy, r + 10, P(C.DEMON_GLOW, 0.18, blur=16))
    world.text(c, str(shown), cx, cy + 46, 136, h=C.LINE_TEXT, align="center")
    world.text(c, "CANCEL", 960, 856, 44, h=C.LINE_INK, align="center")
    c.restore()


# ----------------------------------------------------------------- scenes
def s1(f):
    """1:52. The episode ends; the countdown starts. Medium on him, then the screen face on."""
    i, ts, u = shot(f)
    t = f.time()
    if i == 1:
        screen_insert(f, u, f.T)
        hud(f)
        return
    cam(f, 560, 560, 2.2, u)
    with f.layer(1.0):
        room(f)
        p = bed_pose(t, 1.0, SLEEPY)
        hero_with_laptop(f, p)
    hud(f)


def s2(f):
    """His hand goes to the lid; the double: 'just one more'; the hand drops back; it plays."""
    i, ts, u = shot(f)
    t = f.time()
    cam(f, 600, 585, 1.45, u)
    with f.layer(1.0):
        played = f.T >= 4.4
        room(f, crimson=0.0 if played else 0.25)
        p = bed_pose(t, 1.0)
        reach = ease_in_out(clamp((t - 0.1) / 0.55)) * (1 - ease_in_out(clamp((t - 1.65) / 0.6)))
        p.expr = blend(blend(SLEEPY, X(lid=0.3, brow=0.3, bags=0.6), clamp((t - 0.1) / 0.4)), GIVE_IN,
                       clamp((t - 1.3) / 0.6))
        lap0 = Laptop(p)
        k = HERO.skeleton(p, t)
        if reach > 0.999:
            out, lap = hero_with_laptop(f, p, near_touch="lid")
        elif reach > 0.001:
            near = lerp(lap0.grip("keys"), lap0.grip("lid"), reach)
            out, lap = hero_with_laptop(f, p, near=near)
        else:
            out, lap = hero_with_laptop(f, p)
        form = ease_in_out(clamp((t - 0.15) / 0.45)) * (1 - ease_in_out(clamp((t - 2.0) / 0.45)))
        ghost(f, form, k["sh"], t)
    hud(f)


def s3(f):
    """3:10, four episodes later. The countdown's crimson returns to his face; his brow sets; his hand rises."""
    i, ts, u = shot(f)
    t = f.time()
    cam(f, 505, 520, 3.3, u, push=0.03)
    with f.layer(1.0):
        red = ease_in_out(clamp((t - 0.6) / 0.4)) * (0.75 + 0.25 * math.sin(t * 6.3))
        room(f, crimson=red)
        p = bed_pose(t, 1.0, blend(SPENT, SET, clamp((t - 1.1) / 0.35)))
        lap0 = Laptop(p)
        reach = ease_in_out(clamp((t - 1.3) / 0.4))
        glow_col = C.mix(C.LAMP_LIGHT, C.DEMON_GLOW, red)
        if reach >= 0.999:
            hero_with_laptop(f, p, near_touch="lid", glow_col=glow_col)
        else:
            hero_with_laptop(f, p, near=lerp(lap0.grip("keys"), lap0.grip("lid"), reach), glow_col=glow_col)
    hud(f)


def s4(f):
    """He brings the lid down onto the keys before zero. Thud. The cyan sleep light."""
    i, ts, u = shot(f)
    t = f.time()
    hit = ev(f, "the lid shuts")
    shake = 10 * math.exp(-7 * max(0.0, t - hit)) if t >= hit else 0.0
    cam(f, 560, 556, 2.5, u, push=0.0, shake=shake)
    with f.layer(1.0):
        k = 1.0 - (clamp(t / hit) ** 2.2)                       # the lid accelerates down: a slam
        room(f, screen=k, crimson=0.8)
        p = bed_pose(f.time(), 1.0, SET)
        p.lean += 0.10 * (1 - k)                                # he leans into the push
        glow_col = C.mix(C.LAMP_LIGHT, C.DEMON_GLOW, 0.8)
        out, lap = hero_with_laptop(f, p, open_=k, near_touch="lid", glow_col=glow_col, glow=k)
        light = ease_in_out(clamp((t - (ev(f, "the cyan sleep light") - 0.0)) / 0.3))
        if light > 0:
            at = (lap.p1[0] - lap.b[0] * 6 + lap.n[0] * 4, lap.p1[1] - lap.b[1] * 6 + lap.n[1] * 4)
            sleep_light(f.c, at, t, light)
    hud(f)


def s5(f):
    """6:30. Sunrise through the window. He lies back asleep, opens his eyes, sits up rested; the clock ticks."""
    i, ts, u = shot(f)
    t = f.time()
    cam(f, 660, 600, 1.6, u, push=0.06)
    with f.layer(1.0):
        sun = 0.6 + 0.4 * ease_in_out(clamp(t / 1.8))
        room(f, sun=sun, screen=0.0, laptop_on_stand=True)
        wake, up = ev(f, "he opens his eyes"), ev(f, "he sits up")
        p = bed_pose(t, ease_in_out(clamp((t - up) / 0.7)) * 0.95, blend(ASLEEP, CALM, clamp((t - wake) / 0.3)),
                     knees=False)
        p.look = (1.0, -0.1)
        k = HERO.skeleton(p, t)
        p.hand_near = (k["sh"][0] + 40, k["hip"][1] - 26)
        p.hand_far = (k["sh"][0] + 20, k["hip"][1] - 30)
        f.character(HERO, p)
    hud(f)


SCENES = {"s1": s1, "s2": s2, "s3": s3, "s4": s4, "s5": s5}


def VFOCUS(T):
    return 0.0
