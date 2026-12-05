"""The channel's thumbnail look (director, 2026-11-14, from the reference channel), shared by every film.

He HOLDS the one prop at his chest; the prop is the light and lights his face from below; the top of his head falls
into shadow; the emotion is pushed (sweat drops, bags); near-black with the habit's crimson behind his head; a fat
rounded white headline with a heavy black outline across the top. Films stage their shot with their own drawing code
and call these helpers. Example: one-minute/thumbnails.py (line look), concepts/thumbs_v2/make.py (noir films).
"""
import random
from pathlib import Path

import numpy as np
import skia
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter

from . import config as C

HEAD_FONT = Path("C:/Windows/Fonts/BRLNSDB.TTF")     # Berlin Sans FB Demi Bold, read from Windows (never copied)
STAND_IN = Path("/usr/share/fonts/opentype/inter/InterDisplay-Black.otf")   # previews off Windows only


def head_font():
    """The headline typeface: Berlin Sans on the production machine; elsewhere a fat stand-in, said out loud."""
    if HEAD_FONT.exists():
        return skia.Typeface.MakeFromFile(str(HEAD_FONT))
    print(f"NOTE: {HEAD_FONT} not found: headline drawn in a stand-in font; re-run on Windows for the real one")
    return skia.Typeface.MakeFromFile(str(STAND_IN)) if STAND_IN.exists() else skia.Typeface("sans-serif",
                                                                                              skia.FontStyle.Bold())


def col(h, a=1.0):
    r, g, b = C.rgb(h)[:3]
    return skia.Color4f(r, g, b, a)


def glow(c, x, y, r, h, a):
    c.drawCircle(x, y, r, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
        skia.Point(x, y), r, [col(h, a), col(h, a * 0.4), col(h, 0.0)], [0.0, 0.45, 1.0])))


def _head_clip(c, head, r):
    c.save()
    clip = skia.Path()
    clip.addCircle(head[0], head[1], r * 0.98)
    c.clipPath(clip, doAntiAlias=True)


def underlight(c, head, r, h, a=0.5):
    """The prop's light on his face, from below (screen blend, clipped to the head)."""
    _head_clip(c, head, r)
    sh = skia.GradientShader.MakeRadial(skia.Point(head[0], head[1] + r * 1.15), r * 1.5, [col(h, a), col(h, 0.0)],
                                        [0.0, 1.0])
    c.drawCircle(head[0], head[1], r * 1.2, skia.Paint(AntiAlias=True, Shader=sh, BlendMode=skia.BlendMode.kScreen))
    c.restore()


def top_shade(c, head, r, a=0.45, h=C.LINE_BG):
    """The top of his head falls into shadow (the light is below him)."""
    _head_clip(c, head, r)
    sh = skia.GradientShader.MakeLinear([skia.Point(head[0], head[1] - r), skia.Point(head[0], head[1] + r * 0.2)],
                                        [col(h, a), col(h, 0.0)])
    c.drawCircle(head[0], head[1], r, skia.Paint(AntiAlias=True, Shader=sh))
    c.restore()


def sweat(c, head, r, spots, ink=C.STICK_CONTOUR):
    """Sweat drops on his brow and temple: (u, v, size) in head radii from the centre."""
    for (u, v, k) in spots:
        x, y, d = head[0] + u * r, head[1] + v * r, r * 0.09 * k
        drop = skia.Path()
        drop.moveTo(x, y - d * 1.9)
        drop.cubicTo(x + d * 0.2, y - d, x + d, y - d * 0.2, x + d, y + d * 0.3)
        drop.cubicTo(x + d, y + d * 1.1, x - d, y + d * 1.1, x - d, y + d * 0.3)
        drop.cubicTo(x - d, y - d * 0.2, x - d * 0.2, y - d, x, y - d * 1.9)
        c.drawPath(drop, skia.Paint(AntiAlias=True, Color4f=col(C.mix(C.LINE_SKY_DAY, C.LINE_TEXT, 0.6))))
        c.drawPath(drop, skia.Paint(AntiAlias=True, Color4f=col(ink), Style=skia.Paint.kStroke_Style,
                                    StrokeWidth=r * 0.018))
        c.drawCircle(x - d * 0.35, y, d * 0.28, skia.Paint(AntiAlias=True, Color4f=col(C.LINE_TEXT)))


