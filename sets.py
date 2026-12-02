"""Noir environments: each drawn in three depth layers (background 0.35x parallax, midground 1.0x, foreground and
atmosphere 1.3x), with filled, shaded architectural masses and rim light (never bare wireframe lines).

    shot(name, t, **state) -> RGB numpy image (1920x1080, finished)

Environments (9): bedroom (3:17 AM), bathroom (mirror and sink alcove), study (cluttered desk + cyan timed
lockbox), couch (TV light cone), kitchen (open fridge glow), subway (crowd silhouettes on phones), street (rain,
streetlight, wet reflections), gym (heavy bag + 90-day streak calendar), balcony (sunrise over the ridge).
Split screen: split(left_fn, right_fn, ...). HUD: hud(c, ...). Colours only from filmkit.config.
"""
import math
from pathlib import Path

import numpy as np
import skia

from .. import config as C
from .. import finish
from ..camera import Cam
from ..character import EXPRESSIONS, Character, Pose, seated
from ..draw import Pen
from ..rng import hash01, noise1
from .demon import sparks, tendril
from .shadow_self import pose_for, shadow_self


VILLAIN = "glow"          # the channel villain from 2026-11-07: THE GLOW. "shadow" = the old smoke self.
_PENDING = []             # the Glow is drawn over him (it lights his face), so inner() queues it for hero()
LAST_GLOW = {}            # where the Glow's light is this frame (its lines appear inside it)
SPEAK = [0.0]             # 0..1 while one of its lines is on screen (the scene sets it): the Glow is the speaker


def inner(c, hero_pose, t, grow=1.0, behind=-1, reach=None, rest_on=None, dissolve=0.0, fury=0.5, dx=0.0, dy=0.0):
    """The villain. VILLAIN == "glow": the habit as crimson light with no body; its source is the screen or prop
    it lives in (reach, else the prop in his hands); its beam bends to his face. grow = how strong it is (the Day 4
    relapse ~1.35 spreads it over the room); dissolve thins it (the system). Drawn by hero() right after him.
    VILLAIN == "shadow": the smoke self behind him (older look). Neither is ever tied to him."""
    if VILLAIN == "glow":
        k = HERO.skeleton(hero_pose, t)
        src = reach or (k["sh"][0] + hero_pose.facing * 90 * hero_pose.scale, k["sh"][1] + 70 * hero_pose.scale)
        _PENDING.append(dict(src=src, grow=grow, dissolve=dissolve, fury=fury))
        return {"limbs": {"hand_near": src, "hand_far": src}, "head": src}
    sp = pose_for("smoke", hero_pose, behind=behind, floor_y=FLOOR)
    sp.scale *= grow
    dx += 22 * math.sin(t * 0.7) + 8 * math.sin(t * 1.9)        # it drifts and sways: smoke is never still
    dy += 12 * math.sin(t * 1.1)
    sp.hip = (sp.hip[0] + behind * 90 * (grow - 1) + dx, sp.hip[1] - 40 * (grow - 1) + dy)
    sp.lean += 0.05 * math.sin(t * 0.9)
    kk = Character("hero", hoodie=True).skeleton(sp, t)
    k = HERO.skeleton(hero_pose, t)
    sp.hand_far = rest_on or (k["sh"][0] + behind * 20, k["sh"][1] - 6)
    sp.hand_near = reach or (kk["sh"][0] - behind * 110 * sp.scale, kk["sh"][1] + 70 * sp.scale)
    return shadow_self(c, sp, "smoke", t, dissolve=dissolve, fury=fury)

W, H = C.W, C.H
FLOOR = 880
FONT = Path(__file__).resolve().parents[2] / "assets" / "fonts" / "IBMPlexMono-SemiBold.ttf"
_TF = skia.Typeface.MakeFromFile(str(FONT))
HERO = Character("hero", hoodie=True)
HERO.design = "noir"


# ----------------------------------------------------------------- paint helpers
def col(h, a=1.0):
    return skia.Color4f(*C.rgb(h, a))


def P(h, a=1.0, blur=0.0, stroke=0.0, add=False):
    p = skia.Paint(AntiAlias=True, Color4f=col(h, a))
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(stroke)
        p.setStrokeCap(skia.Paint.kRound_Cap)
    if blur:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    if add:
        p.setBlendMode(skia.BlendMode.kPlus)
    return p


def vgrad(c, rect, top, bottom, a=1.0):
    x, y, w, h = rect
    sh = skia.GradientShader.MakeLinear([skia.Point(x, y), skia.Point(x, y + h)], [col(top, a), col(bottom, a)])
    c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), skia.Paint(AntiAlias=True, Shader=sh))


def mass(c, rect, top=C.NOIR_MASS, bottom=C.NOIR_MASS_DEEP, rim=None, rim_col=C.NOIR_RIM, r=6, rim_w=3):
    """A filled, shaded block (furniture, walls) with a lit edge on the sides named in rim ('t','l','r','b')."""
    x, y, w, h = rect
    sh = skia.GradientShader.MakeLinear([skia.Point(x, y), skia.Point(x, y + h)], [col(top), col(bottom)])
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r)
    c.drawRRect(rr, skia.Paint(AntiAlias=True, Shader=sh))
    for side in (rim or ""):
        a, b = {"t": ((x + r, y), (x + w - r, y)), "b": ((x + r, y + h), (x + w - r, y + h)),
                "l": ((x, y + r), (x, y + h - r)), "r": ((x + w, y + r), (x + w, y + h - r))}[side]
        c.drawLine(*a, *b, P(rim_col, 0.35, blur=4, stroke=rim_w * 3))
        c.drawLine(*a, *b, P(rim_col, 0.95, stroke=rim_w))


def glow(c, x, y, r, h, a=0.5):
    sh = skia.GradientShader.MakeRadial(skia.Point(x, y), r, [col(h, a), col(h, 0.0)])
    c.drawCircle(x, y, r, skia.Paint(AntiAlias=True, Shader=sh, BlendMode=skia.BlendMode.kPlus))


def shaft(c, top_a, top_b, bot_a, bot_b, h, a=0.14):
    """A volumetric light shaft: a quad that fades along its length (additive)."""
    path = skia.Path()
    path.moveTo(*top_a)
    path.lineTo(*top_b)
    path.lineTo(*bot_b)
    path.lineTo(*bot_a)
    path.close()
    mid_top = ((top_a[0] + top_b[0]) / 2, (top_a[1] + top_b[1]) / 2)
    mid_bot = ((bot_a[0] + bot_b[0]) / 2, (bot_a[1] + bot_b[1]) / 2)
    sh = skia.GradientShader.MakeLinear([skia.Point(*mid_top), skia.Point(*mid_bot)], [col(h, a), col(h, 0.0)])
    c.drawPath(path, skia.Paint(AntiAlias=True, Shader=sh, BlendMode=skia.BlendMode.kPlus,
                                MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 18)))


def dust(c, t, region, h, n=60, a=0.55, seed="dust"):
    x, y, w, hh = region
    for i in range(n):
        px = x + (hash01(seed, i, "x") * w + noise1(t * 0.2 + i, seed) * 30) % w
        py = y + (hash01(seed, i, "y") * hh - t * 12 * (0.5 + hash01(seed, i, "s"))) % hh
        r = 1.2 + 2.2 * hash01(seed, i, "r")
        c.drawCircle(px, py, r, P(h, a * (0.3 + 0.7 * hash01(seed, i, "a")), blur=r * 0.6))


def rain(c, t, region, h=C.NOIR_MOONLIGHT, n=220, a=0.35, seed="rain"):
    x, y, w, hh = region
    for i in range(n):
        px = x + (hash01(seed, i, "x") * w + t * 260) % w
        py = y + (hash01(seed, i, "y") * hh + t * 1300 * (0.8 + 0.4 * hash01(seed, i, "s"))) % hh
        c.drawLine(px, py, px - 14, py + 46, P(h, a, stroke=1.6))


def text(c, s, x, y, size, h=C.HUD_TEXT, a=1.0, align="left", glow_col=None):
    f = skia.Font(_TF, size)
    w = f.measureText(s)
    x0 = x - w / 2 if align == "center" else (x - w if align == "right" else x)
    if glow_col:
        c.drawString(s, x0, y, f, P(glow_col, 0.6 * a, blur=size * 0.25))
    c.drawString(s, x0 + 2, y + 3, f, P(C.NOIR_BG, 0.85 * a, blur=3))
    c.drawString(s, x0, y, f, P(h, a))
    return w


class Layer:
    """with Layer(c, cam, t, depth): draw in world space at a parallax depth (0.35 bg, 1.0 mid, 1.3 fg)."""

    def __init__(self, c, cam, t, depth):
        self.c, self.m = c, cam.matrix(t, depth)

    def __enter__(self):
        self.c.save()
        self.c.concat(self.m)
        return self.c

    def __exit__(self, *a):
        self.c.restore()


