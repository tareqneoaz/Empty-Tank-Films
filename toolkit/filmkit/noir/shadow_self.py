"""The inner demon as his own shadow (director: it is the hero's own inside demon, so it shares his shape).

Every option starts from the hero's rig drawn as a silhouette, so the head, hoodie, curl and pose are his;
then each option changes one thing:
  twin     his exact shape, a little taller, hunched over him; glowing eyes and a grin
  hooded   his shape with the hood up, two short horns pushing through the hood, long clawed fingers
  smoke    his upper body only; below the waist he dissolves into smoke and tendrils, floating
  stretched his shape pulled tall and thin, arms too long; the stray curl has grown into a single horn

    shadow_self(c, pose, variant, t)   draws it (world space) with the crimson bloom; returns its landmarks
"""
import math

import skia

from .. import config as C
from ..character import Character, Pose
from ..draw import Pen
from ..rng import hash01, noise1

SHADOW = Character("hero", hoodie=True)
VARIANTS = ("twin", "hooded", "smoke", "stretched")


def _col(h, a=1.0):
    return skia.Color4f(*C.rgb(h, a))


def _tint(h):
    """A colour filter that paints everything it touches in one colour, keeping the alpha."""
    return skia.ColorFilters.Blend(skia.Color4f(*C.rgb(h)).toColor(), skia.BlendMode.kSrcIn)


def _shape(c, pose, variant, t):
    """Draw the silhouette's shape (any colour; it is tinted later). Returns head centre and radius."""
    out = SHADOW.draw(Pen(c, int(t * 30), "shadow-" + variant), pose, t, silhouette=True)
    hx, hy = out["head"]
    r = out["head_r"]
    f = pose.facing
    p = skia.Paint(AntiAlias=True, Color4f=_col(C.DEMON_FILL))
    if variant == "hooded":                                   # two short horns through the hood
        for side in (-1, 1):
            base = (hx + side * r * 0.45, hy - r * 1.05)
            h = skia.Path()
            h.moveTo(base[0] - r * 0.16, base[1] + r * 0.1)
            h.quadTo(base[0] + side * r * 0.05, base[1] - r * 0.55, base[0] + side * r * 0.32, base[1] - r * 0.75)
            h.quadTo(base[0] + side * r * 0.10, base[1] - r * 0.30, base[0] + r * 0.16, base[1] + r * 0.1)
            h.close()
            c.drawPath(h, p)
    if variant == "stretched":                                # the curl, grown into one long hooked horn
        base = (hx - f * r * 0.15, hy - r * 0.92)
        h = skia.Path()
        h.moveTo(base[0] - r * 0.14, base[1] + r * 0.1)
        h.cubicTo(base[0] - f * r * 0.3, base[1] - r * 0.9, base[0] + f * r * 0.7, base[1] - r * 1.2,
                  base[0] + f * r * 0.55, base[1] - r * 0.55)
        h.cubicTo(base[0] + f * r * 0.40, base[1] - r * 0.9, base[0] - f * r * 0.02, base[1] - r * 0.7,
                  base[0] + r * 0.14, base[1] + r * 0.1)
        h.close()
        c.drawPath(h, p)
    if variant in ("hooded", "stretched"):                    # claws: three hooked fingers on each hand
        for limb in ("hand_near", "hand_far"):
            x, y = out["limbs"][limb]
            jx, jy = out["joints"][limb]
            a = math.atan2(y - jy, x - jx)
            for k in (-0.5, 0.0, 0.5):
                L = r * (0.75 if variant == "hooded" else 0.95)
                tip = (x + math.cos(a + k) * L, y + math.sin(a + k) * L)
                cl = skia.Path()
                cl.moveTo(x + math.cos(a + k + 1.57) * r * 0.08, y + math.sin(a + k + 1.57) * r * 0.08)
                cl.quadTo(x + math.cos(a + k) * L * 0.6, y + math.sin(a + k) * L * 0.6 + r * 0.06, *tip)
                cl.lineTo(x - math.cos(a + k + 1.57) * r * 0.08, y - math.sin(a + k + 1.57) * r * 0.08)
                cl.close()
                c.drawPath(cl, p)
    return out


