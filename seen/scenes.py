"""THE SILENCE AFTER SEEN: scene code (LINE look), blocking level (make-film step 4).
Times, words and shots live in timeline.json; this file only draws. ev(f, "...") finds a beat's time by its words.

Cast: TeeHero and Double copied from five-more-minutes (as one-more). Sam: the same stick build in a muted rose-brown
tee (LINE_COAT: never cyan, crimson or gold). Maya is only her messages and her phone (the split at the turn).
Rules: crimson only on the double (the habit); cyan only for the split's divider (the system); gold only in Act IV
(the cafe at night); every touch through f.character(..., touch=...); colours only from config.
Phone inserts show the screen face on, without a thumb (a drawn thumb would be a faked touch).
"""
import math

import skia

from filmkit import config as C
from filmkit.camera import Cam
from filmkit.character import Character, Pose, seated
from filmkit.draw import paint
from filmkit.ease import clamp, ease_in_out
from filmkit.line import rig, world
from filmkit.line.world import FLOOR, P, R, lined

C.FONT_VILLAIN = C.FONT
C.THESIS_SIZE = 84
C.CAPTION_FONT = "Caveat-Bold.ttf"   # director 2026-12-05: handwritten captions (captions only)
C.CAPTION_SIZE = 88                  # Caveat is narrower and lower than Plex: 88 reads like Plex at 60
C.LINE_VOICE_SIZE = 60               # the double's red lines stay Plex at 60 (captions only were changed)
C.TEXT_BACKING = 0.92


def lerp(a, b, u):
    return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)


class alpha_layer:
    """Draw what follows at an opacity (a jacket going on); a no-op at 1."""

    def __init__(self, c, a):
        self.c, self.a = c, a

    def __enter__(self):
        if self.a < 0.999:
            self.c.saveLayer(paint=skia.Paint(Alphaf=max(0.0, self.a)))

    def __exit__(self, *_):
        if self.a < 0.999:
            self.c.restore()


class dim_layer:
    """Draw what follows solid, then pull it toward the dark (background people: opaque, but quieter than him)."""

    def __init__(self, c, keep):
        self.c, self.keep = c, keep

    def __enter__(self):
        self.c.saveLayer()

    def __exit__(self, *_):
        self.c.drawPaint(skia.Paint(Color=world.col(C.LINE_BG), Alphaf=1.0 - self.keep, BlendMode=skia.BlendMode.kSrcATop))
        self.c.restore()


def win(t, a, b):
    """0 before a, 1 after b, eased between."""
    return ease_in_out(clamp((t - a) / max(1e-6, b - a)))


# ----------------------------------------------------------------- the cast (from five-more-minutes, unchanged)
class TeeHero(rig.Stick):
    def __init__(self, name="hero", tee=C.FMM_TEE):
        super().__init__(name)
        self.tee = tee
        self.jacket = 0.0          # 0 = tee only, 1 = his jacket worn open over it (set per frame: SCENES wrapper)

    def _arm(self, pen, limb, s, key, sleeve, skin, outline=None, hand=True):
        super()._arm(pen, limb, s, key, sleeve, skin, outline, hand)
        root, j, end = limb[0], limb[1], limb[2]
        half = (root[0] + (j[0] - root[0]) * 0.55, root[1] + (j[1] - root[1]) * 0.55)
        col = self.tee if not key.endswith("af") else C.mix(self.tee, C.STICK_CONTOUR, 0.22)
        pen.limb([root, half], key + "slv", outline if self._sil else col, 24 * s, outline=None)
        if self.jacket > 0:                                 # the jacket sleeve: shoulder to just short of the wrist
            cuff = lerp(j, end, 0.80)
            jc = C.LINE_SMUDGE if not key.endswith("af") else C.mix(C.LINE_SMUDGE, C.STICK_CONTOUR, 0.25)
            with alpha_layer(pen.c, self.jacket):
                if not self._sil:
                    pen.limb([root, j, cuff], key + "jke", C.STICK_CONTOUR, 26 * s, outline=None)
                pen.limb([root, j, cuff], key + "jk", outline if self._sil else jc, 21 * s, outline=None)

    def _jacket(self, pen, k, outline):
        """His jacket worn open: wider and a little longer than the tee, the tee showing in the open front, a turned
        collar, a pocket on the front (the phone goes in there)."""
        s, hip, sh, fd = k["s"], k["hip"], k["sh"], k["f"]
        dx, dy = sh[0] - hip[0], sh[1] - hip[1]
        ln = math.hypot(dx, dy) or 1
        nx, ny, ux, uy = -dy / ln, dx / ln, dx / ln, dy / ln
        wt, wb = 29 * s, 28 * s
        top = (sh[0] + ux * 6 * s, sh[1] + uy * 6 * s)
        bot = (hip[0] - ux * 4 * s, hip[1] - uy * 4 * s)

        def at(base, off, along=0.0):
            return (base[0] + nx * off + ux * along, base[1] + ny * off + uy * along)

        c = pen.c
        with alpha_layer(c, self.jacket):
            body = skia.Path()
            a, b, cc, d = at(top, wt), at(top, -wt), at(bot, -wb), at(bot, wb)
            body.moveTo(*a)
            body.quadTo(*at(top, 0, 8 * s), *b)
            body.lineTo(*cc)
            body.lineTo(*d)
            body.close()
            c.drawPath(body, paint(fill=outline if self._sil else C.LINE_SMUDGE))
            if self._sil:
                return
            c.drawPath(body, paint(stroke=C.STICK_CONTOUR, width=2.6 * s))
            o1, o2 = fd * (wt - 11 * s), fd * (wb - 13 * s)       # the open front: the tee shows between the edges
            front = skia.Path()
            front.moveTo(*at(top, fd * wt))
            front.lineTo(*at(top, o1))
            front.lineTo(*at(bot, o2))
            front.lineTo(*at(bot, fd * wb))
            front.close()
            c.drawPath(front, paint(fill=self.tee))
            c.drawLine(*at(top, o1), *at(bot, o2), paint(stroke=C.STICK_CONTOUR, width=2.4 * s))
            lap = skia.Path()                                      # the collar, turned over
            lap.moveTo(*at(top, o1))
            lap.lineTo(*at(top, o1 - fd * 10 * s, -22 * s))
            lap.lineTo(*at(top, o1 - fd * 2 * s, -30 * s))
            c.drawPath(lap, paint(stroke=C.STICK_CONTOUR, width=2.4 * s))
            c.drawLine(*at(bot, o2 - fd * 4 * s, 34 * s), *at(bot, o2 - fd * 18 * s, 34 * s),
                       paint(stroke=C.STICK_CONTOUR, width=2.2 * s))  # the pocket

    def _sweater(self, pen, k, sway, key, fill, shade, outline=None, folds=None):
        super()._sweater(pen, k, sway, key, fill, shade, outline, folds)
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
        if self.jacket > 0:
            self._jacket(pen, k, outline)
        return body


class Double(TeeHero):
    """Tomorrow-Me: the hero's double in black, a crimson glow, crimson slippers, sleepy lens eyes, a smirk."""
    size, slippers = 1.0, True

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
            self._glow(pen, p, t, key or self.name, 22, 0.7)
            self._glow(pen, p, t, key or self.name, 6, 0.95)
        return super().draw(pen, p, t, log=log, sway=sway, silhouette=silhouette, key=key)

    def _arm(self, pen, limb, s, key, sleeve, skin, outline=None, hand=True):
        root, j, end = limb[0], limb[1], limb[2]
        col = outline if self._sil else C.FMM_GHOST
        pen.limb([root, j, end], key, col, rig.LINE_W * s, outline=None)
        if hand:
            pen.c.drawCircle(end[0], end[1], rig.HAND * s, paint(fill=col))
        pen.limb([root, lerp(root, j, 0.55)], key + "slv", col, 24 * s, outline=None)

    def _sweater(self, pen, k, sway, key, fill, shade, outline=None, folds=None):
        body = super()._sweater(pen, k, sway, key, fill, shade, outline, folds)
        if not self._sil:
            pen.c.drawPath(body, paint(stroke=C.mix(C.FMM_GHOST, C.LINE_INK, 0.28), width=2.4 * k["s"]))
        return body

    def _face(self, pen, p, k, head, r, t):
        c, f = pen.c, k["f"]
        c.drawCircle(head[0], head[1], r, paint(fill=C.FMM_GHOST))
        cx, cy = head[0] + f * r * 0.10, head[1]

        def feats():
            for side in (-1, 1):
                ex, ey = cx + side * r * 0.34, cy - r * 0.08
                w, h = r * 0.22, r * 0.15
                eye = skia.Path()
                eye.moveTo(ex - w, ey)
                eye.quadTo(ex, ey - h * 0.18, ex + w, ey)
                eye.quadTo(ex, ey + h * 1.1, ex - w, ey)
                eye.close()
                c.drawPath(eye, paint(fill=C.DEMON_GLOW))
            mx, my, w = cx + f * r * 0.02, cy + r * 0.36, r * 0.36
            sm = skia.Path()
            sm.moveTo(mx - w, my - r * 0.02)
            sm.quadTo(mx, my + r * 0.26, mx + w, my - r * 0.10)
            sm.quadTo(mx, my + r * 0.10, mx - w, my - r * 0.02)
            sm.close()
            c.drawPath(sm, paint(fill=C.DEMON_GLOW))

        c.saveLayer(paint=skia.Paint(ImageFilter=skia.ImageFilters.Blur(7, 7), Alphaf=0.85))
        feats()
        c.restore()
        feats()


HERO = TeeHero()
GHOST = Double()
SAM = TeeHero("sam", tee=C.LINE_COAT)
class Sister(TeeHero):
    """Maya: the same stick build, her own silhouette: a dark bob and an olive top (his is blue), so the split at the
    turn reads as two people at a glance."""

    def _curl(self, pen, head, r, f, sway, key, ink):
        super()._curl(pen, head, r, f, sway, key, ink)
        if not (self._sil or getattr(self, "_silpass", False)):
            Character._hair(self, pen, head, r, f, key, C.LINE_HAIR, C.STICK_CONTOUR)


MAYA = Sister("maya", tee=C.AIF_JOSS)          # his sister: muted olive (never cyan, crimson or gold)

# ----------------------------------------------------------------- expressions
EYE = dict(brow=0.0, raise_=0.0, lid=0.05, mouth=0.0, open=0.0, bags=0.0, slump=0.0)


def X(**k):
    e = dict(EYE)
    e.update(k)
    return e


HOPE = X(brow=0.2, raise_=0.2, lid=0.05, mouth=0.35)
LIGHT = X(brow=0.1, lid=0.1, mouth=0.15)
PUZZLED = X(brow=0.45, raise_=0.3, lid=0.1, mouth=-0.05)
STUNG = X(brow=-0.35, lid=0.3, mouth=-0.3, slump=0.15)
FLAT = X(brow=-0.15, lid=0.45, mouth=-0.15, bags=0.5, slump=0.35)
EMPTY = X(brow=-0.1, lid=0.55, mouth=-0.1, bags=0.6, slump=0.5)
CAUGHT = X(brow=0.7, raise_=0.6, lid=0.0, mouth=-0.1, open=0.2)
QUIET = X(brow=0.1, lid=0.2, mouth=0.05)
NERVY = X(brow=0.35, raise_=0.25, lid=0.05, mouth=0.1)
OPEN = X(brow=0.2, raise_=0.15, lid=0.1, mouth=0.2, open=0.15)
NEUTRAL = X(brow=0.0, lid=0.15, mouth=0.0)


def blend(a, b, u):
    u = clamp(u)
    return {k: a[k] + (b[k] - a[k]) * u for k in a}


# ----------------------------------------------------------------- timing, camera, HUD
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


def push_of(f, i):
    mv = f.scene["shots"][i]["move"]
    if "pull-out" in mv:
        return -float(mv.split()[-1].rstrip("%")) / 100
    if "push-in" in mv:
        return float(mv.split()[-1].rstrip("%")) / 100
    return 0.0


def cam(f, cx, cy, z, u, push=0.03, shake=0.0):
    t = f.time()
    sx = shake * math.sin(f.T * 83.0) if shake else 0.0
    sy = shake * math.sin(f.T * 61.0 + 1.3) if shake else 0.0
    f.cam = Cam(cx=cx + 5 * math.sin(t * 0.37) + sx, cy=cy + 3 * math.sin(t * 0.29) + sy,
                zoom=z * (1 + push * ease_in_out(u)))


def hud(f):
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


def pool_of_light(c, centre, radius, col, a):
    g = skia.GradientShader.MakeRadial(skia.Point(*centre), radius, [world.col(col, a), world.col(col, a * 0.35),
                                                                      world.col(col, 0.0)], [0.0, 0.45, 1.0])
    c.drawRect(R(-1400, -800, 4800, 2800), skia.Paint(AntiAlias=True, Shader=g))


def floor(c, fill=C.FMM_TILE_FILL, lines=C.FMM_TILE):
    c.drawRect(R(-1400, FLOOR, 4800, 600), P(fill))
    for j in range(1, 6):
        c.drawLine(-1400, FLOOR + j * 70, 3400, FLOOR + j * 70, P(lines, stroke=2))
    c.drawLine(-1400, FLOOR, 3400, FLOOR, P(C.LINE_INK, 0.55, stroke=2.5))


# ----------------------------------------------------------------- poses
def stand_pose(x, t, expr=NEUTRAL, lean=0.04, walk=0.0, facing=1, look=None):
    hip = (x, FLOOR - 172 + 2 * math.sin(t * 0.9) + 5 * abs(math.sin(t * 6)) * walk)
    p = Pose(hip=hip, facing=facing, expr=expr, lean=lean + 0.02 * math.sin(t * 0.8), look=look or (facing, 0.3))
    st = 26 * math.sin(t * 6) * walk
    p.foot_near = (hip[0] + facing * 14 + st, FLOOR)
    p.foot_far = (hip[0] - facing * 12 - st, FLOOR)
    return p