def nape(out, facing):
    """The back of his head. Director: no tether ever ties the demon to his head or face; tethers go to his
    wrists and chest only. Kept for placing things behind his head."""
    hx, hy = out["head"]
    r = out["head_r"]
    return (hx - facing * r * 0.85, hy - r * 0.25)


def hero(c, pose, t=0.0):
    pose.extras.setdefault("strings_on_rim", True)
    pose.head_tilt += 0.035 * math.sin(t * 1.3)                 # idle life: he never freezes like a still
    pose.head_drop += 2.5 * math.sin(t * 0.9 + 1.0)
    out = HERO.draw(Pen(c, int(t * 30), "noir-hero"), pose, t)
    while _PENDING:
        the_glow(c, out["head"], pose, t, **_PENDING.pop())
    return out


def the_glow(c, head, pose, t, src, grow=1.0, dissolve=0.0, fury=0.5):
    """THE GLOW: its source pulses; a soft beam rises from it and bends onto his face like a head turning to him
    (it leans in and eases back, never still); the side of his face toward it goes crimson. Strong (grow > 1.1):
    the crimson spreads through the room. Thinned (dissolve): the beam shrinks to a seam of light."""
    sp = SPEAK[0]
    s = max(0.0, min(1.6, grow)) * (1.0 - min(1.0, dissolve)) * (1.0 + 0.45 * sp)
    if s <= 0.02:
        return
    sx, sy = src
    fx, fy = head
    pulse = 0.85 + 0.15 * math.sin(t * 2.3) + 0.05 * math.sin(t * 7.1) + 0.25 * sp * math.sin(t * 11.0)
    lean = 0.5 + 0.5 * math.sin(t * 0.8)                         # it leans toward him and eases back
    if grow > 1.1:                                               # the relapse: every surface goes crimson
        glow(c, (sx + fx) / 2, (sy + fy) / 2, 900, C.DEMON_GLOW, 0.16 * min(1.0, (grow - 1.0) / 0.35) * pulse)
    glow(c, sx, sy, 110 * s, C.DEMON_GLOW, 0.45 * s * pulse)
    r = C.HEAD_R * pose.scale
    side = -1 if sx < fx else 1
    tx, ty = fx + side * r * 0.55, fy + r * 0.2                  # where it lands: his near cheek
    mx, my = sx + (tx - sx) * 0.3, min(sy, ty) - (90 + 70 * lean) * s
    w0, w1 = 16 * s, (26 + 22 * lean) * s
    beam = skia.Path()
    beam.moveTo(sx - w0, sy)
    beam.quadTo(mx - w1, my, tx, ty - w1)
    beam.lineTo(tx, ty + w1)
    beam.quadTo(mx + w1, my + 2 * w1, sx + w0, sy)
    beam.close()
    sh = skia.GradientShader.MakeLinear([skia.Point(sx, sy), skia.Point(tx, ty)],
                                        [col(C.DEMON_GLOW, 0.55 * s * pulse), col(C.DEMON_GLOW, 0.2 * s)])
    c.drawPath(beam, skia.Paint(AntiAlias=True, Shader=sh, BlendMode=skia.BlendMode.kPlus,
                                MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 5 + 4 * s)))
    # v3 (director 2026-11-09: "villain action is not clear"): a defined beam, and words travelling along it
    core = skia.Path()                                           # the beam's bright core: a clear line to his face
    core.moveTo(sx, sy)
    core.quadTo(mx, my + w1, tx, ty)
    c.drawPath(core, P(C.DEMON_GLOW, 0.35 * min(1.0, s), blur=6, stroke=10 + 6 * sp))
    c.drawPath(core, P(C.DEMON_GLOW, (0.55 + 0.4 * sp) * min(1.0, s), stroke=2.5 + 2 * sp))
    n = 3 + int(3 * sp)                                          # pulses: slow and faint at rest; when it speaks,
    for i in range(n):                                           # bright and fast, flowing into his head
        u = (t * (0.35 + 1.25 * sp) + i / n) % 1.0
        qx = (1 - u) ** 2 * sx + 2 * (1 - u) * u * mx + u * u * tx
        qy = (1 - u) ** 2 * sy + 2 * (1 - u) * u * (my + w1) + u * u * ty
        a_ = (0.25 + 0.75 * sp) * min(1.0, s) * math.sin(u * math.pi)
        glow(c, qx, qy, 26 + 14 * sp, C.DEMON_GLOW, 0.6 * a_)
        c.drawCircle(qx, qy, 4 + 3 * sp, P(C.NOIR_WHITE, 0.8 * a_))
    if sp > 0.05:                                                # the source flares on every word
        glow(c, sx, sy, 160 * s, C.DEMON_GLOW, 0.5 * sp)
    c.save()                                                     # his face, lit from its side only
    clip = skia.Path()
    clip.addCircle(fx, fy, r - 1)
    c.clipPath(clip, doAntiAlias=True)
    glow(c, fx + side * r * 0.9, fy + r * 0.3, r * 1.3, C.DEMON_GLOW, 0.42 * min(1.0, s) * pulse)
    c.restore()
    LAST_GLOW.update(src=src, mid=(mx, my), head=head)


def phone_in_hands(c, at, light=C.DEMON_GLOW, face=None, a=1.0):
    """A phone held at chest height: its screen burns in the habit's crimson and lights his face."""
    x, y = at
    if face:
        glow(c, face[0], face[1] + 20, 190, light, 0.45 * a)
    c.save()
    c.rotate(-18, x, y)
    c.drawRoundRect(skia.Rect.MakeXYWH(x - 20, y - 36, 40, 72), 7, 7, P(C.NOIR_INK))
    c.drawRoundRect(skia.Rect.MakeXYWH(x - 16, y - 31, 32, 60), 4, 4, P(light, 0.95 * a))
    c.restore()
    glow(c, x, y, 120, light, 0.55 * a)


def planner_prop(c, at, open_=1.0, a=1.0, glow_on=True, col=C.DEMON_GLOW):
    """The colour-coded planner held open at chest height: cream pages, a grid of crimson and grey stripes,
    glowing like a screen (the habit's light)."""
    x, y = at
    if glow_on:
        glow(c, x, y - 10, 150, col, 0.35 * a)
    c.save()
    c.rotate(-12, x, y)
    w, h = 84, 58
    c.drawRoundRect(skia.Rect.MakeXYWH(x - w / 2 - 4, y - h / 2 - 4, w + 8, h + 8), 5, 5, P(C.NOIR_INK))
    for side in (-1, 1):
        c.drawRect(skia.Rect.MakeXYWH(x + (0 if side > 0 else -w / 2), y - h / 2, w / 2 - 1, h), P(C.NOIR_WHITE, a))
        for j in range(5):
            stripe = col if (j + (side > 0)) % 2 == 0 else C.NOIR_SHADE
            c.drawRect(skia.Rect.MakeXYWH(x + (4 if side > 0 else -w / 2 + 4), y - h / 2 + 6 + j * 10, w / 2 - 9, 5),
                       P(stripe, 0.85 * a))
    c.restore()


def book_prop(c, at, open_=True, a=1.0):
    """The textbook held open: dark cover, white pages with lines of text (never readable)."""
    x, y = at
    c.save()
    c.rotate(-12, x, y)
    c.drawRoundRect(skia.Rect.MakeXYWH(x - 50, y - 34, 100, 68), 5, 5, P(C.NOIR_MASS_LIT))
    c.drawRect(skia.Rect.MakeXYWH(x - 46, y - 30, 45, 60), P(C.NOIR_WHITE, a))
    c.drawRect(skia.Rect.MakeXYWH(x + 1, y - 30, 45, 60), P(C.NOIR_WHITE, a))
    for j in range(7):
        for side in (-1, 1):
            c.drawRect(skia.Rect.MakeXYWH(x + (4 if side > 0 else -42), y - 24 + j * 8, 34 - 6 * (j % 3 == 2), 2.5),
                       P(C.NOIR_INK, 0.7 * a))
    c.restore()


def held_prop(c, kind, at, face=None, a=1.0):
    """What he holds: 'phone' (crimson screen), 'planner' (the colour-coded planner), 'book' (the open textbook),
    or None."""
    if kind == "phone":
        phone_in_hands(c, at, face=face, a=a)
    elif kind == "planner":
        if face:
            glow(c, face[0], face[1] + 20, 170, C.DEMON_GLOW, 0.35 * a)
        planner_prop(c, at, a=a)
    elif kind == "book":
        book_prop(c, at, a=a)


