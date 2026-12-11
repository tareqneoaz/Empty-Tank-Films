"""CLEAN SHEET: scene code (LINE look), blocking level (make-film step 4).
Times, words and shots live in timeline.json; this file only draws. ev(f, "...") finds a beat's time by its words.

Cast: the hero (TeeHero, the channel's blue tee, no curl); Tomorrow-Me (ONE MORE's Double: black double, crimson
glow, sleepy red eyes, smirk, crimson slippers), in glass as a reflection or in the chair beside him; his glow dims
and the smirk flattens when he loses (s16). The Imperfect Starter (olive tee) and the Zine Assembler (rose-brown
apron): the same stick build in muted tops, never cyan, crimson or gold.
The device: his scrap sketch (a bird on a wire). Gold only in Act IV. Every touch through f.character(touch=...).
"""
import importlib.util
import math
import sys
from pathlib import Path

import skia

from filmkit import config as C
from filmkit.camera import Cam
from filmkit.character import Pose, seated
from filmkit.ease import clamp, ease_in_out
from filmkit.line import rig, world
from filmkit.line.world import FLOOR, P, R, lined

_spec = importlib.util.spec_from_file_location("one_more_scenes",
                                               Path(__file__).resolve().parents[1] / "one-more" / "scenes.py")
_om = importlib.util.module_from_spec(_spec)          # ONE MORE: the hero's tee rig and Tomorrow-Me, the approved designs
sys.modules["one_more_scenes"] = _om
_spec.loader.exec_module(_om)

C.FONT_VILLAIN = C.FONT
C.THESIS_SIZE = 84
C.CAPTION_FONT = "Caveat-Bold.ttf"   # handwritten captions (approved on seen, 2026-12-05)
C.CAPTION_SIZE = 88
C.LINE_VOICE_SIZE = 60
C.TEXT_BACKING = 0.92


def lerp(a, b, u):
    return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)


def win(t, a, b):
    """0 before a, 1 after b, eased between."""
    return ease_in_out(clamp((t - a) / max(1e-6, b - a)))


# ----------------------------------------------------------------- the cast
class Tee(_om.TeeHero):
    """The tee rig with an optional apron (the Zine Assembler)."""
    def __init__(self, name, tee, apron=False):
        super().__init__(name, tee=tee)
        self.apron = apron

    def _sweater(self, pen, k, sway, key, fill, shade, outline=None, folds=None):
        body = super()._sweater(pen, k, sway, key, fill, shade, outline, folds)
        if self.apron and not self._sil:
            s, hip, sh = k["s"], k["hip"], k["sh"]
            ap = skia.Path()
            ap.moveTo(sh[0] - 12 * s, sh[1] + 26 * s)
            ap.lineTo(sh[0] + 12 * s, sh[1] + 26 * s)
            ap.lineTo(hip[0] + 20 * s, hip[1] + 30 * s)
            ap.lineTo(hip[0] - 20 * s, hip[1] + 30 * s)
            ap.close()
            pen.c.drawPath(ap, P(C.LINE_CARD, 0.85))
            pen.c.drawPath(ap, P(C.STICK_CONTOUR, stroke=2.0 * s))
        return body


class Tomorrow(_om.Double):
    """Tomorrow-Me with a dimmer: dim 0 = full glow and smirk; 1 = the glow faint and the smirk flattened (s16)."""
    dim = 0.0

    def _glow(self, pen, p, t, key, blur, alpha):
        super()._glow(pen, p, t, key, blur, alpha * (1 - 0.8 * self.dim))

    def _face(self, pen, p, k, head, r, t):
        if self.dim <= 0:
            return super()._face(pen, p, k, head, r, t)
        c, fd = pen.c, k["f"]
        c.drawCircle(head[0], head[1], r, P(C.FMM_GHOST))
        cx, cy = head[0] + fd * r * 0.10, head[1]
        a = 1 - 0.55 * self.dim
        for side in (-1, 1):                                           # the same sleepy eyes, dimmer
            ex, ey = cx + side * r * 0.34, cy - r * 0.08
            w, h = r * 0.22, r * 0.15 * (1 - 0.4 * self.dim)
            eye = skia.Path()
            eye.moveTo(ex - w, ey)
            eye.quadTo(ex, ey - h * 0.18, ex + w, ey)
            eye.quadTo(ex, ey + h * 1.1, ex - w, ey)
            eye.close()
            c.drawPath(eye, P(C.DEMON_GLOW, a))
        mx, my, w = cx + fd * r * 0.02, cy + r * 0.36, r * 0.36 * (1 - 0.3 * self.dim)
        curve = 0.26 * (1 - self.dim)                                  # the smirk flattens to a line
        sm = skia.Path()
        sm.moveTo(mx - w, my)
        sm.quadTo(mx, my + r * curve, mx + w, my - r * 0.08 * (1 - self.dim))
        c.drawPath(sm, P(C.DEMON_GLOW, a, stroke=r * 0.07))


def bun(c, fig, p, t):
    """The Imperfect Starter's hair bun: dark, at the back of her head (STOP C fix 2: who is who)."""
    k = fig.skeleton(p, t)
    hx, hy = k["head"]
    r = C.HEAD_R * k["s"]
    bx, by = hx - k["f"] * r * 0.7, hy - r * 0.75
    c.drawCircle(bx, by, r * 0.42, P(C.LINE_HAIR))
    c.drawCircle(bx, by, r * 0.42, P(C.STICK_CONTOUR, stroke=2.5))
    c.drawArc(R(hx - r * 1.02, hy - r * 1.02, r * 2.04, r * 2.04), 190 if k["f"] > 0 else 250, 100, False,
              P(C.LINE_HAIR, stroke=r * 0.22))


HERO = Tee("hero", C.FMM_TEE)
STARTER = Tee("imperfect-starter", C.AIF_JOSS)
ASSEMBLER = Tee("zine-assembler", C.LINE_COAT, apron=True)
GHOST = Tomorrow()

EYE = dict(brow=0.0, raise_=0.0, lid=0.05, mouth=0.0, open=0.0, bags=0.0, slump=0.0)


def X(**k):
    e = dict(EYE)
    e.update(k)
    return e


def blend(a, b, u):
    u = clamp(u)
    return {k: a[k] + (b[k] - a[k]) * u for k in a}


NEUTRAL = X(brow=0.0, lid=0.15, mouth=0.0)
SMILE = X(brow=0.2, lid=0.2, mouth=0.45)
BUSY = X(brow=0.1, lid=0.25, mouth=0.15)
UNEASY = X(brow=-0.25, raise_=0.3, lid=0.1, mouth=-0.15)
SMALL = X(brow=-0.3, raise_=0.4, lid=0.2, mouth=-0.25, slump=0.2)
STALLED = X(brow=-0.15, lid=0.35, mouth=-0.1, bags=0.3, slump=0.2)
STUNNED = X(brow=-0.2, raise_=0.7, lid=0.0, mouth=-0.3, open=0.25)
EMPTY = X(brow=-0.1, lid=0.55, mouth=-0.1, bags=0.6, slump=0.5)
FIRM = X(brow=-0.3, lid=0.15, mouth=-0.05)
TORN = X(brow=-0.5, raise_=0.5, lid=0.1, mouth=-0.3)
QUIET = X(brow=0.1, lid=0.3, mouth=0.1, bags=0.4)
CALM = X(brow=0.0, lid=0.2, mouth=0.2)


# ----------------------------------------------------------------- timing and camera
def ev(f, key):
    for s in [f.scene] + f.film.tl["scenes"]:
        for e in s["new_info_events"]:
            if e["what"].startswith(key):
                return e["t"] - f.scene["start"]
    raise KeyError(f"{f.scene['id']}: no event starting '{key}'")


def TT(f):
    return f.scene["start"] + f.time()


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


def cam(f, cx, cy, z, u, push=0.03):
    t = f.time()
    f.cam = Cam(cx=cx + 5 * math.sin(t * 0.37), cy=cy + 3 * math.sin(t * 0.29), zoom=z * (1 + push * ease_in_out(u)))


def scam(f, i, u, cx, cy, z):
    cam(f, cx, cy, z, u, push_of(f, i))


# ----------------------------------------------------------------- poses
SEAT_Y = 720


def stand_pose(x, t, expr=NEUTRAL, lean=0.04, walk=0.0, facing=1, look=None):
    hip = (x, FLOOR - 172 + 2 * math.sin(t * 0.9) + 5 * abs(math.sin(t * 6)) * walk)
    p = Pose(hip=hip, facing=facing, expr=expr, lean=lean + 0.02 * math.sin(t * 0.8), look=look or (facing, 0.3))
    st = 26 * math.sin(t * 6) * walk
    p.foot_near = (hip[0] + facing * 14 + st, FLOOR)
    p.foot_far = (hip[0] - facing * 12 - st, FLOOR)
    return p


def sit_pose(x, t, expr=NEUTRAL, facing=1, lean=0.22, look=None):
    p = Pose(hip=(x, SEAT_Y - 4 + 1.2 * math.sin(t * 0.8)), facing=facing, sitting=True, expr=expr,
             lean=lean + 0.02 * math.sin(t * 0.7), look=look or (facing, 0.8))
    p.foot_near, p.foot_far = seated(p.hip, FLOOR, facing)
    return p


def chair(f, x, facing=1, name="chair"):
    c = f.c
    lined(c, R(x - 40, SEAT_Y, 80, 14), r=4)
    for lx in (x - 30, x + 30):
        c.drawLine(lx, SEAT_Y + 14, lx, FLOOR, P(C.LINE_INK, stroke=4))
    bx = x - facing * 40
    c.drawLine(bx, SEAT_Y, bx, SEAT_Y - 120, P(C.LINE_INK, stroke=5))
    f.solid(name, (x - 40, SEAT_Y, 80, 14))


def ghost(f, p, t, dim=0.0, touch=None, slippers=True):
    GHOST.dim = dim
    out = f.character(GHOST, p, touch=touch or {})
    if slippers:
        rig.slippers(f.c, {"limbs": {"foot_far": p.foot_far, "foot_near": p.foot_near}})
    return out