def sit_pose(hip, t, expr=NEUTRAL, lean=0.08, facing=1, look=None):
    hip = (hip[0], hip[1] + 1.2 * math.sin(t * 0.8))
    p = Pose(hip=hip, facing=facing, sitting=True, expr=expr, lean=lean + 0.02 * math.sin(t * 0.7),
             look=look or (facing, 0.5))
    p.foot_near, p.foot_far = seated(hip, FLOOR, facing)
    return p


def bed_pose(t, up=1.0, expr=NEUTRAL):
    hip = (470, 735 + 1.5 * math.sin(t * 0.8))
    lean = -1.05 + 1.17 * ease_in_out(clamp(up)) + 0.02 * math.sin(t * 0.9)
    p = Pose(hip=hip, facing=1, lean=lean, expr=expr, look=(1.0, 0.6), head_tilt=0.03 * math.sin(t * 1.1))
    p.foot_near = (hip[0] + 176, 748)
    p.foot_far = (hip[0] + 168, 752)
    return p


def within_reach(fig, p, t, target, side="hand_near", margin=4.0):
    k = fig.skeleton(p, t)
    s, fd, sh = k["s"], k["f"], k["sh"]
    root = (sh[0] + fd * 6 * s, sh[1] + 16 * s) if side == "hand_near" else (sh[0] - fd * 10 * s, sh[1] + 14 * s)
    dx, dy = target[0] - root[0], target[1] - root[1]
    d = math.hypot(dx, dy) or 1.0
    reach = (fig.UPPER_ARM + fig.FORE_ARM) * s - margin
    return target if d <= reach else (root[0] + dx / d * reach, root[1] + dy / d * reach)


def hello_hand(fig, p, t, since, slow=1.0):
    """A raised hand that says hello: the arm out in front and up, the hand above the head line, a small sway
    (not a bent arm by the ear, which reads as a scratch)."""
    k = fig.skeleton(p, t)
    s, fd, sh = k["s"], k["f"], k["sh"]
    root = (sh[0] + fd * 6 * s, sh[1] + 16 * s)
    reach = (fig.UPPER_ARM + fig.FORE_ARM) * s * 0.93
    a = math.radians(30)
    sway = 5 * s * math.sin(max(0.0, since) * 7.0 * slow) * win(since, 0.6, 0.9)
    return (root[0] + fd * (reach * math.cos(a) + sway), root[1] - reach * math.sin(a))


def nods(t, times, depth=0.08):
    """A check on a phone already up: the thumb pulls to refresh and the phone dips, bottom at each time
    (the click lands there)."""
    return depth * max([math.exp(-((t - c) / 0.07) ** 2) for c in times] + [0.0])


def drift(fig, p, t, side=1, dx=0, dy=0):
    k = fig.skeleton(p, t)
    sh = k["sh"]
    return (sh[0] + side * 30 + dx + 6 * math.sin(t * 1.1 + side), k["hip"][1] - 14 + dy + 4 * math.sin(t * 0.9 + side))


def pocket(fig, p, t):
    k = fig.skeleton(p, t)
    return (k["hip"][0] + k["f"] * 14 * k["s"], k["hip"][1] - 18 * k["s"])


# ----------------------------------------------------------------- the phone (a prop in the room)
class Phone:
    """A phone held up in a hand (portrait, face toward him) or lying on a surface. Grip 'base' is where the
    holding hand closes round its lower half."""
    W, H = 40, 74

    def __init__(self, centre, angle=0.0, lying=False, face_down=False, lit=1.0):
        self.c, self.a, self.lying, self.face_down, self.lit = centre, angle, lying, face_down, lit

    def grip(self, name="base"):
        x, y = self.c
        if self.lying:
            return {"top": (x, y - 6 - rig.HAND), "side": (x + 32, y - rig.HAND + 2)}[name]
        ca, sa = math.cos(self.a), math.sin(self.a)
        d = self.H * 0.30
        return (x - sa * d, y + ca * d)

    def box(self):
        x, y = self.c
        return (x - 34, y - 6, 68, 10) if self.lying else (x - self.W / 2, y - self.H / 2, self.W, self.H)

    def draw(self, c):
        x, y = self.c
        if self.lying:
            lined(c, R(x - 34, y - 6, 68, 10), r=4, fill=C.LINE_PROP_DARK, width=2)
            if not self.face_down and self.lit > 0:
                c.drawRect(R(x - 30, y - 7, 60, 2.5), P(C.SCREEN_GLOW, self.lit))
                c.drawCircle(x, y - 40, 90, P(C.SCREEN_GLOW, 0.16 * self.lit, blur=40))
            return
        c.save()
        c.translate(x, y)
        c.rotate(math.degrees(self.a))
        if self.lit > 0:
            c.drawCircle(-14, -10, 120, P(C.SCREEN_GLOW, 0.16 * self.lit, blur=40))
        lined(c, R(-self.W / 2, -self.H / 2, self.W, self.H), r=7, fill=C.LINE_PROP_DARK, width=2)
        c.drawRoundRect(R(-self.W / 2 + 4, -self.H / 2 + 5, self.W - 8, self.H - 10), 4, 4,
                        P(C.mix(C.LINE_PROP_DARK, C.SCREEN_GLOW, 0.75 * self.lit)))
        c.restore()


class Jacket:
    """His jacket, hanging from its collar (on the hook, over his shoulder, on the chair back). Grip 'collar'."""

    def __init__(self, collar, sway=0.0):
        self.c, self.sway = collar, sway

    def grip(self, name="collar"):
        return self.c

    def draw(self, c):
        x, y = self.c
        dx = 10 * self.sway
        body = skia.Path()
        body.moveTo(x - 20, y)
        body.lineTo(x + 20, y)
        body.lineTo(x + 34 + dx, y + 124)
        body.lineTo(x - 34 + dx, y + 124)
        body.close()
        c.drawPath(body, P(C.LINE_SMUDGE))                                       # mid grey: reads on the dark
        c.drawPath(body, P(C.STICK_CONTOUR, stroke=2.5))
        c.drawLine(x, y + 6, x + dx * 0.5, y + 124, P(C.LINE_INK, 0.7, stroke=2))      # the open front
        for side in (-1, 1):                                                        # sleeves hanging
            c.drawLine(x + side * 22, y + 8, x + side * 30 + dx, y + 112, P(C.LINE_INK, 0.6, stroke=2))


def carry_point(fig, p, t):
    """Where his far hand holds the jacket over his shoulder (it hangs down his back)."""
    k = fig.skeleton(p, t)
    return (k["sh"][0] - k["f"] * 16, k["sh"][1] - 8)


HOOK = (1200, 470)


def held_phone(f, fig, p, t, up=1.0, lit=1.0, from_pt=None):
    """The phone in his hand: up 1 = raised and looked at, 0 = down by the hip (or at from_pt, where he picks it
    up). Returns the phone."""
    k = fig.skeleton(p, t)
    s, fd, sh, hip = k["s"], k["f"], k["sh"], k["hip"]
    raised = (sh[0] + fd * 62 * s, sh[1] + 34 * s)
    low = from_pt or (hip[0] + fd * 32 * s, hip[1] - 30 * s)
    ph = Phone(lerp(low, raised, ease_in_out(up)), angle=fd * (0.25 - 0.15 * up), lit=lit * (0.4 + 0.6 * up))
    ph.draw(f.c)
    return ph


def phone_glow_face(p, up):
    p.screen_glow = 0.6 * up
    p.look = (p.facing * 0.7, 0.8 * up + 0.2)
    return p


# ----------------------------------------------------------------- the phone, face on (inserts)
SCR = (610, 300, 700, 940)          # the phone body in an insert: its lower half runs off the frame


def phone_frame(f, u, push=0.04, tint=0.0):
    c = f.c
    c.drawColor(world.col(C.LINE_BG))
    pool_of_light(c, (960, 640), 900, C.SCREEN_GLOW, 0.13)
    z = 1.0 + push * ease_in_out(u)
    c.translate(960, 640)
    c.scale(z, z)
    c.translate(-960, -640)
    x, y, w, h = SCR
    lined(c, R(x, y, w, h), r=70, fill=C.LINE_PROP_DARK, width=3)
    c.drawRoundRect(R(x + 22, y + 22, w - 44, h - 44), 52, 52, P(C.mix(C.LINE_FILL_COOL, C.SCREEN_GLOW, 0.10 + tint)))
    return x + 22, y + 22, w - 44


def header(c, x, y, w, name, status=None):
    c.drawLine(x + 30, y + 120, x + w - 30, y + 120, P(C.LINE_INK, 0.5, stroke=2))
    c.drawCircle(x + 86, y + 64, 32, P(C.LINE_INK, 0.6))
    world.text(c, name, x + 140, y + 66, 46)
    if status:
        if status == "online":
            c.drawCircle(x + 148, y + 92, 7, P(C.LINE_LIGHT_GREY))
        world.text(c, status, x + 164 if status == "online" else x + 140, y + 104, 30, h=C.LINE_LIGHT_GREY)


def bubble(c, x, y, w, text, mine, a=1.0, size=36):
    tw = skia.Font(world.FONT, size).measureText(text)
    bw, bh = tw + 56, size + 40
    bx = x + w - 30 - bw if mine else x + 30
    fill = C.mix(C.LINE_PROP, C.LINE_LIGHT_GREY, 0.18) if mine else C.LINE_PROP_DARK
    c.drawRoundRect(R(bx, y, bw, bh), 30, 30, P(fill, a))
    c.drawRoundRect(R(bx, y, bw, bh), 30, 30, P(C.LINE_INK, 0.6 * a, stroke=2))
    world.text(c, text, bx + 28, y + bh / 2 + size * 0.36, size, a=a)
    return y + bh


def stamp(c, x, y, w, text, a=1.0, col=C.LINE_LIGHT_GREY, size=34):
    world.text(c, text, x + w - 34, y + 46, size, h=col, a=a, align="right")


def input_bar(c, x, w, draft, cursor_on, sent_flash=0.0):
    y = 860
    c.drawRoundRect(R(x + 28, y, w - 150, 84), 42, 42, P(C.LINE_FILL))
    c.drawRoundRect(R(x + 28, y, w - 150, 84), 42, 42, P(C.LINE_INK, 0.6, stroke=2))
    tw = 0
    if draft:
        room = w - 150 - 70                                  # a long draft shrinks to fit the box: every word reads
        size = min(38.0, 38.0 * room / max(1.0, skia.Font(world.FONT, 38).measureText(draft)))
        world.text(c, draft, x + 60, y + 56, size)
        tw = skia.Font(world.FONT, size).measureText(draft)
    if cursor_on:
        c.drawRect(R(x + 62 + tw, y + 22, 4, 44), P(C.LINE_TEXT))
    bx = x + w - 72
    c.drawCircle(bx, y + 42, 38, P(C.mix(C.LINE_PROP, C.LINE_LIGHT_GREY, 0.3 + 0.5 * sent_flash)))
    pth = skia.Path()
    pth.moveTo(bx - 14, y + 26)
    pth.lineTo(bx + 18, y + 42)
    pth.lineTo(bx - 14, y + 58)
    pth.close()
    c.drawPath(pth, P(C.LINE_TEXT))


KEY_Y = (1013, 1093, 1173)                  # keyboard rows (the second and third run off the bottom of frame)


def keyboard(c, x, w):
    """A plain keyboard under the input bar while he types (keys only, no letters: the draft is what we read)."""
    c.drawRect(R(x, 962, w, 300), P(C.mix(C.LINE_FILL_COOL, C.LINE_BG, 0.3)))
    for row, (n, inset) in enumerate(((10, 0), (9, 32), (7, 96))):
        kw = (w - 24 - 2 * inset) / n
        for k in range(n):
            lined(c, R(x + 12 + inset + k * kw + 4, KEY_Y[row] - 33, kw - 8, 66), r=10,
                  fill=C.mix(C.LINE_PROP, C.LINE_FILL_COOL, 0.4), width=1.5)


def key_of(n):
    """Where the thumb lands for the n-th letter: keys on the right half (where his right thumb reaches)."""
    return (1076 + ((n * 53) % 5) * 50, KEY_Y[0] if (n * 29) % 3 else KEY_Y[1] - 20)


BACKSPACE = (1252, KEY_Y[1] - 12)          # delete: the right end of the second row (in frame)


def typing_target(t, a, cps, n):
    """The thumb while typing: down on the n-th key for part of each stroke, lifted between strokes."""
    ph = ((t - a) * cps) % 1.0
    kx, ky = key_of(n)
    if ph < 0.5:
        return (kx, ky), True
    lift = math.sin(math.pi * (ph - 0.5) / 0.5)
    return (kx + 14 * lift, ky - 26 * lift), False


def banner(c, x, w, who, text, slide):
    if slide <= 0:
        return
    y = 330 - 200 * (1 - slide)
    c.drawRoundRect(R(x + 20, y, w - 40, 120), 30, 30, P(C.mix(C.LINE_PROP, C.LINE_LIGHT_GREY, 0.25)))
    c.drawRoundRect(R(x + 20, y, w - 40, 120), 30, 30, P(C.LINE_INK, stroke=2))
    world.text(c, who, x + 60, y + 50, 34)
    world.text(c, text, x + 60, y + 98, 30, h=C.LINE_LIGHT_GREY)


def thread(f, u, name, msgs, status=None, stamp_txt=None, stamp_a=1.0, draft="", cursor=False, sent=0.0,
           ban=None, push=0.04, keys=False):
    """msgs: [(text, mine, alpha)]. The last mine bubble carries the stamp under it."""
    c = f.c
    c.save()
    x, y, w = phone_frame(f, u, push)
    header(c, x, y, w, name, status)
    vis = [m for m in msgs if m[2] > 0]                 # the thread scrolls up when a new bubble needs the room
    room = 850 - (y + 160) - (30 if stamp_txt and stamp_a > 0 else 0)
    full, prev = max(0, 90 * len(vis) - room), max(0, 90 * (len(vis) - 1) - room)
    shift = prev + (full - prev) * min(1.0, vis[-1][2]) if vis else 0
    c.save()
    c.clipRect(R(x, y + 128, w, 852 - (y + 128)))
    c.translate(0, -shift)
    yy = y + 160
    for text, mine, a in vis:
        yy = bubble(c, x, yy + 18 * (1 - a), w, text, mine, a) + 14
    if stamp_txt and stamp_a > 0:
        stamp(c, x, yy - 20, w, stamp_txt, stamp_a)
    c.restore()
    input_bar(c, x, w, draft, cursor, sent)
    if keys:
        keyboard(c, x, w)
    if ban:
        banner(c, x, w, *ban)
    c.restore()