# ----------------------------------------------------------------- actions: his hands always doing the beat
# st["act"] (director 2026-11-07: "characters' activities should be detailed"): the held prop is worked, never just
# held. act_hands() moves his hands (before he is drawn); act_props() draws what the action adds (after the prop).
def act_hands(pose, ph, st, t):
    act = st.get("act")
    if not act:
        return ph
    x, y = ph
    f = pose.facing
    if act in ("highlight", "write"):                   # near hand steadies the page, far hand strokes across it
        u = (t * 0.85) % 1.0
        row = int(t * 0.85) % 3
        tip = (x - 34 + 68 * u, y - 10 + 7 * row - 3 * math.sin(u * math.pi))
        pose.hand_near = (x - f * 30, y + 20)
        pose.hand_far = (tip[0] + 8, tip[1] + 16)
        pose.head_drop += 2.5 * math.sin(t * 5.0)
        pose.look = (f * 0.4, 1.0)
        st["_tip"] = tip
    elif act == "admire":                               # holds the finished week up, tilts it to the light
        y -= 14 + 6 * math.sin(t * 1.4)
        pose.hand_near, pose.hand_far = (x - 30, y + 16), (x + 30, y + 14)
        pose.head_tilt += 0.07 * math.sin(t * 1.2)
        pose.look = (f * 0.5, 0.6)
    elif act == "scroll":                               # thumb flicks up the feed, again and again
        flick = max(0.0, math.sin(t * 7.5)) ** 6
        pose.hand_near = (x - 8, y + 22)
        pose.hand_far = (x + 6 * f, y + 18 - 16 * flick)
        pose.head_drop += 2 * math.sin(t * 0.6)
        pose.look = (f * 0.3, 1.0)
        st["_flick"] = flick
    elif act == "read":                                 # eyes run the lines; a page turns every 3.2 s
        u = (t % 3.2) / 3.2
        pose.hand_near = (x - 34, y + 18)
        pose.hand_far = (x + 34, y + 16)
        if u > 0.72:
            v = (u - 0.72) / 0.28
            pose.hand_far = (x + 34 - 72 * v, y + 10 - 26 * math.sin(v * math.pi))
        pose.head_tilt += 0.035 * math.sin(t * 2.1)
        pose.look = (f * 0.3, 1.0)
        st["_turn"] = (u - 0.72) / 0.28 if u > 0.72 else -1.0
    elif act == "splash":                               # cupped hands up to the face, every 2.4 s
        k = HERO.skeleton(pose, t)
        u = (t % 2.4) / 2.4
        lift = math.sin(min(1.0, u / 0.45) * math.pi) if u < 0.45 else 0.0
        hx, hy = k["head"]
        low = (k["sh"][0] + f * 40, k["sh"][1] + 110)
        pose.hand_near = (low[0] - 20 + (hx - 30 - low[0] + 20) * lift, low[1] + (hy + 20 - low[1]) * lift)
        pose.hand_far = (low[0] + 20 + (hx + 30 - low[0] - 20) * lift, low[1] + (hy + 20 - low[1]) * lift)
        pose.head_drop += 10 * lift
        st["_splash"] = (u, (hx, hy))
    return (x, y)


def act_props(c, st, ph, t):
    act = st.get("act")
    if not act:
        return
    x, y = ph
    if act in ("highlight", "write") and "_tip" in st:
        tx, ty = st["_tip"]
        ink = C.DEMON_GLOW if act == "highlight" else C.NOIR_INK
        c.drawLine(x - 34, ty + 2, tx, ty + 2, P(ink, 0.8, stroke=3 if act == "highlight" else 1.6))   # the line
        c.drawLine(tx, ty, tx + 16, ty - 34, P(C.NOIR_INK, stroke=8))                                 # the pen
        c.drawLine(tx, ty, tx + 16, ty - 34, P(ink if act == "highlight" else C.NOIR_SHADE, stroke=5))
        if act == "highlight":
            glow(c, tx, ty, 26, C.DEMON_GLOW, 0.5)
    elif act == "scroll":
        k = st.get("_flick", 0.0)
        glow(c, x, y - 30, 70 + 30 * k, C.DEMON_GLOW, 0.25 + 0.25 * k)          # the feed flashes as it moves
    elif act == "read" and st.get("_turn", -1.0) >= 0:
        v = st["_turn"]                                                         # a page lifting and falling over
        w = 34 * math.cos(v * math.pi)
        pg = skia.Path()
        pg.moveTo(x, y - 2)
        pg.lineTo(x + w, y - 8 - 22 * math.sin(v * math.pi))
        pg.lineTo(x + w, y + 10 - 22 * math.sin(v * math.pi))
        pg.lineTo(x, y + 14)
        pg.close()
        c.drawPath(pg, P(C.NOIR_WHITE, 0.95))
        c.drawPath(pg, P(C.NOIR_INK, 0.6, stroke=1.5))
    elif act == "splash" and "_splash" in st:
        u, (hx, hy) = st["_splash"]
        if 0.3 < u < 0.9:                                                       # water falls from his face
            for i in range(10):
                d = (u - 0.3) * 260 * (0.6 + 0.4 * hash01("drop", i))
                c.drawCircle(hx - 40 + 80 * hash01("dx", i), hy + 40 + d, 3,
                             P(C.NOIR_MOONLIGHT, 0.8 * (1 - (u - 0.3) / 0.6)))


# ----------------------------------------------------------------- HUD
def hud(c, day, clock, dopamine, hours, accent=C.DEMON_GLOW, extra=None, x=70, y=110):
    """The biometric telemetry panel, top-left: dopamine baseline as a bar, hours lost, day and time."""
    panel = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 24, y - 52, 520, 196 + (40 if extra else 0)), 14, 14)
    c.drawRRect(panel, P(C.NOIR_BG, 0.62))
    c.drawRRect(panel, P(accent, 0.55, stroke=2))
    text(c, f"DAY {day} | {clock}", x, y, 34, C.HUD_TEXT)
    text(c, "DOPAMINE BASELINE", x, y + 50, 22, C.NOIR_SHADE)
    text(c, f"{dopamine:.0f}%", x + 420, y + 50, 26, accent, align="right", glow_col=accent)
    c.drawRoundRect(skia.Rect.MakeXYWH(x, y + 62, 420, 14), 7, 7, P(C.NOIR_MASS_LIT))
    c.drawRoundRect(skia.Rect.MakeXYWH(x, y + 62, 420 * dopamine / 100, 14), 7, 7, P(accent))
    glow(c, x + 420 * dopamine / 100, y + 69, 30, accent, 0.6)
    text(c, "HOURS LOST", x, y + 118, 22, C.NOIR_SHADE)
    text(c, f"{hours:,}", x + 420, y + 118, 30, accent, align="right", glow_col=accent)
    if extra:
        text(c, extra[0], x, y + 158, 22, C.NOIR_SHADE)
        text(c, extra[1], x + 420, y + 158, 26, extra[2], align="right", glow_col=extra[2])


