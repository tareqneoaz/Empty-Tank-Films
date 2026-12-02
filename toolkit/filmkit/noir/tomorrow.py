"""TOMORROW-ME, the channel villain from 2026-11-09 (style bible): the hero in a crimson hoodie and crimson slippers,
relaxed and smug; out of the room he texts as the contact ME. Moved here from concepts/villain_options2.py and
villain_combo.py so every film draws him the same way.

    TWIN                      his rig (the hero's, in the "habit" palette)
    draw(c, pose, t, grey)    him, greyed by `grey` 0..1 (the cost of the night lands on him), with crimson slippers
    avatar(c, x, y, r, a)     the ME avatar: his face over the crimson hoodie collar, half-lidded and pleased
    notification(...)         a lock-screen notification from ME (the engine draws "me_text" villain lines with it)
"""
import skia

from .. import config as C
from ..character import Character
from ..draw import Pen
from .sets import FONT, P, glow

TWIN = Character("hero", design="habit", hoodie=True)
_TF = None


def _font(size):
    global _TF
    if _TF is None:
        _TF = skia.Typeface.MakeFromFile(str(FONT))
    return skia.Font(_TF, size)


def draw(c, pose, t, grey=0.0, slippers=True, ghost=1.0):
    """Tomorrow-Me. grey 0 = smug and crimson; 1 = ash-grey and wrecked (the hoodie drains with him).
    ghost (director 2026-11-10: "he looks like his friend, not a villain"): he is not really there: a crimson rim of
    light round him, a little see-through, and his eyes glow crimson. The hero never looks at him."""
    pose.drained = max(pose.drained, grey)
    if ghost > 0:                                            # the crimson rim: his silhouette, blurred, behind him
        c.saveLayer(paint=skia.Paint(ImageFilter=skia.ImageFilters.Blur(14, 14), Alphaf=0.85 * (1 - 0.6 * grey)))
        TWIN.draw(Pen(c, int(t * 30), "tomorrow-me"), pose, t, silhouette=True)
        c.drawColor(skia.Color4f(*C.rgb(C.DEMON_GLOW)), skia.BlendMode.kSrcIn)
        c.restore()
        c.saveLayer(paint=skia.Paint(Alphaf=1.0 - 0.22 * ghost))
    out = TWIN.draw(Pen(c, int(t * 30), "tomorrow-me"), pose, t)
    if ghost > 0:
        c.restore()
        import math
        r = C.HEAD_R * pose.scale                              # the rig's eye positions (character._face)
        hx, hy = out["head"]
        fx = hx + pose.facing * r * 0.26
        fy = hy + r * 0.06 + math.sin(pose.head_tilt) * r * 0.2
        g = ghost * (1 - 0.8 * grey)
        for side in (-1, 1):
            ex, ey = fx + side * r * 0.29, fy - r * 0.08
            glow(c, ex, ey, r * 0.35, C.DEMON_GLOW, 0.75 * g)
            c.drawCircle(ex, ey, r * 0.07, P(C.DEMON_GLOW, g))
    if slippers and out and "limbs" in out:
        col = C.mix(C.DEMON_GLOW, C.ASH, grey)
        for key in ("foot_far", "foot_near"):
            fx, fy = out["limbs"][key]
            r = 24 * pose.scale
            c.drawOval(skia.Rect.MakeXYWH(fx - r * 1.1, fy - r * 0.45, r * 2.2, r * 0.9), P(col))
            c.drawOval(skia.Rect.MakeXYWH(fx - r * 1.1, fy - r * 0.45, r * 2.2, r * 0.9), P(C.NOIR_INK, stroke=2))
    return out


def avatar(c, ax, ay, r=30, a=1.0):
    c.save()
    clip = skia.Path()
    clip.addCircle(ax, ay, r)
    c.clipPath(clip, doAntiAlias=True)
    c.drawCircle(ax, ay, r, P(C.mix(C.NOIR_SHADE, C.NOIR_WHITE, 0.5), a))
    c.drawOval(skia.Rect.MakeXYWH(ax - r, ay + r * 0.45, 2 * r, r * 1.4), P(C.DEMON_GLOW, a))      # the hoodie
    c.drawCircle(ax, ay - r * 0.12, r * 0.62, P(C.NOIR_WHITE, a))                                   # the face
    c.drawCircle(ax, ay - r * 0.12, r * 0.62, P(C.NOIR_INK, a, stroke=max(1.5, r * 0.07)))
    for ex in (ax - r * 0.22, ax + r * 0.22):                                                       # lidded eyes
        c.drawLine(ex - r * 0.13, ay - r * 0.2, ex + r * 0.13, ay - r * 0.2, P(C.NOIR_INK, a, stroke=max(2, r * 0.08)))
    c.drawArc(skia.Rect.MakeXYWH(ax - r * 0.25, ay - r * 0.1, r * 0.5, r * 0.32), 10, 160, False,
              P(C.NOIR_INK, a, stroke=max(2, r * 0.07)))                                            # smug smile
    c.restore()
    c.drawCircle(ax, ay, r, P(C.DEMON_GLOW, a, stroke=max(2, r * 0.1)))


def notification(c, cx, y, msg, when="now", a=1.0, size=48):
    """A lock-screen notification from ME, centred on cx, its top at y. Returns its box [x, y, w, h]."""
    f, fs = _font(size), _font(size * 0.62)
    h = size * 2.5
    r = size * 0.72
    w = max(f.measureText(msg), fs.measureText("ME") + fs.measureText(when) + size * 3) + r * 2 + size * 1.6
    x = cx - w / 2
    c.drawRoundRect(skia.Rect.MakeXYWH(x + 6, y + 10, w, h), 24, 24, P(C.NOIR_BG, 0.65 * a, blur=14))
    c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), 24, 24, P(C.NOIR_WHITE, 0.96 * a))
    c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), 24, 24, P(C.DEMON_GLOW, 0.9 * a, stroke=4))
    glow(c, cx, y + h / 2, w * 0.55, C.DEMON_GLOW, 0.18 * a)
    avatar(c, x + size * 0.5 + r, y + h / 2, r, a)
    tx = x + size + r * 2
    c.drawString("ME", tx, y + size * 0.95, fs, P(C.DEMON_GLOW, a))
    c.drawString(when, x + w - size * 0.5 - fs.measureText(when), y + size * 0.95, fs, P(C.NOIR_SHADE, a))
    c.drawString(msg, tx, y + size * 2.05, f, P(C.NOIR_INK, a))
    return [x, y, w, h]