SEND_BTN = (SCR[0] + 22 + SCR[2] - 44 - 72, 902)      # the send button's centre, in the insert's world
THUMB_REST = (1252, 1072)                            # his thumb resting on the glass, low right


def thumb(f, u, target, touching=True, push=0.04, jacket=None, s=10.5, sy=None):
    """His thumb in a phone insert: the real rig, drawn huge (scale 10) with the shoulder, head and body off the
    right edge of frame, so only the forearm and the round hand come in and press the glass. The camera repeats
    phone_frame's push-in so the hand and the screen move together. Touches go through f.character (qa CONTACT)."""
    z = 1.0 + push * ease_in_out(u)
    f.cam = Cam(cx=960, cy=640 - 100 / z, zoom=z)       # = phone_frame's scale about (960, 640)
    t = f.time()
    if jacket is not None:
        HERO.jacket = jacket
    p = Pose(hip=(0, 0), facing=-1, lean=0.0, expr=NEUTRAL, look=(-1, 0.0), scale=s)
    k = HERO.skeleton(p, t)
    sh, head = k["sh"], k["head"]
    edge = 960 + 980 / z                                 # the right edge of frame, in this world
    sx = max(2600.0, edge + 40 + C.HEAD_R * s + (sh[0] - head[0]))      # the head stays wholly off the right edge
    if sy == "level":                                   # the arm lies straight and level, in from the right edge
        sx = max(sx, target[0] + 0.97 * (HERO.UPPER_ARM + HERO.FORE_ARM) * s + 6 * s)
        sy = target[1] - 16 * s
    elif sy is None:                                    # a bigger reach: the shoulder rides with the hand's height
        sy = 1000 if s <= 10.5 else 500 + 0.5 * target[1]
    want = (sx + 6 * math.sin(t * 1.3), sy + 4 * math.sin(t * 0.9))     # the shoulder: off frame, right
    p.hip = (want[0] - sh[0], want[1] - sh[1])
    p.hand_far = (want[0] + 300, want[1] + 900)
    with f.layer(1.0):
        if touching:
            f.character(HERO, p, touch={"hand_near": target})
        else:
            p.hand_near = target
            f.character(HERO, p)


def blink(t):
    return (t * 2.2) % 1.0 < 0.6


def typed(text, t, t0, cps=12.0):
    n = int(max(0.0, t - t0) * cps)
    return text[:min(len(text), n)]


# ----------------------------------------------------------------- the reflection in black glass
def black_glass(f, u, people, frame=SCR, push=0.03, outside=None):
    """A locked phone (or a dark window): his face and whoever stands behind him, faint in the glass.
    people: [(fig, pose, alpha)] drawn at reflection scale inside the glass."""
    c = f.c
    c.drawColor(world.col(C.LINE_BG))
    z = 1.0 + push * ease_in_out(u)
    c.save()
    c.translate(960, 640)
    c.scale(z, z)
    c.translate(-960, -640)
    x, y, w, h = frame
    lined(c, R(x, y, w, h), r=70 if frame == SCR else 12, fill=C.LINE_PROP_DARK, width=3)
    glass = R(x + 22, y + 22, w - 44, h - 44)
    c.drawRoundRect(glass, 52, 52, P(C.mix(C.LINE_BG, C.LINE_FILL_COOL, 0.6)))
    if outside:
        outside(c, glass)
    c.save()
    c.clipRRect(skia.RRect.MakeRectXY(glass, 52, 52))
    for fig, pose, a in people:
        c.saveLayerAlpha(None, int(255 * clamp(a)))
        out = f.character(fig, pose)
        if fig is GHOST:
            head = out["head"]
            sx, sy = f.to_screen(head[0], head[1])
            f.villain_anchor = (head[0], head[1] - 330)
            f.log.setdefault("protect", []).append({"what": "villain", "box": [sx - 90, sy - 90, 180, 180]})
        c.restore()
    c.restore()
    c.drawRoundRect(glass, 52, 52, P(C.LINE_LIGHT_GREY, 0.10, stroke=3))
    c.restore()


def ghost(f, form, hip, t, facing=1, lean=0.3, hand_to=None, scale=1.0):
    """The double standing at his shoulder. form 0..1 fades him in; hand_to = his hand on the hero's shoulder."""
    if form <= 0:
        return None
    c = f.c
    p = Pose(hip=(hip[0] + 3 * math.sin(t * 0.8), hip[1] + 2 * math.sin(t * 1.1)), facing=facing,
             lean=lean + 0.03 * math.sin(t * 0.7), expr="neutral", look=(facing, 0.3), scale=scale)
    p.foot_near = (p.hip[0] + facing * 12 * scale, FLOOR - 6)
    p.foot_far = (p.hip[0] - facing * 15 * scale, FLOOR - 4)
    c.saveLayerAlpha(None, int(255 * clamp(form)))
    if hand_to and form >= 0.999:
        out = f.character(GHOST, p, touch={"hand_near": hand_to})
    else:
        if hand_to:
            p.hand_near = within_reach(GHOST, p, t, hand_to)
        out = f.character(GHOST, p)
    rig.slippers(c, {"limbs": {"foot_far": p.foot_far, "foot_near": p.foot_near}}, s=scale)
    c.restore()
    head = out["head"]
    f.villain_anchor = (head[0] + 120, head[1] - 150)
    f.log.setdefault("protect", []).append(
        {"what": "villain", "box": f.box_to_screen((head[0] - 70 * scale, head[1] - 70 * scale, 140 * scale, 140 * scale))})
    return out


def shoulder_of(fig, p, t):
    k = fig.skeleton(p, t)
    return (k["sh"][0] - k["f"] * 6, k["sh"][1] + 8)


# ----------------------------------------------------------------- sets
def bedroom(f, day=0.6):
    c = f.c
    c.drawColor(world.col(C.LINE_BG))
    wx, wy, ww, wh = 860, 250, 220, 270
    pool_of_light(c, (wx + 110, wy + 180), 900, C.LINE_SKY_DAY, 0.16 * day)
    floor(c)
    sky = skia.GradientShader.MakeLinear([skia.Point(wx, wy), skia.Point(wx, wy + wh)],
                                         [world.col(C.mix(C.LINE_SKY_DAWN, C.LINE_SKY_DAY, day)),
                                          world.col(C.LINE_SKY_DAWN)])
    c.drawRoundRect(R(wx, wy, ww, wh), 6, 6, skia.Paint(AntiAlias=True, Shader=sky))
    c.drawRoundRect(R(wx, wy, ww, wh), 6, 6, P(C.LINE_INK, stroke=3))
    c.drawLine(wx + ww / 2, wy, wx + ww / 2, wy + wh, P(C.LINE_INK, stroke=2.5))
    c.drawLine(wx, wy + wh / 2, wx + ww, wy + wh / 2, P(C.LINE_INK, stroke=2.5))
    lined(c, R(wx - 14, wy + wh, ww + 28, 14), r=4)
    lined(c, R(1240, 360, 150, 500), r=6)                       # the door
    c.drawCircle(1262, 620, 7, P(C.LINE_INK))
    c.drawLine(HOOK[0], HOOK[1] - 4, HOOK[0], HOOK[1] - 26, P(C.LINE_INK, stroke=3))   # the hook
    lined(c, R(262, 560, 30, 300), r=12)
    lined(c, R(272, 742, 640, 58), r=10)
    for x in (290, 890):
        c.drawLine(x, 800, x, FLOOR, P(C.LINE_INK, stroke=5))
    lined(c, R(292, 698, 128, 46), r=20, fill=C.LINE_FILL_COOL)
    pth = skia.Path()
    pth.moveTo(430, 800)
    pth.lineTo(428, 744)
    pth.cubicTo(560, 730, 760, 736, 905, 748)
    pth.lineTo(912, 800)
    pth.close()
    c.drawPath(pth, P(C.LINE_FILL_COOL))
    c.drawPath(pth, P(C.LINE_INK, stroke=3))
    f.solid("mattress", (272, 760, 640, 40))


def bus(f, dusk=0.0, speed=1.0):
    c, T = f.c, f.T
    c.drawColor(world.col(C.LINE_BG))
    sky = C.mix(C.LINE_SKY_DAY, C.LINE_SKY_DUSK, dusk)
    pool_of_light(c, (960, 300), 1100, C.LAMP_LIGHT, 0.10)       # the strip lights
    for x0 in range(-400, 2600, 420):                           # windows, the street sliding past
        r = R(x0 + 20, 330, 380, 260)
        c.save()
        c.clipRect(r)
        c.drawRect(r, P(sky))
        for k in range(9):
            bx = ((k * 260 - T * 420 * speed) % 2600) - 400
            h = 120 + 60 * ((k * 37) % 3)
            c.drawRect(R(bx, 590 - h, 150, h), P(C.mix(sky, C.LINE_BG, 0.55)))
            c.drawRect(R(bx, 590 - h, 150, h), P(C.LINE_INK, 0.35, stroke=2))
        c.restore()
        c.drawRect(r, P(C.LINE_INK, stroke=3))
    c.drawLine(-400, 300, 2600, 300, P(C.LINE_LIGHT_GREY, 0.6, stroke=4))
    c.drawRect(R(-400, 600, 3000, 260), P(C.LINE_FILL))
    floor(c, C.LINE_FILL, C.LINE_PROP)
    for sx in (640, 1060, 1480, 220):                           # seats facing right
        lined(c, R(sx, 690, 150, 26), r=8, fill=C.LINE_FILL_COOL)
        lined(c, R(sx - 10, 540, 26, 176), r=10, fill=C.LINE_FILL_COOL)
        c.drawLine(sx + 70, 716, sx + 70, FLOOR, P(C.LINE_INK, stroke=4))
    c.drawLine(1330, 300, 1330, FLOOR, P(C.LINE_LIGHT_GREY, 0.7, stroke=6))   # a pole


SEAT_HIP = (700, 688)


RIDER_WINDOW = TeeHero("rider-window", tee=C.LINE_HAND_INK)     # passengers: muted tees, never cyan, crimson, gold
RIDER_DOZE = TeeHero("rider-doze", tee=C.LINE_BOX)
RIDER_POLE = TeeHero("rider-pole", tee=C.LINE_CLOTH)
POLE_X = 1330


def riders(f, t, jolt=0.0, dim=0.6):
    """The other passengers, real people but quieter than him: one looks out of the window, one dozes, one stands
    holding the pole. All of them rock with the bus; none is on a phone."""
    with dim_layer(f.c, dim):
        p = sit_pose((1130, 688), t + 3.1, X(brow=0.05, lid=0.25), lean=0.06 + 0.26 * jolt, look=(1, -0.35))
        f.character(RIDER_WINDOW, p)
        p = sit_pose((300, 688), t + 7.7, X(lid=0.85, mouth=-0.05, slump=0.3), lean=0.14 + 0.30 * jolt, look=(1, 0.9))
        p.head_tilt = 0.12 + 0.05 * math.sin(t * 0.6)
        f.character(RIDER_DOZE, p)
        p = stand_pose(1408, t + 1.9, X(lid=0.3), lean=0.03 - 0.22 * jolt, facing=-1, look=(-1, 0.2))
        k = RIDER_POLE.skeleton(p, t)
        grip = (POLE_X + 3, k["sh"][1] + 34)                 # his hand round the pole at chest height
        f.character(RIDER_POLE, p, touch={"hand_near": grip})


CAFE_WIN = (900, 360, 400, 400)    # the door on the left, the window right of it (as the inside, s17): he reaches
DOOR = (720, 400, 150, 460)         # the door before he is ever in front of Sam, who works at the window's far end
HANDLE = (744, 650)
COUNTER_OUT = (940, 640, 350, 120)
SAM_FRONT_X = 1180


def door_front_handle(open_):
    """The street door's handle as the door swings in on its right hinge (the panel narrows toward the hinge)."""
    return (HANDLE[0] + 104 * open_, HANDLE[1])


