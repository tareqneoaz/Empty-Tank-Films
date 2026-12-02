"""FIVE MORE MINUTES: scene code (LINE look), one Lisbon bedroom on one Tuesday morning. Times and words live in
timeline.json; this file only draws. Each scene function picks its current shot (index i, shot time ts, progress u)
and draws the same room with that moment's state (notes on the wall, light, the grey pool, the clock).

Rules kept: crimson only for the habit (the ghost, the ripple, the alarm times); gold only in Act IV (the laces);
every touch goes through f.character(..., touch=...); colours only from config (FMM_* block).
The villain (director 2026-11-23): Tomorrow-Me as a snooze ghost, a solid dark body with a soft crimson aura and
sleepy crimson eyes. He puffs out of the bells as soft circles, whispers once, and thins back. Never on screen idle.
"""
import math

import skia

from filmkit import config as C
from filmkit.camera import Cam
from filmkit.character import EXPRESSIONS, Character, Pose, blend_expr, two_bone
from filmkit.draw import paint
from filmkit.ease import clamp, ease_in_out
from filmkit.line import rig, world
from filmkit.line.world import FLOOR, P, R, lined
from filmkit.rng import hash01

class TeeHero(rig.Stick):
    """The hero as before (cream head, bold face, cream stick limbs, round hands, dark edge) in a plain blue
    short-sleeve tee (director 2026-11-23: "keep head and face as previous, just change the cloth", pick A)."""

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


HERO = TeeHero()

# Phone readability (director 2026-11-23): his whispered lines use the captions' bold upright face, not the thin
# italic (the engine reads C.FONT_VILLAIN for both drawing and measuring, so this stays consistent).
C.FONT_VILLAIN = C.FONT
C.THESIS_SIZE = 84            # the gold thesis, larger: it must land as the payoff on a phone (fresh review)
C.TEXT_BACKING = 0.92          # ... and a darker backing behind every line: 4.5:1 even over the bright notes

# ----------------------------------------------------------------- the set (world space, floor at 860)
CLOCK = (226, 652)                 # the wind-up clock's body centre on the nightstand
PLATE = (226, 600)                 # the plate between the bells: where the palm lands
KEY = (262, 640)                   # the winding key at its side
LAMP_X = 150
SHUTTER = (500, 150, 260, 250)     # window box; the shutter is down to SHUTTER_GAP
SHUTTER_GAP = (330, 400)           # the gap's top and bottom (the street shows through)
BIB = (800, 205, 100, 110)
DOOR = (1150, 330, 220)
SHOES = (1040, 1092)               # the two shoes' heel x (the far one behind)
NOTES = [  # (x, y, time, crossed, big)
    (175, 455, "6:30", True, False), (282, 470, "6:20", True, False), (388, 482, "6:15", True, False),
    (705, 505, "6:00", False, False), (820, 540, "5:45", False, False), (935, 578, "5:30", False, False),
    (1092, 706, "4:30", False, True)]
NOTE8 = (1150, 790, "4:00")
HIP_BED = (470, 735)               # his hip in bed
GHOST_HIP = (125, 700)             # the double stands by the nightstand and leans over the bed
EYE = dict(brow=0.0, raise_=0.0, lid=0.05, mouth=0.0, open=0.0, bags=0.0, slump=0.0)


def X(**k):
    e = dict(EYE)
    e.update(k)
    return e


SLEEPY = X(lid=0.75, brow=-0.2, bags=0.6, slump=0.3)
ASLEEP = X(lid=1.0, brow=-0.1, mouth=0.1, slump=0.3)
SMUG = X(lid=0.45, brow=0.25, mouth=0.55)
DREAD = X(brow=-0.75, raise_=0.2, lid=0.15, mouth=-0.35, slump=0.3)
ASHEN = X(brow=-0.5, lid=0.35, mouth=-0.3, bags=1.0, slump=0.6)
WIDE = X(brow=-0.3, raise_=0.55, lid=0.0, mouth=-0.1)
CALM = X(brow=-0.25, raise_=0.15, lid=0.2, mouth=0.35)


# ----------------------------------------------------------------- timing
def ev(f, key):
    for s in [f.scene] + f.film.tl["scenes"]:
        for e in s["new_info_events"]:
            if e["what"].startswith(key):
                return e["t"] - f.scene["start"]
    raise KeyError(f"{f.scene['id']}: no event starting '{key}'")


def after(f, key, dur=0.4, delay=0.0):
    return ease_in_out(clamp((f.time() - ev(f, key) - delay) / dur))


def shot(f):
    t = f.time()
    st = f.scene["start"]
    starts = [sh["start"] - st for sh in f.scene["shots"]] + [f.scene["end"] - st]
    i = max(k for k in range(len(starts) - 1) if starts[k] <= t + 1e-6)
    return i, t - starts[i], clamp((t - starts[i]) / (starts[i + 1] - starts[i]))


_HEADROOM = None


def headroom(f):
    """Per-shot camera lift (world px) from qa/headroom.json, written by frame_heads.py: it measures each shot's faces
    and moves the camera so heads sit below the caption band and stay in frame."""
    global _HEADROOM
    if _HEADROOM is None:
        import json
        from pathlib import Path
        pth = Path(__file__).resolve().parent / "qa" / "headroom.json"
        _HEADROOM = json.loads(pth.read_text(encoding="utf-8")) if pth.exists() else {}
    key = "s15:2" if f.scene["id"] == "s15b" else f"{f.scene['id']}:{shot(f)[0]}"   # s15b holds s15's last shot
    return _HEADROOM.get(key, 0.0)


def cam(f, cx, cy, z, u, push=0.025):
    t = f.time()
    cy = cy + headroom(f)
    f.cam = Cam(cx=cx + 5 * math.sin(t * 0.37), cy=cy + 3 * math.sin(t * 0.29), zoom=z * (1 + push * ease_in_out(u)))


def hud(f):
    """The counter top-left and the day bottom-right, sized for a phone (director 2026-11-23: all text readable on a
    phone): label 44 px, value 76 px, day 56 px, each on a soft dark backing; logged so captions keep clear."""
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


def lerp(a, b, u):
    return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)


# ----------------------------------------------------------------- the room
def pool_of_light(c, centre, radius, col, a):
    """A soft radial fall-off from a practical light: the only thing that lifts the dark room."""
    g = skia.GradientShader.MakeRadial(skia.Point(*centre), radius, [world.col(col, a), world.col(col, a * 0.35),
                                                                      world.col(col, 0.0)], [0.0, 0.45, 1.0])
    c.drawRect(R(-400, -200, 2800, 1600), skia.Paint(AntiAlias=True, Shader=g))


def tiles(c):
    c.drawRect(R(-400, FLOOR, 2800, 400), P(C.FMM_TILE_FILL))
    for i in range(-5, 30):                                    # cement tiles: squares with a small four-leaf motif
        x = i * 96
        c.drawLine(x, FLOOR, x - 40, FLOOR + 240, P(C.FMM_TILE, stroke=2))
        for j in range(3):
            y = FLOOR + 30 + j * 70
            cx = x + 48 - (y - FLOOR) * 40 / 240
            for a in range(4):
                ang = a * math.pi / 2 + math.pi / 4
                c.drawCircle(cx + 12 * math.cos(ang), y + 7 * math.sin(ang), 8, P(C.FMM_TILE, 0.45, stroke=1.4))
    for j in range(4):
        c.drawLine(-400, FLOOR + j * 70, 2400, FLOOR + j * 70, P(C.FMM_TILE, stroke=2))
    c.drawLine(-400, FLOOR, 2400, FLOOR, P(C.LINE_INK, 0.55, stroke=2.5))


def shutter(c, f, light):
    x, y, w, h = SHUTTER
    g0, g1 = SHUTTER_GAP
    sky = {"night": C.LINE_SKY_NIGHT, "dawn": C.LINE_SKY_DAWN, "late": C.LINE_SKY_DAY}[light]
    c.drawRect(R(x, g0, w, g1 - g0), P(sky))                    # the street through the gap
    street_life(c, f, light)
    lined(c, R(x, y, w, g0 - y), r=4, fill=C.LINE_FILL_COOL)     # the roller shutter, its slats
    for k in range(1, int((g0 - y) / 18)):
        c.drawLine(x + 6, y + k * 18, x + w - 6, y + k * 18, P(C.LINE_INK, 0.6, stroke=1.6))
    c.drawRect(R(x, y, w, g1 - y), P(C.LINE_INK, stroke=3))
    c.drawRect(R(x - 14, g1, w + 28, 12), P(C.LINE_FILL))      # the sill
    c.drawRect(R(x - 14, g1, w + 28, 12), P(C.LINE_INK, stroke=2.5))


def street_life(c, f, light):
    """People and vans in the shutter gap: the runner (s6), runners then vans (s9)."""
    x, _, w, _ = SHUTTER
    g0, g1 = SHUTTER_GAP
    c.save()
    c.clipRect(R(x, g0, w, g1 - g0))
    sid, t = f.scene["id"], f.time()
    if sid not in ("s6", "s9") and light != "night":         # someone passes every few seconds (life)
        per = 7.0
        u = ((f.T + 3.1) % per) / 2.2
        if 0 < u < 1:
            runner(c, x - 40 + u * (w + 80), g1 + 8, t * 0.6)
    if sid == "s6":
        u = clamp((t - ev(f, "a hooded runner")) / 3.0)          # slow enough to read
        if 0 < u < 1:
            runner(c, x - 40 + u * (w + 80), g1 + 8, t)
    if sid == "s9":
        for k in range(3):                                      # runners early, vans later
            u = ((t * 0.55 + k * 0.33) % 1.0)
            if t < ev(f, "van wheels"):
                runner(c, x - 40 + u * (w + 80), g1 + 8, t + k)
            else:
                vx = x - 160 + u * (w + 320)
                c.drawRoundRect(R(vx, g0 + 6, 150, 90), 10, 10, P(C.LINE_PROP_DARK))
                c.drawRoundRect(R(vx, g0 + 6, 150, 90), 10, 10, P(C.LINE_INK, stroke=2.5))
                for wx in (vx + 30, vx + 118):
                    c.drawCircle(wx, g1 - 4, 12, P(C.LINE_BG))
                    c.drawCircle(wx, g1 - 4, 12, P(C.LINE_INK, stroke=2.5))
    c.restore()


