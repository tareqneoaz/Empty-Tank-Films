"""The villain: a violet cloud of overlapping blurred circles with tiny glowing dot eyes.

It is ALWAYS born from something already on screen — pass that object's point as `source`.
size 0..1 = how much of it has swelled out; it breathes and leans toward its target.
"""
import math

from . import config as C
from .draw import paint
from .rng import hash01, noise1


def cloud(pen, source, size, t, toward=(0.0, -1.0), reach=260, eyes=True, alpha=1.0, key="villain",
          puffs=11, gaze=(0.0, 0.0), fury=0.0):
    """Draw the cloud. Returns its centre and radius (for text placement / QA).
    fury 0..1: the dot eyes narrow and slant, the glow burns hotter."""
    if size <= 0.001:
        return source, 0.0
    sx, sy = source
    tx, ty = toward
    n = math.hypot(tx, ty) or 1
    tx, ty = tx / n, ty / n
    breathe = 1 + 0.05 * math.sin(t * 2.2)
    r_main = 46 + 120 * size
    cx = sx + tx * reach * size * 0.75
    cy = sy + ty * reach * size * 0.75
    c = pen.c
    # glow first (violet light only comes from the villain)
    pen.glow(cx, cy, r_main * 2.4, C.VILLAIN, alpha=(0.20 + 0.12 * fury) * alpha * min(1, size * 1.5))
    # stem: a trail of puffs from the source object up into the body (born from the object)
    for i in range(6):
        u = i / 5
        px = sx + (cx - sx) * u + noise1(t * 0.8 + i, key, "sx") * 10
        py = sy + (cy - sy) * u
        rr = (10 + (r_main * 0.5) * u) * breathe
        c.drawCircle(px, py, rr, paint(fill=C.VILLAIN, alpha=0.55 * alpha, blur=rr * 0.35))
    for i in range(puffs):
        a = 2 * math.pi * hash01(key, i, "a")
        d = r_main * (0.25 + 0.55 * hash01(key, i, "d"))
        wob = noise1(t * 0.9 + i * 3.1, key, "p") * 0.18
        px = cx + math.cos(a + wob) * d
        py = cy + math.sin(a + wob) * d * 0.8
        rr = r_main * (0.35 + 0.30 * hash01(key, i, "r")) * breathe
        c.drawCircle(px, py, rr, paint(fill=C.VILLAIN, alpha=0.42 * alpha, blur=rr * 0.30))
    c.drawCircle(cx, cy, r_main * 0.62 * breathe, paint(fill=C.VILLAIN, alpha=0.55 * alpha, blur=r_main * 0.25))
    if eyes and size > 0.25:
        ea = min(1.0, (size - 0.25) * 3) * alpha
        gx, gy = gaze
        for side in (-1, 1):
            ex = cx + side * r_main * 0.20 + gx * 6
            ey = cy - r_main * 0.08 + gy * 6
            # blink rarely, deterministically
            blink = 0.15 if (t * 0.37 + hash01(key, "eb")) % 1 < 0.03 else 1.0
            c.drawCircle(ex, ey, 9 + 4 * size, paint(fill=C.VILLAIN, alpha=0.9 * ea, blur=6 + 4 * fury))
            if fury > 0:
                # narrowed and slanted inner-end down: an angry squint
                c.save()
                c.rotate(math.degrees(side * 0.45 * fury), ex, ey)
                c.drawOval(_eye_rect(ex, ey, 4.5 + 2.5 * fury, 4.5 * blink * (1 - 0.6 * fury)),
                           paint(fill=C.VILLAIN_EYE, alpha=ea))
                c.restore()
            else:
                c.drawOval(_eye_rect(ex, ey, 4.5, 4.5 * blink), paint(fill=C.VILLAIN_EYE, alpha=ea))
    return (cx, cy), r_main


def _eye_rect(x, y, rx, ry):
    import skia
    return skia.Rect.MakeLTRB(x - rx, y - ry, x + rx, y + ry)


def wisp(pen, start, end, t, thick=1.0, ring=0.0, ring_r=18, alpha=1.0, key="wisp"):
    """A violet tendril from the cloud (start) to a point (end): its 'claws'. ring 0..1 wraps a cuff
    of puffs round the end point (a wrist, the back of a skull)."""
    c = pen.c
    sx, sy = start
    ex, ey = end
    n = 9
    for i in range(n + 1):
        u = i / n
        bend = math.sin(math.pi * u) * 26 * noise1(t * 0.7, key, "bend")
        px = sx + (ex - sx) * u - (ey - sy) * 0.08 * math.sin(math.pi * u) + bend
        py = sy + (ey - sy) * u + (ex - sx) * 0.08 * math.sin(math.pi * u)
        rr = (16 - 9 * u) * thick
        c.drawCircle(px, py, rr, paint(fill=C.VILLAIN, alpha=0.55 * alpha, blur=rr * 0.4))
    if ring > 0:
        k = int(3 + 7 * ring)
        for i in range(k):
            a = 2 * math.pi * i / 10 + t * 1.3
            px, py = ex + math.cos(a) * ring_r, ey + math.sin(a) * ring_r * 0.75
            c.drawCircle(px, py, 8 * thick, paint(fill=C.VILLAIN, alpha=0.6 * alpha, blur=3))


def neon(pen, cx, cy, w, h, t, alpha=1.0, key="neon"):
    """The blinding screen the villain holds up: a flat white-blue slab with a hot violet edge.
    Plain light only, never content."""
    c = pen.c
    flick = 0.92 + 0.08 * noise1(t * 9, key, "f")
    pen.glow(cx, cy, max(w, h) * 1.4, C.SCREEN_GLOW, alpha=0.55 * alpha * flick)
    pen.glow(cx, cy, max(w, h) * 0.9, C.VILLAIN, alpha=0.30 * alpha)
    import skia
    r = skia.Rect.MakeXYWH(cx - w / 2, cy - h / 2, w, h)
    c.drawRoundRect(r, 8, 8, paint(fill=C.NEON, alpha=0.95 * alpha * flick))
    c.drawRoundRect(r, 8, 8, paint(stroke=C.VILLAIN, width=5, alpha=0.8 * alpha, blur=3))