# ----------------------------------------------------------------- environments
def bedroom(c, cam, t, st):
    """3:17 AM. Recessed window with the night city, moonlight across the bed, a digital clock, his phone."""
    with Layer(c, cam, t, 0.35) as bg:                    # back wall, window, skyline
        vgrad(bg, (-800, -400, 3600, FLOOR + 400), C.NOIR_MASS, C.NOIR_MASS_DEEP)
        wx, wy, ww, wh = 260, 170, 420, 430
        mass(bg, (wx - 26, wy - 26, ww + 52, wh + 52), C.NOIR_MASS_DEEP, C.NOIR_BG, rim="b", r=4)
        vgrad(bg, (wx, wy, ww, wh), "#0A1226", "#05070F")
        bg.drawCircle(wx + 110, wy + 150, 34, P(C.NOIR_MOONLIGHT))
        glow(bg, wx + 110, wy + 150, 140 * st.get("moon", 1.0), C.NOIR_MOONLIGHT, 0.35 * st.get("moon", 1.0))
        for i in range(9):                                # city silhouettes with a few lit windows
            bx = wx + i * 50 - 10
            bh = 90 + 150 * hash01("city", i)
            bg.drawRect(skia.Rect.MakeXYWH(bx, wy + wh - bh, 46, bh), P(C.NOIR_BG))
            for j in range(int(bh / 26)):
                if hash01("lit", i, j) > 0.78:
                    bg.drawRect(skia.Rect.MakeXYWH(bx + 10 + 14 * (j % 2), wy + wh - bh + 12 + j * 24, 6, 8),
                                P(C.LAMP_LIGHT, 0.7))
        bg.drawRect(skia.Rect.MakeXYWH(wx + ww / 2 - 5, wy, 10, wh), P(C.NOIR_MASS_DEEP))
        bg.drawRect(skia.Rect.MakeXYWH(wx, wy + wh / 2 - 5, ww, 10), P(C.NOIR_MASS_DEEP))
    with Layer(c, cam, t, 1.0) as m:                      # floor, bed, nightstand, clock, him, the demon
        vgrad(m, (-800, FLOOR, 3600, 600), C.NOIR_MASS, C.NOIR_BG)
        m.drawLine(-800, FLOOR, 2800, FLOOR, P(C.NOIR_RIM, 0.6, stroke=2))
        shaft(m, (420, 260), (640, 260), (980, FLOOR), (1450, FLOOR), C.NOIR_MOONLIGHT, 0.10)
        mass(m, (760, 560, 30, FLOOR - 560), rim="r")                          # headboard post
        mass(m, (760, 600, 640, 60), C.NOIR_MASS_LIT, C.NOIR_MASS, rim="t", r=10)   # mattress
        mass(m, (760, 650, 640, FLOOR - 650), C.NOIR_MASS, C.NOIR_MASS_DEEP, rim="t")
        mass(m, (790, 585, 140, 40), C.NOIR_SHADE, C.NOIR_RIM, r=18)          # pillow
        mass(m, (520, 690, 200, FLOOR - 690), rim="tr")                        # nightstand
        mass(m, (540, 640, 160, 50), C.NOIR_MASS_DEEP, C.NOIR_BG, rim="t", r=8)
        text(m, st.get("clock", "03:17"), 620, 680, 36, C.DEMON_GLOW, align="center", glow_col=C.DEMON_GLOW)
        hip = (900, 612)
        fn, ff = seated(hip, 612, facing=1)
        pose = Pose(hip=hip, sitting=True, facing=1, lean=-0.18, expr=st.get("expr", "tired"),
                    look=(0.6, 0.9), foot_near=fn, foot_far=ff, head_drop=10, hood=st.get("hood", 0.0))
        k = HERO.skeleton(pose, t)
        ph = (k["sh"][0] + 62, k["sh"][1] + 82)
        pose.hand_near, pose.hand_far = (ph[0] - 8, ph[1] + 22), (ph[0] + 10, ph[1] + 18)
        ph = act_hands(pose, ph, st, t)
        if st.get("demon", True):                         # it floats behind him, a hand on his shoulder
            info = inner(m, pose, t, grow=st.get("grow", 1.0), behind=-1, reach=(ph[0] - 10, ph[1] - 70),
                         dx=90, dy=60)                    # low behind him, clear of the HUD
        out = hero(m, pose, t)
        held_prop(m, st.get("held", "phone"), ph, face=out["head"])
        act_props(m, st, ph, t)
    with Layer(c, cam, t, 1.3) as fg:                     # foreground bedpost and the dust in the moonlight
        mass(fg, (-60, 300, 130, 900), C.NOIR_MASS_DEEP, C.NOIR_BG, rim="r")
        dust(fg, t, (300, 250, 900, 700), C.NOIR_MOONLIGHT, n=70)
    return out


def bathroom(c, cam, t, st):
    """Day 4, 11:48 PM. Tiled alcove, the mirror, the sink, a buzzing bulb; the relapse."""
    with Layer(c, cam, t, 0.35) as bg:
        vgrad(bg, (-800, -400, 3600, FLOOR + 400), C.NOIR_MASS, C.NOIR_MASS_DEEP)
        for i in range(-6, 30):                           # tiles: filled squares with dark grout, not lines
            for j in range(-6, 14):
                tx, ty = i * 78, j * 78
                shade = C.NOIR_MASS_LIT if (i + j) % 7 == 0 else C.NOIR_MASS
                bg.drawRoundRect(skia.Rect.MakeXYWH(tx + 3, ty + 3, 72, 72), 4, 4, P(shade, 0.85))
    with Layer(c, cam, t, 1.0) as m:
        vgrad(m, (-800, FLOOR, 3600, 600), C.NOIR_MASS, C.NOIR_BG)
        mass(m, (560, 240, 520, 340), C.NOIR_MASS_LIT, C.NOIR_MASS, rim="tlrb", r=10)      # mirror frame
        vgrad(m, (580, 260, 480, 300), "#0B1020", "#05060C")                               # the glass
        m.save()
        m.clipRect(skia.Rect.MakeXYWH(580, 260, 480, 300))
        rp = Pose(hip=(860, 690), facing=1, expr="tired", look=(1.0, 0.2), head_drop=24, lean=0.25, scale=0.95)
        hero(m, rp, t)                                    # his reflection, dim
        m.drawRect(skia.Rect.MakeXYWH(580, 260, 480, 300), P(C.NOIR_BG, 0.55))
        m.restore()
        m.drawLine(820, 120, 820, 200, P(C.NOIR_RIM, stroke=3))                            # the bulb
        flick = 0.75 + 0.25 * math.sin(t * 37) * math.sin(t * 11)
        m.drawCircle(820, 210, 16, P(C.NOIR_MOONLIGHT, flick))
        glow(m, 820, 210, 160, C.NOIR_MOONLIGHT, 0.4 * flick)
        shaft(m, (790, 220), (850, 220), (560, FLOOR), (1100, FLOOR), C.NOIR_MOONLIGHT, 0.09 * flick)
        mass(m, (500, 640, 640, 50), C.NOIR_MASS_LIT, C.NOIR_MASS, rim="t", r=8)          # vanity top
        mass(m, (520, 690, 600, FLOOR - 690), C.NOIR_MASS, C.NOIR_MASS_DEEP, rim="t")
        m.drawOval(skia.Rect.MakeXYWH(690, 628, 260, 30), P(C.NOIR_SHADE, 0.9))           # basin
        m.drawOval(skia.Rect.MakeXYWH(705, 634, 230, 20), P(C.NOIR_MASS_DEEP))
        mass(m, (812, 580, 16, 56), C.NOIR_SHADE, C.NOIR_RIM, r=6)                         # faucet
        hip = (1180, FLOOR - (Character.THIGH + Character.SHIN - 8))
        pose = Pose(hip=hip, facing=-1, lean=0.45, expr=dict(EXPRESSIONS["tired"], brow=-0.8, mouth=-0.5),
                    look=(-0.4, 1.0), head_drop=22, hood=st.get("hood", 1.0), hood_tight=0.4)
        k = HERO.skeleton(pose, t)
        ph = (k["sh"][0] - 70, k["sh"][1] + 92)
        pose.hand_near, pose.hand_far = (ph[0] + 6, ph[1] + 22), (ph[0] - 10, ph[1] + 18)
        ph = act_hands(pose, ph, st, t)
        info = inner(m, pose, t, grow=st.get("grow", 1.35), behind=1, fury=1.0,  # Day 4: it has grown
                     reach=(k["sh"][0] - 40, k["sh"][1] + 110))
        out = hero(m, pose, t)
        held_prop(m, st.get("held", "phone"), ph, face=out["head"])
        act_props(m, st, ph, t)
    with Layer(c, cam, t, 1.3) as fg:
        mass(fg, (1640, 200, 220, 1000), C.NOIR_MASS_DEEP, C.NOIR_BG, rim="l")              # door jamb
        dust(fg, t, (500, 200, 700, 600), C.NOIR_MOONLIGHT, n=40, a=0.4)
    return out