def cafe_front(f, t, night=0.0, door_open=0.0):
    """The cafe from the street. night 1 = the same front at 22:00 (Act IV): dark street, the window gold."""
    c = f.c
    lamp = C.SUNRISE if night > 0.5 else C.LAMP_LIGHT
    c.drawColor(world.col(C.LINE_BG))
    if night:
        c.drawRect(R(-1400, -800, 4800, 1660), P(C.LINE_SKY_NIGHT, night))
    pool_of_light(c, (1000, 560), 760, lamp, 0.20)
    floor(c, C.LINE_FILL, C.LINE_PROP)
    lined(c, R(690, 260, 660, 600), r=6)                        # the facade
    x, y, w, h = CAFE_WIN
    c.drawRect(R(x, y, w, h), P(C.mix(C.LINE_FILL, lamp, 0.10 + 0.25 * night)))
    c.save()
    c.clipRect(R(x, y, w, h))
    world.bulb(c, x + 240, y + 40, 260, 0.7, lamp)
    cx, cy, cw, ch = COUNTER_OUT
    for k in range(3):
        lined(c, R(cx + 40 + k * 70, cy - 46, 40, 46), r=6, fill=C.LINE_PROP)
    p = stand_pose(SAM_FRONT_X, t, NEUTRAL, lean=0.14, facing=1, look=(1, 0.6))     # back turned to the street door
    wipe = (SAM_FRONT_X + 85 + 22 * math.sin(t * 2.4), cy - rig.HAND - 1)
    f.character(SAM, p, touch={"hand_near": wipe, "hand_far": (SAM_FRONT_X + 50, cy - rig.HAND - 1)})
    lined(c, R(cx, cy, cw, ch), r=4)                          # the counter, in front of Sam
    # no f.solid here: the counter stands behind the glass, out of reach of anyone on the street
    c.restore()
    c.drawRect(R(x, y, w, h), P(C.LINE_INK, stroke=4))
    c.drawLine(x, y + h / 2, x + w, y + h / 2, P(C.LINE_INK, 0.3, stroke=2))
    world.text(c, "CAFE", x + 30, y + h - 24, 40, h=C.LINE_INK, a=0.8)                # lettering on the glass
    dx, dy, dw, dh = DOOR
    if door_open > 0:                                           # the doorway behind the door: the warm room
        c.drawRect(R(dx, dy, dw, dh), P(C.mix(C.LINE_FILL, lamp, 0.35)))
    left = dx + 104 * door_open
    lined(c, R(left, dy, dx + dw - left, dh), r=4, fill=C.mix(C.LINE_FILL, lamp, 0.06))
    if dx + dw - left > 70:
        c.drawRect(R(left + 20 * (1 - door_open), dy + 30, max(10, dx + dw - left - 40), 180), P(C.LINE_INK, 0.6, stroke=2))
    hx, hy = door_front_handle(door_open)
    c.drawRoundRect(R(hx - 6, hy - 30, 12, 60), 6, 6, P(C.LINE_LIGHT_GREY))


OFFICE_HIP = (840, 700)
DESK = (880, 630, 560, 24)
DRAWER = (950, 660, 180, 200)
DRAWER_HANDLE = (944, 690)
MONITOR = (1200, 430)
MUG = (905, 600)
KEYS = (1010, 100)
DRAWER_OUT = 70


def office(f, drawer_open=0.0, phone_in_drawer=False, dusk=0.0, swivel=False):
    c = f.c
    c.drawColor(world.col(C.LINE_BG))
    sky = C.mix(C.LINE_OFFICE_SKY, C.LINE_SKY_DAY, 0.4 * (1 - dusk))
    c.drawRect(R(260, 200, 520, 320), P(sky))
    for k in range(1, 4):
        c.drawLine(260 + k * 130, 200, 260 + k * 130, 520, P(C.LINE_INK, stroke=2.5))
    c.drawRect(R(260, 200, 520, 320), P(C.LINE_INK, stroke=3))
    world.bulb(c, 1000, 340, 520, 0.8, C.LAMP_LIGHT)
    floor(c, C.LINE_FILL, C.LINE_PROP)
    x, y, w, h = DESK
    lined(c, R(x, y, w, h), r=4)
    c.drawLine(x + 30, y + h, x + 30, FLOOR, P(C.LINE_INK, stroke=5))
    dx, dy, dw, dh = DRAWER
    lined(c, R(dx, dy, dw, dh), r=4)
    out = DRAWER_OUT * drawer_open
    lined(c, R(dx - out, dy + 10, dw, 70), r=4, fill=C.LINE_PROP)
    c.drawRoundRect(R(DRAWER_HANDLE[0] - out - 5, DRAWER_HANDLE[1] - 22, 10, 44), 5, 5, P(C.LINE_LIGHT_GREY))
    if phone_in_drawer and drawer_open > 0.3:
        lined(c, R(dx - out + 50, dy + 16, 70, 10), r=4, fill=C.LINE_PROP_DARK, width=2)
    mx, my = MONITOR
    c.drawCircle(mx - 60, my + 40, 240, P(C.SCREEN_GLOW, 0.10, blur=60))
    lined(c, R(mx, my, 16, 180), r=4, fill=C.LINE_PROP_DARK)
    c.drawRect(R(mx - 3, my + 8, 4, 164), P(C.SCREEN_GLOW, 0.8))
    c.drawLine(mx + 8, my + 180, mx + 8, y, P(C.LINE_INK, stroke=6))
    lined(c, R(KEYS[0], y - 10, KEYS[1], 10), r=3, fill=C.LINE_PROP)    # keyboard
    lined(c, R(MUG[0] - 18, MUG[1], 36, 30), r=6, fill=C.LINE_PROP)
    lined(c, R(OFFICE_HIP[0] - 70, OFFICE_HIP[1] + 6, 120, 20), r=6, fill=C.LINE_FILL_COOL)   # chair
    bx = OFFICE_HIP[0] + (64 if swivel else -86)                # the chair back (it swivels with him)
    lined(c, R(bx, OFFICE_HIP[1] - 170, 22, 190), r=8, fill=C.LINE_FILL_COOL)
    Jacket((bx + 11, OFFICE_HIP[1] - 168)).draw(c)                          # his jacket on the chair back
    c.drawLine(OFFICE_HIP[0] - 10, OFFICE_HIP[1] + 26, OFFICE_HIP[0] - 10, FLOOR, P(C.LINE_INK, stroke=5))
    f.solid("desk", (x, y, w, h))
    f.solid("drawer unit", (dx, dy, dw, dh) if drawer_open < 0.1 else (dx, dy + 90, dw, dh - 90))


KITCHEN_HIP = (790, 700)
TABLE = (840, 640, 560, 22)
PLATE = (1040, 626)
PHONE_ON_TABLE = (915, 636)


def kitchen(f, hood=1.0):
    c = f.c
    c.drawColor(world.col(C.LINE_BG))
    world.bulb(c, 1560, 330, 560, 0.85 * hood, C.LAMP_LIGHT)            # the cooker hood light
    floor(c)
    lined(c, R(1440, 300, 240, 60), r=6)                        # the hood
    lined(c, R(1440, 520, 380, 340), r=4)                       # the cooker and the counter
    for k in range(2):
        c.drawCircle(1500 + k * 120, 520, 30, P(C.LINE_INK, stroke=2.5))
    lined(c, R(260, 260, 220, 600), r=8)                        # the fridge
    c.drawLine(280, 460, 460, 460, P(C.LINE_INK, stroke=2.5))
    c.drawRect(R(560, 230, 300, 240), P(C.LINE_SKY_NIGHT))
    c.drawRect(R(560, 230, 300, 240), P(C.LINE_INK, stroke=3))
    x, y, w, h = TABLE
    lined(c, R(x, y, w, h), r=4)
    for lx in (x + 30, x + w - 30):
        c.drawLine(lx, y + h, lx, FLOOR, P(C.LINE_INK, stroke=5))
    c.drawOval(R(PLATE[0] - 70, PLATE[1] - 10, 140, 18), P(C.LINE_PROP))
    c.drawOval(R(PLATE[0] - 70, PLATE[1] - 10, 140, 18), P(C.LINE_INK, stroke=2))
    c.drawOval(R(PLATE[0] - 36, PLATE[1] - 22, 72, 18), P(C.LINE_NOODLE_COLD))
    lined(c, R(KITCHEN_HIP[0] - 70, KITCHEN_HIP[1] + 6, 120, 20), r=6, fill=C.LINE_FILL_COOL)
    lined(c, R(KITCHEN_HIP[0] - 86, KITCHEN_HIP[1] - 170, 22, 190), r=8, fill=C.LINE_FILL_COOL)
    c.drawLine(KITCHEN_HIP[0] - 10, KITCHEN_HIP[1] + 26, KITCHEN_HIP[0] - 10, FLOOR, P(C.LINE_INK, stroke=5))
    f.solid("table", (x, y, w, h))


def night_street(f, t, gold=1.0):
    c = f.c
    c.drawColor(world.col(C.LINE_BG))
    c.drawRect(R(-1400, -800, 4800, 1660), P(C.LINE_SKY_NIGHT))
    for bx, bh in ((-300, 380), (200, 300), (560, 420)):         # dark houses
        lined(c, R(bx, FLOOR - bh, 320, bh), r=4, fill=C.LINE_FILL)
        for k in range(2):
            c.drawRect(R(bx + 60 + k * 140, FLOOR - bh + 70, 60, 80), P(C.LINE_INK, 0.5, stroke=2))
    for lx in (120, 900):                                       # unlit lamp posts (one light per scene: the cafe)
        c.drawLine(lx, FLOOR, lx, 420, P(C.LINE_INK, stroke=5))
        c.drawLine(lx, 420, lx + 50, 420, P(C.LINE_INK, stroke=5))
    pool_of_light(c, (1700, 640), 900, C.SUNRISE, 0.20 * gold)
    lined(c, R(1500, 360, 560, 500), r=6)
    c.drawRect(R(1540, 420, 300, 260), P(C.mix(C.LINE_FILL, C.SUNRISE, 0.55 * gold)))
    c.drawRect(R(1540, 420, 300, 260), P(C.LINE_INK, stroke=4))
    world.text(c, "CAFE", 1780, 400, 40, h=C.LINE_INK, align="center")
    floor(c, C.LINE_FILL, C.LINE_PROP)


CAFE_COUNTER = (1000, 620, 520, 240)
CAFE_DOOR = (300, 400, 150, 460)
SAM_X = 1250


def cafe_room(f, door_open=0.0, gold=1.0):
    """The cafe at closing, from inside: the door on the left, chairs up on a table, the counter on the right
    (drawn by cafe_counter, after Sam, who stands behind it)."""
    c = f.c
    c.drawColor(world.col(C.LINE_BG))
    for lx in (820, 1340):
        world.bulb(c, lx, 300, 640, gold, C.SUNRISE)
        c.drawLine(lx, 100, lx, 290, P(C.LINE_INK, stroke=2))
    floor(c)
    c.drawRect(R(40, 300, 220, 300), P(C.LINE_SKY_NIGHT))                 # the front window, the night
    c.drawRect(R(40, 300, 220, 300), P(C.LINE_INK, stroke=3))
    dx, dy, dw, dh = CAFE_DOOR
    c.drawRect(R(dx, dy, dw, dh), P(C.LINE_SKY_NIGHT))                    # the doorway
    left = dx + dw * 0.75 * door_open                                    # the door swings in on its right hinge
    lined(c, R(left, dy, dx + dw - left, dh), r=4, fill=C.mix(C.LINE_FILL, C.LINE_SKY_NIGHT, 0.4))
    if door_open < 0.6:
        c.drawRoundRect(R(left + 18, 620, 10, 60), 5, 5, P(C.LINE_LIGHT_GREY))
    lined(c, R(560, 700, 220, 18), r=4)                                    # a table, chairs up on it
    for lx in (580, 760):
        c.drawLine(lx, 718, lx, FLOOR, P(C.LINE_INK, stroke=4))
    for k in range(2):
        cy = 700 - 4 - k * 64
        lined(c, R(590 + k * 60, cy - 14, 110, 14), r=4, fill=C.LINE_PROP)
        c.drawLine(600 + k * 60, cy - 14, 600 + k * 60, cy - 84, P(C.LINE_INK, stroke=3))
        c.drawLine(690 + k * 60, cy, 690 + k * 60, cy + 56, P(C.LINE_INK, stroke=3))
    for k in range(3):
        lined(c, R(1560, 380 + k * 70, 240, 10), r=3)
        for j in range(3):
            lined(c, R(1580 + j * 70, 350 + k * 70, 34, 30), r=6, fill=C.LINE_PROP)


def door_handle(open_):
    dx, dy, dw, dh = CAFE_DOOR
    return (dx + dw * 0.75 * open_ + 23 - 5 - rig.HAND, 650)


def cafe_counter(f):
    c = f.c
    x, y, w, h = CAFE_COUNTER
    lined(c, R(x, y, w, h), r=4)
    lined(c, R(x + 400, y - 80, 110, 80), r=8, fill=C.LINE_PROP)          # the coffee machine
    f.solid("counter", (x, y, w, h))


def counter_top(x):
    return (x, CAFE_COUNTER[1] - rig.HAND - 1)


def s1(f):
    """8:01. He sends 'coffee later?'; Delivered; Seen 8:02; a small smile; he lowers the phone, snaps it back up;
    nothing; the screen locks; the double in the black glass."""
    i, ts, u = shot(f)
    t = f.time()
    if i == 0:
        sent = ev(f, "insert") + 0.2
        thread(f, u, "Sam", [("coffee later?", True, win(t, sent, sent + 0.2))],
               stamp_txt="Seen 8:02" if t >= ev(f, "Seen 8:02") else ("Delivered" if t >= ev(f, "Delivered") else None),
               draft="" if t >= sent else "coffee later?", cursor=t < sent, sent=1.0 - win(t, sent, sent + 0.4))
        lift = win(t, sent + 0.25, sent + 0.7)              # on the button, pressed, then off the glass to rest
        thumb(f, u, lerp(SEND_BTN, THUMB_REST, lift) if lift < 1 else THUMB_REST, touching=lift <= 0 or lift >= 1)
    elif i == 1:
        cam(f, 560, 540, 2.3, u, push_of(f, i))
        with f.layer(1.0):
            bedroom(f)
            again = ev(f, "he looks again")
            # acting: the smile; the phone sinks to his chest (he lets it go) ... and snaps back up: a check
            up = 1.0 - 0.75 * win(t, again - 1.3, again - 0.8) + 0.75 * win(t, again - 0.12, again + 0.08)
            expr = blend(blend(HOPE, LIGHT, win(t, again - 1.3, again - 0.8)), PUZZLED, win(t, again, again + 0.4))
            p = phone_glow_face(bed_pose(t, 1.0, expr), up)
            p.head_tilt += 0.06 * win(t, again + 0.3, again + 0.9)          # the small tilt: why nothing?
            ph = held_phone(f, HERO, p, t, up)
            f.character(HERO, p, touch={"hand_near": ph.grip()})
    else:
        lock = ev(f, "the screen locks")
        form = win(t, lock - 0.1, lock + 0.2)
        hp = Pose(hip=(880, 1420), facing=1, lean=0.0, expr=blend(PUZZLED, FLAT, form), look=(0.2, 0.0), scale=3.2)
        gp = Pose(hip=(1170, 1290), facing=-1, lean=0.12, expr="neutral", look=(-1, 0.1), scale=2.6)
        black_glass(f, u, [(HERO, hp, 0.55), (GHOST, gp, 0.9 * form)])
    hud(f)