def _smoke_mask(c, pose, out, t):
    """smoke: erase him below the waist with a ragged edge, then add drifting smoke puffs and tendrils."""
    hip = out["hip"]
    r = out["head_r"]
    waist = hip[1] - r * 0.2
    edge = skia.Path()
    edge.moveTo(hip[0] - 600, waist)
    for i in range(25):
        x = hip[0] - 300 + i * 25
        edge.lineTo(x, waist + r * 0.18 * math.sin(i * 1.7 + t * 2) + r * 0.1 * noise1(i, t))
    edge.lineTo(hip[0] + 600, waist)
    edge.lineTo(hip[0] + 600, waist + 2000)
    edge.lineTo(hip[0] - 600, waist + 2000)
    edge.close()
    c.drawPath(edge, skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kClear))


def _smoke(c, out, t, alpha=1.0):
    """The smoke below the waist: soft dark puffs with only a faint red edge (drawn after the bloom, so the
    puffs are never outlined one by one)."""
    hip = out["hip"]
    r = out["head_r"]
    waist = hip[1] - r * 0.2
    for i in range(14):                                      # the smoke he trails off into
        u = i / 13
        x = hip[0] + (hash01("sm", i) - 0.5) * r * 2.2 + noise1(t * 0.6 + i, "smx") * r * 0.3
        y = waist + u * r * 3.2
        rr = r * (0.45 - 0.30 * u) * (0.7 + 0.6 * hash01("smr", i))
        c.drawCircle(x, y, rr * 1.15, skia.Paint(AntiAlias=True, Color4f=_col(C.DEMON_GLOW, 0.10 * (1 - u) * alpha),
                                                 MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, rr * 0.6)))
        c.drawCircle(x, y, rr, skia.Paint(AntiAlias=True, Color4f=_col(C.DEMON_FILL, 0.9 * (1 - 0.75 * u) * alpha),
                                          MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, rr * 0.45)))


def shadow_self(c, pose, variant, t, canvas_size=(1920, 1080), alpha=1.0, fury=0.5, dissolve=0.0):
    """Draw the shadow self. pose is in world space on the current canvas transform. dissolve 0..1 (Act III):
    it thins, drifts up and breaks into smoke, with the cyan sparks of the snapped hold."""
    if dissolve > 0:
        alpha *= max(0.0, 1 - dissolve * 1.15)
        pose = Pose(**{k: getattr(pose, k) for k in pose.__dataclass_fields__})
        pose.hip = (pose.hip[0], pose.hip[1] - 120 * dissolve)
    m = c.getTotalMatrix()
    w, h = canvas_size
    layer = skia.Surface(w, h)
    lc = layer.getCanvas()
    lc.clear(skia.Color4f(0, 0, 0, 0))
    lc.setMatrix(m)
    out = _shape(lc, pose, variant, t)
    if variant == "smoke":
        _smoke_mask(lc, pose, out, t)
    img = layer.makeImageSnapshot()
    c.save()
    c.resetMatrix()
    s = m.getScaleX()
    for blur, a in ((30 * s, 0.55), (11 * s, 0.75), (3 * s, 1.0)):     # the crimson bloom, outer to inner
        p = skia.Paint(Alphaf=a * alpha, ColorFilter=_tint(C.DEMON_GLOW),
                       ImageFilter=skia.ImageFilters.Blur(blur, blur))
        c.drawImage(img, 0, 0, skia.SamplingOptions(), p)
    rim = skia.Paint(Alphaf=alpha, ColorFilter=_tint(C.DEMON_GLOW),   # a crisp rim: the shape, grown 3 px
                     ImageFilter=skia.ImageFilters.Dilate(max(1.0, 3 * s), max(1.0, 3 * s)))
    c.drawImage(img, 0, 0, skia.SamplingOptions(), rim)
    c.drawImage(img, 0, 0, skia.SamplingOptions(), skia.Paint(Alphaf=alpha, ColorFilter=_tint(C.DEMON_FILL)))
    c.restore()
    if variant == "smoke":
        _smoke(c, out, t, alpha)
    if dissolve > 0:                                          # it comes apart into drifting smoke
        hx, hy = out["head"]
        r = out["head_r"]
        for i in range(26):
            a_ = 6.283 * hash01("dz", i)
            d = r * (0.6 + 3.5 * dissolve * hash01("dd", i))
            x, y = hx + math.cos(a_) * d, hy + r * 1.2 + math.sin(a_) * d * 1.4 - 160 * dissolve
            rr = r * (0.25 + 0.3 * hash01("dr", i)) * (1 - 0.5 * dissolve)
            c.drawCircle(x, y, rr, skia.Paint(AntiAlias=True, Color4f=_col(C.DEMON_FILL, 0.8 * (1 - dissolve)),
                                              MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, rr * 0.5)))
            c.drawCircle(x, y, rr * 0.5, skia.Paint(AntiAlias=True, Color4f=_col(C.DEMON_GLOW, 0.35 * (1 - dissolve)),
                                                    MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, rr)))
    if alpha > 0.02:
        _face(c, pose, out, t, alpha, fury)
    return out