def grade(im, centre=(680, 420), bloom=0.22):
    """Bloom on the lights, a vignette, fine grain, a touch of contrast."""
    W, H = im.size
    b = im.filter(ImageFilter.GaussianBlur(14))
    im = ImageChops.screen(im, ImageEnhance.Brightness(b).enhance(bloom))
    a = np.asarray(im).astype(np.float32) / 255
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.hypot((xx - centre[0]) / 900, (yy - centre[1]) / 600)
    a *= np.clip(1.1 - 0.55 * d ** 2, 0.2, 1.05)[..., None]
    a += np.random.default_rng(3).normal(0, 0.012, a.shape[:2])[..., None]
    return ImageEnhance.Contrast(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))).enhance(1.1)


def headline(im, text_):
    """Fat rounded caps, white, a heavy black outline and a soft shadow, each letter a little tilted and off the
    baseline (hand-drawn), as big as fits across the top."""
    W, H = im.size
    rnd = random.Random(text_)
    text_ = text_.upper()
    tf = head_font()
    size = 200.0
    while True:
        f = skia.Font(tf, size)
        ws = [f.measureText(ch) for ch in text_]
        total = sum(ws) - size * 0.02 * (len(text_) - 1)
        if total < W * 0.9 or size < 70:
            break
        size -= 4
    f.setEdging(skia.Font.Edging.kAntiAlias)
    s = skia.Surface(W, H)
    c = s.getCanvas()
    c.drawImage(skia.Image.fromarray(np.ascontiguousarray(np.asarray(im.convert("RGBA"))),
                                     colorType=skia.kRGBA_8888_ColorType), 0, 0)
    x, base = (W - total) / 2, size * 0.8 + 16
    glyphs = []
    for ch, w in zip(text_, ws):
        glyphs.append((ch, x, base + rnd.uniform(-5, 5), rnd.uniform(-4, 4), w))
        x += w - size * 0.02
    rj = dict(AntiAlias=True, StrokeJoin=skia.Paint.kRound_Join, Style=skia.Paint.kStrokeAndFill_Style)
    layers = [(skia.Paint(Color=skia.Color4f(0, 0, 0, 0.6), StrokeWidth=size * 0.2,
                          MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 9), **rj), 5, 9),
              (skia.Paint(Color=skia.Color4f(0.02, 0.02, 0.03, 1), StrokeWidth=size * 0.17, **rj), 0, 0),
              (skia.Paint(Color=skia.Color4f(1, 1, 1, 1), StrokeWidth=size * 0.01, **rj), 0, 0)]
    for paint_, dx, dy in layers:                      # all shadows, then all outlines, then all fills
        for ch, gx, gy, rot, w in glyphs:
            b = skia.TextBlob.MakeFromString(ch, f)
            if b:
                c.save()
                c.translate(gx + w / 2 + dx, gy + dy)
                c.rotate(rot)
                c.drawTextBlob(b, -w / 2, 0, paint_)
                c.restore()
    return Image.fromarray(s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[:, :, :3])


def board(items, small_w=300, pad=24):
    """[(label, image)] at full size beside a 5 cm phone-size copy."""
    W, H = items[0][1].size
    b = Image.new("RGB", (W + small_w + pad * 3, (H + 70) * len(items) + pad), (12, 14, 20))
    d = ImageDraw.Draw(b)
    y = pad
    for label, im in items:
        b.paste(im, (pad, y + 34))
        b.paste(im.resize((small_w, int(H * small_w / W)), Image.LANCZOS), (pad * 2 + W, y + 34))
        d.text((pad, y + 6), label + "   (full size)", fill=(220, 220, 220))
        d.text((pad * 2 + W, y + 6), "5 cm on a phone", fill=(220, 220, 220))
        y += H + 70
    return b