def s2(f):
    """He gets ready between checks: walks to the hook checking, swings his jacket on, checks again;
    the group chat buzzes; he reads it, pockets the phone (later); at the door he checks again."""
    i, ts, u = shot(f)
    t = f.time()
    if i == 1:
        thread(f, u, "friday crew", [("who's in friday?", False, 1.0)], status="jo, ana, you + 3",
               stamp_txt="Read", stamp_a=win(t, ev(f, "he reads Jo") - 0.8, ev(f, "he reads Jo") - 0.4))
        thumb(f, u, THUMB_REST, jacket=1.0)                 # he reads, thumb resting on the glass
        hud(f)
        return
    one, two, read, three = ev(f, "check one"), ev(f, "check two"), ev(f, "he reads Jo"), ev(f, "check three")
    grab, lift = two - 1.2, two - 0.9                       # the far hand takes the jacket off the hook, swings it
    on0, on1 = two - 0.5, two - 0.1                         # round his back, and he shrugs into it before check two
    x = 560 + 550 * win(t, 0.0, grab - 0.2) + 70 * win(t, three + 0.3, three + 1.6)
    walking = 1.0 if (t < grab - 0.2 or three + 0.3 < t < three + 1.6) else 0.0
    cam(f, 760 if i == 0 else x - 40, 580 if i == 0 else 500, 1.25 if i == 0 else 1.9, u, push_of(f, i) or 0.02)
    with f.layer(1.0):
        bedroom(f)
        up = max(win(t, c0, c0 + 0.3) * (1 - win(t, c0 + 1.0, c0 + 1.3)) for c0 in (one, two, read, three))
        pocketed = win(t, read + 1.0, read + 1.4) * (1 - win(t, three, three + 0.2))
        shrug = math.sin(math.pi * win(t, on0, on1))         # a dip of the shoulders as the jacket goes on
        p = stand_pose(x, t, blend(LIGHT, NEUTRAL, up), lean=0.04 + 0.10 * shrug, walk=walking)
        p.hip = (p.hip[0], p.hip[1] + 6 * shrug)
        HERO.jacket = win(t, on0, on1)
        phone_glow_face(p, up)
        touch = {}
        if t < grab:                                        # the jacket on its hook
            jk = Jacket(HOOK)
        elif t < lift:                                      # his hand on the collar
            jk = Jacket(HOOK)
            touch["hand_far"] = jk.grip()
        else:                                               # swung round onto his back, then on
            jk = Jacket(lerp(HOOK, carry_point(HERO, p, t), win(t, lift, on0)), sway=math.sin(t * 5) * 0.4)
            if t < on0 + 0.25:
                touch["hand_far"] = jk.grip()
        if HERO.jacket < 1.0:
            with alpha_layer(f.c, 1.0 - HERO.jacket):
                jk.draw(f.c)
        if pocketed > 0.5:
            touch["hand_near"] = pocket(HERO, p, t)
        else:
            ph = held_phone(f, HERO, p, t, up, from_pt=pocket(HERO, p, t) if t > read + 1.4 else None)
            touch["hand_near"] = ph.grip()
        f.character(HERO, p, touch=touch)
    hud(f)


def s3(f):
    """The bus. Checks; Sam 'online', not typing; faster checks; the brakes throw him forward; he looks up late."""
    i, ts, u = shot(f)
    t = f.time()
    if i == 1:
        thread(f, u, "Sam", [("coffee later?", True, 1.0)], status="online", stamp_txt="Seen 8:02", push=push_of(f, i))
        thumb(f, u, THUMB_REST, push=push_of(f, i))
        hud(f)
        return
    zoom = {0: 1.3, 2: 3.0, 3: 2.0}[i]
    cy = {0: 560, 2: 420, 3: 500}[i]
    brake = ev(f, "the bus brakes")
    jolt = math.exp(-4 * (t - brake)) * math.sin(min(math.pi, (t - brake) * 9)) if t > brake else 0.0
    cam(f, 760 if i else 900, cy, zoom, u, push_of(f, i) or 0.02, shake=6 * math.exp(-5 * max(0, t - brake)) if t > brake else 0)
    with f.layer(1.0):
        bus(f, 0.0, speed=1.0 - 0.8 * win(t, brake, brake + 0.6))
        riders(f, t, jolt)
        fast = win(t, ev(f, "checks six"), ev(f, "checks six") + 0.3)
        late = win(t, brake + 0.35, brake + 0.7)            # he looks up, late: where is he?
        p = sit_pose(SEAT_HIP, t, blend(blend(PUZZLED, X(brow=0.5, raise_=0.4, lid=0.0), fast), CAUGHT, late),
                     lean=0.10 + 0.28 * jolt, look=(1, 0.8 * (1 - late) - 0.3 * late))
        p.screen_glow = 0.6 * (1 - late)
        six = ev(f, "checks six")
        tap = nods(t, [ev(f, "check four"), ev(f, "check five")] + [six + 0.45 * k for k in range(4)])   # six to nine
        ph = held_phone(f, HERO, p, t, 1.0 - 0.6 * late - tap * (1 - late))
        f.character(HERO, p, touch={"hand_near": ph.grip()})
    hud(f)


def s4(f):
    """He walks past the cafe in his jacket; Sam inside; his hand lifts toward the handle; stops 2 cm
    short; the same hand goes to his pocket and comes back with the phone; he walks on, reading."""
    i, ts, u = shot(f)
    t = f.time()
    slow, lift, stop, out = ev(f, "he slows"), ev(f, "his hand lifts"), ev(f, "the hand stops"), ev(f, "phone out")
    if t < slow:
        x = 620 - 200 * (slow - t)                          # in from the left: the door comes before the window
    elif t < stop:
        x = 620 + 30 * win(t, slow, lift)
    else:
        x = 650 + 100 * (t - stop)                          # he walks on slowly, reading: still clear of Sam at the cut
    walking = 1.0 if (t < slow or t > stop) else 0.0
    camx = {0: 700 + 0.15 * (x - 650), 1: HANDLE[0] - 54, 2: x + 60}[i]
    zoom = {0: 1.35, 1: 2.6, 2: 1.8}[i]
    cam(f, camx, {0: 560, 1: 600, 2: 560}[i], zoom, u, push_of(f, i))
    with f.layer(1.0):
        cafe_front(f, t)
        reach = win(t, lift, lift + 0.8) * (1 - win(t, stop, stop + 0.4))
        tremble = 3 * math.sin(t * 31) * win(t, lift + 0.8, stop) * (1 - win(t, stop, stop + 0.1))
        towards = win(t, slow - 0.4, slow + 0.2) * (1 - win(t, stop + 0.3, stop + 0.8))   # he looks in at Sam
        p = stand_pose(x, t, blend(NERVY, FLAT, win(t, stop, stop + 0.6)), walk=walking,
                       look=(1, -0.1 + 0.4 * reach - 0.25 * towards))
        p.head_tilt = -0.06 * towards
        touch = {}
        pk = pocket(HERO, p, t)
        if t >= out - 0.3:                                  # the phone, up out of the pocket
            rise = win(t, out - 0.3, out + 0.2)
            phone_glow_face(p, rise)
            ph = held_phone(f, HERO, p, t, rise, from_pt=pk)
            touch["hand_near"] = ph.grip()
        elif t >= out - 0.7:                                # the hand goes into the pocket
            touch["hand_near"] = pk
        else:
            short = (HANDLE[0] - 26, HANDLE[1] + 6)            # stops 2 cm short of the handle: never touches
            k = HERO.skeleton(p, t)
            rest = (k["sh"][0] + 22, k["hip"][1] + 6)
            to_pocket = win(t, stop + 0.4, out - 0.7)
            hand = lerp(rest, within_reach(HERO, p, t, short), reach)
            hand = (hand[0], hand[1] + tremble)
            p.hand_near = lerp(hand, pk, to_pocket)
        f.character(HERO, p, touch=touch)
    hud(f)


def desk_hero(f, t, expr, phone_up=0.0, typing=False, drawer_hand=None, phone_lying=None, mug=False, lean=0.12):
    p = sit_pose(OFFICE_HIP, t, expr, lean=lean)
    touch = {}
    if drawer_hand is not None:
        touch["hand_near"] = drawer_hand
    elif phone_up > 0:
        phone_glow_face(p, phone_up)
        ph = held_phone(f, HERO, p, t, phone_up)
        touch["hand_near"] = ph.grip()
    elif phone_lying is not None:
        touch["hand_near"] = phone_lying
    elif typing and not mug:
        touch["hand_near"] = (KEYS[0] + 40 + 10 * math.sin(t * 9), DESK[1] - 10 - rig.HAND)
    if mug:
        touch["hand_near"] = (MUG[0] - 18 - rig.HAND + 2, MUG[1] + 14)
    elif typing:
        touch["hand_far"] = (KEYS[0] + 14 + 8 * math.sin(t * 8 + 1), DESK[1] - 10 - rig.HAND)
    return f.character(HERO, p, touch=touch), p


def handle_at(opened):
    return (DRAWER_HANDLE[0] - DRAWER_OUT * opened - 5 - rig.HAND, DRAWER_HANDLE[1])


DROP = (912, 672)                   # inside the pulled-out drawer, under the desk top
SLOT = (858, 668)                   # just in front of the desk's edge, at drawer height: the way in and out


def drum(t, at, rate=6.0):
    """Fingers drumming on the desk: down (touching) half of each beat, lifted the other half."""
    down = (t * rate) % 1.0 < 0.5
    return (at, True) if down else ((at[0], at[1] - 9), False)


def s5(f):
    """He pulls the drawer, drops the phone in, shuts it with a push; sits back a beat; works, easy."""
    i, ts, u = shot(f)
    t = f.time()
    t_in, t_shut = ev(f, "phone into the drawer"), ev(f, "the drawer shuts")
    opened = win(t, 0.25, 0.7) * (1 - win(t, t_shut - 0.4, t_shut))
    zoom = {0: 1.2, 1: 1.7, 2: 1.8}[i]
    cx, cy = {0: (900, 560), 1: (900, 560), 2: (960, 560)}[i]
    cam(f, cx, cy, zoom, u, push_of(f, i), shake=5 * math.exp(-8 * max(0, t - t_shut)) if t > t_shut else 0)
    with f.layer(1.0):
        office(f, opened, phone_in_drawer=t >= t_in)
        sip = ev(f, "a sip of coffee")
        if i == 2:
            desk_hero(f, t, blend(QUIET, LIGHT, win(t, t_shut, t_shut + 1)), typing=True, mug=sip <= t < sip + 1.6)
            hud(f)
            return
        back = win(t, t_shut + 0.3, t_shut + 0.9)            # done: he sits back, a breath
        p = sit_pose(OFFICE_HIP, t, blend(QUIET, LIGHT, back), lean=0.35 - 0.38 * back, look=(1, 0.8 - 0.6 * back))
        p.hip = (p.hip[0], p.hip[1] - 3 * math.sin(math.pi * win(t, t_shut + 0.5, t_shut + 1.4)))
        touch = {}
        if t < t_in:                                         # the far hand pulls the drawer, the near hand lowers the phone
            touch["hand_far"] = handle_at(opened)
            if i == 0:
                over = (SLOT[0] + 2, DESK[1] - 40)               # left, above the desk, then down past its edge
                ph = held_phone(f, HERO, p, t, 1.0 - win(t, 0.3, 0.7), from_pt=lerp(over, SLOT, win(t, 0.7, 0.95)))
                touch["hand_near"] = ph.grip()
            else:
                ph = Phone(lerp((SLOT[0], DROP[1]), (DROP[0] + 40, DROP[1]), win(t, ts, t_in)), lying=True)   # lit: Seen 8:02
                ph.draw(f.c)
                touch["hand_near"] = ph.grip("top")
        elif t < t_shut + 0.25:                              # dropped; the same hand pushes it shut
            if opened > 0.3:
                Phone((DROP[0] + 40, DROP[1]), lying=True, lit=1.0 - win(t, t_in + 0.2, t_shut)).draw(f.c)
            if t > t_in + 0.35:
                touch["hand_near"] = handle_at(opened)
            else:
                w_ = win(t, t_in, t_in + 0.35)                 # back out under the desk edge, to the handle
                p.hand_near = lerp((DROP[0] + 40, DROP[1] - 4), (SLOT[0] - 10, DROP[1] + 4), w_) if w_ < 1 else handle_at(opened)
        f.character(HERO, p, touch=touch)
    hud(f)


