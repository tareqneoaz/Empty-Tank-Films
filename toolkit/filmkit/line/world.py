"""The LINE look's world helpers (rebuilt 2026-12-02: the original module was not in the upload; same API as
five-more-minutes/scenes.py calls). Near-black rooms drawn as thin grey lines over dark fills, one warm light.

    P(col, a=1, blur=0, stroke=None) -> skia.Paint        R(x, y, w, h) -> skia.Rect
    lined(c, rect, r=6, fill=LINE_FILL, ink=LINE_INK, width=2.5)   a dark fill with a thin grey outline
    text(c, s, x, y, size, h=LINE_TEXT, a=1, align="left")         IBM Plex Mono SemiBold
    col(hex, a) -> skia.Color4f     FONT: the typeface     FLOOR: the floor line (world y)
"""
import skia

from .. import config as C
from ..ease import clamp, ease_in_out
from ..text import typeface

FONT = typeface(C.FONT)
FLOOR = 860


def col(hexstr, a=1.0):
    return skia.Color4f(*C.rgb(hexstr, a))


def P(colour, a=1.0, blur=0.0, stroke=None):
    p = skia.Paint(AntiAlias=True, Color4f=col(colour, max(0.0, min(1.0, a))))
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(stroke)
        p.setStrokeCap(skia.Paint.kRound_Cap)
        p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur > 0:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p


def R(x, y, w, h):
    return skia.Rect.MakeXYWH(x, y, w, h)


def lined(c, rect, r=6, fill=C.LINE_FILL, ink=C.LINE_INK, width=2.5, a=1.0):
    c.drawRoundRect(rect, r, r, P(fill, a))
    c.drawRoundRect(rect, r, r, P(ink, a, stroke=width))
    return rect


def text(c, s, x, y, size, h=C.LINE_TEXT, a=1.0, align="left"):
    """One line of text; (x, y) is the baseline anchor. Returns its box [x, y, w, h]."""
    f = skia.Font(FONT, size)
    f.setEdging(skia.Font.Edging.kAntiAlias)
    w = f.measureText(s)
    x0 = x - w / 2 if align == "center" else (x - w if align == "right" else x)
    m = f.getMetrics()
    c.drawString(s, x0, y, f, P(h, a))
    return [x0, y + m.fAscent, w, m.fDescent - m.fAscent]


def bulb(c, x, y, r=200, a=1.0, colour=C.LINE_WARM):
    """The one warm practical light: a small bright bulb and a soft radial pool round it."""
    g = skia.GradientShader.MakeRadial(skia.Point(x, y), r, [col(colour, 0.32 * a), col(colour, 0.10 * a),
                                                             col(colour, 0.0)], [0.0, 0.4, 1.0])
    c.drawCircle(x, y, r, skia.Paint(AntiAlias=True, Shader=g))
    c.drawCircle(x, y, 10, P(colour, a))


def stat_card(c, top, bottom, t, fw=C.W, fh=C.H):
    """The cost as a number: a clean dark frame, the top line in white, the bottom in the habit's crimson."""
    a = ease_in_out(clamp(t / 0.5))
    c.drawRect(R(-200, -200, fw + 400, fh + 400), P(C.LINE_BG, 0.5 * a))
    text(c, top, fw / 2, fh / 2 - 20, 96, a=a, align="center")
    text(c, bottom, fw / 2, fh / 2 + 100, 72, h=C.DEMON_GLOW, a=ease_in_out(clamp((t - 0.4) / 0.5)), align="center")