def runner(c, x, y, t):
    """A small hooded runner seen through the gap (legs and body; his hood at the top edge)."""
    s = 0.42
    ph = t * 9
    hip = (x, y - 150 * s)
    for k in (1, -1):
        knee = (hip[0] + 30 * s * math.sin(ph * k), hip[1] + 80 * s)
        foot = (knee[0] - 20 * s + 26 * s * math.sin(ph * k + 0.8), knee[1] + 80 * s)
        c.drawLine(*hip, *knee, P(C.STICK_CONTOUR, stroke=10))       # a dark silhouette on the bright street
        c.drawLine(*knee, *foot, P(C.STICK_CONTOUR, stroke=10))
    sh = (hip[0] + 12 * s, hip[1] - 140 * s)
    c.drawLine(*hip, *sh, P(C.STICK_CONTOUR, stroke=12))
    c.drawCircle(sh[0] + 10 * s, sh[1] - 60 * s, 30 * s, P(C.STICK_CONTOUR))     # the hood


def lamp(c, a=1.0):
    c.drawLine(LAMP_X, 700, LAMP_X, 515, P(C.LINE_INK, stroke=4))
    c.drawCircle(LAMP_X, 520, 120, P(C.LAMP_LIGHT, 0.16 * a, blur=60))
    shade = skia.Path()
    shade.moveTo(LAMP_X - 34, 450)
    shade.lineTo(LAMP_X + 34, 450)
    shade.lineTo(LAMP_X + 56, 512)
    shade.lineTo(LAMP_X - 56, 512)
    shade.close()
    c.drawPath(shade, P(C.mix(C.LINE_FILL, C.LAMP_LIGHT, 0.35 * a)))
    c.drawPath(shade, P(C.LINE_INK, stroke=3))
    c.drawCircle(LAMP_X, 520, 8, P(C.LAMP_LIGHT, a))


def note(c, x, y, txt, crossed=False, big=False, a=1.0, lit=0.0):
    s = 1.35 if big else 1.0
    w, h = 88 * s, 76 * s
    c.save()
    c.translate(x, y)
    c.rotate(-4 + 8 * hash01("note", txt))
    c.drawRect(R(-w / 2, -h / 2, w, h), P(C.mix(C.FMM_NOTE, C.LINE_BG, 0.15 * (1 - lit)), a))
    c.drawRect(R(-w / 2, -h / 2, w, 10 * s), P(C.mix(C.FMM_NOTE, C.LINE_INK, 0.4), 0.5 * a))   # the sticky strip
    world.text(c, txt, 0, 16 * s, 38 * s, h=C.FMM_NOTE_INK, a=a, align="center")
    if crossed:
        c.drawLine(-w / 2 + 8, 10 * s, w / 2 - 8, -8 * s, P(C.FMM_NOTE_INK, a, stroke=3.5))
    c.restore()


def bib(c):
    x, y, w, h = BIB
    lined(c, R(x, y, w, h), r=4, fill=C.mix(C.FMM_NOTE, C.LINE_BG, 0.45))
    world.text(c, "142", x + w / 2, y + 74, 44, h=C.LINE_BG, align="center")
    for px, py in ((x + 8, y + 8), (x + w - 8, y + 8), (x + 8, y + h - 8), (x + w - 8, y + h - 8)):
        c.drawCircle(px, py, 4, P(C.LINE_INK))


def door(c):
    x, y, w = DOOR
    c.drawRect(R(x, y, w, FLOOR - y), P(C.LINE_FILL))
    c.drawRect(R(x, y, w, FLOOR - y), P(C.LINE_INK, stroke=3))
    c.drawRect(R(x + 20, y + 24, w - 40, FLOOR - y - 24), P(C.LINE_INK, 0.7, stroke=2))
    c.drawCircle(x + 32, y + 300, 7, P(C.LINE_INK))


def nightstand(c):
    lined(c, R(110, 700, 150, 160), r=8)
    c.drawLine(118, 770, 252, 770, P(C.LINE_INK, stroke=2.5))
    c.drawCircle(185, 735, 4, P(C.LINE_INK))


def bed(c):
    lined(c, R(262, 560, 30, 300), r=12)                       # headboard
    lined(c, R(272, 742, 640, 58), r=10)                       # mattress
    for x in (290, 890):
        c.drawLine(x, 800, x, FLOOR, P(C.LINE_INK, stroke=5))
    lined(c, R(292, 698, 128, 46), r=20, fill=C.LINE_FILL_COOL)  # pillow


def blanket(c, hip, foot_x, top_y=None, t=0.0):
    """The blanket over his legs and hips (drawn over him, so the torso and arms stay clear)."""
    top_y = top_y or hip[1] - 20
    pth = skia.Path()
    pth.moveTo(hip[0] - 40, 800)
    pth.lineTo(hip[0] - 46, top_y + 10)
    pth.cubicTo(hip[0] + 30, top_y - 18 + 2 * math.sin(t * 1.5), foot_x - 60, top_y + 4, foot_x + 30, top_y + 20)
    pth.lineTo(foot_x + 46, 800)
    pth.close()
    c.drawPath(pth, P(C.LINE_FILL_COOL))
    c.drawPath(pth, P(C.LINE_INK, stroke=3))


def clock(c, f, ring=0.0, face_down=0.0, dead=False, time_txt=(6, 40)):
    """The wind-up clock: a round body, twin bells with the hammer between, a plate on top, the winding key.
    ring 0..1 shakes it; face_down 0..1 tips it onto its face."""
    t = f.T
    cx, cy = CLOCK
    jx = ring * 3.2 * math.sin(t * 90)
    c.save()
    c.translate(cx + jx, cy)
    if face_down:
        c.translate(0, 44 * face_down)
        c.rotate(-90 * face_down)
        c.translate(0, -0 * face_down)
    for k in (-1, 1):                                          # legs
        c.drawLine(k * 18, 30, k * 28, 46, P(C.LINE_INK, stroke=5))
    for k in (-1, 1):                                          # the twin bells
        bx = k * 24 + ring * 2 * math.sin(t * 70 + k)
        c.drawArc(R(bx - 20, -56, 40, 36), 180, 180, True, P(C.FMM_BRASS))
        c.drawArc(R(bx - 20, -56, 40, 36), 180, 180, False, P(C.LINE_INK, stroke=2.5))
    c.drawLine(0, -44, 0, -30, P(C.LINE_INK, stroke=4))       # the plate's post and the plate
    c.drawRoundRect(R(-16, -52, 32, 8), 3, 3, P(C.LINE_INK))
    c.drawCircle(0, 0, 36, P(C.FMM_BRASS))
    c.drawCircle(0, 0, 36, P(C.LINE_INK, stroke=3))
    c.drawCircle(0, 0, 28, P(C.FMM_NOTE))
    h, m = time_txt
    for ang, ln, wd in (((h + m / 60) / 12, 14, 4), (m / 60, 22, 2.5)):
        a = ang * 2 * math.pi - math.pi / 2
        c.drawLine(0, 0, ln * math.cos(a), ln * math.sin(a), P(C.STICK_CONTOUR, stroke=wd))
    c.drawLine(36, -6, 46, -6, P(C.LINE_INK, stroke=4))      # the winding key
    c.drawRoundRect(R(44, -16, 10, 22), 3, 3, P(C.LINE_INK))
    c.restore()
    if ring > 0 and not dead:                                  # the rattle in the air
        for k in range(3):
            r = 52 + 14 * k + 6 * math.sin(t * 40 + k)
            c.drawArc(R(cx - r, cy - 30 - r, 2 * r, 2 * r), 220, 100, False, P(C.LINE_INK, 0.5 * ring, stroke=2))


def shoes(c, f, lifted=None, gold=0.0, bow=1.0):
    """The pair by the door: grey-brown uppers, pale soles, a bow of off-white laces. lifted: skip the near one."""
    for k, x in enumerate(SHOES):
        if lifted is not None and k == 1:
            continue
        shoe(c, x, FLOOR, 1.0 - 0.15 * (k == 0), gold=gold, bow=bow)


def shoe(c, x, y, s=1.0, gold=0.0, bow=1.0, rot=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)
    up = skia.Path()
    up.moveTo(0, -8)
    up.cubicTo(-2, -40, 20, -52, 40, -48)
    up.lineTo(70, -38)
    up.cubicTo(96, -30, 110, -20, 112, -8)
    up.close()
    c.drawPath(up, P(C.FMM_SHOE))
    c.drawPath(up, P(C.LINE_INK, stroke=2.5))
    c.drawRoundRect(R(-4, -10, 120, 12), 6, 6, P(C.FMM_SHOE_SOLE))
    lace = C.mix(C.FMM_SHOE_SOLE, C.SUNRISE, gold)
    for k in range(3):
        c.drawLine(42 + k * 12, -44 + k * 4, 50 + k * 12, -36 + k * 4, P(lace, stroke=2.5 + 1.5 * gold))
    if bow > 0:
        for k in (-1, 1):
            c.drawOval(R(52 + k * 12 - 9, -60, 18, 12 * bow), P(lace, stroke=2.5))
    c.restore()


def pool(c, f, size, climb=0.0, t=0.0):
    """The grey pool of dread: it grows out of the shoes' own small shadow; climb 0..1 runs it up the doorframe."""
    if size <= 0:
        return
    cx = (SHOES[0] + SHOES[1]) / 2 + 50
    rx = 70 + 520 * size
    pth = skia.Path()
    n = 28
    for k in range(n + 1):
        a = math.pi + k / n * math.pi
        wob = 1 + 0.06 * math.sin(a * 5 + t * 1.3)
        x = cx + rx * math.cos(a) * wob
        y = FLOOR + 4 + 60 * size * abs(math.sin(a)) * wob
        (pth.moveTo if k == 0 else pth.lineTo)(x, y)
    pth.close()
    c.drawPath(pth, P(C.FMM_POOL, 0.92))                       # spread on the tiles, below the floor line
    c.drawPath(pth, P(C.FMM_POOL_EDGE, 0.8, stroke=2))
    if climb > 0:
        x0, y0, _ = DOOR
        h = (FLOOR - y0) * climb
        up = skia.Path()
        up.moveTo(x0 - 26, FLOOR)
        for k in range(8):
            yy = FLOOR - h * (k + 1) / 8
            up.lineTo(x0 - 26 - 8 * math.sin(k + t), yy)
        up.lineTo(x0 + 18, FLOOR - h)
        up.lineTo(x0 + 18, FLOOR)
        up.close()
        c.drawPath(up, P(C.FMM_POOL, 0.9))
        c.drawPath(up, P(C.FMM_POOL_EDGE, 0.8, stroke=2))