def _face(c, pose, out, t, alpha, fury):
    """His face, turned: the same eye spacing, but slanted glowing eyes and a wide jagged grin."""
    hx, hy = out["head"]
    r = out["head_r"]
    f = pose.facing
    fx = hx + f * r * 0.26
    blink = 0.15 if (t * 0.29 + 0.4) % 1 < 0.025 else 1.0
    for side in (-1, 1):
        ex, ey = fx + side * r * 0.29, hy - r * 0.02
        c.save()
        c.rotate(math.degrees(-side * (0.40 + 0.20 * fury)), ex, ey)      # inner ends down: scheming, not sleepy
        rect = skia.Rect.MakeLTRB(ex - r * 0.17, ey - r * 0.045 * blink, ex + r * 0.17, ey + r * 0.07 * blink)
        c.drawOval(rect, skia.Paint(AntiAlias=True, Color4f=_col(C.DEMON_GLOW, 0.8 * alpha),
                                    MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, r * 0.1)))
        c.drawOval(rect, skia.Paint(AntiAlias=True, Color4f=_col(C.DEMON_GLOW, alpha)))
        c.drawOval(skia.Rect.MakeLTRB(ex - r * 0.07, ey - r * 0.018 * blink, ex + r * 0.07, ey + r * 0.018 * blink),
                   skia.Paint(AntiAlias=True, Color4f=_col(C.NOIR_WHITE, 0.9 * alpha)))
        c.restore()
        inner_, outer_ = (ex - side * r * 0.04, ey - r * 0.10), (ex + side * r * 0.20, ey - r * 0.24)   # a hard brow
        c.drawLine(*inner_, *outer_, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=r * 0.05,
                                                StrokeCap=skia.Paint.kRound_Cap, Color4f=_col(C.DEMON_GLOW, alpha)))
    # a villain's smile (director): smooth, wide and crooked, one corner hooked higher; no teeth
    f = pose.facing
    my = hy + r * 0.30
    mw = r * 0.44
    mouth = skia.Path()
    mouth.moveTo(fx - f * mw, my - r * 0.10)                  # one corner up
    mouth.cubicTo(fx - f * mw * 0.45, my + r * 0.30, fx + f * mw * 0.5, my + r * 0.28,
                  fx + f * mw, my - r * 0.22)                 # the other higher still: a wide, sly crescent
    mouth.quadTo(fx + f * mw * 1.12, my - r * 0.22, fx + f * mw * 1.08, my - r * 0.10)   # its little hook
    c.drawPath(mouth, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=r * 0.10,
                                 Color4f=_col(C.DEMON_GLOW, 0.55 * alpha), StrokeCap=skia.Paint.kRound_Cap,
                                 MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, r * 0.06)))
    c.drawPath(mouth, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=r * 0.05,
                                 Color4f=_col(C.DEMON_GLOW, alpha), StrokeCap=skia.Paint.kRound_Cap))


def pose_for(variant, hero_pose, behind=-1, floor_y=880):
    """A pose for the shadow self standing behind the hero (behind = -1: to his left)."""
    hx, hy = hero_pose.hip
    stand = floor_y - (Character.THIGH + Character.SHIN - 8)
    if variant == "twin":
        p = Pose(hip=(hx + behind * 300, stand - 40), facing=-behind, scale=1.18, lean=0.40, expr="neutral",
                 hood=0.0)
    elif variant == "hooded":
        p = Pose(hip=(hx + behind * 320, stand - 70), facing=-behind, scale=1.3, lean=0.38, expr="neutral",
                 hood=1.0, hood_tight=0.5)
    elif variant == "smoke":
        p = Pose(hip=(hx + behind * 260, stand - 150), facing=-behind, scale=1.2, lean=0.30, expr="neutral",
                 hood=0.0)
    else:
        p = Pose(hip=(hx + behind * 330, stand - 190), facing=-behind, scale=1.45, lean=0.45, expr="neutral",
                 hood=0.0)
    p.extras["strings_on_rim"] = True
    p.breathe = 0.0
    return p