def s6(f):
    """Eleven minutes. Typing stops; fingers drum; his eyes go to the drawer, away, back; the hand drifts, stalls,
    goes; the drawer opens; he takes the phone out; Seen 8:02; he knocks the drawer shut with the other hand."""
    i, ts, u = shot(f)
    t = f.time()
    t_open, t_seen, chk = ev(f, "relapse"), ev(f, "the phone: Seen"), ev(f, "check eleven")
    grab = t_open + 0.6
    opened = win(t, t_open, t_open + 0.6) * (1 - win(t, chk, chk + 0.4))
    zoom = {0: 3.0, 1: 1.8}[i]
    cx, cy = {0: (900, 470), 1: (920, 570)}[i]
    cam(f, cx, cy, zoom, u, push_of(f, i))
    with f.layer(1.0):
        office(f, opened, phone_in_drawer=t < grab + 0.15)
        glance = win(t, 0.4, 0.8) * (1 - win(t, 0.9, 1.2)) + win(t, 1.25, 1.5)   # to the drawer, away, back
        expr = blend(QUIET, X(brow=-0.2, lid=0.35, mouth=-0.1), win(t, 0.5, 1.5))
        p = sit_pose(OFFICE_HIP, t, expr, lean=0.12 + 0.23 * win(t, 1.5, 2.0), look=(1, 0.2 + 0.8 * glance))
        p.head_tilt = 0.05 * glance
        touch = {}
        rest = (KEYS[0] + 30, DESK[1] - rig.HAND)
        if t < 0.3:                                         # still typing
            touch["hand_near"] = (KEYS[0] + 40 + 10 * math.sin(t * 9), DESK[1] - 10 - rig.HAND)
            touch["hand_far"] = (KEYS[0] + 14 + 8 * math.sin(t * 8 + 1), DESK[1] - 10 - rig.HAND)
        else:
            pt, on = drum(t, (KEYS[0] - 10, DESK[1] - rig.HAND))
            if t < t_seen:
                if on:
                    touch["hand_far"] = pt
                else:
                    p.hand_far = within_reach(HERO, p, t, pt, "hand_far")
            if t < 1.6:
                touch["hand_near"] = rest
            elif t < t_open:                                # the drift to the drawer: it stalls halfway, then goes
                drift_u = 0.5 * win(t, 1.6, 2.0) + 0.5 * win(t, 2.25, t_open)
                edge = (DESK[0] - 26, DESK[1] - rig.HAND)      # off the desk at its front edge, then down to the handle
                p.hand_near = within_reach(HERO, p, t, lerp(rest, edge, drift_u * 2) if drift_u < 0.5 else
                                           lerp(edge, handle_at(0), drift_u * 2 - 1))
                if drift_u >= 1.0:
                    touch["hand_near"] = handle_at(0)
            elif t < grab:
                touch["hand_near"] = handle_at(opened)
            elif t < grab + 0.3:                            # in for the phone: it lights; he slides it out
                ph = Phone(lerp((DROP[0] + 40, DROP[1]), (SLOT[0], DROP[1]), win(t, grab + 0.1, grab + 0.3)), lying=True,
                           lit=win(t, grab, grab + 0.15))
                ph.draw(f.c)
                touch["hand_near"] = ph.grip("top")
            else:
                up = win(t, grab + 0.3, t_seen)
                phone_glow_face(p, up)
                ph = held_phone(f, HERO, p, t, up, from_pt=SLOT)
                touch["hand_near"] = ph.grip()
                if chk - 0.3 <= t < chk + 0.5:              # the other hand knocks the drawer shut
                    touch["hand_far"] = handle_at(opened)
        f.character(HERO, p, touch=touch)
    hud(f)


CUP_TAP = (1142, 742)                     # the right-hand cup in Sam's photo: where his thumb double-taps


def photo_view(f, u, t, zoom=0.0):
    c = f.c
    c.save()
    x, y, w = phone_frame(f, u, 0.06)
    header(c, x, y, w, "sam.k", "new post")
    px, py, pw, ph = x + 30, y + 150, w - 60, 520
    c.save()
    c.clipRect(R(px, py, pw, ph))
    e = ease_in_out(zoom)                                 # he zooms in: all three cups and their hands stay
    zf = 1.0 + 0.22 * e
    gc = (996, py + 270)                                  # the middle of the three cups and their hands ...
    c.translate(gc[0] + (px + pw / 2 - gc[0]) * e, gc[1])    # ... slides to the photo's middle as it grows
    c.scale(zf, zf)
    c.translate(-gc[0], -gc[1])
    c.drawRect(R(px, py, pw, ph), P(C.mix(C.LINE_PROP_DARK, C.LAMP_LIGHT, 0.12)))
    c.drawRect(R(px, py + 300, pw, 220), P(C.WOOD))
    for k, cx in enumerate((px + 140, px + 310, px + 480)):
        lined(c, R(cx - 40, py + 230, 80, 80), r=10, fill=C.CUP)
        c.drawCircle(cx + 62, py + 280, 26, P(C.STICK_CREAM))         # a hand round each cup (in the photo)
        c.drawCircle(cx + 62, py + 280, 26, P(C.STICK_CONTOUR, stroke=3))
    c.restore()
    c.drawRect(R(px, py, pw, ph), P(C.LINE_INK, stroke=2))
    world.text(c, "posted 9:58", x + 40, py + ph + 70, 38, h=C.LINE_LIGHT_GREY)
    c.restore()


def s7(f):
    """Sam's new photo: three cups. The double behind his chair: 'online. just not for you.'"""
    i, ts, u = shot(f)
    t = f.time()
    if i == 0:
        zt = ev(f, "he zooms in")
        photo_view(f, u, t, win(t, zt + 0.3, zt + 1.0))
        taps = [zt - 0.25, zt]                              # a double tap on the cups, then it zooms
        on = any(a <= t < a + 0.12 for a in taps)
        near = win(t, zt - 0.8, zt - 0.4) * (1 - win(t, zt + 0.5, zt + 1.0))
        hover = (CUP_TAP[0] + 10, CUP_TAP[1] - 24)
        thumb(f, u, CUP_TAP if on else lerp(THUMB_REST, hover, near), touching=on or near == 0, push=0.06, s=11.5)
        hud(f)
        return
    zoom = {1: 1.8, 2: 3.0}[i]
    cx, cy = {1: (880, 520), 2: (900, 470)}[i]
    cam(f, cx, cy, zoom, u, push_of(f, i))
    with f.layer(1.0):
        office(f)
        appear = ev(f, "medium: the double")
        hand_at = ev(f, "the double's hand")
        p = sit_pose(OFFICE_HIP, t, STUNG, lean=0.12)
        sh = shoulder_of(HERO, p, t)
        form = win(t, appear, appear + 0.6)
        ghost(f, form, (OFFICE_HIP[0] - 170, FLOOR - 172), t, facing=1, lean=0.35,
              hand_to=sh if t >= hand_at else None)
        phone_glow_face(p, 1.0)
        c12 = ev(f, "checks twelve")
        ph = held_phone(f, HERO, p, t, 1.0 - nods(t, [c12 + 0.6 * k for k in range(4)]))   # twelve to fifteen
        f.character(HERO, p, touch={"hand_near": ph.grip()})
    hud(f)


def span_text(text, t, a, b, del_dur=0.5):
    """Typed between a and b, deleted over del_dur after b."""
    if t < a:
        return None
    if t < b:
        return text[:int(len(text) * clamp((t - a) / (b - a)))]
    if t < b + del_dur:
        return text[:int(len(text) * (1 - (t - b) / del_dur))]
    return None


def drafting_thumb(t, spans, t4, sent):
    """Where his thumb is while he drafts: typing each draft, holding backspace to delete it, hovering between,
    then draft four and the press on send. Returns (target, touching)."""
    hover = (1180, 960)
    for txt, a, b in spans:
        if a <= t < b:
            return typing_target(t, a, len(txt) / (b - a), len(span_text(txt, t, a, b) or ""))
        if b <= t < b + 0.5:
            return BACKSPACE, True                          # held down: the draft runs back to nothing
    a4 = t4 + 0.2
    end4 = a4 + len("btw no rush on coffee :)") / 12
    if a4 <= t < end4:
        return typing_target(t, a4, 12, int((t - a4) * 12))
    if end4 <= t < sent:                                    # done typing: up, over to send, and down
        go = win(t, max(end4, sent - 0.6), sent - 0.15)
        return lerp(hover, SEND_BTN, go), go >= 1.0
    if sent <= t < sent + 0.1:
        return SEND_BTN, True
    if t >= sent + 0.1:
        back = win(t, sent + 0.1, sent + 0.5)
        return lerp(SEND_BTN, THUMB_REST, back), back >= 1.0
    for txt, a, b in spans:                                 # between drafts: lifted, waiting over the keys
        if t < a:
            return lerp(hover, key_of(0), win(t, a - 0.3, a)), False
    return hover, False


def s8(f):
    """Drafts typed and deleted; the double at his ear; draft four, casual, sent."""
    i, ts, u = shot(f)
    t = f.time()
    t4, sent = ev(f, "draft four"), ev(f, "sent")
    spans = [("did I do something?", ev(f, "insert: 'did I do something?'"), ev(f, "deleted")),
             ("are we ok?", ev(f, "'are we ok?'"), ev(f, "'are we ok?'") + 1.4),
             ("lol whatever", ev(f, "'lol whatever'") - 0.2, ev(f, "'lol whatever'") + 0.8)]
    if i in (0, 2):
        draft = ""
        for txt, a, b in spans:
            d = span_text(txt, t, a, b)
            if d is not None:
                draft = d
        if t4 <= t < sent:
            draft = typed("btw no rush on coffee :)", t, t4 + 0.2, 12)
        msgs = [("coffee later?", True, 1.0), ("btw no rush on coffee :)", True, win(t, sent, sent + 0.2))]
        thread(f, u, "Sam", msgs, stamp_txt="Seen 8:02" if t < sent else None, draft=draft, cursor=blink(t),
               sent=1.0 - win(t, sent, sent + 0.4) if t >= sent else 0.0, keys=t < sent + 0.3)
        thumb(f, u, *drafting_thumb(t, spans, t4, sent), s=11.5)
        hud(f)
        return
    cam(f, 900, 470, 3.0, u, push_of(f, i))
    with f.layer(1.0):
        office(f)
        p = sit_pose(OFFICE_HIP, t, X(brow=0.25, lid=0.15, mouth=-0.15), lean=0.12)
        sh = shoulder_of(HERO, p, t)
        ghost(f, 1.0, (OFFICE_HIP[0] - 150, FLOOR - 172), t, lean=0.45, hand_to=sh)
        phone_glow_face(p, 1.0)
        ph = held_phone(f, HERO, p, t, 1.0)
        f.character(HERO, p, touch={"hand_near": ph.grip()})
    hud(f)


def s9(f):
    """Delivered; Seen 10:32; nothing. He sits back; the screen dims."""
    i, ts, u = shot(f)
    t = f.time()
    if i == 0:
        seen = ev(f, "Seen 10:32")
        thread(f, u, "Sam", [("coffee later?", True, 1.0), ("btw no rush on coffee :)", True, 1.0)],
               stamp_txt="Seen 10:32" if t >= seen else "Delivered")
        thumb(f, u, THUMB_REST)
        hud(f)
        return
    cam(f, 920, 560, 1.9, u, push_of(f, i))
    with f.layer(1.0):
        office(f)
        back_t, dim_t, chk = ev(f, "medium: he sits back"), ev(f, "the screen dims"), ev(f, "check seventeen")
        back = win(t, back_t, back_t + 0.8) * (1 - win(t, chk, chk + 0.3))     # he leans back: fine. whatever.
        dim = win(t, dim_t, dim_t + 0.6) * (1 - win(t, chk, chk + 0.2))
        up = 1.0 - 0.85 * back
        expr = blend(blend(STUNG, FLAT, win(t, back_t, back_t + 1.0)), X(brow=0.3, raise_=0.2, lid=0.1), win(t, chk, chk + 0.3))
        p = sit_pose(OFFICE_HIP, t, expr, lean=0.12 - 0.34 * back, look=(1, 0.5 - 1.0 * back))
        p.head_tilt = -0.08 * back
        phone_glow_face(p, up)
        ph = held_phone(f, HERO, p, t, up, lit=1.0 - 0.75 * dim)
        touch = {"hand_near": ph.grip()}
        if back > 0.6:                                      # the other hand behind his head
            k = HERO.skeleton(p, t)
            r = C.HEAD_R * k["s"]
            touch["hand_far"] = (k["head"][0] - k["f"] * r * 0.95, k["head"][1] + r * 0.35)
        f.character(HERO, p, touch=touch)
    hud(f)


def s10(f):
    """Maya: 'sunday lunch at mum's? 1 or 2?'. He types 'y', stops; phone face down; eyes on the window."""
    i, ts, u = shot(f)
    t = f.time()
    if i == 0:
        opened = ev(f, "he opens it")
        y0 = ev(f, "he types 'y'")
        ban_pt = (1256, 392)                                # the banner's right end: the arm comes in level, off the words
        if t < opened:
            thread(f, u, "Sam", [("coffee later?", True, 1.0), ("btw no rush on coffee :)", True, 1.0)],
                   stamp_txt="Seen 10:32", ban=("maya", "sunday lunch at mum's? 1 or 2?", win(t, 0.0, 0.4)))
            go = win(t, opened - 0.35, opened - 0.1)          # late: the message reads clear for 1.2 s first
            thumb(f, u, lerp((1500, 520), ban_pt, go), touching=go >= 1, s=11.5, sy="level")
        else:
            thread(f, u, "maya", [("sunday lunch at mum's?", False, 1.0), ("1 or 2?", False, 1.0)],
                   draft="y" if t >= y0 + 0.15 else "", cursor=True, keys=True)
            k = key_of(7)
            if t < opened + 0.15:                            # off the banner, out to the right
                thumb(f, u, ban_pt if t < opened + 0.05 else lerp(ban_pt, (1500, 520), win(t, opened + 0.05, opened + 0.15)),
                      touching=t < opened + 0.05, s=11.5, sy="level")
            elif t < y0 - 0.4:                              # and in low, over the keys
                thumb(f, u, lerp((1420, 1150), (k[0] + 14, k[1] - 26), win(t, opened + 0.4, y0 - 0.4)), touching=False, s=11.5)
            elif y0 <= t < y0 + 0.15:
                thumb(f, u, k, s=11.5)                      # 'y'
            else:                                           # ... and it stops, lifted over the keys
                thumb(f, u, (k[0] + 14, k[1] - 26 - 18 * win(t, y0 + 0.3, y0 + 1.2)), touching=False, s=11.5)
        hud(f)
        return
    down = ev(f, "phone face down")
    zoom = {1: 1.8, 2: 3.0}[i]
    cx, cy = {1: (900, 540), 2: (900, 470)}[i]
    cam(f, cx, cy, zoom, u, push_of(f, i))
    with f.layer(1.0):
        turn = ev(f, "he turns it back over")
        office(f, swivel=down + 1.6 <= t < turn)
        lying = Phone(PHONE_DESK, lying=True, face_down=True)
        if t < turn:
            lying.draw(f.c)
            f.solid("phone", lying.box())
            away = t >= down + 1.6                          # he swivels his chair to the window: his back to her
            p = sit_pose(OFFICE_HIP, t, blend(QUIET, FLAT, win(t, down, down + 1.0)), lean=0.05 if away else 0.12,
                         facing=-1 if away else 1, look=(-1, -0.3) if away else (1, 0.6))
            p.head_tilt = 0.06 * win(t, down + 2.2, down + 3.2) if away else 0.0
            f.character(HERO, p, touch={"hand_near": lying.grip("top")} if t < down + 1.5 else {})
        else:
            p = sit_pose(OFFICE_HIP, t, FLAT, lean=0.12)
            phone_glow_face(p, 1.0)
            ph = held_phone(f, HERO, p, t, win(t, turn, turn + 0.5), from_pt=(PHONE_DESK[0], PHONE_DESK[1] - 22))
            f.character(HERO, p, touch={"hand_near": ph.grip()})
    hud(f)