def strip(c, x, col, a, w=170):
    """A slanted strip of light on the back wall (dawn slate, or late white)."""
    if a <= 0:
        return
    pth = skia.Path()
    pth.moveTo(x, 120)
    pth.lineTo(x + w, 120)
    pth.lineTo(x + w + 160, FLOOR)
    pth.lineTo(x + 160, FLOOR)
    pth.close()
    c.drawPath(pth, P(col, 0.16 * a, blur=10))


def room(f, st):
    """The whole set at one moment. st: notes (count shown), light ('night'/'dawn'/'late'), strip (x or None),
    strip_col, pool, climb, ring, face_down, dead, clock_time, lit_notes (0..1 light reaching the row),
    shoe_lifted, gold, peeled (last note gone)."""
    c, t = f.c, f.time()
    c.drawColor(world.col(C.LINE_BG))
    # the reference look (director 2026-11-23): a near-black room, lit only round its one practical light
    pool_of_light(c, (LAMP_X, 520), 760, C.LAMP_LIGHT, 0.20 * st.get("lamp", 1.0))
    if st.get("light") == "late":
        pool_of_light(c, (640, 380), 900, C.FMM_LATE, 0.12)
    elif st.get("light") == "dawn":
        pool_of_light(c, (640, 380), 700, C.FMM_DAWN, 0.10)
    tiles(c)
    shutter(c, f, st.get("light", "night"))
    bib(c)
    door(c)
    strip(c, st.get("strip", -999), st.get("strip_col", C.FMM_DAWN), st.get("strip_a", 1.0))
    n = st.get("notes", 3)
    for k, (x, y, tx, cr, big) in enumerate(NOTES[:n]):
        if k == 6 and st.get("peeled"):
            continue
        lit = clamp((st.get("lit_notes", 0.0) * 8) - k) if st.get("lit_notes") else 0.0
        note(c, x, y, tx, cr, big, a=0.55 if st.get("dark_notes") else 1.0, lit=lit)
    bed(c)
    nightstand(c)
    breathe = 1.0 + 0.07 * math.sin(f.T * 1.3) + 0.03 * math.sin(f.T * 3.1)   # the lamp breathes
    lamp(c, st.get("lamp", 1.0) * breathe)
    if st.get("lamp", 1.0) > 0:                                # dust drifting in the lamp light
        for k in range(14):
            dx = 150 * (hash01("dust", k) - 0.5) + 14 * math.sin(f.T * 0.4 + k)
            dy = ((hash01("dusty", k) + f.T * 0.025) % 1.0) * 260
            c.drawCircle(LAMP_X + dx, 520 + dy - 60, 2.0, P(C.LAMP_LIGHT, 0.45 * st.get("lamp", 1.0)))
    clock(c, f, st.get("ring", 0.0), st.get("face_down", 0.0), st.get("dead", False), st.get("clock_time", (6, 40)))
    pool(c, f, st.get("pool", 0.08), st.get("climb", 0.0), t)
    shoes(c, f, st.get("shoe_lifted"), st.get("gold", 0.0), st.get("bow", 1.0))
    f.solid("nightstand", (110, 700, 150, 160))
    f.solid("mattress", (272, 760, 640, 40))


# ----------------------------------------------------------------- him
def bed_pose(t, up=0.0, expr=SLEEPY, x=None, reach_lean=0.0):
    """In bed, legs under the blanket toward the door. up 0 = lying back on the pillow .. 1 = sitting up."""
    hip = (x or HIP_BED[0], HIP_BED[1] + 1.5 * math.sin(t * 0.8))
    lean = -1.05 + (1.17 + reach_lean) * ease_in_out(clamp(up)) + 0.02 * math.sin(t * 0.9)
    p = Pose(hip=hip, facing=1, lean=lean, expr=expr, look=(1.0, 0.1), head_tilt=0.03 * math.sin(t * 1.1))
    p.foot_near = (hip[0] + 176, 748)
    p.foot_far = (hip[0] + 168, 752)
    return p


def stand_pose(x, t, expr=ASHEN, lean=0.04, walk=0.0, facing=1):
    hip = (x, FLOOR - 172 + 2 * math.sin(t * 0.9))
    p = Pose(hip=hip, facing=facing, expr=expr, lean=lean + 0.02 * math.sin(t * 0.8), look=(facing, 0.3))
    st = 22 * math.sin(t * 6) * walk
    p.foot_near = (hip[0] + facing * 14 + st, FLOOR)
    p.foot_far = (hip[0] - facing * 12 - st, FLOOR)
    return p


def kneel_pose(x, t, expr=DREAD, lean=0.25):
    hip = (x, FLOOR - 92 + 1.5 * math.sin(t * 0.9))
    p = Pose(hip=hip, facing=1, expr=expr, lean=lean + 0.02 * math.sin(t * 0.7), look=(1.0, 0.6))
    p.foot_near = (x - 82, FLOOR - 6)
    p.foot_far = (x - 92, FLOOR - 4)
    return p


def floor_sit_pose(x, t, expr=CALM):
    hip = (x, FLOOR - 16)
    p = Pose(hip=hip, facing=1, sitting=True, expr=expr, lean=0.12 + 0.02 * math.sin(t * 0.8), look=(1.0, 0.7))
    p.foot_near = (x + 150, FLOOR - 50)                        # knees up, feet flat on the tile
    p.foot_far = (x + 140, FLOOR - 46)
    return p


def drift(fig, p, t, side=1, dx=0, dy=0):
    """A free hand resting a little forward of the hip, never frozen."""
    k = fig.skeleton(p, t)
    sh = k["sh"]
    return (sh[0] + side * 30 + dx + 6 * math.sin(t * 1.1 + side), k["hip"][1] - 14 + dy + 4 * math.sin(t * 0.9 + side))


def ripple(c, f, centre, t0, dur, size=1.0):
    """The habit's reward: a crimson ring running over his body. Shorter each snooze."""
    t = f.time() - t0
    if not 0 <= t <= dur:
        return
    u = t / dur
    for k in range(3):
        uu = clamp(u * 1.3 - k * 0.15)
        if uu <= 0:
            continue
        r = (40 + 260 * size * uu)
        c.drawOval(R(centre[0] - r, centre[1] - r * 0.45, 2 * r, r * 0.9),
                   P(C.DEMON_GLOW, 0.55 * (1 - uu), stroke=5 - k, blur=2))


def pad_and_pen(c, out, txt=None, write=0.0):
    """A notepad in his near hand, a pen in his far hand."""
    hx, hy = out["limbs"]["hand_near"]
    c.drawRect(R(hx - 10, hy - 50, 68, 56), P(C.FMM_NOTE))
    c.drawRect(R(hx - 10, hy - 50, 68, 56), P(C.LINE_INK, stroke=2))
    if txt and write > 0:
        world.text(c, txt[: max(1, int(len(txt) * write))], hx + 24, hy - 12, 28, h=C.FMM_NOTE_INK, align="center")
    px, py = out["limbs"]["hand_far"]
    c.drawLine(px, py, px + 12, py - 30, P(C.LINE_TEXT, stroke=4))


# ----------------------------------------------------------------- the snooze ghost (Tomorrow-Me)
class Ghost(rig.Stick):
    """A solid dark body on the rig's skeleton, thick soft limbs, a crimson aura, sleepy crimson eyes."""

    def __init__(self):
        super().__init__("tomorrow-me", line_col=C.FMM_GHOST, shade_col=C.FMM_GHOST, rim=C.DEMON_GLOW)

    def palette(self, p):
        pal = super().palette(p)
        pal.update(skin=C.FMM_GHOST, skin_shade=C.FMM_GHOST)
        return pal

    def _stick(self, pen, pts, key, s, col):
        pen.limb(pts, key, col, rig.LINE_W * 2.6 * s, outline=None)

    def _sweater(self, pen, k, sway, key, fill, shade, outline=None, folds=None):
        s, hip, sh, head = k["s"], k["hip"], k["sh"], k["head"]
        neck = (head[0] - k["f"] * 4 * s, head[1] + C.HEAD_R * s * 0.9)
        return pen.limb([hip, lerp(hip, sh, 0.5), sh, neck], key + "spine", outline if self._sil else C.FMM_GHOST,
                        rig.LINE_W * 4.2 * s, outline=None)

    def _arm(self, pen, limb, s, key, sleeve, skin, outline=None, hand=True):
        self._stick(pen, [limb[0], limb[1], limb[2]], key, s, outline if self._sil else C.FMM_GHOST)
        e = limb[2]
        pen.c.drawCircle(e[0], e[1], 15 * s, paint(fill=outline if self._sil else C.FMM_GHOST))

    def _face(self, pen, p, k, head, r, t):
        c, f = pen.c, k["f"]
        c.drawCircle(head[0], head[1], r * 1.02, paint(fill=C.FMM_GHOST))
        fx, fy = head[0] + f * r * 0.22, head[1] + r * 0.02
        for side in (-1, 1):                                   # half-shut sleepy eyes: drooping crimson arcs
            ex = fx + side * r * 0.3
            eye = skia.Path()
            eye.moveTo(ex - r * 0.2, fy - r * 0.02)
            eye.quadTo(ex, fy + r * 0.16, ex + r * 0.2, fy - r * 0.02)
            eye.quadTo(ex, fy + r * 0.05, ex - r * 0.2, fy - r * 0.02)
            c.drawPath(eye, paint(fill=C.DEMON_GLOW))
        bx = fx - r * 0.3                                      # one cocked brow, over the far eye
        c.drawLine(bx - r * 0.18, fy - r * 0.2, bx + r * 0.16, fy - r * 0.34, paint(stroke=C.DEMON_GLOW, width=r * 0.07))
        smile = skia.Path()                                    # a small lop-sided half-smile
        smile.moveTo(fx - r * 0.12, fy + r * 0.36)
        smile.quadTo(fx + r * 0.06, fy + r * 0.46, fx + r * 0.24, fy + r * 0.28)
        c.drawPath(smile, paint(stroke=C.DEMON_GLOW, width=r * 0.07))