def reflection(f, rect, draw, a=0.7):
    """Something seen in glass: clipped to the pane, faded."""
    c = f.c
    c.save()
    c.clipRect(R(*rect))
    c.saveLayer(paint=skia.Paint(Alphaf=a))
    draw()
    c.restore()
    c.restore()


# ----------------------------------------------------------------- paper props (top down, world units)
def paper(c, x, y, w, h, a=1.0, col=C.LINE_PAPER, tilt=0.0):
    c.save()
    c.translate(x + w / 2, y + h / 2)
    c.rotate(tilt)
    c.drawRect(R(-w / 2 + 6, -h / 2 + 8, w, h), P(C.STICK_CONTOUR, 0.5 * a))   # its shadow
    c.drawRect(R(-w / 2, -h / 2, w, h), P(col, a))
    c.drawRect(R(-w / 2, -h / 2, w, h), P(C.LINE_INK, a, stroke=2))
    c.restore()


def bird(c, x, y, s=1.0, a=1.0, rough=True, width=3.0):
    """A bird on a wire: the sketch's subject. rough = his scrap line; else the polished reference."""
    ink = P(C.LINE_HAND_INK, a, stroke=width * s)
    c.drawLine(x - 150 * s, y + 40 * s, x + 150 * s, y + 30 * s, ink)            # the wire
    body = skia.Path()
    j = (lambda k: 6 * s * math.sin(k * 2.3)) if rough else (lambda k: 0.0)
    body.moveTo(x - 50 * s, y + j(1))
    body.quadTo(x - 20 * s + j(2), y - 50 * s, x + 30 * s, y - 30 * s + j(3))
    body.quadTo(x + 60 * s, y - 50 * s + j(4), x + 70 * s, y - 34 * s)               # the head
    body.lineTo(x + 92 * s, y - 30 * s)                                            # the beak
    body.lineTo(x + 66 * s, y - 22 * s)
    body.quadTo(x + 40 * s, y + 30 * s + j(5), x - 50 * s, y + j(6))
    c.drawPath(body, ink)
    c.drawLine(x - 50 * s, y, x - 100 * s, y - 16 * s + j(7), ink)                 # the tail
    c.drawCircle(x + 58 * s, y - 36 * s, 4 * s, P(C.LINE_HAND_INK, a))
    for dx in (-6, 12):                                                            # feet on the wire
        c.drawLine(x + dx * s, y + 12 * s, x + dx * s, y + 36 * s, ink)
    if rough:
        c.drawLine(x - 40 * s, y + 6 * s, x + 20 * s, y + 12 * s, P(C.LINE_HAND_INK, 0.5 * a, stroke=2 * s))  # a doubled line
    else:
        for k in range(6):                                                         # the reference's feather shading
            c.drawLine(x - 30 * s + k * 12 * s, y - 20 * s, x - 20 * s + k * 12 * s, y + 8 * s,
                       P(C.LINE_HAND_INK, 0.6 * a, stroke=1.6 * s))


def sketch(c, x, y, s=1.0, a=1.0, pinned=False):
    """The scrap sketch: a torn, slightly crumpled scrap with the rough bird."""
    w, h = 360 * s, 260 * s
    paper(c, x, y, w, h, a, tilt=-4)
    c.save()
    c.translate(x + w / 2, y + h / 2)
    c.rotate(-4)
    bird(c, 0, 0, 0.9 * s, a)
    c.drawLine(-w / 2 + 20, -h / 2 + 30, -w / 2 + 60, -h / 2 + 60, P(C.LINE_INK, 0.4 * a, stroke=1.5))   # a crease
    if pinned:
        c.drawCircle(0, -h / 2 + 14, 8 * s, P(C.LINE_INK, a))
    c.restore()


def flyer(c, x, y, s=1.0, a=1.0, names=False, closed=False):
    """The zine flyer: a 3x3 grid of sample drawings, one empty contribution square; DAY 3 circled."""
    w, h = 420 * s, 560 * s
    paper(c, x, y, w, h, a, col=C.LINE_CARD)
    world.text(c, "ZINE #1", x + w / 2, y + 62 * s, int(44 * s), h=C.STICK_CONTOUR, a=a, align="center")
    cell = 100 * s
    gx, gy = x + (w - 3 * cell - 20 * s) / 2, y + 96 * s
    for r in range(3):
        for k in range(3):
            cx, cy = gx + k * (cell + 10 * s), gy + r * (cell + 10 * s)
            if (r, k) == (1, 1):                                               # the empty square: his
                dash = skia.Paint(AntiAlias=True, Color4f=world.col(C.STICK_CONTOUR, a), Style=skia.Paint.kStroke_Style,
                                  StrokeWidth=3 * s, PathEffect=skia.DashPathEffect.Make([10 * s, 8 * s], 0))
                c.drawRect(R(cx, cy, cell, cell), dash)
                if closed:
                    c.drawRect(R(cx - 6 * s, cy + cell * 0.32, cell + 12 * s, cell * 0.36), P(C.LINE_INK, a))
                    world.text(c, "CLOSED", cx + cell / 2, cy + cell * 0.62, int(26 * s), h=C.LINE_TEXT, a=a,
                               align="center")
                continue
            c.drawRect(R(cx, cy, cell, cell), P(C.LINE_INK, a, stroke=2 * s))
            filled = names and (r, k) == (0, 2)
            if (r * 3 + k) % 2 == 0 or filled:                                 # sample doodles
                c.drawCircle(cx + cell / 2, cy + cell / 2, cell * 0.25, P(C.LINE_HAND_INK, a, stroke=2.5 * s))
            else:
                c.drawLine(cx + 18 * s, cy + cell - 22 * s, cx + cell - 18 * s, cy + 24 * s,
                           P(C.LINE_HAND_INK, a, stroke=2.5 * s))
            if names:                                                          # other names pencilled in
                c.drawLine(cx + 14 * s, cy + cell - 10 * s, cx + cell - 30 * s, cy + cell - 12 * s,
                           P(C.LINE_HAND_INK, a, stroke=2 * s))
            if filled:
                bird(c, cx + cell / 2, cy + cell / 2 - 6 * s, 0.22 * s, a, rough=False, width=4)
    world.text(c, "DUE: DAY 3", x + w / 2, y + h - 52 * s, int(38 * s), h=C.STICK_CONTOUR, a=a, align="center")
    c.drawOval(R(x + w / 2 - 130 * s, y + h - 96 * s, 260 * s, 64 * s), P(C.LINE_HAND_INK, a, stroke=4 * s))