def study(c, cam, t, st):
    """The cluttered desk at 9:30 PM: he locks the phone in the cyan timed box; a tether snaps."""
    with Layer(c, cam, t, 0.35) as bg:
        vgrad(bg, (-800, -400, 3600, FLOOR + 400), C.NOIR_MASS, C.NOIR_MASS_DEEP)
        for i in range(5):                                # a shelf of books, filled spines
            mass(bg, (120, 230 + i * 4, 600, 22), C.NOIR_MASS_LIT, C.NOIR_MASS, rim="t", r=3)
        for i in range(16):
            h_ = 70 + 40 * hash01("book", i)
            bg.drawRect(skia.Rect.MakeXYWH(140 + i * 34, 230 - h_, 28, h_),
                        P(C.NOIR_MASS_LIT if i % 3 else C.NOIR_RIM, 0.9))
        mass(bg, (900, 160, 380, 280), C.NOIR_MASS_DEEP, C.NOIR_BG, rim="b", r=4)           # a dark window
        vgrad(bg, (920, 180, 340, 240), "#08101F", "#04060C")
    with Layer(c, cam, t, 1.0) as m:
        vgrad(m, (-800, FLOOR, 3600, 600), C.NOIR_MASS, C.NOIR_BG)
        # the desk lamp's warm cone onto the desk
        mass(m, (500, 600, 70, 30), C.NOIR_MASS_LIT, C.NOIR_MASS, rim="t", r=12)                 # lamp base
        m.drawLine(535, 605, 600, 470, P(C.NOIR_MASS_LIT, stroke=14))                         # its arm, a mass
        m.drawLine(535, 605, 600, 470, P(C.NOIR_RIM, stroke=3))
        shade_ = skia.Path()
        shade_.moveTo(585, 455)
        shade_.lineTo(700, 500)
        shade_.lineTo(680, 540)
        shade_.lineTo(600, 500)
        shade_.close()
        m.drawPath(shade_, P(C.NOIR_MASS_LIT))
        m.drawPath(shade_, P(C.NOIR_RIM, stroke=3))
        glow(m, 690, 530, 260, C.LAMP_LIGHT, 0.30)
        shaft(m, (660, 530), (720, 530), (500, 640), (980, 640), C.LAMP_LIGHT, 0.16)
        mass(m, (380, 630, 900, 34), C.NOIR_MASS_LIT, C.NOIR_MASS, rim="t", r=6)            # desk top
        mass(m, (410, 664, 40, FLOOR - 664), rim="r")
        mass(m, (1200, 664, 40, FLOOR - 664), rim="l")
        mass(m, (420, 560, 150, 70), C.NOIR_SHADE, C.NOIR_RIM, r=4)                         # a paper stack
        mass(m, (440, 520, 110, 40), C.NOIR_RIM, C.NOIR_MASS_LIT, r=4)
        m.drawRoundRect(skia.Rect.MakeXYWH(600, 580, 50, 50), 8, 8, P(C.NOIR_SHADE))       # a mug
        # the timed lockbox: a cyan-lit box with its countdown
        bx, by = 860, 540
        glow(m, bx + 110, by + 45, 220, C.SYSTEM_CYAN, 0.35)
        mass(m, (bx, by, 220, 90), C.NOIR_MASS_LIT, C.NOIR_MASS, rim="tlr", rim_col=C.SYSTEM_CYAN, r=10)
        lid = st.get("lid", 0.35)                          # 0 shut .. 1 wide open
        m.save()
        m.rotate(-55 * lid, bx + 4, by)
        mass(m, (bx, by - 22, 220, 22), C.NOIR_MASS_LIT, C.NOIR_MASS, rim="t", rim_col=C.SYSTEM_CYAN, r=6)
        m.restore()
        text(m, st.get("timer", "10:00:00"), bx + 110, by + 66, 30, C.SYSTEM_CYAN, align="center",
             glow_col=C.SYSTEM_CYAN)
        hip = (1250, FLOOR - (Character.THIGH + Character.SHIN - 8))                         # beside the box,
        pose = Pose(hip=hip, facing=-1, lean=0.25, expr=dict(EXPRESSIONS["determined"], bags=0.6), look=(-0.6, 0.6),
                    hood=0.0)
        k = HERO.skeleton(pose, t)
        drop = (bx + 150, by - 6)                          # the phone going into the box (beside him, not before
        pose.hand_far = drop                               # his face)
        snap = st.get("snap", 0.45)                        # it reaches for the phone as he locks it away: the
        info = inner(m, pose, t, grow=1.0, behind=1, fury=1.0, dissolve=0.35 * snap,   # system pushes it back, it
                     reach=(drop[0] + 60, drop[1] + 30), rest_on=(k["sh"][0] + 40, k["sh"][1] + 70),   # thins
                     dy=130)
        out = hero(m, pose, t)
        phone_in_hands(m, (drop[0] - 6, drop[1] + 12), face=out["head"], a=0.7)
        if snap > 0:                                       # its fingers meet the cyan lid and are repelled
            sparks(m, info["limbs"]["hand_near"], t, snap, "s-repel")
    with Layer(c, cam, t, 1.3) as fg:
        mass(fg, (1760, 150, 240, 1000), C.NOIR_MASS_DEEP, C.NOIR_BG, rim="l")
        dust(fg, t, (450, 380, 800, 400), C.LAMP_LIGHT, n=45, a=0.45)
    return out