class Double(TeeHero):
    """Tomorrow-Me as his exact double (director 2026-11-23: "similar shape of the character", face 1): the hero's rig,
    height, head, thin limbs, round hands and tee, all in the ghost's black; a soft crimson glow with a hot edge;
    crimson slippers; a clean red face: heavy sleepy lens eyes and a wide smirk, glowing. (Ghost above: the first
    draft, kept for the concept sheets.)"""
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
        box = rig._figure_bounds(p).makeOutset(3 * blur, 3 * blur)   # blur only round him (profiled: 2 s a frame)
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


GHOST = Double()


def ghost(f, form, hip, facing=1, lean=0.3, source=None, hand=None, line_at=None):
    """Tomorrow-Me: form 0 = a cloud of soft circles at the source, 1 = his whole shape at `hip`. He floats: his
    feet fade into wisps. Sets the villain line's anchor and protects his body from captions."""
    if form <= 0:
        return
    c, t = f.c, f.time()
    S = getattr(GHOST, "size", 0.66)                           # his height comes from his design
    hip = (hip[0], hip[1] - getattr(GHOST, "lift", 0.0))
    source = source or (PLATE[0], PLATE[1] - 20)
    p = Pose(hip=(hip[0] + 4 * math.sin(t * 0.8), hip[1] + 6 * math.sin(t * 1.1)), facing=facing,
             lean=lean + 0.04 * math.sin(t * 0.7), expr="neutral", look=(facing, 0.2), scale=S)
    p.foot_near = (p.hip[0] + facing * 12 * S, p.hip[1] + 160 * S)
    p.foot_far = (p.hip[0] - facing * 15 * S, p.hip[1] + 155 * S)
    kk = GHOST.skeleton(p, t)                                  # his hands never hang into the furniture:
    p.hand_far = (kk["sh"][0] + facing * 18, kk["sh"][1] + 64 * S)   # one rests on his chest,
    p.hand_near = within_reach(GHOST, p, t, hand) if hand else (kk["head"][0] + facing * 22 * S, kk["head"][1] + 78 * S)
    k = GHOST.skeleton(p, t)
    pts = [k["head"], k["sh"], k["hip"], lerp(k["sh"], k["hip"], 0.5), p.foot_near, p.foot_far,
           hand or (k["sh"][0] + facing * 40, k["sh"][1] + 90)]
    body = clamp((form - 0.45) / 0.55)
    puff = 1 - clamp((form - 0.7) / 0.3)
    for i in range(14):                                        # the cloud of soft circles, each with sleepy eyes
        u = ease_in_out(clamp(form / 0.8 + 0.06 * hash01("g", i) - 0.06))
        tgt = pts[i % len(pts)]
        off = (40 * (hash01("gx", i) - 0.5), 40 * (hash01("gy", i) - 0.5))
        x, y = lerp((source[0] + off[0] * 0.6, source[1] - 30 * hash01("gs", i)), (tgt[0] + off[0], tgt[1] + off[1]), u)
        y += 5 * math.sin(t * 2 + i)
        r = (16 + 12 * hash01("gr", i)) * (0.6 + 0.4 * u)
        a = puff * 0.9 * min(1.0, form * 1.4)                  # the circles thin out with him: no red cluster
        if a <= 0.01:
            continue
        c.drawCircle(x, y, r + 5, P(C.DEMON_GLOW, 0.35 * a, blur=6))
        c.drawCircle(x, y, r, P(C.FMM_GHOST, a))
        for sd in (-1, 1):
            c.drawLine(x + sd * r * 0.32 - 3, y - 1, x + sd * r * 0.32 + 3, y + 1, P(C.DEMON_GLOW, a, stroke=2))
    if body > 0:
        c.saveLayerAlpha(None, int(255 * body))
        f.character(GHOST, p)
        if getattr(GHOST, "slippers", True):
            rig.slippers(c, {"limbs": {"foot_far": p.foot_far, "foot_near": p.foot_near}}, s=S)
        c.restore()
    head = k["head"]
    if line_at is None:
        line_at = villain_line_spot(f, head, facing, source)
    f.villain_anchor = line_at
    f.log.setdefault("protect", []).append(
        {"what": "villain", "box": f.box_to_screen((head[0] - 70 * S, head[1] - 70 * S, 140 * S, 140 * S))})   # his head


def villain_line_spot(f, head, facing, source=None):
    """Where his whispered line goes (world point): the first spot, in a fixed order, where the whole line (with its
    upward drift) clears every face, hand, his head and the counter: a band under the captions, then near the bottom.
    The same order every frame, with a margin, so the line does not hop."""
    from filmkit.text import measure
    cam_ = f.cam
    hx = cam_.to_screen(*head, f.T)[0]
    active = [v for v in f.scene["villain_lines"] if v["t"] - 0.3 <= f.T <= v["t"] + v["dur"]]
    txt = (active[0]["text"] if active else "five more minutes.").lower()
    w, asc, desc = measure(txt, C.CAPTION_SIZE, C.FONT_VILLAIN)
    block = [pr["box"] for pr in f.log.get("protect", [])]
    block += [[36, 44, 400, 172], [C.W - 640, C.H - 150, 640, 150]]       # the counter and the day label (drawn later)
    a = cam_.to_screen(head[0] - 140, head[1] - 90, f.T)                   # his whole body and glow: red on red is unreadable
    b = cam_.to_screen(head[0] + 140, head[1] + 420, f.T)
    block.append([a[0], a[1], b[0] - a[0], b[1] - a[1]])
    if source:                                                             # ... and the cloud puffing out of the source
        a = cam_.to_screen(source[0] - 160, source[1] - 200, f.T)
        b = cam_.to_screen(source[0] + 160, source[1] + 60, f.T)
        block.append([a[0], a[1], b[0] - a[0], b[1] - a[1]])
    sh = cam_.to_screen(head[0] - 70, head[1] - 70, f.T)
    block.append([sh[0], sh[1], 140 * cam_.zoom, 140 * cam_.zoom])
    m = 24

    def clear(sx, sy):
        box = (sx - w / 2 - m, sy - asc - 28 - m, w + 2 * m, asc + desc + 28 + 2 * m)
        return not any(box[0] < b[0] + b[2] and b[0] < box[0] + box[2] and box[1] < b[1] + b[3] and b[1] < box[1] + box[3]
                       for b in block)

    spot = None
    for sy in (372, 975, 450, 900):
        for sx in (hx + facing * 330, 1440, 480, 960, 1220, 700):
            sx = min(max(sx, w / 2 + 50), C.W - w / 2 - 50)
            if clear(sx, sy):
                spot = (sx, sy)
                break
        if spot:
            break
    sx, sy = spot or (hx + facing * 330, 372)
    return (cam_.cx + (sx - C.W / 2) / cam_.zoom, cam_.cy + (sy - C.H / 2) / cam_.zoom)


def line_visit(f):
    """His visit, timed from his own line in timeline.json: he puffs up 1 s before he speaks, stays while the line is
    on screen, and thins away after it. A line can never start before he is there."""
    vls = f.scene.get("villain_lines") or []
    if not vls:
        return 0.0
    v = vls[0]
    return ghost_form(f, v["t"] - f.scene["start"] - 1.0, linger=v["dur"] + 0.1, fade=0.9, rise=0.9)


def ghost_form(f, appear, linger=2.6, fade=0.9, rise=0.9):
    """0..1 over the ghost's visit: puffs up from `appear` (local s), whispers for `linger`, thins away."""
    t = f.time() - appear
    if t < 0 or t > rise + linger + fade:
        return 0.0
    if t < rise:
        return ease_in_out(t / rise)
    if t < rise + linger:
        return 1.0
    return 1 - ease_in_out((t - rise - linger) / fade)


# ----------------------------------------------------------------- shared moments
def slap_pose(f, t, t_slaps, expr=SLEEPY, up=0.15):
    """His flat right palm comes back over his head to the plate, twice, on the slap times (local s)."""
    p = bed_pose(t, up, expr)
    k = HERO.skeleton(p, t)
    rest = (k["sh"][0] + 40, k["hip"][1] - 30)
    # one continuous motion (smooth, after the reference): the arm rises to hover over the clock, each slap is a short
    # eased strike down to the plate and back up, then the arm settles. No stage switches on in one frame.
    lift = 0.0
    if t_slaps:
        rise = ease_in_out(clamp((t - (t_slaps[0] - 0.75)) / 0.45))
        settle = 1 - ease_in_out(clamp((t - (t_slaps[-1] + 0.3)) / 0.6))
        lift = 0.6 * rise * settle
        for ts in t_slaps:
            d = t - ts
            strike = ease_in_out(clamp((d + 0.14) / 0.14)) * (1 - ease_in_out(clamp((d - 0.1) / 0.16)))
            lift = max(lift, 0.6 + 0.4 * strike) if -0.14 < d < 0.26 else lift
    target = lerp(rest, (PLATE[0], PLATE[1] - 6), lift)
    on_plate = any(0 <= t - ts < 0.1 for ts in t_slaps)
    return p, ({"hand_far": (PLATE[0], PLATE[1] - 6)} if on_plate else {}), target


def rest_far(fig, p, t):
    """Where his far hand rests in bed (the same in every phase, so no phase change makes it jump)."""
    k = fig.skeleton(p, t)
    return within_reach(fig, p, t, (k["sh"][0] + 40, k["hip"][1] - 30), side="hand_far")