PHONE_DESK = (965, DESK[1] - 4)


def bus_window_outside(dusk):
    def draw(c, glass):
        c.save()
        c.clipRect(glass)
        c.drawRect(glass, P(C.mix(C.LINE_SKY_DUSK, C.LINE_SKY_NIGHT, dusk)))
        for k in range(6):
            c.drawCircle(glass.left() + 80 + k * 110, glass.bottom() - 80, 6, P(C.LAMP_LIGHT, 0.5))
        c.restore()
    return draw


def s11(f):
    """The bus home: maya's '?' swiped away; the double's reflection beside his in the glass."""
    i, ts, u = shot(f)
    t = f.time()
    if i == 0:
        b = ev(f, "banner")
        slide = win(t, b - 0.6, b - 0.3) * (1 - win(t, b + 0.4, b + 0.8))
        thread(f, u, "Sam", [("coffee later?", True, 1.0), ("btw no rush on coffee :)", True, 1.0)],
               stamp_txt="Seen 10:32", ban=("maya", "?", slide))
        by = 330 - 200 * (1 - slide) + 60                     # the banner's middle
        bx = 1256                                           # its right end: the arm comes in level above the thread
        if t < b - 0.3:
            thumb(f, u, THUMB_REST, s=10.5)
        elif t < b + 0.4:                                   # out low, round, and onto the banner from the right
            go = win(t, b + 0.05, b + 0.35)
            thumb(f, u, lerp((1500, by + 60), (bx, by), go), touching=go >= 1, s=11.5, sy="level")
        elif t < b + 0.8:                                   # flicked up and away with it
            thumb(f, u, (bx, by), s=11.5, sy="level")
        else:                                               # back off to the right, and down to rest
            thumb(f, u, lerp((1500, 300), THUMB_REST, win(t, b + 0.8, b + 1.3)), touching=t >= b + 1.3, s=10.5)
        hud(f)
        return
    form = win(t, ev(f, "the double in"), ev(f, "the double in") + 0.5)
    hp = Pose(hip=(760, 1240), facing=1, lean=0.05, expr=EMPTY, look=(1, 0.5), scale=2.8)
    gp = Pose(hip=(1120, 1180), facing=-1, lean=0.12, expr="neutral", look=(-1, 0.1), scale=2.5)
    black_glass(f, u, [(HERO, hp, 0.6), (GHOST, gp, 0.85 * form)], frame=(380, 180, 1160, 820),
                outside=bus_window_outside(0.8))
    hud(f)


def kitchen_hero(f, t, expr, phone=None, hand=None, lean=0.12, look=None, up=1.0):
    p = sit_pose(KITCHEN_HIP, t, expr, lean=lean, look=look)
    touch = {}
    if phone == "held":
        phone_glow_face(p, up)
        ph = held_phone(f, HERO, p, t, up)
        touch["hand_near"] = ph.grip()
    elif hand:
        touch["hand_near"] = hand
    return f.character(HERO, p, touch=touch), p


def s12(f):
    """Dinner cold; the phone face up by the plate; the stat card."""
    i, ts, u = shot(f)
    t = f.time()
    cam(f, 980, 560, 1.45, u, push_of(f, i))
    with f.layer(1.0):
        kitchen(f)
        ph = Phone(PHONE_ON_TABLE, lying=True, lit=0.6 + 0.4 * win(t, ev(f, "the phone glows"), ev(f, "the phone glows") + 0.3))
        ph.draw(f.c)
        f.solid("phone", ph.box())
        kitchen_hero(f, t, EMPTY, look=(1, 0.7))
    k = ev(f, "stat:")
    out = 1.0 - win(t, k + 2.4, k + 2.7)                    # the card reads, then the room is back for the glow
    if t >= k and out > 0:
        f.c.saveLayerAlpha(None, int(255 * out))
        f.c.drawRect(R(0, 0, C.W, C.H), P(C.LINE_BG, 0.7 * win(t, k, k + 0.5)))   # the room steps back
        world.stat_card(f.c, "54 CHECKS", "0 WORDS OUT LOUD", t - k)
        f.c.restore()
    else:
        hud(f)


def s13(f):
    """The phone turned face down. Silence."""
    i, ts, u = shot(f)
    t = f.time()
    cam(f, 900, 600, 3.0, u, push_of(f, i))
    with f.layer(1.0):
        kitchen(f)
        ph = Phone(PHONE_ON_TABLE, lying=True, face_down=True)
        ph.draw(f.c)
        f.solid("phone", ph.box())
        kitchen_hero(f, t, EMPTY, hand=ph.grip("top"), lean=0.3)
    hud(f)


def chat_list(f, u, rows, push=0.03):
    c = f.c
    c.save()
    x, y, w = phone_frame(f, u, push)
    world.text(c, "Chats", x + 40, y + 80, 48)
    yy = y + 130
    for name, last, unread in rows:
        c.drawCircle(x + 76, yy + 56, 36, P(C.LINE_INK, 0.6))
        world.text(c, name, x + 136, yy + 48, 42)
        world.text(c, last, x + 136, yy + 92, 32, h=C.LINE_LIGHT_GREY)
        if unread:
            c.drawCircle(x + w - 60, yy + 56, 14, P(C.LINE_LIGHT_GREY))
        c.drawLine(x + 136, yy + 120, x + w - 30, yy + 120, P(C.LINE_INK, 0.4, stroke=2))
        yy += 130
    c.restore()


MAYA_X = 3000                      # her kitchen, far from his in world space (each half is clipped to its own set)


def maya_kitchen(f):
    c = f.c
    world.bulb(c, MAYA_X - 40, 300, 560, 0.85, C.LAMP_LIGHT)
    c.drawRect(R(MAYA_X - 700, FLOOR, 1400, 400), P(C.FMM_TILE_FILL))
    c.drawLine(MAYA_X - 700, FLOOR, MAYA_X + 700, FLOOR, P(C.LINE_INK, 0.55, stroke=2.5))
    c.drawRect(R(MAYA_X + 60, 230, 240, 220), P(C.LINE_SKY_NIGHT))
    c.drawRect(R(MAYA_X + 60, 230, 240, 220), P(C.LINE_INK, stroke=3))
    c.drawLine(MAYA_X + 180, 230, MAYA_X + 180, 450, P(C.LINE_INK, stroke=2.5))
    lined(c, R(MAYA_X - 560, 640, 420, 220), r=4)                       # her counter, a kettle on it
    lined(c, R(MAYA_X - 420, 590, 60, 50), r=10, fill=C.LINE_PROP)
    for k in range(2):
        lined(c, R(MAYA_X + 380, 300 + k * 90, 200, 10), r=3)
    f.solid("her counter", (MAYA_X - 560, 640, 420, 220))


def split_people(f, u, t):
    """Before the phones: him in his kitchen (left), Maya in hers (right), facing each other across the line,
    each holding a phone and checking it."""
    c = f.c
    c.drawColor(world.col(C.LINE_BG))
    z = 1.55 * (1 + 0.02 * ease_in_out(u))
    for side in (0, 1):
        c.save()
        c.clipRect(R(side * 960, 0, 960, C.H))
        if side == 0:
            f.cam = Cam(cx=850 + 480 / z, cy=540, zoom=z)
            with f.layer(1.0):
                kitchen(f)
                kitchen_hero(f, t, CAUGHT, phone="held")
        else:
            f.cam = Cam(cx=MAYA_X - 30 - 480 / z, cy=540, zoom=z)
            with f.layer(1.0):
                maya_kitchen(f)
                look = 0.55 + 0.45 * math.cos(t * 4.2)                  # she checks it, lowers it, checks again
                p = stand_pose(MAYA_X - 30, t, X(brow=0.25, raise_=0.15, lid=0.1, mouth=-0.05), facing=-1, lean=0.06)
                phone_glow_face(p, look)
                ph = held_phone(f, MAYA, p, t, look)
                f.character(MAYA, p, touch={"hand_near": ph.grip()})
        c.restore()
    c.drawRect(R(957, 0, 6, C.H), P(C.SYSTEM_CYAN, 0.9))
    c.drawRect(R(950, 0, 20, C.H), P(C.SYSTEM_CYAN, 0.25, blur=10))
    f.cam = Cam()


def split(f, u, t, both):
    """Left: his phone, Sam, Seen 10:32. Right: Maya's phone, 'little bro', Seen 15:10. The same layout; the camera
    pushes in on both stamps until they fill the frame side by side."""
    c = f.c
    c.drawColor(world.col(C.LINE_BG))
    z = 1.0 + 0.65 * ease_in_out(u)
    for side, (name, msgs, st, bg) in enumerate([
            ("Sam", ["coffee later?", "btw no rush on coffee :)"], "Seen 10:32", C.LINE_SKY_NIGHT),
            ("little bro", ["sunday lunch at mum's?", "1 or 2?", "?"], "Seen 15:10", C.LINE_SKY_NIGHT)]):
        cx = 480 + side * 960
        c.save()
        c.clipRect(R(side * 960, 0, 960, C.H))
        c.drawRect(R(side * 960, 0, 960, C.H), P(C.mix(C.LINE_BG, bg, 0.5)))
        pool_of_light(c, (cx, 640), 520, C.SCREEN_GLOW, 0.14)
        x, y, w, h = cx - 340, 110, 680, 1000
        yy = y + 180
        for m in msgs:
            yy += 36 + 40 + 12
        focus = (x + w - 150, yy - 10)                       # the stamp: where the push lands
        c.translate(cx, 540)
        c.scale(z, z)
        c.translate(-(cx + (focus[0] - cx) * (z - 1) / z * 1.2), -(540 + (focus[1] - 540) * (z - 1) / z * 1.2))
        lined(c, R(x, y, w, h), r=66, fill=C.LINE_PROP_DARK, width=3)
        c.drawRoundRect(R(x + 20, y + 20, w - 40, h - 40), 50, 50, P(C.mix(C.LINE_FILL_COOL, C.SCREEN_GLOW, 0.1)))
        header(c, x + 20, y + 20, w - 40, name)
        yy = y + 180
        for m in msgs:                                        # on each phone these are the owner's own messages
            yy = bubble(c, x + 20, yy, w - 40, m, True, size=34) + 12
        stamp(c, x + 20, yy - 10, w - 40, st, both, size=56)
        c.restore()
    c.drawRect(R(957, 0, 6, C.H), P(C.SYSTEM_CYAN, 0.9))
    c.drawRect(R(950, 0, 20, C.H), P(C.SYSTEM_CYAN, 0.25, blur=10))


def s14(f):
    """The turn: Maya at the top; 'sorry!! saw it, got busy'; the cursor after 'got busy'; the split."""
    i, ts, u = shot(f)
    t = f.time()
    if i == 0:
        opened = ev(f, "he opens Maya")
        row = (1150, 508)                                   # maya's row in the list
        if t < opened:
            chat_list(f, u, [("maya", "sunday lunch at mum's? 1 or 2?", True), ("Sam", "Seen 10:32", False),
                             ("friday crew", "jo: who's in friday?", True)])
            go = win(t, opened - 0.8, opened - 0.2)
            thumb(f, u, lerp(THUMB_REST, row, go), touching=go <= 0 or go >= 1, s=11.5)
        else:
            msg = "sorry!! saw it, got busy"
            a, cps = ev(f, "he types 'sorry"), 16.0          # fast: a line he has typed before
            thread(f, u, "maya", [("sunday lunch at mum's?", False, 1.0), ("1 or 2?", False, 1.0), ("?", False, 1.0)],
                   draft=typed(msg, t, a, cps), cursor=blink(t), keys=True)
            end = a + len(msg) / cps
            if t < a:
                thumb(f, u, lerp(row, key_of(0), win(t, opened + 0.1, a)), touching=t < opened + 0.1, s=11.5)
            elif t < end:
                thumb(f, u, *typing_target(t, a, cps, int((t - a) * cps)), s=11.5)
            else:                                           # he stops: the thumb comes off the glass, away from the words
                k = key_of(len(msg))
                thumb(f, u, lerp((k[0] + 14, k[1] - 26), (1300, 1190), win(t, end, end + 0.45)), touching=False, s=11.5)
        hud(f)
        return
    if i == 2:
        split_people(f, u, t)
        return
    if i == 3:
        both = win(t, ev(f, "push in"), ev(f, "push in") + 0.3)
        split(f, u, t, both)
        return
    cam(f, 920, 470, 3.2, u, push_of(f, i))
    with f.layer(1.0):
        kitchen(f)
        if i == 1:                                          # he stops: very still; he eases back from the phone
            still = win(t, ts, ts + 1.6)
            kitchen_hero(f, t, blend(CAUGHT, X(brow=0.5, raise_=0.4, lid=0.05, mouth=-0.2), still), phone="held",
                         lean=0.12 - 0.10 * still, up=1.0 - 0.15 * still)
        else:                                               # from his phone, up (the line, Maya's side), and back
            lk = ev(f, "close: he looks")
            away = win(t, lk + 0.4, lk + 0.8) * (1 - win(t, lk + 1.8, lk + 2.2))
            kitchen_hero(f, t, blend(CAUGHT, QUIET, win(t, lk + 1.0, lk + 2.5)), phone="held",
                         look=(1, 0.6 - 0.75 * away), up=1.0 - 0.3 * away)
    hud(f)