def gym(c, cam, t, st):
    """The gym: high windows, a swinging heavy bag he drives into, the 90-day streak calendar lighting up."""
    with Layer(c, cam, t, 0.35) as bg:
        vgrad(bg, (-800, -400, 3600, FLOOR + 400), C.NOIR_MASS, C.NOIR_MASS_DEEP)
        for j in range(-2, 16):                            # brick courses: filled, offset
            for i in range(-6, 30):
                bx = i * 120 + (60 if j % 2 else 0)
                bg.drawRoundRect(skia.Rect.MakeXYWH(bx + 3, j * 52 + 3, 114, 46), 4, 4,
                                 P(C.NOIR_MASS_LIT if hash01("brick", i, j) > 0.8 else C.NOIR_MASS, 0.9))
        for wx in (300, 760, 1220):                        # high windows, pre-dawn light
            mass(bg, (wx - 14, 90, 248, 168), C.NOIR_MASS_DEEP, C.NOIR_BG, rim="b", r=4)
            vgrad(bg, (wx, 104, 220, 140), "#1A2C55", "#0B1430")
    with Layer(c, cam, t, 1.0) as m:
        vgrad(m, (-800, FLOOR, 3600, 600), C.NOIR_MASS_LIT, C.NOIR_BG)
        for wx in (300, 760, 1220):
            shaft(m, (wx + 30, 250), (wx + 190, 250), (wx + 260, FLOOR), (wx + 560, FLOOR), C.NOIR_MOONLIGHT, 0.08)
        # the 90-day calendar: a grid of days, the done ones lit cyan
        gx, gy = 1180, 300
        mass(m, (gx - 24, gy - 70, 15 * 30 + 48, 6 * 30 + 100), C.NOIR_MASS_LIT, C.NOIR_MASS, rim="tlrb", r=8)
        text(m, "90-DAY STREAK", gx, gy - 28, 26, C.HUD_TEXT)
        done = st.get("done", 41)
        for d in range(90):
            x, y = gx + (d % 15) * 30, gy + (d // 15) * 30
            on = d < done
            m.drawRoundRect(skia.Rect.MakeXYWH(x, y, 24, 24), 4, 4, P(C.SYSTEM_CYAN if on else C.NOIR_MASS_DEEP,
                                                                      0.95 if on else 1.0))
            if d == done - 1:
                glow(m, x + 12, y + 12, 60, C.SYSTEM_CYAN, 0.8)
        # the heavy bag on its chain, swinging from the hit
        swing = st.get("swing", 14)
        top = (760, 40)
        m.save()
        m.rotate(swing, *top)
        m.drawLine(top[0], top[1], top[0], 300, P(C.NOIR_RIM, stroke=6))
        mass(m, (top[0] - 70, 300, 140, 380), C.NOIR_SHADE, C.NOIR_RIM, rim="l", rim_col=C.NOIR_WHITE, r=50)
        m.drawRect(skia.Rect.MakeXYWH(top[0] - 70, 360, 140, 16), P(C.NOIR_INK, 0.9))
        m.drawRect(skia.Rect.MakeXYWH(top[0] - 70, 600, 140, 16), P(C.NOIR_INK, 0.9))
        m.restore()
        a = math.radians(swing)
        hit = (top[0] - math.sin(a) * 470 + math.cos(a) * 70, top[1] + math.cos(a) * 470)   # bag's left face
        for k_, r in enumerate((60, 110, 170)):            # impact shockwave rings
            m.drawCircle(hit[0] - 10, hit[1], r, P(C.NOIR_WHITE, 0.6 / (k_ + 1), stroke=4, blur=2))
        hip = (hit[0] - 250, FLOOR - (Character.THIGH + Character.SHIN - 24))
        fn, ff = (hip[0] + 90, FLOOR - 8), (hip[0] - 80, FLOOR - 8)
        pose = Pose(hip=hip, facing=1, lean=0.22, expr=dict(EXPRESSIONS["determined"], mouth=-0.5),
                    look=(1.0, 0.0), foot_near=fn, foot_far=ff, hood=0.0)
        pose.hand_far = (hit[0] - 6, hit[1])               # the punch lands
        k = HERO.skeleton(pose, t)
        pose.hand_near = (k["sh"][0] + 30, k["sh"][1] + 30)   # guard up
        if st.get("shatter", 0.6) > 0:                     # behind him, it comes apart into smoke
            inner(m, pose, t, grow=1.0, behind=-1, dissolve=st.get("shatter", 0.6))
        out = hero(m, pose, t)
    with Layer(c, cam, t, 1.3) as fg:
        mass(fg, (-80, 0, 170, 1200), C.NOIR_MASS_DEEP, C.NOIR_BG, rim="r")                  # a pillar
        dust(fg, t, (200, 200, 1300, 700), C.NOIR_MOONLIGHT, n=80, a=0.5)
    return out


def balcony(c, cam, t, st):
    """Sunrise over the ridge: gold, open, him upright at the rail."""
    with Layer(c, cam, t, 0.35) as bg:
        vgrad(bg, (-800, -400, 3600, 1000), "#0B1530", "#7A4A1C")
        vgrad(bg, (-800, 380, 3600, 400), "#7A4A1C", "#C77A12", a=0.8)
        bg.drawCircle(1180, 560, 90, P(C.SUNRISE))
        glow(bg, 1180, 560, 520, C.SUNRISE, 0.55)
        for k, (yy, h_, shade) in enumerate(((560, 160, "#2A1B14"), (610, 140, "#1A120E"), (660, 120, "#0D0A08"))):
            path = skia.Path()
            path.moveTo(-800, 1400)
            for i in range(0, 46):
                x = -800 + i * 80
                y = yy - h_ * (0.5 + 0.5 * math.sin(i * 0.7 + k * 1.9) * math.cos(i * 0.31 + k))
                path.lineTo(x, y)
            path.lineTo(2900, 1400)
            path.close()
            bg.drawPath(path, P(shade))
    with Layer(c, cam, t, 1.0) as m:
        shaft(m, (1120, 560), (1240, 560), (300, FLOOR + 200), (1500, FLOOR + 200), C.SUNRISE, 0.12)
        vgrad(m, (-800, FLOOR, 3600, 600), "#2A1B14", C.NOIR_BG)                            # balcony floor
        m.drawLine(-800, FLOOR, 2800, FLOOR, P(C.SUNRISE, 0.7, stroke=3))
        for x in range(-400, 2400, 90):                                                    # railing balusters
            mass(m, (x, 700, 14, FLOOR - 700), C.NOIR_MASS_LIT, C.NOIR_BG, rim="r", rim_col=C.SUNRISE, r=4)
        mass(m, (-800, 680, 3600, 26), C.NOIR_MASS_LIT, C.NOIR_MASS, rim="t", rim_col=C.SUNRISE, r=8)   # rail
        hip = (760, FLOOR - (Character.THIGH + Character.SHIN - 8))
        pose = Pose(hip=hip, facing=1, lean=-0.03, expr=dict(EXPRESSIONS["relieved"], lid=0.45, mouth=0.4),
                    look=(1.0, -0.2), hood=0.0, ember=0.0)
        pose.hand_far = (hip[0] + 120, 690)                # a hand on the rail
        k = HERO.skeleton(pose, t)
        if st.get("held"):
            pose.hand_near = (k["sh"][0] + 70, k["sh"][1] + 90)
        bph = act_hands(pose, (k["sh"][0] + 80, k["sh"][1] + 70), st, t)
        out = hero(m, pose, t)
        if st.get("held"):
            held_prop(m, st["held"], bph, face=out["head"])
            act_props(m, st, bph, t)
        hx, hy = out["head"]                               # the gold rim on his face, from the sun
        m.drawArc(skia.Rect.MakeLTRB(hx - 62, hy - 62, hx + 62, hy + 62), -70, 140, False,
                  P(C.SUNRISE, 0.9, stroke=6, blur=2))
    with Layer(c, cam, t, 1.3) as fg:
        dust(fg, t, (0, 100, 1920, 800), C.SUNRISE, n=90, a=0.55)
        glow(fg, 1180, 560, 900, C.SUNRISE, 0.12)
    return out


def couch(c, cam, t, st):
    """The living room: slumped on the couch in the TV's light cone, the remote in his hand, the demon on the arm."""
    with Layer(c, cam, t, 0.35) as bg:
        vgrad(bg, (-800, -400, 3600, FLOOR + 400), C.NOIR_MASS, C.NOIR_MASS_DEEP)
        for i, (x, w_) in enumerate(((180, 300), (620, 120))):           # framed pictures, dark
            mass(bg, (x, 220, w_, 200), C.NOIR_MASS_LIT, C.NOIR_MASS, rim="tb", r=4)
            vgrad(bg, (x + 14, 234, w_ - 28, 172), C.NOIR_MASS_DEEP, C.NOIR_BG)
        mass(bg, (980, 120, 30, 560), C.NOIR_MASS_DEEP, C.NOIR_BG, rim="r")    # a floor lamp, off
        bg.drawPath(_lampshade(995, 120), P(C.NOIR_MASS_LIT))
    with Layer(c, cam, t, 1.0) as m:
        vgrad(m, (-800, FLOOR, 3600, 600), C.NOIR_MASS, C.NOIR_BG)
        mass(m, (-300, FLOOR - 6, 2600, 14), C.NOIR_MASS_DEEP, C.NOIR_BG)      # rug edge
        # the TV on its stand, far right, throwing a cone of cold light across him
        tvx, tvy = 1470, 470
        mass(m, (tvx - 40, 640, 380, FLOOR - 640), C.NOIR_MASS_LIT, C.NOIR_MASS, rim="t", r=6)
        mass(m, (tvx - 14, tvy - 10, 340, 196), C.NOIR_INK, C.NOIR_BG, rim="tlrb", r=8)
        flick = 0.85 + 0.15 * math.sin(t * 9) * math.sin(t * 2.3)
        m.drawRect(skia.Rect.MakeXYWH(tvx, tvy + 4, 312, 168), P(C.DEMON_GLOW, 0.85 * flick))
        glow(m, tvx + 156, tvy + 88, 320, C.DEMON_GLOW, 0.45 * flick)
        cone = skia.Path()
        cone.moveTo(tvx, tvy + 10)
        cone.lineTo(tvx, tvy + 170)
        cone.lineTo(300, FLOOR + 40)
        cone.lineTo(260, 380)
        cone.close()
        sh = skia.GradientShader.MakeLinear([skia.Point(tvx, 0), skia.Point(260, 0)],
                                            [col(C.DEMON_GLOW, 0.20 * flick), col(C.DEMON_GLOW, 0.0)])
        m.drawPath(cone, skia.Paint(AntiAlias=True, Shader=sh, BlendMode=skia.BlendMode.kPlus,
                                    MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 22)))
        # the couch: back, seat, arms, cushions, all filled masses lit on the TV side (seat at the rig's height)
        cy0 = 110                                         # everything sits 110 px lower than a dining chair
        mass(m, (220, 520 + cy0, 760, 160), C.NOIR_MASS_LIT, C.NOIR_MASS, rim="tr", rim_col=C.DEMON_GLOW, r=40)
        mass(m, (200, 650 + cy0, 800, FLOOR - 650 - cy0), C.NOIR_MASS_LIT, C.NOIR_MASS_DEEP, rim="t",
             rim_col=C.DEMON_GLOW, r=24)
        mass(m, (150, 600 + cy0, 110, FLOOR - 600 - cy0), C.NOIR_MASS_LIT, C.NOIR_MASS, rim="t", r=40)
        mass(m, (940, 600 + cy0, 110, FLOOR - 600 - cy0), C.NOIR_MASS_LIT, C.NOIR_MASS, rim="tr",
             rim_col=C.DEMON_GLOW, r=40)
        for x in (300, 560):
            mass(m, (x, 560 + cy0, 220, 100), C.NOIR_RIM, C.NOIR_MASS_LIT, r=30)
        hip = (720, 650 + cy0)                            # sunk into the cushion, slumped back, facing the TV
        fn, ff = seated(hip, FLOOR, facing=1)
        pose = Pose(hip=hip, sitting=True, facing=1, lean=-0.2, expr=st.get("expr", "tired"), look=(1.0, 0.1),
                    foot_near=fn, foot_far=ff, head_drop=6, hood=st.get("hood", 1.0), hood_tight=0.3,
                    screen_glow=0.9, glow_tint=0.0)
        k = HERO.skeleton(pose, t)
        remote = (k["sh"][0] + 90, k["sh"][1] + 110)
        pose.hand_far = remote
        cph = (act_hands(pose, (remote[0] - 20, remote[1] - 10), st, t) if st.get("act")
               else (remote[0] - 20, remote[1] - 10))
        if st.get("demon", True):                         # sprawled on the couch arm behind him
            inner(m, pose, t, behind=-1, rest_on=(k["sh"][0] - 10, k["sh"][1]), dx=40, dy=40,
                  reach=(remote[0] - 30, remote[1] - 70))
        out = hero(m, pose, t)
        if st.get("held", "remote") == "remote":
            m.save()
            m.rotate(-25, *remote)
            mass(m, (remote[0] - 8, remote[1] - 34, 16, 60), C.NOIR_INK, C.NOIR_BG, r=6)
            m.drawCircle(remote[0], remote[1] - 22, 3, P(C.DEMON_GLOW))
            m.restore()
        else:
            held_prop(m, st["held"], cph, face=out["head"])
            act_props(m, st, cph, t)
        hx, hy = out["head"]                              # the TV's light on the side of his face
        m.drawArc(skia.Rect.MakeLTRB(hx - 64, hy - 64, hx + 64, hy + 64), -60, 120, False,
                  P(C.DEMON_GLOW, 0.8, stroke=5, blur=3))
    with Layer(c, cam, t, 1.3) as fg:                     # a coffee table edge in the foreground, a can on it
        mass(fg, (380, 880, 700, 60), C.NOIR_MASS_LIT, C.NOIR_MASS_DEEP, rim="t", rim_col=C.DEMON_GLOW, r=8)
        mass(fg, (720, 820, 44, 64), C.NOIR_SHADE, C.NOIR_RIM, r=6)
        dust(fg, t, (300, 300, 1300, 600), C.DEMON_GLOW, n=50, a=0.35)
    return out