def draw_bed_hero(f, p, touch=None, far=None, near=None, foot_x=None, blanket_at=None):
    c, t = f.c, f.time()
    if far is None and "hand_far" not in (touch or {}) and p.hand_far is None:
        far = rest_far(HERO, p, t)
    if far and "hand_far" not in (touch or {}):
        p.hand_far = far
    if near and "hand_near" not in (touch or {}):
        p.hand_near = near
    if p.hand_near is None:
        p.hand_near = drift(HERO, p, t, 1)
    out = f.character(HERO, p, touch=touch or {})
    bl = blanket_at or getattr(f, "_blanket_at", None)
    if bl:                                                     # he is out from under it
        blanket(c, bl[0], bl[1], t=t)
    else:
        blanket(c, p.hip, foot_x or p.hip[0] + 180, t=t)
    return out


# ----------------------------------------------------------------- scenes
def s1(f):
    i, ts, u = shot(f)
    t = f.time()
    t1, t2 = ev(f, "the first slap"), ev(f, "the second slap")
    ring = 1.0 if t < t1 else 0.0
    st = dict(notes=3, light="night", ring=ring, clock_time=(6, 40))
    frames = [(290, 560, 2.2), (300, 560, 3.2), (480, 600, 2.2)]     # STOP C 4: a medium hook, the double in it
    cx, cy, z = frames[i]
    cam(f, cx, cy, z, u)
    with f.layer(1.0):
        room(f, st)
        p, touch, tgt = slap_pose(f, t, [t1, t2])
        kt = ev(f, "his thumb rolls")                          # the hand eases from the plate to the key and back
        a = ease_in_out(clamp((t - (kt - 0.6)) / 0.5)) * (1 - ease_in_out(clamp((t - (kt + 0.9)) / 0.5)))
        if a > 0:
            tgt = lerp(tgt, KEY, a)
            touch = {"hand_far": KEY} if a >= 0.999 else {}
        out = draw_bed_hero(f, p, touch, far=tgt)
        ripple(f.c, f, out["sh"], ev(f, "a crimson ripple"), 1.8, 1.0)
        ghost(f, line_visit(f), GHOST_HIP, facing=1, lean=0.7)
    hud(f)


def s2(f):
    """STOP C 2: one wide push-in, the room to the shoes; the title rides over its first 2 s (the film never stops)."""
    t = f.time()
    span = f.scene["end"] - f.scene["start"]
    u = ease_in_out(clamp(t / span))
    st = dict(notes=3, light="night", clock_time=(6, 41))
    f.cam = Cam(cx=740 + 300 * u + 5 * math.sin(t * 0.37), cy=560 + 120 * u + 3 * math.sin(t * 0.29) + headroom(f),
                zoom=1.5 + 0.7 * u)
    with f.layer(1.0):
        room(f, st)
        p = bed_pose(t, 0.0, ASLEEP if t > 3 else SLEEPY)
        draw_bed_hero(f, p, far=drift(HERO, p, t, -1))
    ov = f.scene.get("title_overlay")
    if ov:
        a = clamp(t / 0.25) * clamp((ov["dur"] - t) / 0.4)
        if a > 0:
            f.c.drawRect(R(-2000, -2000, C.W + 4000, C.H + 4000), P(C.LINE_BG, 0.55 * a))   # the whole frame, any shape
            if f.vertical:                                   # a Short: two lines, centred on the vertical frame
                cx = C.W / 2 + getattr(f, "vdx", 0.0)
                words = f.film.tl["title"].split()
                world.text(f.c, " ".join(words[:2]), cx, C.H / 2 - 20, 110, a=a, align="center")
                world.text(f.c, " ".join(words[2:]), cx, C.H / 2 + 110, 110, a=a, align="center")
            else:
                world.text(f.c, f.film.tl["title"], C.W / 2, C.H / 2 + 40, 120, a=a, align="center")
    hud(f)


def s3(f):
    i, ts, u = shot(f)
    t = f.time()
    sx = 120 + 420 * clamp((t - ev(f, "the slate strip")) / 7.0)
    grow = after(f, "the grey pool spreads", 1.2)
    st = dict(notes=3, light="dawn", strip=sx, pool=0.08 + 0.85 * grow, clock_time=(6, 42))
    frames = [(420, 540, 2.2), (720, 800, 3.6), (420, 570, 3.2)]       # the insert holds his foot and the pool reaching it
    cx, cy, z = frames[i]
    cam(f, cx, cy, z, u)
    with f.layer(1.0):
        room(f, st)
        out_u = after(f, "his foot touches", 0.8) * (1 - after(f, "the foot goes back", 0.6))
        expr = blend_expr(SLEEPY, DREAD, after(f, "the pool touches", 0.6))
        p = bed_pose(t, 0.25 * out_u, expr, x=HIP_BED[0] + 60 * out_u)
        if out_u > 0.0:                                        # his near foot slides out over the side, down to the tile
            p.foot_near = lerp((p.hip[0] + 176, 748), (p.hip[0] + 64, FLOOR - 2), ease_in_out(out_u))
        draw_bed_hero(f, p, foot_x=p.hip[0] + 170)
    hud(f)


def press_pose(f, t, nk, t_press, expr, write_t=None, sit=1.0):
    """Sitting up in bed, he writes on the pad, then reaches to press note nk on the wall."""
    x, y = NOTES[nk][0], NOTES[nk][1]
    reach = after(f, t_press, 0.7) if isinstance(t_press, str) else 0.0
    hipx = HIP_BED[0] + clamp((x - 640) / 300) * 300 * reach
    p = bed_pose(t, sit, expr, x=hipx, reach_lean=0.15 * reach)
    k = HERO.skeleton(p, t)
    writing = (k["sh"][0] + 60, k["sh"][1] + 70)
    return p, writing, (x, y)


def pad_at(c, hand, txt=None, write=0.0):
    """The notepad in his near hand; txt appears as he writes it."""
    hx, hy = hand
    c.drawRect(R(hx - 10, hy - 50, 68, 56), P(C.FMM_NOTE))
    c.drawRect(R(hx - 10, hy - 50, 68, 56), P(C.LINE_INK, stroke=2))
    if txt and write > 0:
        world.text(c, txt[: max(1, int(len(txt) * write))], hx + 24, hy - 12, 28, h=C.FMM_NOTE_INK, align="center")


def write_and_press(f, p, nt, txt, w0, tp, big=False, reach_dur=1.2):
    """He writes the time on the pad (from w0), his pen hand carries the torn-off note up to the wall and presses it
    on at tp, then both hands ease back down. One smooth motion: every hand travels from where it was."""
    c, t = f.c, f.time()
    k = HERO.skeleton(p, t)
    writing = (k["sh"][0] + 60, k["sh"][1] + 70)
    pen = (writing[0] + 8, writing[1] - 6)
    a = ease_in_out(clamp((t - (tp - reach_dur)) / reach_dur))   # up to the wall
    b = ease_in_out(clamp((t - (tp + 0.35)) / 1.1))          # and back down
    # the pad rides in his far hand; the pen, then the note, in his near hand, which the rig draws in front of his
    # head: the press is always seen, never hidden behind him
    if t < tp - reach_dur:
        out = draw_bed_hero(f, p, touch={"hand_far": writing, "hand_near": pen})
        pad_at(c, out["limbs"]["hand_far"], txt, clamp((t - w0) / 1.2))
        px, py = out["limbs"]["hand_near"]
        c.drawLine(px, py, px + 12, py - 30, P(C.LINE_TEXT, stroke=4))
        return out
    if t < tp + 0.35:
        touch = {"hand_far": writing}
        if a >= 0.999:
            touch["hand_near"] = nt
        arc = math.sin(math.pi * a)                            # the hand swings out and up, never across his face
        way = within_reach(HERO, p, t, (lerp(pen, nt, a)[0] + 26 * arc, lerp(pen, nt, a)[1] + 14 * arc))
        out = draw_bed_hero(f, p, touch, near=way)
        pad_at(c, out["limbs"]["hand_far"])
        if t < tp:
            note(c, *out["limbs"]["hand_near"], txt, big=big)
        return out
    out = draw_bed_hero(f, p, {}, near=lerp(nt, drift(HERO, p, t, 1), b), far=lerp(writing, rest_far(HERO, p, t), b))
    if b < 0.7:
        pad_at(c, out["limbs"]["hand_far"])
    return out


def s4(f):
    i, ts, u = shot(f)
    t = f.time()
    pressed = t >= ev(f, "he presses it")
    st = dict(notes=4 if pressed else 3, light="dawn", strip=540, pool=0.6 - 0.4 * after(f, "the pool shrinks", 1.0),
              clock_time=(6, 43))
    frames = [(560, 620, 3.2), (560, 520, 2.2), (470, 590, 2.2)]   # the last shot holds his whole lie-back
    cx, cy, z = frames[i]
    cam(f, cx, cy, z, u)
    with f.layer(1.0):
        room(f, st)
        sit = 1.0 - after(f, "he sinks back", 1.8)
        expr = blend_expr(SLEEPY, SMUG, after(f, "6:00 written", 0.6))     # faces change over 0.6 s, never in a frame
        tp = ev(f, "he presses it")
        lean = ease_in_out(clamp((t - (tp - 1.2)) / 1.2)) * (1 - after(f, "he sinks back", 1.8))
        p = bed_pose(t, sit, expr, x=HIP_BED[0] + 120 * lean)    # he shuffles toward the spot (no lean: his head stays clear)
        write_and_press(f, p, NOTES[3][:2], "6:00", ev(f, "pen on"), tp)
        ghost(f, line_visit(f), GHOST_HIP, facing=1, lean=0.7)
    hud(f)