def s15(f):
    """'got busy' deleted; '1pm. see you sunday'; her reply; Jo answered; Sam still Seen; the lock: only him."""
    i, ts, u = shot(f)
    t = f.time()
    if i == 0:
        s1t, rep, jo, sam = ev(f, "'1pm"), ev(f, "Maya's reply"), ev(f, "he answers Jo"), ev(f, "Sam's thread")
        if t < jo:                                          # the excuse held down to nothing; the plain yes; send
            plain = "1pm. see you sunday"
            draft = "sorry!! saw it, got busy"[:max(0, 24 - int(t * 60))] if t < 0.45 else (
                typed(plain, t, 0.5, 20) if t < s1t else "")
            msgs = [("sunday lunch at mum's?", False, 1.0), ("1 or 2?", False, 1.0), ("?", False, 1.0),
                    ("1pm. see you sunday", True, win(t, s1t, s1t + 0.2)), ("yay. see u x", False, win(t, rep, rep + 0.2))]
            if s1t + 0.5 <= t < rep:                        # she is typing: she answers in a second
                msgs[-1] = ("." * (1 + int((t - s1t) / 0.16) % 3), False, win(t, s1t + 0.5, s1t + 0.65))
            thread(f, u, "maya", msgs, draft=draft, cursor=t < s1t, sent=1.0 - win(t, s1t, s1t + 0.4) if t >= s1t else 0,
                   keys=t < s1t + 0.3)
            end = 0.5 + len(plain) / 20
            if t < 0.45:
                thumb(f, u, BACKSPACE, s=11.5)
            elif t < end:
                thumb(f, u, *typing_target(t, 0.5, 20, int((t - 0.5) * 20)), s=11.5)
            elif t < s1t + 0.1:
                go = win(t, end, s1t - 0.05)
                thumb(f, u, lerp(key_of(len(plain)), SEND_BTN, go), touching=go >= 1, s=11.5)
            else:                                           # her answer lands; his thumb rests
                back = win(t, s1t + 0.1, s1t + 0.5)
                on = win(t, rep + 0.8, jo - 0.05)               # ... and on to Jo's chat, toward its send
                thumb(f, u, lerp(lerp(SEND_BTN, THUMB_REST, back), SEND_BTN, ease_in_out(on)),
                      touching=back >= 1 and on <= 0, s=11.5)
        elif t < sam:                                       # Jo answered too: one press on send
            thread(f, u, "friday crew", [("who's in friday?", False, 1.0), ("in. see you fri", True, win(t, jo + 0.1, jo + 0.3))],
                   draft="in. see you fri" if t < jo + 0.1 else "", sent=1.0 - win(t, jo + 0.1, jo + 0.5) if t >= jo + 0.1 else 0)
            press = jo - 0.05 <= t < jo + 0.15
            thumb(f, u, SEND_BTN if press else lerp(SEND_BTN, THUMB_REST, win(t, jo + 0.15, jo + 0.5)),
                  touching=press or t >= jo + 0.5, s=11.5)
        else:
            thread(f, u, "Sam", [("coffee later?", True, 1.0), ("btw no rush on coffee :)", True, 1.0)],
                   stamp_txt="Seen 10:32")
            near = win(t, sam + 0.5, sam + 0.9) * (1 - win(t, sam + 1.5, sam + 1.9))   # toward the box; he stops; back
            thumb(f, u, lerp(THUMB_REST, (1190, 975), ease_in_out(near)), touching=near <= 0, s=11.5)
        hud(f)
        return
    lock = ev(f, "he locks the phone")
    if t >= lock:
        hp = Pose(hip=(960, 1420), facing=1, lean=0.0, expr=QUIET, look=(0.2, 0.0), scale=3.2)
        black_glass(f, u, [(HERO, hp, 0.55)])
    else:
        cam(f, 900, 520, 2.2, u, push_of(f, i))
        with f.layer(1.0):
            kitchen(f)
            kitchen_hero(f, t, QUIET, phone="held")
    hud(f)


def s16(f):
    """The phone into his pocket; he walks toward the gold cafe window."""
    i, ts, u = shot(f)
    t = f.time()
    w0 = ev(f, "wide: the street")
    x = 700 if t < w0 else 300 + 210 * (t - w0)
    cam(f, {0: 760, 1: x + 200}[i], {0: 520, 1: 560}[i], {0: 2.2, 1: 1.3}[i], u, push_of(f, i))
    with f.layer(1.0):
        night_street(f, t)
        p = stand_pose(x, t, OPEN if t > w0 else QUIET, walk=0.0 if t < w0 else 1.0)
        if t < w0:                                          # down, and into the jacket pocket: it goes, it stays
            up = 1.0 - win(t, 0.2, 0.8)
            pk = pocket(HERO, p, t)
            if t < 0.95:
                ph = held_phone(f, HERO, p, t, up, lit=1.0 - win(t, 0.2, 0.6), from_pt=(pk[0] + 4, pk[1] - 10 + 12 * win(t, 0.8, 0.95)))
                f.character(HERO, p, touch={"hand_near": ph.grip()})
            else:
                f.character(HERO, p, touch={"hand_near": pk} if t < 1.15 else {})
        else:
            f.character(HERO, p)
    hud(f)


def street_door(f, t, u, t_open):
    """... his hand rises the same way, a smaller tremble, and this time it closes on the handle and pushes. The door
    swings in; he steps into the warm doorway."""
    opened = win(t, t_open - 0.5, t_open + 0.3)
    cam(f, HANDLE[0] - 54, 600, 2.6, u, 0.0)
    with f.layer(1.0):
        cafe_front(f, t + 20.0, night=1.0, door_open=opened)
        x = 650 + 60 * win(t, t_open - 0.3, t_open + 0.5)          # he follows the door in
        lift, grip = 0.2, 1.0
        reach = win(t, lift, grip)
        tremble = 1.5 * math.sin(t * 31) * win(t, 0.6, 0.9) * (1 - win(t, 0.9, 1.0))
        p = stand_pose(x, t, blend(NERVY, X(brow=0.1, lid=0.1, mouth=0.05), win(t, grip, grip + 0.8)),
                       look=(1, -0.1 + 0.3 * reach))
        hx, hy = door_front_handle(opened)
        on = (hx - 6 - rig.HAND, hy)
        if t >= grip:
            f.character(HERO, p, touch={"hand_near": on})
        else:
            k = HERO.skeleton(p, t)
            rest = (k["sh"][0] + 22, k["hip"][1] + 6)
            hand = lerp(rest, within_reach(HERO, p, t, on), ease_in_out(reach))
            p.hand_near = (hand[0], hand[1] + tremble)
            f.character(HERO, p)
    hud(f)


def s17(f):
    """The same door; he pushes; Sam, wiping the counter, looks up; his hand lifts; Sam's, slowly; to the counter."""
    i, ts, u = shot(f)
    t = f.time()
    t_open = ev(f, "the door opens")
    opened = win(t, t_open - 1.2, t_open + 0.2)
    walk_in = ev(f, "he walks to the counter")
    look_up = ev(f, "wide: Sam")
    lift_h, lift_s = ev(f, "he lifts a hand"), ev(f, "Sam lifts one back")
    if t < t_open + 0.4:
        hx = 250 + 105 * opened
    else:
        hx = 420 + 400 * win(t, walk_in, walk_in + 2.0) + 120 * win(t, t_open + 0.4, t_open + 1.4)  # in, clear of the door
    if i == 0:                                              # the same door, the same frame as the morning (s4) ...
        street_door(f, t, u, t_open)
        return
    cam(f, {0: 400, 1: 920, 2: 860}[i], {0: 600, 1: 560, 2: 540}[i], {0: 2.4, 1: 1.15, 2: 1.55}[i], u, push_of(f, i))
    with f.layer(1.0):
        cafe_room(f, opened)
        sp = stand_pose(SAM_X, t, blend(NEUTRAL, X(brow=0.25, raise_=0.2, lid=0.05), win(t, look_up, look_up + 0.4)),
                        facing=-1, lean=0.05 if t > look_up else 0.28, look=(-1, 0.2 if t > look_up else 0.7))
        if t < look_up + 0.4:
            f.character(SAM, sp, touch={"hand_near": counter_top(1150 + 25 * math.sin(t * 2.4)),
                                        "hand_far": counter_top(1200)})
        else:
            k = SAM.skeleton(sp, t)
            wave = win(t, lift_s, lift_s + 1.2)
            if wave <= 0:
                f.character(SAM, sp, touch={"hand_near": counter_top(1160), "hand_far": counter_top(1200)})
            else:
                sp.hand_near = lerp(counter_top(1160), hello_hand(SAM, sp, t, t - lift_s, slow=0.5), wave)
                f.character(SAM, sp, touch={"hand_far": counter_top(1200)})
        cafe_counter(f)
        hp = stand_pose(hx, t, blend(NERVY, OPEN, win(t, lift_s, lift_s + 1.0)),
                        walk=1.0 if walk_in < t < walk_in + 2.0 else 0.0)
        if t < t_open + 0.4:
            f.character(HERO, hp, touch={"hand_near": door_handle(opened)})
        else:
            k = HERO.skeleton(hp, t)
            lift = win(t, lift_h, lift_h + 0.8) * (1 - win(t, walk_in, walk_in + 0.6))
            hp.hand_near = lerp((k["sh"][0] + 22, k["hip"][1] + 6), hello_hand(HERO, hp, t, t - lift_h), lift)
            f.character(HERO, hp)
    hud(f)


def s18(f):
    """At the counter. His pocket glows; his hands stay flat; Sam's face gives nothing; he breathes in. Black."""
    i, ts, u = shot(f)
    t = f.time()
    if i == 3:
        f.c.drawColor(world.col(C.LINE_BG))
        return
    cam(f, {0: 1060, 1: 960, 2: 1180}[i], {0: 520, 1: 728, 2: 450}[i], {0: 1.9, 1: 3.0, 2: 3.4}[i], u, push_of(f, i))   # the insert: top at y 548, under the chins (537)
    with f.layer(1.0):
        cafe_room(f, 0.0)
        blink_s = 1.0 if (t % 3.1) < 0.12 else 0.0              # Sam: only a blink. Nothing to read.
        sp = stand_pose(SAM_X, t, blend(NEUTRAL, X(lid=0.9), blink_s), facing=-1, lean=0.12, look=(-1, 0.1))
        f.character(SAM, sp, touch={"hand_near": counter_top(1150), "hand_far": counter_top(1190)})
        cafe_counter(f)
        breath = ev(f, "he breathes in")
        inhale = win(t, breath - 0.9, breath)                    # the breath in: his shoulders rise
        hp = stand_pose(900, t, blend(QUIET, OPEN, win(t, breath - 0.5, breath)), lean=0.14 - 0.08 * inhale, look=(1, 0.1))
        hp.hip = (hp.hip[0], hp.hip[1] + 2 * inhale)              # the chest lifts, the knees soften: the breath in
        glow = ev(f, "his pocket glows")
        twitch = glow + 0.95 <= t < glow + 1.25                 # the first buzz: his near hand lifts a hair, and settles
        touch = {"hand_far": counter_top(1006)}
        if twitch:
            hp.hand_near = (counter_top(1030)[0] + 2, counter_top(1030)[1] - 5 * math.sin(math.pi * (t - glow - 0.95) / 0.3))
        else:
            touch["hand_near"] = counter_top(1030)
        with dim_layer(f.c, 0.5 if i == 2 else 1.0):             # over his shoulder: he is the dark shape in front
            f.character(HERO, hp, touch=touch)
        if t >= glow and i != 2:                             # a notification through the jacket pocket: its three pulses with the buzz (cue every 2.4 s), then a glow
            k = HERO.skeleton(hp, t)
            px, py = pocket(HERO, hp, t)
            ph_ = (t - glow) % 2.4
            a = max(0.55, max(math.exp(-((ph_ - c0) / 0.09) ** 2) for c0 in (0.08, 0.35, 0.63)))   # the buzz sfx's 3 pulses
            sc = k["s"]
            jx = 1.2 * sc * math.sin(t * 90) * (a > 0.6)          # the buzz shakes it in the pocket
            lit = C.mix(C.SCREEN_GLOW, C.LINE_PAPER, 0.7)       # a lit screen: near white, cool
            for rad, al, bl in ((110, 0.30, 34), (40, 0.45, 12)):  # light, not grey: screened over the gold
                g = P(C.SCREEN_GLOW, al * a, blur=bl * sc)
                g.setBlendMode(skia.BlendMode.kScreen)
                f.c.drawCircle(px, py - 10 * sc, rad * sc, g)
            ph_r = R(px - 7 * sc + jx, py - 26 * sc, 14 * sc, 26 * sc)      # the phone, upright, half out of the pocket
            f.c.drawRoundRect(ph_r, 2.5 * sc, 2.5 * sc, P(lit, 0.6 + 0.4 * a))   # its lit screen, edge to edge
            f.c.drawRoundRect(ph_r, 2.5 * sc, 2.5 * sc, P(C.STICK_CONTOUR, stroke=1.4 * sc))
            f.c.drawLine(px - 14 * sc, py, px + 14 * sc, py, P(C.STICK_CONTOUR, stroke=1.6 * sc))   # the pocket's mouth
    hud(f)


JACKET = {"s3": 1.0, "s4": 1.0, "s11": 1.0, "s16": 1.0, "s17": 1.0, "s18": 1.0}   # worn out of the house; s2 puts it on


def dressed(sid, fn):
    def run(f):
        HERO.jacket = JACKET.get(sid, 0.0)           # set every frame: a worker process renders many scenes
        return fn(f)
    run.__name__ = fn.__name__
    return run


SCENES = {f"s{k}": dressed(f"s{k}", globals()[f"s{k}"]) for k in range(1, 19)}


def VFOCUS(T):
    return 0.0