def _lampshade(x, y):
    p = skia.Path()
    p.moveTo(x - 60, y + 10)
    p.lineTo(x + 60, y + 10)
    p.lineTo(x + 40, y - 70)
    p.lineTo(x - 40, y - 70)
    p.close()
    return p


def kitchen(c, cam, t, st):
    """The kitchen at night: the open fridge is the only light; he eats standing in its cold glow."""
    with Layer(c, cam, t, 0.35) as bg:
        vgrad(bg, (-800, -400, 3600, FLOOR + 400), C.NOIR_MASS, C.NOIR_MASS_DEEP)
        for i in range(-4, 24):                           # a splashback of filled tiles
            for j in range(5):
                bg.drawRoundRect(skia.Rect.MakeXYWH(i * 70 + 2, 400 + j * 34 + 2, 66, 30), 3, 3,
                                 P(C.NOIR_MASS_LIT if hash01("kt", i, j) > 0.85 else C.NOIR_MASS, 0.9))
        for x in (120, 420, 720):                         # upper cabinets
            mass(bg, (x, 150, 280, 210), C.NOIR_MASS_LIT, C.NOIR_MASS, rim="b", r=6)
            bg.drawRoundRect(skia.Rect.MakeXYWH(x + 120, 300, 40, 8), 4, 4, P(C.NOIR_RIM))
    with Layer(c, cam, t, 1.0) as m:
        vgrad(m, (-800, FLOOR, 3600, 600), C.NOIR_MASS, C.NOIR_BG)
        mass(m, (60, 580, 1000, 34), C.NOIR_MASS_LIT, C.NOIR_MASS, rim="t", r=6)          # worktop
        mass(m, (80, 614, 960, FLOOR - 614), C.NOIR_MASS, C.NOIR_MASS_DEEP, rim="t")
        for x in (80, 400, 720):
            m.drawLine(x + 320, 630, x + 320, FLOOR - 20, P(C.NOIR_MASS_DEEP, stroke=4))
            m.drawRoundRect(skia.Rect.MakeXYWH(x + 140, 650, 40, 8), 4, 4, P(C.NOIR_RIM))
        for i in range(4):                                # dishes stacked in the sink corner
            mass(m, (180, 550 - i * 12, 120, 12), C.NOIR_SHADE, C.NOIR_RIM, r=6)
        # the fridge, door wide open, its light falling across the floor
        fx, fy, fw, fh = 1240, 240, 300, FLOOR - 240
        mass(m, (fx, fy, fw, fh), C.NOIR_MASS_LIT, C.NOIR_MASS, rim="tl", r=10)
        vgrad(m, (fx + 14, fy + 14, fw - 28, fh - 28), "#DDE8F5", "#8FA3C8")
        for j, yy in enumerate((fy + 160, fy + 300, fy + 440)):
            m.drawRect(skia.Rect.MakeXYWH(fx + 14, yy, fw - 28, 6), P(C.NOIR_SHADE))
            for i in range(3):
                mass(m, (fx + 30 + i * 85, yy - 70 + 10 * (i % 2), 60, 70 - 10 * (i % 2)),
                     C.NOIR_RIM, C.NOIR_MASS_LIT, r=8)
        door = skia.Path()                                # the open door, seen edge-on toward us
        door.moveTo(fx + fw, fy)
        door.lineTo(fx + fw + 150, fy - 40)
        door.lineTo(fx + fw + 150, FLOOR + 30)
        door.lineTo(fx + fw, FLOOR)
        door.close()
        m.drawPath(door, P(C.NOIR_MASS_LIT))
        m.drawPath(door, P(C.NOIR_RIM, stroke=3))
        glow(m, fx + fw / 2, fy + fh / 2, 520, C.NOIR_MOONLIGHT, 0.45)
        shaft(m, (fx, fy + 20), (fx, FLOOR), (200, FLOOR + 160), (700, FLOOR + 160), C.NOIR_MOONLIGHT, 0.16)
        hip = (1080, FLOOR - (Character.THIGH + Character.SHIN - 8))
        pose = Pose(hip=hip, facing=1, lean=0.12, expr=dict(EXPRESSIONS["tired"], open=0.15), look=(1.0, 0.3),
                    hood=st.get("hood", 0.0), head_drop=8)
        k = HERO.skeleton(pose, t)
        food = (k["sh"][0] + 60, k["sh"][1] + 40)         # eating from the container, at the open fridge
        pose.hand_far = (food[0] + 6, food[1] - 6)
        pose.hand_near = (food[0] - 10, food[1] + 30)
        kph = act_hands(pose, (food[0], food[1] + 20), st, t)
        if st.get("demon", True):
            inner(m, pose, t, behind=-1, rest_on=(k["sh"][0] - 20, k["sh"][1] - 10), dy=40)
        out = hero(m, pose, t)
        if st.get("held", "food") == "food":
            mass(m, (food[0] - 30, food[1] + 10, 60, 40), C.NOIR_SHADE, C.NOIR_RIM, r=6)      # the container
        else:
            held_prop(m, st["held"], kph, face=out["head"])
            act_props(m, st, kph, t)
        hx, hy = out["head"]                              # the fridge light on his face
        m.drawArc(skia.Rect.MakeLTRB(hx - 64, hy - 64, hx + 64, hy + 64), -70, 140, False,
                  P(C.NOIR_MOONLIGHT, 0.9, stroke=5, blur=3))
    with Layer(c, cam, t, 1.3) as fg:
        mass(fg, (-60, 200, 150, 1000), C.NOIR_MASS_DEEP, C.NOIR_BG, rim="r")              # doorframe
        dust(fg, t, (900, 200, 800, 700), C.NOIR_MOONLIGHT, n=50, a=0.5)
    return out


def subway(c, cam, t, st):
    """The subway car: a crowd of silhouettes, every face lit crimson by a phone; his too."""
    with Layer(c, cam, t, 0.35) as bg:                    # the tunnel streaking past the windows
        vgrad(bg, (-800, -400, 3600, FLOOR + 400), C.NOIR_BG, C.NOIR_MASS_DEEP)
        for i in range(12):
            x = (i * 260 - t * 900) % 3200 - 800
            bg.drawRect(skia.Rect.MakeXYWH(x, 260, 120, 6), P(C.LAMP_LIGHT, 0.6, blur=4))
    with Layer(c, cam, t, 1.0) as m:
        # the car body: wall panels with windows cut through to the tunnel
        wall = skia.Path()
        wall.addRect(skia.Rect.MakeXYWH(-800, 120, 3600, 640))
        for x in range(-500, 2400, 420):
            wall.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, 190, 300, 170), 26, 26))
        wall.setFillType(skia.PathFillType.kEvenOdd)
        sh = skia.GradientShader.MakeLinear([skia.Point(0, 120), skia.Point(0, 760)],
                                            [col(C.NOIR_MASS_LIT), col(C.NOIR_MASS_DEEP)])
        m.drawPath(wall, skia.Paint(AntiAlias=True, Shader=sh))
        for x in range(-500, 2400, 420):
            m.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, 190, 300, 170), 26, 26),
                        P(C.NOIR_RIM, stroke=4))
        m.drawRect(skia.Rect.MakeXYWH(-800, 100, 3600, 20), P(C.NOIR_MOONLIGHT, 0.85))      # strip light
        glow(m, 960, 110, 900, C.NOIR_MOONLIGHT, 0.12)
        m.drawLine(-800, 150, 2800, 150, P(C.NOIR_RIM, stroke=6))                          # grab rail
        for x in range(-400, 2400, 160):
            m.drawLine(x, 150, x, 210, P(C.NOIR_RIM, stroke=3))
            m.drawCircle(x, 222, 14, P(C.NOIR_RIM, stroke=4))
        vgrad(m, (-800, FLOOR, 3600, 600), C.NOIR_MASS, C.NOIR_BG)
        mass(m, (-800, 768, 3600, 40), C.NOIR_MASS_LIT, C.NOIR_MASS, rim="t", r=10)         # the bench
        mass(m, (-800, 808, 3600, FLOOR - 808), C.NOIR_MASS_DEEP, C.NOIR_BG)
        crowd = [(170, 1.0), (430, 0.95), (1250, 1.0), (1500, 0.92), (1760, 1.0)]
        for i, (x, sc) in enumerate(crowd):               # silhouettes, heads bowed into crimson screens
            pp = Pose(hip=(x, 768), sitting=True, facing=1 if i % 2 else -1, lean=0.3, scale=sc,
                      head_drop=10, hood=1.0 if i % 3 == 0 else 0.0)
            pp.foot_near, pp.foot_far = seated((x, 768), FLOOR, facing=pp.facing, scale=sc)
            kk = HERO.skeleton(pp, t)
            ph = (kk["sh"][0] + pp.facing * 60 * sc, kk["sh"][1] + 80 * sc)
            pp.hand_near, pp.hand_far = (ph[0], ph[1] + 20), (ph[0] + pp.facing * 8, ph[1] + 16)
            m.saveLayer(paint=skia.Paint(ColorFilter=skia.ColorFilters.Blend(col(C.NOIR_RIM).toColor(),
                                                                             skia.BlendMode.kSrcIn)))
            m.translate(0, -4)                            # a cold rim along their tops: strangers in the dark
            HERO.draw(Pen(m, 0, f"crowdrim{i}"), pp, t, silhouette=True)
            m.restore()
            HERO.draw(Pen(m, 0, f"crowd{i}"), pp, t, silhouette=True)
            glow(m, ph[0], ph[1] - 40, 120, C.DEMON_GLOW, 0.45)
            m.drawRoundRect(skia.Rect.MakeXYWH(ph[0] - 10, ph[1] - 18, 20, 34), 4, 4, P(C.DEMON_GLOW))
        hip = (850, 768)                                  # him, in the middle, the same
        fn, ff = seated(hip, FLOOR, facing=1)
        pose = Pose(hip=hip, sitting=True, facing=1, lean=0.3, expr="tired", look=(0.6, 1.0), head_drop=14,
                    foot_near=fn, foot_far=ff, hood=st.get("hood", 0.0))
        k = HERO.skeleton(pose, t)
        ph = (k["sh"][0] + 62, k["sh"][1] + 84)
        pose.hand_near, pose.hand_far = (ph[0] - 6, ph[1] + 22), (ph[0] + 10, ph[1] + 18)
        ph = act_hands(pose, ph, st, t)
        if st.get("demon", True):
            inner(m, pose, t, behind=-1, rest_on=(k["sh"][0] - 20, k["sh"][1] - 6), dx=60, dy=-30)
        out = hero(m, pose, t)
        held_prop(m, st.get("held", "phone"), ph, face=out["head"])
        act_props(m, st, ph, t)
    with Layer(c, cam, t, 1.3) as fg:                     # a pole in the foreground
        mass(fg, (1180, 0, 34, 1200), C.NOIR_RIM, C.NOIR_MASS_LIT, rim="l", rim_col=C.NOIR_WHITE, r=17)
    return out