# ----------------------------------------------------------------- the stick man on a poster (every film, 2026-11-15)
# Director: every film's thumbnail shares ONE MINUTE's character, colours and environment (the line look): the modern
# stick man, warm-white light from the prop, the habit's crimson behind him, a dim line-art hint of the room.
from .character import Pose  # noqa: E402
from .draw import Pen  # noqa: E402
from .line import rig  # noqa: E402
from .line.world import P  # noqa: E402


class PosterStick(rig.Stick):
    """With a poster-size head his shoulders hide behind it, and a bent elbow loops across his face: each arm is one
    straight line from shoulder to hand instead."""
    def _arm(self, pen, limb, s, key, sleeve, skin, outline=None, hand=True):
        a, e = limb[0], limb[2]
        return super()._arm(pen, [a, ((a[0] + e[0]) / 2, (a[1] + e[1]) / 2), e], s, key, sleeve, skin, outline, hand)


POSTER_HERO = PosterStick("hero")


def figure(c, fig, head, scale, expr, look, hands, facing=1, t=1.0):
    """A stick figure whose head centre lands on `head`, hands on the given targets. Returns (head, radius)."""
    p = Pose(hip=(0, 0), facing=facing, scale=scale, expr=expr, look=look)
    p.breathe = 0.0
    k = fig.skeleton(p, t)
    p.hip = (head[0] - k["head"][0], head[1] - k["head"][1])
    p.hand_near, p.hand_far = hands
    p.foot_near = (p.hip[0] + 18 * scale, p.hip[1] + 172 * scale)
    p.foot_far = (p.hip[0] - 16 * scale, p.hip[1] + 172 * scale)
    fig.draw(Pen(c, t, "poster-" + fig.name), p, t)
    return head, C.HEAD_R * scale


def hands_on_top(c, hands, s):
    """His round hands drawn again over the prop: a real grip, in front of what he holds."""
    for h in hands:
        c.drawCircle(h[0], h[1], rig.HAND * s * 1.25, P(C.STICK_CREAM))
        c.drawCircle(h[0], h[1], rig.HAND * s * 1.25, P(C.STICK_CONTOUR, stroke=2.5 * s))


def lamp(c, x=170, y=170):
    """The one warm-white lamp, top left, as in every line room."""
    c.drawLine(x, 0, x, y - 10, P(C.LINE_INK, 0.4, stroke=2))
    c.drawCircle(x, y, 11, P(C.LAMP_LIGHT, 0.6))
    glow(c, x, y, 120, C.LAMP_LIGHT, 0.18)


def room(c, kind="kitchen"):
    """A dim line-art hint of the room behind him (1280x720 frame): kitchen counter, bed, or desk."""
    if kind == "kitchen":
        c.drawLine(0, 560, 1280, 560, P(C.LINE_INK, 0.35, stroke=3))
        for x in (60, 300, 980, 1220):
            c.drawLine(x, 560, x, 720, P(C.LINE_INK, 0.25, stroke=2.5))
    elif kind == "bed":                                   # headboard and the duvet's edge
        c.drawRoundRect(skia.Rect.MakeXYWH(-40, 470, 1360, 300), 40, 40, P(C.LINE_INK, 0.3, stroke=3))
        c.drawLine(0, 590, 1280, 575, P(C.LINE_INK, 0.25, stroke=2.5))
        c.drawRoundRect(skia.Rect.MakeXYWH(980, 430, 220, 90), 30, 30, P(C.LINE_INK, 0.3, stroke=2.5))   # pillow
    elif kind == "desk":                                  # the desk top and a shelf of books
        c.drawLine(0, 600, 1280, 600, P(C.LINE_INK, 0.35, stroke=3))
        c.drawLine(940, 300, 1280, 300, P(C.LINE_INK, 0.3, stroke=2.5))
        for i, h in enumerate((70, 90, 60, 80, 75)):
            c.drawRect(skia.Rect.MakeXYWH(970 + i * 34, 300 - h, 26, h), P(C.LINE_INK, 0.28, stroke=2))
    lamp(c)