def blend_pose(pa, pb, u):
    """One pose eased into another (hip, lean, feet, head, look, face): the body never switches in a frame."""
    u = clamp(u)
    if u <= 0:
        return pa
    if u >= 1:
        return pb
    ea = pa.expr if isinstance(pa.expr, dict) else EXPRESSIONS[pa.expr]
    eb = pb.expr if isinstance(pb.expr, dict) else EXPRESSIONS[pb.expr]
    p = Pose(hip=lerp(pa.hip, pb.hip, u), facing=pb.facing, lean=pa.lean + (pb.lean - pa.lean) * u,
             expr=blend_expr(ea, eb, u), look=lerp(pa.look, pb.look, u),
             head_tilt=pa.head_tilt + (pb.head_tilt - pa.head_tilt) * u,
             head_drop=pa.head_drop + (pb.head_drop - pa.head_drop) * u)
    p.foot_near = lerp(pa.foot_near, pb.foot_near, u)
    p.foot_far = lerp(pa.foot_far, pb.foot_far, u)
    return p


def kneel_on_bed(t, x, lean, expr):
    """Up on his knees on the mattress, shins along the bed behind him."""
    p = Pose(hip=(x, 700 + 1.5 * math.sin(t * 0.9)), facing=1, lean=lean + 0.02 * math.sin(t * 0.8), expr=expr,
             look=(1.0, 0.3))
    p.foot_near, p.foot_far = (x - 90, 752), (x - 100, 754)
    return p


def within_reach(fig, p, t, target, side="hand_near", margin=4.0):
    """The nearest point to `target` his hand can really reach: a hand that falls short, never an IK miss."""
    k = fig.skeleton(p, t)
    s, f = k["s"], k["f"]
    sh = k["sh"]
    root = (sh[0] + f * 6 * s, sh[1] + 16 * s) if side == "hand_near" else (sh[0] - f * 10 * s, sh[1] + 14 * s)
    dx, dy = target[0] - root[0], target[1] - root[1]
    d = math.hypot(dx, dy) or 1.0
    reach = (fig.UPPER_ARM + fig.FORE_ARM) * s - margin
    if d <= reach:
        return target
    return (root[0] + dx / d * reach, root[1] + dy / d * reach)


def hands_to_pad(f, p, t, w0, txt, write_dur=1.0, prev=None):
    """His hands come to the pad and pen over 0.6 s before w0 (from wherever they were), then he writes."""
    c = f.c
    k = HERO.skeleton(p, t)
    writing = (k["sh"][0] + 60, k["sh"][1] + 70)
    pen = (writing[0] + 8, writing[1] - 6)
    g = ease_in_out(clamp((t - (w0 - 0.6)) / 0.6))
    if g < 1:
        a0 = prev or (rest_far(HERO, p, t), drift(HERO, p, t, 1))
        out = draw_bed_hero(f, p, {}, far=lerp(a0[0], writing, g), near=lerp(a0[1], pen, g),
                            blanket_at=getattr(f, "_blanket_at", None))
        if g > 0.4:
            pad_at(c, out["limbs"]["hand_far"])
        return out
    out = draw_bed_hero(f, p, touch={"hand_far": writing, "hand_near": pen}, blanket_at=getattr(f, "_blanket_at", None))
    pad_at(c, out["limbs"]["hand_far"], txt, clamp((t - w0) / write_dur))
    px, py = out["limbs"]["hand_near"]
    c.drawLine(px, py, px + 12, py - 30, P(C.LINE_TEXT, stroke=4))
    return out


def snooze_press(f, slaps, nk, txt, t_up, w0, tp, expr_up=SMUG, look=None, reach_dur=1.2, write_dur=1.0):
    """The snooze-and-promise motion, continuous: lying back he slaps (if any), sits up from t_up, writes from w0,
    shuffles toward note nk's spot and presses it on at tp with his near hand, then settles back."""
    t = f.time()
    nt = NOTES[nk][:2]
    hipx = min(max(nt[0] - 120, HIP_BED[0]), 840)
    up = ease_in_out(clamp((t - t_up) / 0.9))
    shuffle = ease_in_out(clamp((t - (tp - reach_dur)) / reach_dur)) * (1 - ease_in_out(clamp((t - (tp + 0.6)) / 1.2)))
    if up <= 0:
        p, touch, tgt = slap_pose(f, t, slaps)
        return draw_bed_hero(f, p, touch, far=tgt), p
    p = bed_pose(t, 0.15 + 0.85 * up, blend_expr(SLEEPY, expr_up, up), x=HIP_BED[0] + (hipx - HIP_BED[0]) * shuffle)
    if look:
        p.look = look
    if t < w0:                                                 # sitting up, hands still at rest
        return draw_bed_hero(f, p), p
    if t < tp - reach_dur:
        return hands_to_pad(f, p, t, w0 + 0.6, txt, write_dur), p
    return write_and_press(f, p, nt, txt, w0, tp, reach_dur=reach_dur), p


def s5(f):
    i, ts, u = shot(f)
    t = f.time()
    tp, sl = ev(f, "note five"), ev(f, "two quick slaps")
    st = dict(notes=4 + (1 if t >= tp else 0), light="dawn", strip=600, pool=0.2 + 0.5 * after(f, "the pool wider", 1.2),
              clock_time=(6, 50), ring=1.0 if t < sl else 0.0)
    frames = [(300, 560, 3.2), (760, 600, 1.5), (480, 640, 2.2), (820, 545, 4.0)]
    cx, cy, z = frames[i]
    cam(f, cx, cy, z, u)
    with f.layer(1.0):
        room(f, st)
        out, p = snooze_press(f, [sl, sl + 0.3], 4, "5:45", t_up=tp - 2.7, w0=tp - 2.0, tp=tp)
        ripple(f.c, f, out["sh"], ev(f, "a shorter ripple"), 1.0, 0.7)
        ghost(f, line_visit(f), GHOST_HIP, facing=1, lean=0.7)
    hud(f)


def s6(f):
    """Slap, slap (neat); a runner passes; he sits up, eyes on the shoes; the double at his shoulder; the pen instead."""
    i, ts, u = shot(f)
    t = f.time()
    sl, su, pen, tp = ev(f, "slap, slap"), ev(f, "he sits up"), ev(f, "pen instead"), ev(f, "note six")
    st = dict(notes=5 + (1 if t >= tp else 0), light="dawn", strip=670, ring=1.0 if t < sl else 0.0,
              pool=0.55 + 0.15 * after(f, "he sits up", 1.0), clock_time=(7, 0))
    frames = [(226, 620, 5.0), (580, 470, 1.9), (600, 600, 2.2), (680, 600, 3.2)]   # shot 2: him and the shutter gap
    cx, cy, z = frames[i]
    cam(f, cx, cy, z, u)
    with f.layer(1.0):
        room(f, st)
        g = after(f, "pen instead", 0.6)
        out, p = snooze_press(f, [sl, sl + 0.3], 5, "5:30", t_up=su, w0=pen, tp=tp,
                              expr_up=blend_expr(DREAD, SMUG, g), look=lerp((1.0, 0.45), (1.0, 0.1), g),
                              reach_dur=0.8, write_dur=0.6)
        ripple(f.c, f, out["sh"], sl + 0.4, 0.6, 0.6)
        k = HERO.skeleton(p, t)
        ghost(f, line_visit(f), (330, 690), facing=1, lean=0.35,
              hand=(k["sh"][0] - 12, k["sh"][1] + 8))                  # behind him, a hand on his shoulder
    hud(f)


def s7(f):
    """The hour, one continuous motion: the knob rolls a full hour; he sits up and writes 4:30 big; shuffles to the
    foot of the bed, kneels up and carries it to the far end of the row; slides back; sinks into the biggest ripple."""
    i, ts, u = shot(f)
    t = f.time()
    f._blanket_at = ((HIP_BED[0] + 60, HIP_BED[1]), 820)       # he crawls out from under it: it stays on the bed
    kt, w0 = ev(f, "the knob rolls"), ev(f, "4:30 written") - 1.0
    tsr, tp, tr = ev(f, "the long stretch"), ev(f, "seven notes"), ev(f, "the biggest ripple")
    st = dict(notes=7 if t >= tp else 6, light="dawn", strip=700, pool=0.6 - 0.45 * after(f, "the biggest ripple", 1.5),
              clock_time=(7, 2) if t < kt else (8, 0))
    frames = [(226, 620, 5.0), (420, 470, 3.2), (760, 600, 1.5), (440, 600, 3.2)]
    cx, cy, z = frames[i]
    cam(f, cx, cy, z, u)
    n7 = NOTES[6][:2]
    up = ease_in_out(clamp((t - (kt + 1.0)) / 0.8))
    m = ease_in_out(clamp((t - (tsr - 1.6)) / 1.4))            # to the foot of the bed, up on his knees
    b = ease_in_out(clamp((t - (tp + 0.3)) / 1.0))             # back up the bed (done before he sinks)
    s = ease_in_out(clamp((t - tr) / 1.8))                     # sinking back
    base = bed_pose(t, 0.4 + 0.6 * up, blend_expr(SLEEPY, SMUG, up))
    p = blend_pose(base, kneel_on_bed(t, 908, 0.8, SMUG), m * (1 - b))
    if s > 0:
        p = blend_pose(p, bed_pose(t, 1.0 - s, blend_expr(SMUG, X(lid=0.9, mouth=0.6, brow=-0.2), s)),
                       ease_in_out(clamp((t - tr) / 0.3)))
    with f.layer(1.0):
        room(f, st)
        k = HERO.skeleton(p, t)
        if t < kt + 1.2:                                       # the knob: the hand eases on and off the key
            a = ease_in_out(clamp((t - (kt - 0.4)) / 0.4)) * (1 - ease_in_out(clamp((t - (kt + 0.6)) / 0.5)))
            rest = (k["sh"][0] + 40, k["hip"][1] - 30)
            out = draw_bed_hero(f, p, {"hand_far": KEY} if a >= 0.999 else {}, far=lerp(rest, KEY, a))
        elif t < tsr - 1.6:                                    # sits up, writes 4:30
            out = hands_to_pad(f, p, t, w0, "4:30", 1.0)
        elif t < tp + 0.4:                                     # carries it out and up, presses it on
            writing = (k["sh"][0] + 60, k["sh"][1] + 70)
            carry = (k["sh"][0] + 50, k["sh"][1] + 30)
            g = ease_in_out(clamp((t - (tsr - 1.6)) / 0.5))
            a = ease_in_out(clamp((t - (tsr - 0.2)) / (tp - tsr + 0.2)))
            arc = math.sin(math.pi * a)
            near = lerp(lerp((writing[0] + 8, writing[1] - 6), carry, g), n7, a)
            near = within_reach(HERO, p, t, (near[0] + 26 * arc, near[1] + 14 * arc))
            out = draw_bed_hero(f, p, {"hand_near": n7} if t >= tp else {}, near=near,
                                far=lerp(writing, rest_far(HERO, p, t), g))
            if m < 0.5:
                pad_at(f.c, out["limbs"]["hand_far"])
            if t < tp:
                note(f.c, *out["limbs"]["hand_near"], "4:30", big=True)
        elif s <= 0:                                           # lets go, slides back up the bed
            out = draw_bed_hero(f, p, {}, near=within_reach(HERO, p, t, lerp(n7, drift(HERO, p, t, 1),
                                                                          ease_in_out(clamp((t - (tp + 0.4)) / 0.8)))))
        else:
            out = draw_bed_hero(f, p)
        if s > 0:
            ripple(f.c, f, out["sh"], tr, 2.6, 1.4)
        ghost(f, line_visit(f), GHOST_HIP, facing=1, lean=0.7)
    hud(f)