def street(c, cam, t, st):
    """A rainy street at night: wet pavement mirroring the crimson signs, him under a streetlight, head down."""
    with Layer(c, cam, t, 0.35) as bg:                    # the skyline, lit windows, a crimson sign
        vgrad(bg, (-800, -400, 3600, FLOOR + 400), "#04060E", "#0D1122")
        for i in range(-4, 22):
            bx = i * 140
            bh = 260 + 380 * hash01("sky", i)
            mass(bg, (bx, FLOOR - bh, 128, bh + 50), C.NOIR_MASS, C.NOIR_MASS_DEEP, r=2)
            for j in range(int(bh / 40)):
                for q in range(3):
                    if hash01("sw", i, j, q) > 0.8:
                        bg.drawRect(skia.Rect.MakeXYWH(bx + 18 + q * 36, FLOOR - bh + 20 + j * 38, 16, 18),
                                    P(C.LAMP_LIGHT, 0.55))
        bg.drawRoundRect(skia.Rect.MakeXYWH(1180, 300, 360, 90), 10, 10, P(C.DEMON_GLOW, 0.9))
        text(bg, "OPEN 24H", 1360, 362, 46, C.NOIR_BG, align="center")
        glow(bg, 1360, 345, 360, C.DEMON_GLOW, 0.4)
    with Layer(c, cam, t, 1.0) as m:
        vgrad(m, (-800, FLOOR, 3600, 600), "#0D1122", C.NOIR_BG)                          # wet road
        for x, w_, h in ((1360, 300, 160), (700, 80, 200)):                                # reflections
            vgrad(m, (x - w_ / 2, FLOOR + 6, w_, h), C.DEMON_GLOW if x > 1000 else C.LAMP_LIGHT, C.NOIR_BG, a=0.35)
        mass(m, (-800, FLOOR - 26, 3600, 26), C.NOIR_MASS_LIT, C.NOIR_MASS, rim="t", r=2)  # kerb
        # the streetlight he stands under
        mass(m, (680, 160, 22, FLOOR - 160), C.NOIR_MASS_LIT, C.NOIR_MASS, rim="r", r=8)
        mass(m, (640, 150, 160, 26), C.NOIR_MASS_LIT, C.NOIR_MASS, r=10)
        m.drawOval(skia.Rect.MakeXYWH(700, 168, 90, 18), P(C.LAMP_LIGHT))
        glow(m, 745, 180, 260, C.LAMP_LIGHT, 0.5)
        shaft(m, (712, 180), (780, 180), (520, FLOOR), (1000, FLOOR), C.LAMP_LIGHT, 0.20)
        hip = (800, FLOOR - (Character.THIGH + Character.SHIN - 8))
        pose = Pose(hip=hip, facing=1, lean=0.18, expr="tired", look=(0.5, 1.0), head_drop=16, hood=1.0,
                    hood_tight=0.6, pockets=st.get("pockets", 0.0))
        if st.get("walk"):                                 # walking right through the rain, feet planted per step
            from ..character import walk as _walk
            x = 560 + 95 * t
            pose.hip, pose.foot_near, pose.foot_far, _ = _walk(560, x, FLOOR, facing=1)
        k = HERO.skeleton(pose, t)
        ph = (k["sh"][0] + 60, k["sh"][1] + 80)
        pose.hand_near, pose.hand_far = (ph[0] - 6, ph[1] + 22), (ph[0] + 10, ph[1] + 18)
        ph = act_hands(pose, ph, st, t)
        if st.get("demon", True):
            inner(m, pose, t, behind=-1, rest_on=(k["sh"][0] - 20, k["sh"][1] - 6))
        out = hero(m, pose, t)
        held_prop(m, st.get("held", "phone"), ph, face=out["head"])
        act_props(m, st, ph, t)
    with Layer(c, cam, t, 1.3) as fg:                     # the rain, and a lamppost passing close
        rain(fg, t, (-300, -200, 2600, 1500), n=260, a=0.4)
        mass(fg, (1640, 0, 60, 1200), C.NOIR_MASS_DEEP, C.NOIR_BG, rim="l", r=6)
    return out


ENVIRONMENTS = {"bedroom": bedroom, "bathroom": bathroom, "study": study, "couch": couch, "kitchen": kitchen,
                "subway": subway, "street": street, "gym": gym, "balcony": balcony}


# ----------------------------------------------------------------- compositing
def surface():
    s = skia.Surface(W, H)
    c = s.getCanvas()
    c.clear(col(C.NOIR_BG))
    return s, c


def finished(s):
    img = s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[:, :, :3].copy()
    return finish.apply(img, 0, scale=1.0, letterbox=0, vignette=0.30, grain=0.02)


def split(c, left, right, t, label_l, label_r, col_l=C.DEMON_GLOW, col_r=C.SYSTEM_CYAN):
    """Dual reality: the frame cut vertically, each half its own shot, labelled in its own colour."""
    for i, (fn, label, h_) in enumerate(((left, label_l, col_l), (right, label_r, col_r))):
        c.save()
        c.clipRect(skia.Rect.MakeXYWH(i * W / 2, 0, W / 2, H))
        c.translate(i * W / 2 - W / 4, 0)
        fn(c, t)
        c.restore()
        f_ = skia.Font(_TF, 34)
        lw = f_.measureText(label)
        c.drawRoundRect(skia.Rect.MakeXYWH(i * W / 2 + W / 4 - lw / 2 - 24, 42, lw + 48, 62), 12, 12,
                        P(C.NOIR_BG, 0.8))                 # a dark plate: the label never sits on the picture
        c.drawRoundRect(skia.Rect.MakeXYWH(i * W / 2 + W / 4 - lw / 2 - 24, 42, lw + 48, 62), 12, 12,
                        P(h_, 0.7, stroke=2))
        text(c, label, i * W / 2 + W / 4, 86, 34, h_, align="center", glow_col=h_)
    c.drawRect(skia.Rect.MakeXYWH(W / 2 - 3, 0, 6, H), P(C.NOIR_WHITE, 0.9))
    c.drawRect(skia.Rect.MakeXYWH(W / 2 - 12, 0, 24, H), P(C.NOIR_WHITE, 0.25, blur=10))


def slam(c, line, h=C.NOIR_WHITE, accent=C.SYSTEM_CYAN):
    """A full-screen title card on black."""
    c.clear(col(C.NOIR_BG))
    words = line.split(". ")
    for i, w in enumerate(words):
        w = w if w.endswith(".") else w + "."
        text(c, w.upper(), W / 2, H / 2 - 30 + i * 110, 92, h if i == 0 else accent, align="center",
             glow_col=None if i == 0 else accent)
