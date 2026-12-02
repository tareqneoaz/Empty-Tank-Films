"""Staged thumbnail shots (template: AVOIDANCE's props as the example; replace _book/_quiz/planner per film) (director: "not a random film frame; attractive, not too cartoonish").

Each shot is composed for the thumbnail, in the film's own noir world and drawing code: a black room, one cold key
light, the habit's crimson behind him as a rim, the grinning smoke self looming over his shoulder, and empty dark
space top-left for the headline. Drawn at 2x the film's 1080p world, then graded (bloom, vignette, grain).
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "toolkit"))

import numpy as np  # noqa: E402
import skia  # noqa: E402
from PIL import Image, ImageChops, ImageEnhance, ImageFilter  # noqa: E402

from filmkit import config as C  # noqa: E402
from filmkit.character import Pose  # noqa: E402
from filmkit.noir import sets  # noqa: E402
from filmkit.noir.sets import HERO, P, dust, glow, mass, text, vgrad  # noqa: E402
from filmkit.noir.shadow_self import shadow_self  # noqa: E402

SS = 2                                       # supersampling
W, H = 1280, 720


def _at_head(head, **kw):
    p = Pose(hip=(0, 0), **kw)
    k = HERO.skeleton(p, 0.0)
    p.hip = (head[0] - k["head"][0], head[1] - k["head"][1])
    return p


def _book(c, x, y, w):
    """The textbook, closed, seen from above at an angle so it reads as a book at 5 cm: a thick cream page
    block, a dark cover with a lighter spine band, the bookmark still at page 1, dust on the cover."""
    h = w * 0.62
    c.save()
    c.translate(x, y - h * 0.5)
    c.rotate(-9)
    c.scale(1.0, 0.42)                                   # the desk plane, seen from his eye line
    glow(c, 0, 0, w * 0.9, C.NOIR_MOONLIGHT, 0.3)
    c.drawRoundRect(skia.Rect.MakeXYWH(-w / 2 + 6, -h / 2 + 34, w, h), 18, 18, P(C.NOIR_WHITE, 0.92))   # pages
    for j in range(7):
        c.drawLine(-w / 2 + 14, h / 2 + 10 + j * 4, w / 2 - 6, h / 2 + 10 + j * 4, P(C.NOIR_SHADE, 0.9, stroke=1.5))
    mass(c, (-w / 2, -h / 2, w, h), C.NOIR_MASS_LIT, C.NOIR_MASS_DEEP, rim="tl", r=18, rim_w=6)        # the cover
    c.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w * 0.1, h), P(C.NOIR_RIM, 0.9))                      # spine
    c.drawRect(skia.Rect.MakeXYWH(-w * 0.28, -h * 0.28, w * 0.55, 30), P(C.NOIR_SHADE, 0.6))            # title
    c.drawRect(skia.Rect.MakeXYWH(-w * 0.28, -h * 0.28 + 52, w * 0.34, 16), P(C.NOIR_SHADE, 0.4))
    c.drawRect(skia.Rect.MakeXYWH(w * 0.3, -h / 2 - 40, w * 0.06, h + 80), P(C.DEMON_GLOW, 0.95))      # bookmark
    for k in range(80):
        c.drawCircle(-w / 2 + (k * 37 % 97) / 97 * w, -h / 2 + (k * 53 % 89) / 89 * h, 2.6, P(C.NOIR_SHADE, 0.5))
    c.restore()


def _lit_hero(c, hp, t, head, rim=C.DEMON_GLOW):
    """Him with a coloured rim from behind and a cold key from the top left falling into shadow."""
    c.saveLayer(paint=skia.Paint(ImageFilter=skia.ImageFilters.Blur(6, 6)))
    c.translate(10, -6)
    sets.hero(c, hp, t)
    c.drawColor(skia.Color4f(*C.rgb(rim)), skia.BlendMode.kSrcIn)
    c.restore()
    c.saveLayer()
    out = sets.hero(c, hp, t)
    x0 = head[0] - 200
    sh = skia.GradientShader.MakeLinear([skia.Point(x0, 0), skia.Point(x0 + 700, 300)],
                                        [skia.Color4f(0.55, 0.7, 1.0, 0.0), skia.Color4f(0.02, 0.03, 0.08, 0.62)],
                                        [0.25, 1.0])
    c.drawPaint(skia.Paint(Shader=sh, BlendMode=skia.BlendMode.kSrcATop))
    c.restore()
    return out


def _scaled(c, at, k, fn):
    c.save()
    c.translate(*at)
    c.scale(k, k)
    c.translate(-at[0], -at[1])
    fn()
    c.restore()


def _quiz(c, at):
    """The practice quiz held up: crosses down the margin, 41% circled in crimson."""
    x, y = at
    c.save()
    c.rotate(-8, x, y)
    c.drawRect(skia.Rect.MakeXYWH(x - 170, y - 220, 340, 440), P(C.NOIR_WHITE))
    for j in range(9):
        c.drawRect(skia.Rect.MakeXYWH(x - 140, y - 120 + j * 34, 200, 4), P(C.NOIR_SHADE))
        if j % 3 != 1:
            c.drawLine(x + 90, y - 128 + j * 34, x + 110, y - 110 + j * 34, P(C.DEMON_GLOW, stroke=5))
            c.drawLine(x + 110, y - 128 + j * 34, x + 90, y - 110 + j * 34, P(C.DEMON_GLOW, stroke=5))
    text(c, "41%", x + 20, y - 145, 74, C.DEMON_GLOW)
    c.drawOval(skia.Rect.MakeXYWH(x + 5, y - 215, 170, 100), P(C.DEMON_GLOW, stroke=6))
    c.restore()


def compose(kind="book", t=1.0):
    surf = skia.Surface(C.W * SS, C.H * SS)
    c = surf.getCanvas()
    c.clear(skia.Color4f(0, 0, 0, 1))
    c.scale(SS, SS)
    head = (1270, 560)
    vgrad(c, (0, 0, C.W, C.H), "#0B1222", C.NOIR_BG)                    # cold night haze, black at the floor
    glow(c, 1500, 330, 700, C.DEMON_GLOW, 0.28)                         # the habit's light behind his shoulder
    sp = _at_head((1560, 300), facing=-1, scale=3.4, lean=0.25, expr="neutral", hood=0.0)
    sp.extras["strings_on_rim"] = True
    sp.breathe = 0.0
    sp.hand_far = (head[0] + 120, head[1] + 260)
    shadow_self(c, sp, "smoke", t, canvas_size=(C.W * SS, C.H * SS), fury=0.9)
    glow(c, 380, 1000, 650, C.DEMON_GLOW, 0.35)                         # crimson underlight from off-frame left
    if kind == "book":                         # the main: his hand an inch above the cover he will not open
        hp = _at_head(head, sitting=True, facing=-1, scale=2.6, lean=0.35, expr="sad", look=(-1.0, 0.7), hood=1.0,
                      hood_tight=0.5, sweat=0.4)
        hp.hand_far = (960, 840)                         # elbow bent, the hand hanging over the cover
        _lit_hero(c, hp, t, head)
        _book(c, 900, 1090, 400)                         # smaller, under his hand, a clear gap: no contact
    elif kind == "planner":                    # the planner in his hands, glowing like a screen into his face
        hp = _at_head(head, sitting=True, facing=-1, scale=2.6, lean=0.25, expr="tired", look=(-0.6, 1.0), hood=1.0,
                      hood_tight=0.5)
        at = (1080, 900)
        hp.hand_far, hp.hand_near = (at[0] - 90, at[1] + 20), (at[0] + 90, at[1] + 30)
        glow(c, head[0] - 40, head[1] + 60, 420, C.DEMON_GLOW, 0.4)
        _lit_hero(c, hp, t, head)
        _scaled(c, at, 2.8, lambda: sets.planner_prop(c, at))
        _book(c, 520, 1080, 460)
    elif kind == "quiz":                       # the Day 4 practice quiz: 41%
        hp = _at_head(head, sitting=True, facing=-1, scale=2.6, lean=0.2, expr="worried", look=(-1.0, 0.5),
                      hood=1.0, hood_tight=0.5, sweat=0.6)
        at = (820, 640)
        hp.hand_far = (at[0] + 150, at[1] + 120)
        _lit_hero(c, hp, t, head)
        _quiz(c, at)
        _book(c, 420, 1080, 420)                         # the book that would have fixed it, still closed
    dust(c, t, (300, 600, 900, 400), C.NOIR_MOONLIGHT, n=50, a=0.5)
    a = surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[:, :, :3]
    return grade(Image.fromarray(a).resize((W, H), Image.LANCZOS))


def grade(im):
    """Bloom on the lights, a vignette toward his face, fine grain, a touch of contrast."""
    bloom = im.filter(ImageFilter.GaussianBlur(14))
    im = ImageChops.screen(im, ImageEnhance.Brightness(bloom).enhance(0.45))
    a = np.asarray(im).astype(np.float32) / 255
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.hypot((xx - 760) / 900, (yy - 380) / 600)
    a *= np.clip(1.1 - 0.6 * d ** 2, 0.2, 1.05)[..., None]
    a += np.random.default_rng(3).normal(0, 0.015, a.shape[:2])[..., None]
    return ImageEnhance.Contrast(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))).enhance(1.12)


# ----------------------------------------------------------------- the "big face" format (director's reference)
# One huge face with one strong emotion filling the lower frame, one prop at the bottom edge, a near-black
# background with a single coloured glow, and the headline across the full top width.
DREAD = dict(brow=-0.95, raise_=0.8, lid=0.0, mouth=-0.6, open=0.45, bags=1.0, slump=0.0)
GRIT = dict(brow=1.3, raise_=-0.2, lid=0.15, mouth=-0.7, open=0.3, bags=1.0, slump=-0.2)
STARE = dict(brow=-0.5, raise_=0.9, lid=0.0, mouth=-0.3, open=0.7, bags=1.0, slump=0.0)


def big_face(kind="book", t=1.0):
    surf = skia.Surface(C.W * SS, C.H * SS)
    c = surf.getCanvas()
    c.clear(skia.Color4f(0, 0, 0, 1))
    c.scale(SS, SS)
    head = (880, 640)
    light = {"book": C.DEMON_GLOW, "planner": C.DEMON_GLOW, "quiz": C.DEMON_GLOW}[kind]
    vgrad(c, (0, 0, C.W, C.H), "#05070D", C.NOIR_BG)
    glow(c, head[0], head[1] + 120, 900, light, 0.30)                    # one glow behind him
    if kind == "book":                         # his own shadow, grinning just behind his shoulder
        sp = _at_head((1430, 520), facing=-1, scale=3.6, lean=0.15, expr="neutral", hood=0.0)
        sp.extras["strings_on_rim"] = True
        sp.breathe = 0.0
        sp.hand_far = (head[0] + 380, head[1] + 380)
        shadow_self(c, sp, "smoke", t, canvas_size=(C.W * SS, C.H * SS), fury=1.0, alpha=0.9)
    expr, look, hood = {"book": (DREAD, (0.0, 1.0), 0.0), "planner": (STARE, (0.0, 1.0), 0.0),
                        "quiz": (GRIT, (0.0, 0.8), 0.0)}[kind]          # director: no hood on the thumbnails
    hp = _at_head(head, sitting=True, facing=1, scale=5.4, lean=0.0, expr=expr, look=look, hood=hood,
                  hood_tight=0.6, sweat=1.0)
    hp.extras["big_eyes"] = 1.0
    hp.breathe = 0.0
    k = HERO.skeleton(hp, t)
    if kind == "book":                         # gripping the closed textbook at the bottom edge
        hp.hand_near, hp.hand_far = (head[0] - 150, 1500), (head[0] + 250, 1500)     # hands below the frame
    elif kind == "planner":
        hp.hand_near, hp.hand_far = (head[0] - 150, 1500), (head[0] + 250, 1500)
    else:
        hp.hand_near, hp.hand_far = (head[0] - 150, 1500), (head[0] + 250, 1500)
    glow(c, head[0], head[1] + 300, 520, light, 0.35)                    # underlight from the prop
    _lit_hero(c, hp, t, (head[0] - 300, head[1]))
    if kind == "book":
        _book(c, head[0] + 80, 1300, 820)
    elif kind == "planner":
        _scaled(c, (head[0] + 80, 1040), 5.0, lambda: sets.planner_prop(c, (head[0] + 80, 1040)))
    else:
        _scaled(c, (head[0] - 360, 960), 1.15, lambda: _quiz(c, (head[0] - 360, 960)))
    dust(c, t, (0, 300, C.W, 700), C.NOIR_MOONLIGHT, n=40, a=0.35)
    a = surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[:, :, :3]
    return grade(Image.fromarray(a).resize((W, H), Image.LANCZOS))