def s8(f):
    i, ts, u = shot(f)
    t = f.time()
    dying = 1 - after(f, "relapse:", 1.2)
    st = dict(notes=7, light="dawn", strip=760, pool=0.2, ring=0.6 * dying if t < ev(f, "relapse:") + 1.2 else 0.0,
              dead=t > ev(f, "relapse:") + 1.2, clock_time=(8, 0), lamp=0.8)
    frames = [(226, 620, 5.0), (470, 640, 2.2)]
    cx, cy, z = frames[i]
    cam(f, cx, cy, z, u)
    with f.layer(1.0):
        room(f, st)
        draw_bed_hero(f, bed_pose(t, 0.0, ASLEEP))
        # the cloud sags and comes apart: no ghost rises
        sag = clamp((t - ev(f, "the cloud sags")) / 1.6)
        if 0 <= sag < 1:
            ghost(f, 0.35 * (1 - sag), (GHOST_HIP[0], GHOST_HIP[1] + 80 * sag), facing=1, lean=0.6)
    hud(f)


def s9(f):
    i, ts, u = shot(f)
    t = f.time()
    gone = clamp(t / 4.0)
    st = dict(notes=7, light="dawn" if t < ev(f, "van wheels") else "late", strip=760 + 700 * gone,
              strip_a=1 - gone, pool=0.2 + 0.4 * clamp(t / 7), dark_notes=t > ev(f, "the notes go dark"),
              dead=True, clock_time=(8, 0), lamp=0.6)
    frames = [(760, 560, 1.5), (630, 370, 5.0)]
    cx, cy, z = frames[i]
    cam(f, cx, cy, z, u)
    with f.layer(1.0):
        room(f, st)
        draw_bed_hero(f, bed_pose(t, 0.0, ASLEEP))
    hud(f)


LATE = dict(notes=7, light="late", strip=1380, strip_col=C.FMM_LATE, dead=True, clock_time=(8, 0), lamp=0.0)


def s10(f):
    i, ts, u = shot(f)
    t = f.time()
    st = dict(LATE, pool=0.7, climb=0.75 * after(f, "the pool up", 1.5) + 0.2)
    frames = [(380, 600, 3.2), (226, 620, 5.0), (760, 560, 1.5)]
    cx, cy, z = frames[i]
    cam(f, cx, cy, z, u)
    with f.layer(1.0):
        room(f, st)
        p, touch, tgt = slap_pose(f, t, [ev(f, "slap, slap"), ev(f, "slap, slap") + 0.4], expr=ASHEN, up=0.1)
        if t < ev(f, "his eyes open"):
            p.expr = ASLEEP
        draw_bed_hero(f, p, touch, far=tgt)
    hud(f)


def s11(f):
    i, ts, u = shot(f)
    t = f.time()
    frames = [(600, 560, 2.2), (400, 600, 3.2)]
    cx, cy, z = frames[i]
    cam(f, cx, cy, z, u)
    with f.layer(1.0):
        room(f, dict(LATE, pool=0.75, climb=0.95))
        draw_bed_hero(f, bed_pose(t, 0.3, ASHEN))
    k = clamp((ev(f, "the room returns") - t) / 0.6)
    if k > 0:                                                   # STOP C 3: the card on a clean dark frame
        f.c.drawRect(R(0, 0, C.W, C.H), P(C.LINE_BG, 0.5 * k * clamp((t - ev(f, "stat: 7")) / 0.5)))   # qa 25: 0.8 fell under 0.08
    world.stat_card(f.c, "7 PROMISES", "= 0 KILOMETRES", t - ev(f, "stat: 7") if k > 0 else 0)
    hud(f)


def s12(f):
    """Twice the hand goes to the winding key and comes away; then he eases up and writes the next note: 4:00."""
    i, ts, u = shot(f)
    t = f.time()
    st = dict(LATE, pool=0.75, climb=0.95)
    frames = [(250, 545, 3.2), (330, 600, 3.2), (520, 640, 3.2)]
    cx, cy, z = frames[i]
    cam(f, cx, cy, z, u)
    t8 = ev(f, "note eight")
    up = ease_in_out(clamp((t - (t8 - 2.0)) / 0.9))
    p = bed_pose(t, 0.35 + 0.65 * up, ASHEN)
    with f.layer(1.0):
        room(f, st)
        k = HERO.skeleton(p, t)
        rest = (k["sh"][0] + 40, k["hip"][1] - 30)
        r1 = after(f, "the key, first reach", 0.5) * (1 - after(f, "the key, first reach", 0.5, 0.9))
        r2 = after(f, "the key, second reach", 0.5) * (1 - after(f, "the key put back", 0.5))
        reach = max(r1, r2)
        if t < t8 - 1.4:
            draw_bed_hero(f, p, {"hand_far": KEY} if reach > 0.97 else {}, far=lerp(rest, KEY, reach))
        else:
            hands_to_pad(f, p, t, t8 - 0.8, "4:00", 1.0, prev=(rest, drift(HERO, p, t, 1)))
        ghost(f, line_visit(f), GHOST_HIP, facing=1, lean=0.7)
    hud(f)


def s13(f):
    """Note eight has to go a hand further: up on his knees at the foot of the bed he stretches, and falls short. To keep
    his own rule he climbs off the bed, stands, and walks along the notes toward the door. One continuous motion."""
    i, ts, u = shot(f)
    t = f.time()
    f._blanket_at = ((HIP_BED[0] + 60, HIP_BED[1]), 820)
    st = dict(LATE, pool=0.75, climb=0.95)
    frames = [(780, 620, 1.8), (760, 560, 1.5), (860, 600, 2.2)]   # shot 1 shows the gap to the spot
    cx, cy, z = frames[i]
    cam(f, cx, cy, z, u)
    sf, upt = ev(f, "the stretch falls short"), ev(f, "feet on the tile")
    s = ease_in_out(clamp((t - sf) / 0.9))
    g = ease_in_out(clamp((t - upt) / 1.0))
    w = clamp((t - upt - 0.8) / 4.2)
    walk = ease_in_out(clamp(w / 0.12)) * (1 - ease_in_out(clamp((w - 0.88) / 0.12)))
    stand = stand_pose(880 + 110 * ease_in_out(w), t, ASHEN, walk=walk)
    p = blend_pose(blend_pose(bed_pose(t, 1.0, ASHEN), kneel_on_bed(t, 790, 0.45, ASHEN), s), stand, g)
    with f.layer(1.0):
        room(f, st)
        k = HERO.skeleton(p, t)
        carry = (k["sh"][0] + 40, k["sh"][1] + 60)
        short = within_reach(HERO, p, t, NOTE8[:2])            # the spot is out of reach: his hand stops short
        near = lerp(carry, short, s * (1 - g))
        out = f.character(HERO, p) if False else draw_bed_hero(f, p, {}, near=near)
        note(f.c, *out["limbs"]["hand_near"], NOTE8[2])
    hud(f)


def kneel_scene(f, reach_frac, expr, lit=0.0, collapse=0.0, gold=0.0, lifted=False, frames=None, ghost_t=None,
                lean=None):
    i, ts, u = shot(f)
    t = f.time()
    st = dict(LATE, pool=0.85 * (1 - collapse) + 0.08 * collapse, climb=1.0 * (1 - collapse), lit_notes=lit,
              shoe_lifted=lifted or None)
    cx, cy, z = frames[i]
    cam(f, cx, cy, z, u)
    with f.layer(1.0):
        room(f, st)
        if lit > 0:                                             # the white strip sweeping along the row to the door
            strip(f.c, 160 + 900 * lit, C.FMM_LATE, 1.4)
        lean = 0.25 + 0.6 * reach_frac if lean is None else lean   # he bends down to the shoe as he reaches
        p = kneel_pose(960, t, expr, lean=lean)
        if getattr(f, "_look", None):
            p.look = f._look
        k = HERO.skeleton(p, t)
        shoe_pt = (SHOES[1] + 20, FLOOR - 46)                    # the shoe's collar: where fingers close
        rest = within_reach(HERO, p, t, (k["sh"][0] + 50, k["hip"][1] + 20))
        stop = (shoe_pt[0] - 60, shoe_pt[1] - 80)                 # where "three centimetres short" stops: clear air
        if reach_frac <= 0.8:                                     # (above and before the shoe; the gap must read)
            near = lerp(rest, stop, reach_frac / 0.8)
        else:                                                     # ... then on to the grip point, continuously
            near = lerp(stop, shoe_pt, (reach_frac - 0.8) / 0.2)
        chest = (k["sh"][0] - 6, k["sh"][1] + 96)               # note eight, held at his chest, clear of 4:30
        hipside = (k["hip"][0] - 110, k["hip"][1] + 30)         # ... and back behind him as he bends to the shoe
        far = lerp(chest, hipside, ease_in_out(clamp((lean - 0.4) / 0.3)))
        if lifted:
            lift = lifted if isinstance(lifted, float) else 1.0
            held = within_reach(HERO, p, t, lerp(shoe_pt, (k["sh"][0] + 10, k["sh"][1] + 130), lift))
            p.hand_far = within_reach(HERO, p, t, lerp(far, rest, 0.25 * ease_in_out(lift)), side="hand_far")   # it opens and drops the note where it is
            out = f.character(HERO, p, touch={"hand_near": held})
            shoe(f.c, held[0] - 36, held[1] + 46, 1.0, rot=-10 * lift)
            fall = ease_in_out(clamp(lift * 2.0))                 # note eight drops from his hand to the tile
            note(f.c, *lerp(out["limbs"]["hand_far"], (k["hip"][0] + 40, FLOOR - 14), fall), NOTE8[2])
        else:
            touch = {"hand_near": within_reach(HERO, p, t, shoe_pt)} if reach_frac >= 1 else {}   # no reach assist: no jolt at the lift
            p.hand_far = within_reach(HERO, p, t, far, side="hand_far")
            if reach_frac < 1:
                p.hand_near = within_reach(HERO, p, t, near)
            out = f.character(HERO, p, touch=touch)
            note(f.c, *out["limbs"]["hand_far"], NOTE8[2])
        if ghost_t is not None and shot(f)[0] != 1:               # never in the insert of the stopped hand
            ghost(f, line_visit(f), (860, 700), facing=1, lean=0.35,
                  hand=(k["sh"][0] - 12, k["sh"][1] + 8),
                  source=(760, FLOOR - 10))                   # rises behind him, not over the shoes
    hud(f)
    return out