def notebook(c, x, y, w=300, h=220, open_=0.0, diagrams=0, a=1.0):
    if open_ < 0.5:                                                         # closed: pages showing, a label, an elastic
        c.drawRect(R(x + 6, y + 6, w, h), P(C.LINE_PAPER, 0.8 * a))
        lined(c, R(x, y, w, h), r=8, fill=C.LINE_CLOTH, a=a)
        c.drawRect(R(x, y, w * 0.08, h), P(C.LINE_PROP_DARK, a))              # the spine
        lined(c, R(x + w * 0.3, y + h * 0.18, w * 0.5, h * 0.2), r=4, fill=C.LINE_PAPER, a=a)   # the label
        c.drawLine(x + w * 0.85, y - 4, x + w * 0.85, y + h + 4, P(C.STICK_CONTOUR, a, stroke=w * 0.03))  # the elastic
        return
    for k in (0, 1):
        paper(c, x + k * w / 2, y, w / 2, h, a)
    c.drawLine(x + w / 2, y, x + w / 2, y + h, P(C.LINE_INK, a, stroke=3))
    for k in range(diagrams):                                                  # bird diagrams: circles and guide lines
        px, py = x + 30 + (k % 4) * (w / 4 - 6), y + 40 + (k // 4) * 70
        c.drawCircle(px + 20, py, 16, P(C.LINE_HAND_INK, a, stroke=2))
        c.drawLine(px, py + 22, px + 44, py + 16, P(C.LINE_HAND_INK, 0.7 * a, stroke=1.6))


def pencil(c, x, y, ang=-40, L=220, a=1.0):
    r = math.radians(ang)
    ex, ey = x + L * math.cos(r), y + L * math.sin(r)
    c.drawLine(x, y, ex, ey, P(C.LINE_PROP, a, stroke=16))
    c.drawLine(x, y, ex, ey, P(C.LINE_INK, a, stroke=2))
    c.drawLine(x, y, x + 24 * math.cos(r), y + 24 * math.sin(r), P(C.LINE_HAND_INK, a, stroke=8))      # the tip
    return (x + 70 * math.cos(r), y + 70 * math.sin(r))                       # where fingers hold it


def eraser(c, x, y, s=1.0, a=1.0):
    lined(c, R(x - 40 * s, y - 22 * s, 80 * s, 44 * s), r=8 * s, fill=C.LINE_LIGHT_GREY, a=a)
    c.drawRect(R(x - 40 * s, y - 22 * s, 34 * s, 44 * s), P(C.LINE_CLOTH, 0.8 * a))


def card(c, x, y, a=1.0, tilt=0.0):
    paper(c, x, y, 150, 100, a, col=C.LINE_CARD, tilt=tilt)
    c.save()
    c.translate(x + 75, y + 50)
    c.rotate(tilt)
    bird(c, 0, 0, 0.28, a, rough=False, width=5)
    c.restore()


def hand_top(c, x, y, a=1.0, ang=200):
    """A hand seen from above: the cream round end of the line arm coming in from off-frame. ang points from the
    hand towards his shoulder (0 = from the right, 90 = from below, 180 = from the left)."""
    r = math.radians(ang)
    sx, sy = x + 900 * math.cos(r), y + 900 * math.sin(r)
    c.drawLine(x, y, sx, sy, P(C.STICK_CONTOUR, a, stroke=28))
    c.drawLine(x, y, sx, sy, P(C.STICK_CREAM, a, stroke=22))
    c.drawCircle(x, y, 26, P(C.STICK_CREAM, a))
    c.drawCircle(x, y, 26, P(C.STICK_CONTOUR, a, stroke=3))


def ghost_hand_top(c, x, y, a=1.0, ang=-20):
    """Tomorrow-Me's hand from above: his black arm and sleeve, a flat palm and four fingers pressing (not a beam)."""
    r = math.radians(ang)
    ux, uy = math.cos(r), math.sin(r)                      # towards his shoulder
    nx, ny = -uy, ux
    sx, sy = x + 900 * ux, y + 900 * uy
    glow = skia.Paint(AntiAlias=True, Color4f=world.col(C.DEMON_GLOW, 0.7 * a), StrokeWidth=40,
                      Style=skia.Paint.kStroke_Style, ImageFilter=skia.ImageFilters.Blur(12, 12))
    c.drawLine(x, y, sx, sy, glow)
    c.drawLine(x + 90 * ux, y + 90 * uy, sx, sy, P(C.FMM_GHOST, a, stroke=46))       # the sleeve
    c.drawLine(x, y, x + 120 * ux, y + 120 * uy, P(C.FMM_GHOST, a, stroke=26))      # the wrist
    palm = skia.Path()
    palm.addOval(R(x - 38, y - 30, 76, 60))
    c.drawPath(palm, P(C.FMM_GHOST, a))
    for k in (-1.5, -0.5, 0.5, 1.5):                                                  # four fingers, away from him
        bx, by = x - 28 * ux + 14 * k * nx, y - 28 * uy + 14 * k * ny
        c.drawLine(bx, by, bx - 46 * ux, by - 46 * uy, P(C.FMM_GHOST, a, stroke=13))
        c.drawLine(bx, by, bx - 46 * ux, by - 46 * uy, P(C.DEMON_GLOW, 0.9 * a, stroke=2))
    c.drawOval(R(x - 38, y - 30, 76, 60), P(C.DEMON_GLOW, a, stroke=3))


def table_top(f, warm=False, col=C.LINE_FILL, edge=False):
    """The insert background: a desk surface under a lamp; edge = the desk's front edge along the bottom."""
    c = f.c
    c.drawColor(world.col(C.LINE_BG))
    c.drawRect(R(-400, -300, 2700, 1700), P(col))
    for k in range(-4, 40):
        c.drawLine(-400, k * 64, 2300, k * 64 + 30, P(C.LINE_GRIME, 0.25, stroke=1.5))        # the wood grain
    pool_of_light(c, (960, 520), 900, C.LINE_WARM if warm else C.LINE_LIGHT_GREY, 0.18)
    if edge:
        c.drawRect(R(-400, EDGE_Y, 2700, 400), P(C.LINE_BG))
        c.drawLine(-400, EDGE_Y, 2300, EDGE_Y, P(C.LINE_INK, stroke=4))


EDGE_Y = 940


def pool_of_light(c, centre, radius, col, a):
    g = skia.GradientShader.MakeRadial(skia.Point(*centre), radius, [world.col(col, a), world.col(col, a * 0.35),
                                                                      world.col(col, 0.0)], [0.0, 0.45, 1.0])
    c.drawRect(R(-1400, -800, 4800, 2800), skia.Paint(AntiAlias=True, Shader=g))


def floor_line(c):
    c.drawRect(R(-1400, FLOOR, 4800, 600), P(C.FMM_TILE_FILL))
    for j in range(1, 6):
        c.drawLine(-1400, FLOOR + j * 70, 3400, FLOOR + j * 70, P(C.FMM_TILE, stroke=2))
    c.drawLine(-1400, FLOOR, 3400, FLOOR, P(C.LINE_INK, 0.55, stroke=2.5))


def side_sheet(c, x, y, w=150, a=1.0, col=C.LINE_PAPER):
    """A sheet lying on a table top, seen from the side: a thin pale slab."""
    c.drawRect(R(x, y - 5, w, 5), P(col, a))


# ----------------------------------------------------------------- the bedroom
DESK = (560, 640, 700, 24)
B_WIN = (840, 170, 360, 330)
SHELF = (190, 430, 260)
LAMP = (1180, 640)
SEAT_X = 790


def bedroom(f, sunrise=False):
    c = f.c
    c.drawColor(world.col(C.LINE_BG))
    sky = C.LINE_SKY_DAWN if sunrise else C.LINE_SKY_NIGHT
    if sunrise:
        pool_of_light(c, (B_WIN[0] + 180, B_WIN[1] + 200), 1300, C.FIRST_LIGHT, 0.26)
    else:
        pool_of_light(c, (LAMP[0] - 70, LAMP[1] - 120), 760, C.LINE_WARM, 0.20)
    floor_line(c)
    x, y, w, h = B_WIN                                                  # the window
    c.drawRoundRect(R(x, y, w, h), 6, 6, P(C.mix(sky, C.FIRST_LIGHT, 0.45) if sunrise else sky))
    c.drawRoundRect(R(x, y, w, h), 6, 6, P(C.LINE_INK, stroke=3))
    c.drawLine(x + w / 2, y, x + w / 2, y + h, P(C.LINE_INK, stroke=2.5))
    lined(c, R(x - 14, y + h, w + 28, 14), r=4)
    sx, sy, sw = SHELF                                                  # the shelf, the real notebook on it
    c.drawLine(sx, sy, sx + sw, sy, P(C.LINE_INK, stroke=5))
    for k in range(4):
        lined(c, R(sx + 20 + k * 34, sy - 120 + (k % 2) * 14, 28, 120 - (k % 2) * 14), r=3, fill=C.LINE_PROP)
    lined(c, R(sx + 170, sy - 90, 70, 90), r=4, fill=C.LINE_PROP_DARK)              # the notebook
    dx, dy, dw, dh = DESK
    lined(c, R(dx, dy, dw, dh), r=4)
    for lx in (dx + 20, dx + dw - 20):
        c.drawLine(lx, dy + dh, lx, FLOOR, P(C.LINE_INK, stroke=5))
    f.solid("desk", (dx, dy, dw, dh))
    lx, ly = LAMP                                                       # the desk lamp
    c.drawLine(lx, ly, lx + 20, ly - 120, P(C.LINE_INK, stroke=4))
    c.drawLine(lx + 20, ly - 120, lx - 40, ly - 150, P(C.LINE_INK, stroke=4))
    on = not sunrise
    c.drawCircle(lx - 46, ly - 142, 14, P(C.mix(C.LINE_WARM, C.LINE_LIGHT_GREY, 0.7) if on else C.LINE_PROP))


def in_window(f, t, gesture=0.0, smile=0.0, a=0.7, x=None):
    """Tomorrow-Me's reflection in the bedroom window, waist-up, pointing at the shelf when gesture > 0."""
    def draw():
        p = Pose(hip=(x or B_WIN[0] + 230, B_WIN[1] + B_WIN[3] + 20 + 2 * math.sin(t)), facing=-1, expr=NEUTRAL,
                 lean=0.05 + 0.02 * math.sin(t * 0.8), look=(-1, 0.2))
        p.scale = 1.35
        p.foot_near, p.foot_far = (p.hip[0] - 14, p.hip[1] + 168 * p.scale), (p.hip[0] + 12, p.hip[1] + 168 * p.scale)
        k = GHOST.skeleton(p, t)
        if gesture > 0:                                   # the arm out to the shelf, inside the glass
            p.hand_near = lerp((k["sh"][0] - 30, k["sh"][1] + 150), (k["sh"][0] - 190, k["sh"][1] - 10), gesture)
        GHOST.dim = 0.0
        f.character(GHOST, p)
    reflection(f, B_WIN, draw, a)


def desk_items(c, sheet=True, sketch_on=True, flyer_on=True, pencil_up=False, notebook_open=False):
    """The desk top seen from the side: thin slabs for the papers."""
    y = DESK[1]
    if sketch_on:
        side_sheet(c, 900, y, 120, col=C.LINE_PAPER)
    if flyer_on:
        side_sheet(c, 1030, y, 110, col=C.LINE_CARD)
    if sheet:
        side_sheet(c, 860, y - 1, 170)
    if notebook_open:
        c.drawRect(R(680, y - 10, 150, 10), P(C.LINE_PAPER))
        c.drawLine(755, y - 14, 755, y, P(C.LINE_INK, stroke=2))


def seated_hero(f, t, expr, look=None, touch=None, lean=0.22):
    chair(f, SEAT_X)
    p = sit_pose(SEAT_X, t, expr, look=look, lean=lean)
    return f.character(HERO, p, touch=touch or {}), p


def desk_point(x):
    return (x, DESK[1] - 8)


# ----------------------------------------------------------------- ACT I
def s1(f):
    """Insert: the scrap sketch; the flyer slides in beside it. Close: he looks, smiles, a clean sheet, pencil up."""
    i, ts, u = shot(f)
    t = f.time()
    if i == 0:
        f.cam = Cam(cx=960, cy=540, zoom=1.0 * (1 + 0.03 * ease_in_out(u)))
        table_top(f, warm=True)
        c = f.c
        sketch(c, 300, 330)
        slide = win(t, 0.2, 1.3)
        fx = 1500 - 520 * slide
        flyer(c, fx, 230, 1.0)
        if slide < 1.0:
            hand_top(c, fx + 380, 520, ang=-10)                        # his hand slides it in
        if t > ev(f, "the empty contribution square"):                 # the empty square, picked out
            pool_of_light(c, (fx + 210, 400), 200, C.LINE_LIGHT_GREY, 0.18 * win(t, 1.6, 2.2))
        return
    scam(f, i, u, 900, 560, 1.9)
    with f.layer(1.0):
        bedroom(f)
        desk_items(f.c, sheet=t > ev(f, "a clean sheet"))
        look_t, smile_t, up_t = ev(f, "he looks from"), ev(f, "he smiles"), ev(f, "the pencil goes up")
        expr = blend(NEUTRAL, SMILE, win(t, smile_t, smile_t + 0.5))
        look = (1, 0.9) if int((t - look_t) * 1.2) % 2 == 0 else (1, 0.6)
        if t > up_t:
            hand = (SEAT_X + 130, DESK[1] - 70 * win(t, up_t, up_t + 0.6) - 8)
            pencil(f.c, hand[0] - 6, hand[1] + 30, ang=-70, L=60)
            seated_hero(f, t, expr, look=(1, 0.8), touch={"hand_near": hand})
        else:
            seated_hero(f, t, expr, look=look, touch={"hand_near": desk_point(SEAT_X + 120)})


def s2(f):
    """Over his shoulder: the dark window. Tomorrow-Me's reflection, waist-up, points at the notebook on the shelf."""
    i, ts, u = shot(f)
    t = f.time()
    scam(f, i, u, 860, 430, 1.55)
    with f.layer(1.0):
        bedroom(f)
        appear = win(t, ev(f, "Tomorrow-Me's reflection") - 0.4, ev(f, "Tomorrow-Me's reflection") + 0.4)
        in_window(f, t, gesture=win(t, ev(f, "he gestures"), ev(f, "he gestures") + 0.6), a=0.75 * appear)
        desk_items(f.c)
        hand = (SEAT_X + 130, DESK[1] - 70)
        pencil(f.c, hand[0] - 6, hand[1] + 30, ang=-70, L=60)
        seated_hero(f, t, blend(SMILE, UNEASY, win(t, 12.4 - 11, 13.4 - 11)), look=(1, -0.6),
                    touch={"hand_near": hand})


def s3(f):
    """Three inserts (notebook straightened, paper squared, pencil sharpened); pencil down, notebook open."""
    i, ts, u = shot(f)
    t = f.time()
    if i == 0:
        f.cam = Cam(cx=960, cy=540, zoom=1.0)
        table_top(f, warm=True, edge=True)
        c = f.c
        k = 0 if t < ev(f, "the paper squared") else (1 if t < ev(f, "the pencil sharpened") else 2)
        t0 = [ev(f, "the crooked notebook"), ev(f, "the paper squared"), ev(f, "the pencil sharpened")][k]
        uu = win(t, t0 + 0.2, t0 + 1.6)
        if k == 0:                                                     # crooked -> square to the desk edge
            c.save()
            c.translate(960, EDGE_Y - 40 - 200)
            c.rotate(-18 * (1 - uu))
            notebook(c, -280, -200, 560, 400)
            c.restore()
            hand_top(c, 1240 - 20 * (1 - uu), 560 - 90 * (1 - uu), ang=-10)
        elif k == 1:                                                   # the sheet squared to the desk edge
            paper(c, 640, EDGE_Y - 40 - 640, 640, 640, tilt=-12 * (1 - uu))
            c.drawLine(640, EDGE_Y - 34, 1280, EDGE_Y - 34, P(C.LINE_LIGHT_GREY, 0.5 * uu, stroke=2))
            hand_top(c, 1280, 560, ang=-10)
            hand_top(c, 640, 560, ang=190)
        else:
            paper(c, 520, 180, 640, 640)
            spin = (t - t0) * 400
            pencil(c, 1000, 520, ang=180 + 8 * math.sin(math.radians(spin)), L=420)
            lined(c, R(940, 490, 80, 60), r=10, fill=C.LINE_PROP)                    # the sharpener
            hand_top(c, 1020, 560, ang=-30)
            hand_top(c, 1500, 520, ang=-5)
            for n in range(int(win(t, ev(f, "shavings"), ev(f, "shavings") + 1.2) * 9)):   # shavings on the sheet
                c.drawCircle(900 - n * 34, 600 + (n % 3) * 30, 7, P(C.LINE_GRIME))
        return
    scam(f, i, u, 860, 470, 1.6)
    with f.layer(1.0):
        bedroom(f)
        smile = win(t, ev(f, "Tomorrow-Me smiles"), ev(f, "Tomorrow-Me smiles") + 0.5)
        in_window(f, t, a=0.7)
        nb = t > ev(f, "he opens the notebook")
        desk_items(f.c, notebook_open=nb)
        down = ev(f, "he puts the pencil down")
        if t < down + 0.4:
            hand = lerp((SEAT_X + 130, DESK[1] - 70), desk_point(SEAT_X + 150), win(t, down - 0.2, down + 0.3))
        else:
            hand = desk_point(760 if nb else SEAT_X + 120)
        expr = blend(SMILE, BUSY, win(t, down, down + 0.6))
        seated_hero(f, t, expr, look=(1, 0.9) if not nb else (-1, 0.8), touch={"hand_near": hand})
        if smile > 0:
            pool_of_light(f.c, (B_WIN[0] + 190, B_WIN[1] + 230), 160, C.DEMON_GLOW, 0.10 * smile)


# ----------------------------------------------------------------- the studio
BOARD = (420, 210, 760, 420)


def studio(f, door=False, light=1.0):
    """The shared studio: a long wall, high windows, the noticeboard, a door at left."""
    c = f.c
    c.drawColor(world.col(C.LINE_BG))
    pool_of_light(c, (900, 150), 1500, C.LINE_SKY_DAY, 0.18 * light)
    floor_line(c)
    for k in range(4):                                                  # high windows
        lined(c, R(100 + k * 460, 60, 300, 120), r=4, fill=C.LINE_SKY_DAWN)
    if door:
        lined(c, R(-80, 420, 200, FLOOR - 420), r=6, fill=C.LINE_FILL)


def noticeboard(c, names=False, closed=False, s=1.0):
    x, y, w, h = BOARD
    lined(c, R(x, y, w, h), r=6, fill=C.LINE_GRIME)
    for k in range(5):                                                  # other notices
        c.drawRect(R(x + 30 + k * 140, y + 30 + (k % 2) * 40, 100, 130), P(C.LINE_PAPER, 0.55))
    flyer(c, x + 280, y + 90, 0.55, names=names, closed=closed)


def s4(f):
    """Day 2: the studio door; the noticeboard; the flyer: other names in the other squares, one already drawn."""
    i, ts, u = shot(f)
    t = f.time()
    if i == 1:
        f.cam = Cam(cx=960, cy=540, zoom=1.0 * (1 + 0.03 * ease_in_out(u)))
        f.c.drawColor(world.col(C.LINE_BG))
        f.c.drawRect(R(-400, -300, 2700, 1700), P(C.LINE_GRIME))
        pool_of_light(f.c, (960, 520), 900, C.LINE_LIGHT_GREY, 0.18)
        flyer(f.c, 750, 200, 1.25, names=True)
        if t > ev(f, "one square already filled"):
            pool_of_light(f.c, (1160, 380), 170, C.LINE_LIGHT_GREY, 0.2)
        title_overlay(f)
        return
    scam(f, i, u, 820, 520, 1.0)
    with f.layer(1.0):
        studio(f, door=True)
        noticeboard(f.c, names=True)
        x = 60 + 560 * win(t, 0.4, 3.6)
        f.character(HERO, stand_pose(x, t, UNEASY if t > 2 else NEUTRAL, walk=1.0 if t < 3.6 else 0.0,
                                     look=(1, -0.5) if t > 1.4 else None))
    title_overlay(f)


def title_overlay(f):
    ov = f.scene.get("title_overlay")
    if not ov:
        return
    tt = TT(f) - ov["t"]
    a = clamp(tt / 0.25) * clamp((ov["dur"] - tt) / 0.4)
    if a > 0:
        f.c.drawRect(R(-2000, -2000, C.W + 4000, C.H + 4000), P(C.LINE_BG, 0.55 * a))
        world.text(f.c, f.film.tl["title"], C.W / 2, C.H / 2 + 40, 140, a=a, align="center")


TABLE = (980, 640, 620, 24)


def studio_table(f, x=TABLE[0], w=TABLE[2], name="table"):
    c = f.c
    lined(c, R(x, TABLE[1], w, TABLE[3]), r=4)
    for lx in (x + 20, x + w - 20):
        c.drawLine(lx, TABLE[1] + TABLE[3], lx, FLOOR, P(C.LINE_INK, stroke=5))
    f.solid(name, (x, TABLE[1], w, TABLE[3]))


def s5(f):
    """The Imperfect Starter draws a rough line, corrects it, keeps going; his tidy sketchbook against her page."""
    i, ts, u = shot(f)
    t = f.time()
    if i == 0:
        scam(f, i, u, 1260, 560, 1.7)
        with f.layer(1.0):
            studio(f)
            studio_table(f)
            side_sheet(f.c, 1220, TABLE[1], 200)
            chair(f, 1150, name="her chair")
            stroke = 30 * math.sin(t * 3) if t < ev(f, "she corrects") or t > ev(f, "and keeps going") else 0
            p = sit_pose(1150, t, BUSY, lean=0.3)
            f.character(STARTER, p, touch={"hand_near": (1270 + stroke, TABLE[1] - 8)})
            bun(f.c, STARTER, p, t)
        return
    f.cam = Cam(cx=960, cy=540, zoom=1.0 * (1 + 0.03 * ease_in_out(u)))
    table_top(f)
    c = f.c
    shut = win(t, ev(f, "he closes it"), ev(f, "he closes it") + 0.5)
    paper(c, 1180, 120, 520, 400, a=0.75)                                      # her page, beyond: rough lines
    for k in range(7):
        c.drawLine(1220 + k * 60, 200 + 30 * math.sin(k), 1300 + k * 50, 420 - 20 * math.cos(k * 1.7),
                   P(C.LINE_HAND_INK, 0.7, stroke=3))
    if shut < 1:                                                               # his sketchbook: neat boxes, nothing drawn
        notebook(c, 260, 360, int(640 * (1 - 0.5 * shut)), 420, open_=1.0)
        for r in range(3):
            for k in range(2):
                c.drawRect(R(300 + k * 150, 400 + r * 120, 120, 90), P(C.LINE_INK, stroke=1.5))
    else:
        notebook(c, 260, 360, 320, 420)
    hand_top(c, 600, 820, ang=60)


# ----------------------------------------------------------------- the reference nook
CABINET = (1240, 250, 360, 420)


def nook(f, lamp=1.0):
    c = f.c
    c.drawColor(world.col(C.LINE_BG))
    pool_of_light(c, (760, 300), 900, C.LINE_LIGHT_GREY, 0.16 * lamp)
    floor_line(c)
    for r in range(4):                                                   # shelves of art books
        y = 180 + r * 130
        c.drawLine(180, y, 1080, y, P(C.LINE_INK, stroke=4))
        for k in range(14):
            lined(c, R(196 + k * 62, y - 104 + (k * 7) % 20, 50, 104 - (k * 7) % 20), r=3, fill=C.LINE_PROP)
    x, y, w, h = CABINET                                                 # the glass cabinet
    lined(c, R(x, y, w, h), r=4, fill=C.LINE_FILL_COOL)
    c.drawLine(x + w / 2, y, x + w / 2, y + h, P(C.LINE_INK, stroke=2))
    for k in range(3):
        c.drawLine(x + 40 + k * 90, y + 30, x + 10 + k * 90, y + 110, P(C.LINE_LIGHT_GREY, 0.25, stroke=3))   # glare
    lined(c, R(x, y + h, w, FLOOR - y - h), r=2, fill=C.LINE_PROP_DARK)


def in_cabinet(f, t, nod=0.0, a=0.65, recede=0.0, rect=CABINET):
    def draw():
        x, y, w, h = rect
        p = Pose(hip=(x + w * 0.5, y + h + 40 + 160 * recede), facing=-1, expr=NEUTRAL,
                 lean=0.03 + 0.05 * math.sin(nod * math.pi * 2), look=(-1, 0.2 + 0.4 * math.sin(nod * math.pi)))
        p.scale = 0.9 * (1 - 0.3 * recede)
        p.foot_near, p.foot_far = (p.hip[0] - 14, p.hip[1] + 168 * p.scale), (p.hip[0] + 12, p.hip[1] + 168 * p.scale)
        GHOST.dim = 0.3 * recede
        f.character(GHOST, p)
    reflection(f, rect, draw, a * (1 - 0.8 * recede))


def s6(f):
    """He opens an art book on a polished bird; close: the polished bird, then his rough one; the sketch slid away."""
    i, ts, u = shot(f)
    t = f.time()
    if i == 1:
        f.cam = Cam(cx=960, cy=540, zoom=1.0)
        table_top(f)
        c = f.c
        paper(c, 180, 220, 760, 560)                                           # the book's page: the polished bird
        bird(c, 560, 500, 1.6, rough=False, width=4)
        rough_in = win(t, ev(f, "his rough bird") - 0.4, ev(f, "his rough bird"))
        under = win(t, ev(f, "he slides his sketch"), ev(f, "he slides his sketch") + 0.8)
        if rough_in > 0:
            sx = 1000 + 400 * (1 - rough_in) + 500 * under
            sketch(c, sx, 340, 1.4 * (1 - 0.3 * under))
            hand_top(c, sx + 420, 520, ang=-10)
        if under > 0:
            notebook(c, 1100, 260, 640, 460, a=win(t, 4.0, 4.6))
        return
    scam(f, i, u, 640, 520, 1.4)
    with f.layer(1.0):
        nook(f)
        studio_table(f, x=420, w=520, name="nook table")
        book = (560, TABLE[1])
        c = f.c
        opened = win(t, 0.3, 1.2)
        lined(c, R(book[0], book[1] - 14, 220, 14), r=2, fill=C.LINE_PAPER)
        if opened > 0:
            c.drawLine(book[0] + 110, book[1] - 14, book[0] + 110, book[1] - 14 - 60 * (1 - opened),
                       P(C.LINE_PAPER, stroke=6))
        f.character(HERO, stand_pose(420, t, BUSY if t < 3 else SMALL, lean=0.3, look=(1, 0.9)),
                    touch={"hand_near": (book[0] + 40, book[1] - 16)})


def s7(f):
    """Cards slide into rows; the notebook fills with diagrams; in the cabinet glass Tomorrow-Me nods; one more card."""
    i, ts, u = shot(f)
    t = f.time()
    if i == 0:
        f.cam = Cam(cx=960, cy=540, zoom=1.0 * (1 + 0.03 * ease_in_out(u)))
        table_top(f)
        c = f.c
        n = int(2 + 14 * win(t, 0.0, 5.0))
        for k in range(n):
            card(c, 140 + (k % 8) * 170, 140 + (k // 8) * 130)
        notebook(c, 300, 520, 900, 380, open_=1.0, diagrams=int(14 * win(t, 3.4, 6.0)))
        hand_top(c, 140 + ((n - 1) % 8) * 170 + 75, 190 + ((n - 1) // 8) * 130, ang=80)
        return
    scam(f, i, u, 1200, 500, 1.5)
    with f.layer(1.0):
        nook(f)
        nod = win(t, ev(f, "he nods"), ev(f, "he nods") + 1.0)
        in_cabinet(f, t, nod=nod)
        studio_table(f, x=420, w=520, name="nook table")
        for k in range(6):
            side_sheet(f.c, 470 + k * 70, TABLE[1], 60, col=C.LINE_CARD)
        pick = win(t, ev(f, "one more card"), ev(f, "one more card") + 0.8)
        hand = lerp((880, TABLE[1] - 8), (900, TABLE[1] - 90), pick)
        f.character(HERO, stand_pose(800, t, BUSY, lean=0.3, look=(1, 0.8 - 1.2 * nod)),
                    touch={"hand_near": hand})
        if pick > 0:
            f.c.drawRect(R(hand[0] - 30, hand[1] - 50, 60, 44), P(C.LINE_CARD))


# ----------------------------------------------------------------- the worktable
WT = (520, 640, 900, 24)
WT_SEAT = 820
GHOST_SEAT = 1080
PINNED = (1300, 200)
PRESS_X = 1540


def worktable(f, starter=True, assembler=True, light=1.0, day=True):
    c = f.c
    c.drawColor(world.col(C.LINE_BG))
    pool_of_light(c, (960, 260), 1100, C.LINE_LIGHT_GREY if day else C.LINE_SKY_DUSK, 0.18 * light)
    lx = 960                                                            # the hanging lamp
    c.drawLine(lx, -200, lx, 230, P(C.LINE_INK, stroke=3))
    c.drawArc(R(lx - 60, 220, 120, 70), 180, 180, True, P(C.LINE_PROP))
    floor_line(c)
    if starter:                                                         # her drawing pinned up behind
        sketch(c, PINNED[0], PINNED[1], 0.7, pinned=True)
    x, y, w, h = WT
    lined(c, R(x, y, w, h), r=4)
    for lxx in (x + 20, x + w - 20):
        c.drawLine(lxx, y + h, lxx, FLOOR, P(C.LINE_INK, stroke=5))
    f.solid("worktable", (x, y, w, h))


def press(c, x=PRESS_X, y=WT[1], down=0.0):
    lined(c, R(x - 70, y - 30, 140, 30), r=3, fill=C.LINE_PROP)
    c.drawLine(x, y - 30, x, y - 160, P(C.LINE_INK, stroke=8))
    lined(c, R(x - 60, y - 70 + 36 * down, 120, 18), r=3, fill=C.LINE_PROP_DARK)
    c.drawLine(x, y - 160, x + 80, y - 190 + 30 * down, P(C.LINE_INK, stroke=6))


def assembler_at_press(f, t, work=0.0):
    c = f.c
    lined(c, R(PRESS_X - 90, WT[1], 180, 24), r=4)
    c.drawLine(PRESS_X - 70, WT[1] + 24, PRESS_X - 70, FLOOR, P(C.LINE_INK, stroke=5))
    c.drawLine(PRESS_X + 70, WT[1] + 24, PRESS_X + 70, FLOOR, P(C.LINE_INK, stroke=5))
    f.solid("press bench", (PRESS_X - 90, WT[1], 180, 24))
    down = abs(math.sin(t * 1.6)) * work
    press(c, down=down)
    f.character(ASSEMBLER, stand_pose(PRESS_X + 170, t, BUSY, facing=-1, lean=0.25, look=(-1, 0.7)),
                touch={"hand_far": (PRESS_X + 80, WT[1] - 190 + 30 * down)})


def ghost_seat(f, t, expr_dim=0.0, hand=None, lean=0.2, back=0.0):
    x = GHOST_SEAT + 160 * back                                   # STOP C fix 5: he slides his chair away
    chair(f, x, facing=-1, name="his chair")
    p = sit_pose(x, t, NEUTRAL, facing=-1, lean=lean, look=(-1, 0.6))
    ghost(f, p, t, dim=expr_dim, touch={"hand_near": hand} if hand else None)
    return p


def wt_hero(f, t, expr, hand=None, look=None, lean=0.24, hand_far=None):
    chair(f, WT_SEAT)
    p = sit_pose(WT_SEAT, t, expr, look=look, lean=lean)
    touch = {}
    if hand:
        touch["hand_near"] = hand
    if hand_far:
        touch["hand_far"] = hand_far
    return f.character(HERO, p, touch=touch), p


def wt_point(x):
    return (x, WT[1] - 8)


def s8(f):
    """The worktable: the Starter's drawing pinned up, the Assembler stacks pages; one line, erased; cards rearranged."""
    i, ts, u = shot(f)
    t = f.time()
    line_t, erase_t = ev(f, "one line"), ev(f, "he erases it")
    if i == 2:
        f.cam = Cam(cx=960, cy=540, zoom=1.0 * (1 + 0.03 * ease_in_out(u)))
        table_top(f)
        c = f.c
        paper(c, 500, 180, 760, 620)
        left = 1 - win(t, erase_t + 0.2, erase_t + 1.4)
        if left > 0:
            c.drawLine(640, 520, 640 + 400 * left, 470, P(C.LINE_HAND_INK, stroke=5))
        rub = t < erase_t + 1.6
        if rub:
            eraser(c, 640 + 400 * left + 30 * math.sin(t * 14), 480, 1.4)
            hand_top(c, 700 + 400 * left + 30 * math.sin(t * 14), 520, ang=-30)
        for k in range(6):                                                   # the cards, rearranged
            shift = win(t, ev(f, "and rearranges them"), ev(f, "and rearranges them") + 1.2)
            card(c, 1320 + 60 * math.sin(k + shift * 3), 100 + k * 140 + 30 * shift * ((k % 2) * 2 - 1))
        if not rub:
            hand_top(c, 1400, 500, ang=-10)
        return
    if i == 0:
        scam(f, i, u, 1000, 470, 1.0)
    else:
        scam(f, i, u, WT_SEAT + 80, 560, 2.0)
    with f.layer(1.0):
        worktable(f)
        assembler_at_press(f, t, work=0.3)
        sat = t >= ev(f, "he sits")
        if sat:
            side_sheet(f.c, WT_SEAT + 60, WT[1], 200)
            stroke = 120 * win(t, line_t, line_t + 0.7) if t < erase_t else 60 + 20 * math.sin(t * 14)
            wt_hero(f, t, blend(BUSY, STALLED, win(t, erase_t, erase_t + 1)), hand=wt_point(WT_SEAT + 90 + stroke),
                    look=(1, 0.9))
        else:
            x = 300 + (WT_SEAT - 300) * win(t, 0.2, ev(f, "he sits"))
            f.character(HERO, stand_pose(x, t, NEUTRAL, walk=1.0, look=(1, 0.3)))


def s9(f):
    """Tomorrow-Me sits in the empty chair beside him, crimson slippers; sets a notebook down; he opens it."""
    i, ts, u = shot(f)
    t = f.time()
    scam(f, i, u, 960, 560, 1.5 if i == 0 else 2.1)
    with f.layer(1.0):
        worktable(f)
        form = win(t, 0.0, 0.8)
        nb_t, open_t = ev(f, "he sets a notebook"), ev(f, "he opens the notebook")
        if t < nb_t + 0.6:
            hand = lerp((GHOST_SEAT - 50, WT[1] - 30), wt_point(WT_SEAT + 160), win(t, nb_t - 0.6, nb_t))
        else:
            hand = None
        settle = win(t, ev(f, "Tomorrow-Me settles back"), ev(f, "Tomorrow-Me settles back") + 0.8)
        if form > 0:
            f.c.saveLayer(paint=skia.Paint(Alphaf=form))
            p = ghost_seat(f, t, hand=hand, lean=0.2 - 0.15 * settle)
            f.c.restore()
        nbx = hand[0] - 70 if hand else WT_SEAT + 90
        if t > open_t:
            f.c.drawRect(R(WT_SEAT + 40, WT[1] - 10, 170, 10), P(C.LINE_PAPER))
        else:
            lined(f.c, R(nbx, WT[1] - 18, 140, 18), r=3, fill=C.LINE_PROP_DARK)
        side_sheet(f.c, WT_SEAT + 230, WT[1], 120)
        wt_hero(f, t, blend(STALLED, BUSY, win(t, open_t, open_t + 0.6)),
                hand=wt_point(WT_SEAT + (110 if t > open_t else 70)), look=(1, 0.9))


def calendar(c, x, y, s, day_k, crossed=0.0, circled=True):
    paper(c, x, y, 420 * s, 520 * s, col=C.LINE_CARD)
    world.text(c, f"DAY {day_k}", x + 210 * s, y + 296 * s, int(112 * s), h=C.STICK_CONTOUR, align="center")
    if circled and day_k == 3:
        c.drawOval(R(x + 40 * s, y + 140 * s, 340 * s, 220 * s), P(C.LINE_HAND_INK, stroke=8 * s))
    if crossed > 0:
        L = 340 * s * crossed
        c.drawLine(x + 40 * s, y + 140 * s, x + 40 * s + L, y + 140 * s + L * 0.65, P(C.LINE_HAND_INK, stroke=10 * s))


def s10(f):
    """The calendar on the noticeboard: days pass; DAY 3 circled, then crossed off; the page turns to DAY 4."""
    i, ts, u = shot(f)
    t = f.time()
    f.cam = Cam(cx=960, cy=540, zoom=1.0 * (1 + 0.03 * ease_in_out(u)))
    f.c.drawColor(world.col(C.LINE_BG))
    f.c.drawRect(R(-400, -300, 2700, 1700), P(C.LINE_GRIME))
    pool_of_light(f.c, (960, 520), 900, C.LINE_LIGHT_GREY, 0.18)
    cross = ev(f, "DAY 3 circled")
    turn = ev(f, "the page turns")
    day = 3 if t < turn else 4                                         # STOP C fix 1: DAY 3 from the first frame
    flip = win(t, turn, turn + 0.4)
    calendar(f.c, 750, 230, 1.0, day, crossed=win(t, cross, cross + 0.6) if day == 3 else 0.0)
    if 0 < flip < 1:
        paper(f.c, 750, 230, 420, 520 * (1 - flip), col=C.LINE_CARD)
    if day == 3 and t >= cross:                                         # the deadline, missed: the empty square beside it
        flyer(f.c, 1260, 340, 0.55)


def printed_page(c, x, y, s=1.0, a=1.0):
    """Edition #1's printed grid: eight squares filled, her bird in hers, and a gap where his square was."""
    w, h = 420 * s, 520 * s
    paper(c, x, y, w, h, a, col=C.LINE_CARD)
    world.text(c, "ZINE #1", x + w / 2, y + 58 * s, int(40 * s), h=C.STICK_CONTOUR, a=a, align="center")
    cell = 110 * s
    gx, gy = x + (w - 3 * cell - 20 * s) / 2, y + 100 * s
    for r in range(3):
        for k in range(3):
            cx, cy = gx + k * (cell + 10 * s), gy + r * (cell + 10 * s)
            if (r, k) == (1, 1):                                          # his square: not there
                continue
            c.drawRect(R(cx, cy, cell, cell), P(C.STICK_CONTOUR, a, stroke=2.5 * s))
            if (r, k) == (0, 2):                                          # her bird, printed
                bird(c, cx + cell / 2, cy + cell / 2 - 8 * s, 0.26 * s, a, rough=True, width=5)
            elif (r * 3 + k) % 2 == 0:
                c.drawCircle(cx + cell / 2, cy + cell / 2, cell * 0.25, P(C.LINE_HAND_INK, a, stroke=3 * s))
            else:
                c.drawLine(cx + 18 * s, cy + cell - 22 * s, cx + cell - 18 * s, cy + 24 * s,
                           P(C.LINE_HAND_INK, a, stroke=3 * s))


def s11(f):
    """Top down, hands only: the Assembler binds edition #1; an open copy shows the grid, her bird, his gap; the stack."""
    i, ts, u = shot(f)
    t = f.time()
    f.cam = Cam(cx=960, cy=540, zoom=1.0 * (1 + 0.03 * ease_in_out(u)))
    table_top(f, col=C.LINE_PROP)
    c = f.c
    open_t, close_t, stack_t = ev(f, "the Starter's bird"), ev(f, "the copy closes"), ev(f, "the stack forms")
    n = int(win(t, 0.0, stack_t + 0.6) * 9)
    for k in range(n):                                                    # the stack, bound copies
        lined(c, R(1380 + k * 3, 700 - k * 14, 380, 260), r=4, fill=C.LINE_CARD)
        world.text(c, "#1", 1400 + k * 3 + 190, 700 - k * 14 + 150, 60, h=C.STICK_CONTOUR, align="center")
    if t < open_t:                                                        # the press coming down on a copy
        lined(c, R(520, 260, 560, 600), r=6, fill=C.LINE_CARD)
        down = abs(math.sin(t * 2.2))
        lined(c, R(500, 200 + 60 * down, 600, 60), r=6, fill=C.LINE_PROP_DARK)
        apron_hand(c, 1120, 230 + 60 * down, ang=-15)
        apron_hand(c, 480, 230 + 60 * down, ang=195)
    else:
        sh = 1 - win(t, close_t, close_t + 0.6)                           # the open copy: two pages, then shut
        if sh > 0.05:
            printed_page(c, 560, 220, 1.05)
            lined(c, R(560 - 440 * sh, 220, 440 * sh, 546), r=4, fill=C.LINE_CARD)
            if sh > 0.9 and t > open_t + 0.8:                             # his square, missing: looked at
                pool_of_light(c, (560 + 220, 220 + 105 + 175), 140, C.LINE_LIGHT_GREY, 0.25)
        else:
            lined(c, R(560, 220, 440, 546), r=4, fill=C.LINE_CARD)
            world.text(c, "#1", 780, 520, 80, h=C.STICK_CONTOUR, align="center")
        apron_hand(c, 560 - 440 * sh, 500, ang=190)
        apron_hand(c, 1010, 500, ang=-10)


def apron_hand(c, x, y, ang=0):
    """The Assembler's hand from above: a rose-brown sleeve (her top), so it is never his."""
    r = math.radians(ang)
    sx, sy = x + 900 * math.cos(r), y + 900 * math.sin(r)
    c.drawLine(x, y, sx, sy, P(C.STICK_CONTOUR, stroke=30))
    c.drawLine(x, y, sx, sy, P(C.STICK_CREAM, stroke=22))
    mx, my = x + 120 * math.cos(r), y + 120 * math.sin(r)
    c.drawLine(mx, my, sx, sy, P(C.LINE_COAT, stroke=40))
    c.drawCircle(x, y, 26, P(C.STICK_CREAM))
    c.drawCircle(x, y, 26, P(C.STICK_CONTOUR, stroke=3))


def s12(f):
    """Day 4: he arrives with a bag of preparation, sees edition #1 and the square CLOSED; he stops."""
    i, ts, u = shot(f)
    t = f.time()
    if i == 0:
        scam(f, i, u, 960, 470, 1.0)
    else:
        scam(f, i, u, 600, 400, 2.1)                                     # his face, the CLOSED square behind him
    with f.layer(1.0):
        worktable(f, light=0.85)
        noticeboard_small(f.c, closed=t > ev(f, "the contribution space"))
        c = f.c
        if i == 0:                                                      # the stack reads in the wide; the close is his face
            for k in range(8):
                lined(c, R(1000, WT[1] - 10 - k * 10, 180, 10), r=2, fill=C.LINE_CARD)
            world.text(c, "EDITION #1", 1090, WT[1] - 100, 30, align="center")
        stop = ev(f, "he stops")
        x = 120 + 520 * win(t, 0.0, stop)
        walking = 1.0 if t < stop else 0.0
        p = stand_pose(x, t, blend(NEUTRAL, STUNNED, win(t, ev(f, "the contribution space"), stop)), walk=walking,
                       look=(1, -0.2))
        hand = (x - 24, p.hip[1] - 10)
        lined(c, R(hand[0] - 70, hand[1], 140, 110), r=12, fill=C.LINE_CLOTH)       # the bag, full
        for k in range(3):
            lined(c, R(hand[0] - 60 + k * 36, hand[1] - 30 + 6 * k, 30, 40), r=2, fill=C.LINE_CARD)
        f.character(HERO, p, touch={"hand_far": hand})
        if t > ev(f, "the contribution space"):                          # the closed square, readable
            pool_of_light(c, (790, 350), 220, C.LINE_LIGHT_GREY, 0.2)


def noticeboard_small(c, closed=False):
    lined(c, R(640, 150, 300, 380), r=6, fill=C.LINE_GRIME)
    flyer(c, 660, 165, 0.62, names=True, closed=closed)


def s13(f):
    """Overhead: the bag opened; notebooks and cards come out; the scrap sketch at the bottom. His face. The #2 sheet."""
    i, ts, u = shot(f)
    t = f.time()
    found = ev(f, "at the bottom")
    if i == 0:
        f.cam = Cam(cx=960, cy=540, zoom=1.0 * (1 + 0.03 * ease_in_out(u)))
        table_top(f, col=C.LINE_PROP_DARK)
        c = f.c
        lined(c, R(600, 300, 720, 520), r=60, fill=C.LINE_CLOTH)              # the open bag, from above
        for side in (-1, 1):                                                  # its two handles
            c.drawArc(R(860 + side * 120 - 70, 200, 140, 180), 180, 180, False, P(C.LINE_CLOTH, stroke=16))
        c.drawOval(R(660, 380, 600, 360), P(C.LINE_BG))                       # the mouth, open
        for k in range(24):                                                   # the zip's teeth round it
            a = 2 * math.pi * k / 24
            zx, zy = 960 + 312 * math.cos(a), 560 + 192 * math.sin(a)
            c.drawLine(zx - 5, zy, zx + 5, zy, P(C.LINE_LIGHT_GREY, 0.8, stroke=3))
        lined(c, R(960 + 300, 540, 30, 60), r=6, fill=C.LINE_LIGHT_GREY)      # the zip pull
        n_nb = int(win(t, ev(f, "notebooks come out") - 0.4, found - 0.4) * 5)
        for k in range(n_nb):                                                 # notebooks piled beside the bag
            c.save()
            c.translate(330 - (k % 2) * 40, 260 + k * 120)
            c.rotate(-12 + 9 * k)
            notebook(c, -140, -90, 280, 180)
            c.restore()
        n_c = int(win(t, ev(f, "reference cards"), found) * 10)
        for k in range(n_c):
            card(c, 1360 + (k % 2) * 180, 60 + (k // 2) * 160, tilt=(k * 13) % 20 - 10)
        if t > found - 0.3:
            lift = win(t, ev(f, "he lifts it"), ev(f, "he lifts it") + 0.8)
            sketch(c, 780, 420 - 60 * lift, 1.0, a=win(t, found - 0.3, found + 0.3))
            hand_top(c, 1120, 560 - 60 * lift, ang=-20)
        else:
            hand_top(c, 960, 640, ang=80)
        return
    scam(f, i, u, WT_SEAT + 120, 520, 2.1)
    with f.layer(1.0):
        worktable(f, light=0.7)
        c = f.c
        sheet_t = ev(f, "the Assembler sets a blank sheet")
        if t >= sheet_t - 1.2:                                           # the Assembler brings the #2 sheet
            ax = 1500 - 360 * win(t, sheet_t - 1.2, sheet_t)
            pa = stand_pose(ax, t, CALM, facing=-1, lean=0.25, walk=1.0 if t < sheet_t else 0.0)
            put = wt_point(WT_SEAT + 160)
            f.character(ASSEMBLER, pa, touch={"hand_near": put if t >= sheet_t else (ax - 90, pa.hip[1] - 20)})
            sx = put[0] - 20 if t >= sheet_t else ax - 150
            sy = put[1] + 4 if t >= sheet_t else pa.hip[1] - 20
            side_sheet(c, sx, sy, 160)
            if t >= sheet_t:
                lined(c, R(sx + 110, sy - 60, 60, 46), r=4, fill=C.LINE_PAPER)    # the #2 tag, stood up so it reads
                world.text(c, "#2", sx + 140, sy - 24, 30, h=C.STICK_CONTOUR, align="center")
        sits = ev(f, "he sits")
        if t >= sits:
            wt_hero(f, t, EMPTY, hand=wt_point(WT_SEAT + 100), look=(1, 0.9))
        else:
            p = stand_pose(WT_SEAT - 60, t, EMPTY, lean=0.15, look=(1, 0.8))
            sx = WT_SEAT + 30
            lined(c, R(sx - 40, WT[1] - 40, 160, 32), r=4, fill=C.LINE_PAPER)      # the old sketch, held
            f.character(HERO, p, touch={"hand_near": (sx, WT[1] - 30)})


# ----------------------------------------------------------------- ACT III
def drawing_insert(f, line=1.0, more=0.0, fresh_over=0.0, eraser_at=None, eraser_hold=0.0, ghost_push=0.0,
                   hand=None, finished=0.0, light_shift=0.0, warm=False):
    """Top down: the old sketch (left), the #2 sheet with his flawed line (centre); the eraser; Tomorrow-Me's sheet."""
    c = f.c
    table_top(f, warm=warm)
    if light_shift:
        pool_of_light(c, (400 + 1100 * light_shift, 500), 600, C.LINE_LIGHT_GREY, 0.2)
    sketch(c, 70, 330, 0.95)
    paper(c, 560, 150, 760, 760)
    world.text(c, "#2", 1270, 200, 34, h=C.LINE_HAND_INK, align="right")
    if line > 0:                                                            # the flawed first line: a wobble, a doubled bit
        path = skia.Path()
        path.moveTo(660, 620)
        for k in range(1, 21):
            u = k / 20 * line
            path.lineTo(660 + 420 * u, 620 - 90 * u + 10 * math.sin(u * 9))
        c.drawPath(path, P(C.LINE_HAND_INK, stroke=5))
        if line >= 1:
            c.drawLine(840, 560, 900, 566, P(C.LINE_HAND_INK, 0.6, stroke=4))
    if more > 0:                                                            # drawn past it: the bird grows on the sheet
        c.save()
        c.clipRect(R(560, 150, 760 * min(1.0, 0.2 + more), 760))
        bird(c, 950, 480, 1.7 * (0.6 + 0.4 * finished), rough=True, width=3.2)
        c.restore()
    if fresh_over > 0:                                                      # Tomorrow-Me's fresh sheet slid over the mark
        paper(c, 560 + 760 * (1 - fresh_over), 170, 760, 740)
        ghost_hand_top(c, 1320 + 760 * (1 - fresh_over), 520, ang=-10)
    if eraser_at:                                                           # the eraser lies beside: never under the sheet
        eraser(c, *eraser_at, 1.5)
    if ghost_push > 0 and eraser_at:
        ghost_hand_top(c, eraser_at[0] + 70, eraser_at[1], ang=-10)
    if hand:
        hand_top(c, hand[0], hand[1], ang=hand[2] if len(hand) > 2 else 90)


def s14(f):
    """The turn: one rough line; his hand to the eraser; Tomorrow-Me slides a fresh sheet over it; a notebook."""
    i, ts, u = shot(f)
    t = f.time()
    line_u = win(t, ev(f, "he begins"), ev(f, "one rough line") + 0.6)
    slide = win(t, ev(f, "Tomorrow-Me slides"), ev(f, "Tomorrow-Me slides") + 1.2)
    if i in (0, 1):
        f.cam = Cam(cx=960, cy=540, zoom=(1.0 if i == 0 else 1.05) * (1 + push_of(f, i) * ease_in_out(u)))
        reach = win(t, ev(f, "his hand reaches"), ev(f, "his hand reaches") + 0.8)
        er = (1430, 760)
        tip = (660 + 420 * line_u, 620 - 90 * line_u + 60)
        hand = (lerp(tip, (er[0] - 60, er[1]), reach) + (100,)) if t < ev(f, "his hand reaches") + 0.8 or slide == 0 \
            else (er[0] - 60, er[1], 100)
        f.villain_anchor = (900, 1000)                    # his line in the dark band under the sheets
        drawing_insert(f, line=line_u, eraser_at=er, fresh_over=slide, hand=hand)
        if t < ev(f, "his hand reaches"):
            pencil(f.c, tip[0], tip[1] - 60, ang=-60, L=200)
        return
    scam(f, i, u, 950, 560, 2.0)
    with f.layer(1.0):
        worktable(f)
        c = f.c
        side_sheet(c, WT_SEAT + 60, WT[1], 220)
        side_sheet(c, WT_SEAT + 64, WT[1] - 3, 220, col=C.LINE_LIGHT_GREY)
        nb = ev(f, "the notebook placed")
        hand = lerp((GHOST_SEAT - 50, WT[1] - 30), wt_point(WT_SEAT + 260), win(t, nb - 0.8, nb)) if t < nb + 0.8 else None
        ghost_seat(f, t, hand=hand)
        lined(c, R(WT_SEAT + 190, WT[1] - 18, 140, 18), r=3, fill=C.LINE_PROP_DARK) if t >= nb else None
        wt_hero(f, t, TORN, hand=wt_point(WT_SEAT + 150), look=(1, 0.9))


def s15(f):
    """The peak: he pulls the fresh sheet away, picks up the eraser, holds it over the line... puts it down; draws on."""
    i, ts, u = shot(f)
    t = f.time()
    pull, pick, hold = ev(f, "he pulls the fresh"), ev(f, "picks up the eraser"), ev(f, "holds it over")
    down, push, draw = ev(f, "he puts it down"), ev(f, "Tomorrow-Me pushes"), ev(f, "he draws past")
    fresh = 1 - win(t, pull, pull + 1.0)
    rest = (1430, 760)
    over = (860, 560)
    if t < pick:
        er, hand = rest, (1500 - 200 * fresh, 600, 70)
    elif t < down:
        er = lerp(rest, over, win(t, pick, hold))
        er = (er[0], er[1] - 12 * math.sin(max(0, t - hold) * 2.0))           # hovering, a small tremor
        hand = (er[0] + 30, er[1] + 30, 80)
    else:
        er = lerp(over, (1180, 800), win(t, down, down + 0.8))
        if t > push:
            er = lerp(er, (1000, 720), win(t, push, push + 1.0))              # pushed back towards him
        hand = (er[0] + 30, er[1] + 30, 80) if t < down + 0.8 else (1000 + 200 * win(t, draw, draw + 1.5), 600, 100)
    f.cam = Cam(cx=960 if i == 0 else 980, cy=540 if i == 0 else 600,
                zoom=(1.0 if i == 0 else 1.2) * (1 + push_of(f, i) * ease_in_out(u)))
    drawing_insert(f, line=1.0, more=win(t, draw, draw + 2.0) * 0.4, fresh_over=fresh, eraser_at=er,
                   ghost_push=win(t, push - 0.3, push) * (1 - win(t, push + 1.2, push + 1.6)), hand=hand)
    if t > draw:
        pencil(f.c, hand[0] - 40, hand[1] - 60, ang=-60, L=200)


def s16(f):
    """The light moves across the paper; the last details; the page complete; Tomorrow-Me's glow dims."""
    i, ts, u = shot(f)
    t = f.time()
    if i == 0:
        f.cam = Cam(cx=960, cy=540, zoom=1.05)
        drawing_insert(f, line=1.0, more=0.4 + 0.3 * win(t, 0, 2.0), light_shift=win(t, 0, 2.0),
                       hand=(1100, 620, 100))
        return
    scam(f, i, u, 960, 560, 2.0)
    with f.layer(1.0):
        worktable(f, day=False)
        c = f.c
        side_sheet(c, WT_SEAT + 60, WT[1], 220)
        dim = win(t, ev(f, "Tomorrow-Me's glow dims"), ev(f, "Tomorrow-Me's glow dims") + 1.2)
        f.c.saveLayer(paint=skia.Paint(Alphaf=1 - 0.5 * dim))         # fades to half, slides back, the smirk flat
        ghost_seat(f, t, expr_dim=dim, lean=0.05 - 0.1 * dim, back=dim)
        f.c.restore()
        lift = win(t, ev(f, "the pencil lifts"), ev(f, "the pencil lifts") + 0.5)
        hand = (WT_SEAT + 150, WT[1] - 8 - 50 * lift)
        pencil(c, hand[0] - 6, hand[1] + 30, ang=-70, L=60) if lift > 0 else None
        wt_hero(f, t, blend(FIRM, QUIET, win(t, ev(f, "the page complete"), ev(f, "the page complete") + 1)),
                hand=hand, look=(1, 0.9))


DISP_CAB = (1260, 230, 340, 420)


def s17(f):
    """The display: edition #1 and the #2 folder; the page goes into #2; the Assembler makes room; Tomorrow-Me recedes."""
    i, ts, u = shot(f)
    t = f.time()
    file_t = ev(f, "the page goes into #2")
    c = f.c
    if i == 1:
        f.cam = Cam(cx=960, cy=540, zoom=1.0 * (1 + 0.03 * ease_in_out(u)))
        table_top(f, col=C.LINE_PROP)
        lined(c, R(560, 260, 800, 600), r=10, fill=C.LINE_CLOTH)               # the #2 folder, open
        world.text(c, "#2", 1300, 330, 64, h=C.LINE_TEXT, align="right")
        slide = win(t, file_t - 0.6, file_t + 0.6)                       # the page slides down into the folder
        paper(c, 640, 300 - 500 * (1 - slide), 640, 520)
        bird(c, 960, 560 - 500 * (1 - slide), 1.4, rough=True)
        room = win(t, ev(f, "the Assembler makes room"), ev(f, "the Assembler makes room") + 0.8)
        hand_top(c, 1340 + 120 * room, 420, ang=-10)
        return
    scam(f, i, u, 1000 if i == 0 else 1380, 480, 1.0 if i == 0 else 1.8)
    with f.layer(1.0):
        c.drawColor(world.col(C.LINE_BG))
        pool_of_light(c, (900, 300), 1000, C.LINE_LIGHT_GREY, 0.18)
        floor_line(c)
        c.drawLine(380, 560, 1140, 560, P(C.LINE_INK, stroke=6))             # the display shelf
        f.solid("shelf", (380, 556, 760, 10))
        for k in range(8):
            lined(c, R(420, 546 - k * 10, 200, 10), r=2, fill=C.LINE_CARD)
        world.text(c, "#1", 520, 450, 40, align="center")
        lined(c, R(820, 420, 180, 136), r=6, fill=C.LINE_CLOTH)              # the #2 folder, stood up
        world.text(c, "#2", 910, 510, 52, align="center")
        x, y, w, h = DISP_CAB
        lined(c, R(x, y, w, h), r=4, fill=C.LINE_FILL_COOL)
        in_cabinet(f, t, recede=win(t, ev(f, "the cabinet glass"), ev(f, "the cabinet glass") + 1.6), rect=DISP_CAB)
        walk = win(t, 0.0, 1.6)
        hx = 300 + 460 * walk
        p = stand_pose(hx, t, CALM, walk=1.0 if walk < 1 else 0.0, look=(1, 0.3))
        if t < file_t:
            hand = (hx + 90, p.hip[1] - 40)
            paper_held = True
        else:
            hand = (850, 452)
            paper_held = False
        if paper_held:
            c.drawRect(R(hand[0] - 10, hand[1] - 70, 90, 120), P(C.LINE_PAPER))
        f.character(HERO, p, touch={"hand_near": hand})
        room = win(t, ev(f, "the Assembler makes room"), ev(f, "the Assembler makes room") + 0.8)
        pa = stand_pose(1150 - 30 * room, t, CALM, facing=-1, lean=0.15)
        f.character(ASSEMBLER, pa, touch={"hand_near": (1000, 470)})


# ----------------------------------------------------------------- ACT IV
def s18(f):
    """Sunrise: the sketch pinned up; a fresh sheet; the pencil hovers; the first rough mark; he keeps going."""
    i, ts, u = shot(f)
    t = f.time()
    mark = ev(f, "the first rough mark")
    if i == 2:
        f.cam = Cam(cx=960, cy=540, zoom=1.0 * (1 + 0.03 * ease_in_out(u)))
        table_top(f, warm=True)
        pool_of_light(f.c, (1300, 300), 900, C.FIRST_LIGHT, 0.2)
        paper(f.c, 520, 160, 860, 760)
        grow = win(t, mark, f.scene["end"] - f.scene["start"])
        path = skia.Path()
        path.moveTo(640, 640)
        for k in range(1, 30):
            uu = k / 29 * min(1.0, 0.15 + grow)
            path.lineTo(640 + 600 * uu, 640 - 140 * uu + 18 * math.sin(uu * 13))
        f.c.drawPath(path, P(C.LINE_HAND_INK, stroke=5))
        tip = (640 + 600 * min(1.0, 0.15 + grow), 640 - 140 * min(1.0, 0.15 + grow))
        pencil(f.c, tip[0], tip[1], ang=-60, L=260)
        hand_top(f.c, tip[0] + 40, tip[1] - 60, ang=100)
        return
    scam(f, i, u, {0: 900, 1: 960, 3: 860}[i], {0: 470, 1: 560, 3: 470}[i], {0: 1.2, 1: 2.0, 3: 1.0}[i])
    with f.layer(1.0):
        bedroom(f, sunrise=True)
        sketch(f.c, 600, 230, 0.55, pinned=True)                            # the old sketch, pinned up
        faint = 1 - win(t, ev(f, "Tomorrow-Me, faint") + 1.5, ev(f, "Tomorrow-Me, faint") + 3.0)
        if t > ev(f, "Tomorrow-Me, faint") - 0.5:
            in_window(f, t, a=0.3 * faint)
        side_sheet(f.c, 880, DESK[1], 200, col=C.LINE_PAPER)
        hover = ev(f, "the pencil hovers")
        if t < hover:
            hand = desk_point(SEAT_X + 120)
        elif t < mark:
            hand = (SEAT_X + 150, DESK[1] - 40)
        else:
            hand = desk_point(SEAT_X + 150 + 40 * math.sin(t * 3))
        seated_hero(f, t, blend(CALM, FIRM, win(t, hover, mark)) if t < mark + 1 else CALM, look=(1, 0.9),
                    touch={"hand_near": hand})


def s19(f):
    """The CTA end card: the desk top down at sunrise; a fresh sheet slides in beside the old sketch; SUBSCRIBE."""
    t = f.time()
    button = ev(f, "the subscribe button")
    f.cam = Cam(cx=960, cy=540, zoom=1.0 + 0.03 * clamp(t / 6))
    table_top(f, warm=True)
    pool_of_light(f.c, (1300, 200), 1000, C.FIRST_LIGHT, 0.22)
    sketch(f.c, 200, 760, 0.75)
    paper(f.c, 1300 + 400 * (1 - win(t, 0.0, 0.8)), 760, 380, 270)
    u = win(t, button, button + 0.35)
    if u > 0:
        k = 1.0 + 0.12 * (1 - u) + 0.03 * math.sin(t * 2.4) * u
        f.c.save()
        f.c.translate(960, 714)
        f.c.scale(k, k)
        f.c.drawRoundRect(R(-210, -50, 420, 100), 50, 50, P(C.DEMON_GLOW, u))
        world.text(f.c, "SUBSCRIBE", 0, 19, 54, h=C.LINE_TEXT, a=u, align="center")
        f.c.restore()


# ----------------------------------------------------------------- the HUD
def hud(f):
    """Counter top-left (LINES KEPT) and the day bottom-right; steps change them at their film time."""
    h = f.scene.get("hud")
    if not h:
        return
    T = TT(f)
    value, day = h["value"], h["day"]
    for st in h.get("steps", []):
        if T >= st["t"]:
            value, day = st.get("value", value), st.get("day", day)
    c = f.c
    c.drawRoundRect(R(36, 44, 400, 172), 26, 26, P(C.LINE_BG, 0.62, blur=18))
    world.text(c, h["label"], 70, 104, 44)
    world.text(c, value, 70, 190, 76)
    boxes = [[36, 44, 400, 172]]
    w = skia.Font(world.FONT, 56).measureText(day)
    c.drawRoundRect(R(C.W - 110 - w, C.H - 142, w + 76, 100), 26, 26, P(C.LINE_BG, 0.62, blur=18))
    world.text(c, day, C.W - 72, C.H - 70, 56, align="right")
    boxes.append([C.W - 110 - w, C.H - 142, w + 76, 100])
    for b in boxes:
        f.log.setdefault("protect", []).append({"what": "HUD", "box": b})


def _with_hud(fn):
    def run(f):
        fn(f)
        hud(f)
    run.__doc__ = fn.__doc__
    return run


SCENES = {f"s{k}": _with_hud(globals()[f"s{k}"]) for k in range(1, 20)}


def VFOCUS(T):
    return 0.0