def s14(f):
    t = f.time()
    r = 0.8 * after(f, "his hand drifts", 1.2)                  # stops visibly short: the gap must read
    kneel_scene(f, r, blend_expr(ASHEN, DREAD, after(f, "it stops short", 0.6)),
                frames=[(880, 620, 2.4), (1060, 790, 3.6), (930, 640, 2.6)], ghost_t=ev(f, "it stops short") - 0.6)


def s15(f):
    """STOP C 1, the turn as a picture: the light crosses his face (close); his view pans the note trail, note by
    note, across the wall to the door and down to the shoes (no figure in it: it is what he sees); a held reaction."""
    i, ts, u = shot(f)
    t = f.time()
    lit = clamp((t - ev(f, "the light reaches")) / 2.0)
    if i == 1:
        e = ease_in_out(u)
        f.cam = Cam(cx=240 + 860 * e, cy=470 + 300 * e * e + headroom(f), zoom=2.6)
        with f.layer(1.0):
            room(f, dict(LATE, pool=0.85, climb=1.0, lit_notes=1.0))
            strip(f.c, 160 + 900 * e, C.FMM_LATE, 1.4)
        hud(f)
        return
    if f.scene["id"] == "s15b":                                  # the held silence: the same close, pushing on,
        f._look = lerp((1.0, -0.4), (1.0, 0.7), after(f, "his eyes drop", 0.8))   # his eyes drop to the shoes
        kneel_scene(f, 0.8, WIDE, lit=1.0, frames=[(980, 600, 3.6 * 1.025)], lean=0.35)
        return
    kneel_scene(f, 0.8, blend_expr(DREAD, WIDE, after(f, "his brows lift", 0.6)), lit=lit,
                frames=[(980, 600, 3.2), (980, 600, 3.2), (980, 600, 3.6)], lean=0.35)


def s16(f):
    t = f.time()
    grip = after(f, "fingers close", 0.4)
    lift = after(f, "the shoe lifts", 1.0)
    col = after(f, "the pool collapses", 1.2)
    down = after(f, "fingers close", 0.9, -0.9)                  # bend down over 0.9 s before the grip
    kneel_scene(f, 0.8 + 0.2 * grip, blend_expr(WIDE, CALM, after(f, "the pool collapses", 0.8)), lit=1.0,
                collapse=col, lifted=lift if lift > 0 else False, lean=0.35 + 0.5 * down - 0.5 * lift,
                frames=[(1100, 790, 3.6), (760, 600, 1.5), (980, 640, 3.2)])


def s17(f):
    i, ts, u = shot(f)
    t = f.time()
    st = dict(LATE, pool=0.08, climb=0.0, shoe_lifted=True, face_down=after(f, "the clock turned", 1.4),
              peeled=t >= ev(f, "the last note peeled"))
    frames = [(240, 640, 5.0), (980, 640, 2.2), (980, 640, 3.2)]
    cx, cy, z = frames[i]
    cam(f, cx, cy, z, u)
    with f.layer(1.0):
        room(f, st)
        if i == 0:                                              # the same flat right hand lays the clock face-down
            p = bed_pose(t, 1.0, CALM, x=420)
            p.foot_near, p.foot_far = (540, FLOOR - 4), (520, FLOOR - 2)
            hold = (CLOCK[0] + 10, CLOCK[1] - 30 + 40 * after(f, "the clock turned", 1.4))
            f.character(HERO, p, touch={"hand_far": hold})
        else:
            peel = after(f, "the last note peeled", 0.8, -1.0)
            back = after(f, "the last note peeled", 0.9, 0.2)
            p = stand_pose(1010, t, CALM, lean=0.04 + 0.36 * peel * (1 - back))
            k = HERO.skeleton(p, t)
            rest = (k["sh"][0] + 40, k["hip"][1] - 10)
            nt = NOTES[6][:2]
            hand = lerp(rest, nt, peel) if t < ev(f, "the last note peeled") else \
                lerp(nt, (k["sh"][0] + 50, k["sh"][1] + 90), back)
            on_note = peel >= 0.999 and t < ev(f, "the last note peeled") + 0.1
            if not on_note:
                p.hand_near = within_reach(HERO, p, t, hand)
            out = f.character(HERO, p, touch={"hand_near": nt} if on_note else {})
            if t >= ev(f, "the last note peeled"):
                crumple = after(f, "the note crumpled", 0.6)
                hx, hy = out["limbs"]["hand_near"]
                if crumple < 1:
                    note(f.c, hx, hy, "4:30", big=True, a=1 - crumple)
                f.c.drawCircle(hx, hy, 16 * crumple, P(C.FMM_NOTE, crumple))
            # the shoe rests at his feet now, by the bed
            shoe(f.c, 900, FLOOR, 1.0)
    hud(f)


def s18(f):
    i, ts, u = shot(f)
    t = f.time()
    gold = after(f, "gold light", 2.0)
    st = dict(LATE, pool=0.06, climb=0.0, shoe_lifted=True, face_down=1.0, peeled=True, gold=0.0)
    frames = [(880, 640, 2.2), (930, 800, 3.6), (760, 560, 1.5)]   # shot 2: the shoe in his lap, centred
    cx, cy, z = frames[i]
    cam(f, cx, cy, z, u)
    with f.layer(1.0):
        room(f, st)
        if gold > 0:
            f.c.drawCircle(1000, 760, 260, P(C.SUNRISE, 0.10 * gold, blur=90))
        p = floor_sit_pose(860, t, CALM)
        hipn = (p.hip[0] + 8, p.hip[1] - 4)
        knee = two_bone(hipn, p.foot_near, HERO.THIGH, HERO.SHIN, -1)[0]
        lap = lerp(hipn, knee, 0.62)                               # the shoe rests on his thighs
        sx, sy = lap[0] - 52, lap[1] - 6
        loosen = after(f, "the bow loosens", 1.5)
        a = (sx + 58 + 6 * math.sin(t * 3) * loosen, sy - 56)
        b = (sx + 72, sy - 52 + 4 * math.sin(t * 2.6) * loosen)
        out = f.character(HERO, p, touch={"hand_near": a, "hand_far": b})
        if gold > 0:                                               # gold light sliding along the laces
            gx = sx + 20 + 80 * gold
            f.c.drawCircle(gx, sy - 40, 80, P(C.SUNRISE, 0.30 * gold, blur=30))
        shoe(f.c, sx, sy, 1.0, gold=gold, bow=1 - 0.7 * loosen, rot=-6)   # in his lap, in front of his legs
        for limb in ("hand_far", "hand_near"):                     # his fingers stay on the laces, over the shoe
            hx, hy = out["limbs"][limb]
            f.c.drawCircle(hx, hy, rig.HAND, P(C.STICK_CREAM))
            f.c.drawCircle(hx, hy, rig.HAND, P(C.STICK_CONTOUR, stroke=2.5))
    hud(f)


def s19(f):
    """The CTA end card (director-rules): the lamp swinging with dust; the question and "Tell us in the comments."
    come from timeline.json captions; a red SUBSCRIBE button lands and settles."""
    t = f.time()
    span = f.scene["end"] - f.scene["start"]
    f.cam = Cam(zoom=1.0 + 0.03 * clamp(t / span))
    f.c.drawColor(world.col(C.LINE_BG))
    s = 20 * math.sin(t * 0.7) + 6 * math.sin(t * 1.9)
    with f.layer(1.0):
        world.bulb(f.c, 960 + s, 160, 0.7 + 0.22 * math.sin(t * 1.3 + 1.0), C.LAMP_LIGHT)
        for k in range(12):                                    # dust in the light
            dx = 300 * (hash01("dust", k) - 0.5) + 20 * math.sin(t * 0.5 + k)
            dy = 200 + 500 * ((hash01("dusty", k) + t * 0.03) % 1.0)
            f.c.drawCircle(960 + s * dy / 700 + dx * dy / 700, dy, 2.2, P(C.LAMP_LIGHT, 0.5))
    u = after(f, "the subscribe button", 0.35)
    if u > 0:
        k = 1.0 + 0.12 * (1 - u) + 0.03 * math.sin(t * 2.4) * u
        f.c.save()
        f.c.translate(960, 760)
        f.c.scale(k, k)
        f.c.drawRoundRect(R(-210, -50, 420, 100), 50, 50, P(C.DEMON_GLOW, u))
        world.text(f.c, "SUBSCRIBE", 0, 19, 54, h=C.LINE_TEXT, a=u, align="center")
        f.c.restore()


SCENES = {f"s{k}": globals()[f"s{k}"] for k in range(1, 20)}
SCENES["s15b"] = s15                                              # the held silence before the grip (sound step)


def VFOCUS(T):
    return 0.0
