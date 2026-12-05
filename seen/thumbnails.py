"""THE SILENCE AFTER SEEN: the A/B/C thumbnail packages for YouTube's Test & Compare (docs/packaging.md, approved
2026-12-05). Drawn with the film's own characters, never an image generator's guess at them.

    A  freeze-frame before the collision  DON'T SEND      his thumb over SEND, Tomorrow-Me forcing his hand
    B  extreme scale                      14 HOURS        a tiny him under a towering phone: Seen 8:02, then nothing
    C  cutaway                            10 METRES AWAY  the cafe wall cut open: him on his phone, Sam steps away

    python thumbnails.py      (from this folder; on Windows for the real headline font)

Never the twist: no sister, no thread from the other side, no reply, no meeting. The words never repeat the title.
Writes publish/thumb_A.png, thumb_B.png, thumb_C.png, THUMBNAIL_MAIN.png (C) and thumbnails_board.png (each package
full size, at 160x90 on dark and light mode, as a silhouette, with its checks).
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "toolkit"))
sys.path.insert(0, str(HERE))

import skia  # noqa: E402
from PIL import Image  # noqa: E402

import scenes as Sc  # noqa: E402
from filmkit import config as C  # noqa: E402
from filmkit import poster  # noqa: E402
from filmkit.line import rig, world  # noqa: E402
from filmkit.line.world import P, R  # noqa: E402

OUT = HERE / "publish"
W, H, SS = 1280, 720, 3
TITLE = "Online All Day but Never Answers One Simple Text"
MAIN = "C"
TOP_BAND = (60, 22, 1160, 190)
UPPER_LEFT = (40, 34, 440, 210)
PANIC = Sc.X(brow=-0.9, raise_=0.9, lid=0.0, mouth=-0.4, open=0.18, bags=0.1)
DREAD = Sc.X(brow=-0.8, raise_=0.9, lid=0.0, mouth=-0.3, open=0.3, bags=0.0)
WORRY = Sc.X(brow=-0.6, raise_=0.5, lid=0.15, mouth=-0.45, open=0.0, bags=0.3)
SMUG = Sc.X(brow=0.25, lid=0.5, mouth=0.55)
BUSY = Sc.X(brow=0.0, lid=0.35, mouth=0.0)


def straight_arms(cls):
    class Poster(cls):
        """With a poster-size head a bent elbow loops across the face: each arm is one straight line."""
        def _arm(self, pen, limb, s, key, sleeve, skin, outline=None, hand=True):
            a, e = limb[0], limb[2]
            mid = ((a[0] + e[0]) / 2, (a[1] + e[1]) / 2)
            return super()._arm(pen, [a, mid, e], s, key, sleeve, skin, outline, hand)
    return Poster


HERO = straight_arms(Sc.TeeHero)()
SAM = straight_arms(Sc.TeeHero)("sam", tee=C.LINE_COAT)
DOUBLE = straight_arms(Sc.Double)()


def hand_r(s):
    return rig.HAND * s * 1.25


def screen(c, rect, angle, scale=1.0, draft=None, glow_void=False, fill=0.14):
    """The phone, screen to us: Sam's thread, 'coffee later?', Seen 8:02. Returns the send button's centre."""
    x, y, w, h = rect
    k = scale
    c.save()
    c.rotate(angle, x + w / 2, y + h / 2)
    c.drawRoundRect(R(x, y, w, h), 40 * k, 40 * k, P(C.LINE_PROP_DARK))
    c.drawRoundRect(R(x, y, w, h), 40 * k, 40 * k, P(C.STICK_CONTOUR, stroke=6 * k))
    sx, sy, sw, shh = x + 16 * k, y + 16 * k, w - 32 * k, h - 32 * k
    c.drawRoundRect(R(sx, sy, sw, shh), 28 * k, 28 * k, P(C.mix(C.LINE_FILL_COOL, C.SCREEN_GLOW, fill)))
    if glow_void:                                   # the empty space under the stamp: the brightest thing in frame
        cy = sy + 300 * k + (shh - 300 * k) * 0.42
        c.save()
        c.clipRRect(skia.RRect.MakeRectXY(R(sx, sy, sw, shh), 28 * k, 28 * k), doAntiAlias=True)
        c.drawCircle(sx + sw / 2, cy, sw * 0.5, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
            skia.Point(sx + sw / 2, cy), sw * 0.5, [poster.col("#FFFFFF", 1.0), poster.col("#FFFFFF", 0.9),
                                                   poster.col(C.SCREEN_GLOW, 0.0)], [0.0, 0.3, 1.0])))
        c.restore()
    c.drawCircle(sx + 46 * k, sy + 46 * k, 22 * k, P(C.LINE_INK, 0.6))
    world.text(c, "Sam", sx + 82 * k, sy + 58 * k, 34 * k, h=C.LINE_LIGHT_GREY)
    c.drawLine(sx + 16 * k, sy + 92 * k, sx + sw - 16 * k, sy + 92 * k, P(C.LINE_INK, 0.5, stroke=2 * k))
    by = sy + 120 * k
    txt, size = "coffee later?", 32 * k
    tw = skia.Font(world.FONT, size).measureText(txt)
    bw, bh = tw + 40 * k, size + 30 * k
    bx = sx + sw - 16 * k - bw
    c.drawRoundRect(R(bx, by, bw, bh), 24 * k, 24 * k, P(C.mix(C.LINE_PROP, C.LINE_LIGHT_GREY, 0.18)))
    c.drawRoundRect(R(bx, by, bw, bh), 24 * k, 24 * k, P(C.LINE_INK, 0.6, stroke=2 * k))
    world.text(c, txt, bx + 20 * k, by + bh / 2 + size * 0.36, size, h=C.LINE_LIGHT_GREY)
    by += bh + 12 * k
    world.text(c, "Seen 8:02", sx + sw - 20 * k, by + 34 * k, 32 * k, h=C.LINE_LIGHT_GREY, align="right")
    send = None
    if draft:                                       # the input bar with the casual draft and the send button
        iy = y + h * 0.60
        c.drawRoundRect(R(sx + 14, iy, sw - 100, 64), 32, 32, P(C.LINE_FILL))
        c.drawRoundRect(R(sx + 14, iy, sw - 100, 64), 32, 32, P(C.LINE_INK, 0.6, stroke=2))
        room = sw - 100 - 40
        size = min(24.0, 24.0 * room / skia.Font(world.FONT, 24).measureText(draft))
        world.text(c, draft, sx + 34, iy + 32 + size * 0.36, size, h=C.LINE_LIGHT_GREY)
        send = (sx + sw - 44, iy + 32)
    c.restore()
    if send:                                        # where it lands once the phone's tilt is applied
        cx, cy = x + w / 2, y + h / 2
        a = math.radians(angle)
        dx, dy = send[0] - cx, send[1] - cy
        send = (cx + dx * math.cos(a) - dy * math.sin(a), cy + dx * math.sin(a) + dy * math.cos(a))
    return send


def send_button(c, at, r=30):
    """The send button: white-hot, ringed in the habit's crimson (the one peak of package A)."""
    poster.glow(c, at[0], at[1], r * 3.2, C.DEMON_GLOW, 0.55)
    c.drawCircle(at[0], at[1], r + 7, P(C.DEMON_GLOW))
    c.drawCircle(at[0], at[1], r, P("#FFFFFF"))
    tri = skia.Path()
    tri.moveTo(at[0] - 10, at[1] - 13)
    tri.lineTo(at[0] + 14, at[1])
    tri.lineTo(at[0] - 10, at[1] + 13)
    tri.close()
    c.drawPath(tri, P(C.LINE_PROP_DARK))


def black_arm(c, a, b, s, hand=True):
    """Tomorrow-Me's arm reaching round him: black, a crimson glow, a black ball hand."""
    for blur, alpha, wd in ((14, 0.8, 2.6), (4, 1.0, 1.5)):
        c.saveLayer(None, skia.Paint(ImageFilter=skia.ImageFilters.Blur(blur, blur), Alphaf=alpha))
        c.drawLine(*a, *b, P(C.DEMON_GLOW, stroke=rig.LINE_W * s * wd))
        if hand:
            c.drawCircle(*b, hand_r(s) * 1.25, P(C.DEMON_GLOW))
        c.restore()
    c.drawLine(*a, *b, P(C.FMM_GHOST, stroke=rig.LINE_W * s * 1.3))
    if hand:
        c.drawCircle(*b, hand_r(s), P(C.FMM_GHOST))


def package_a(c):
    """Freeze-frame before the collision: draft four under his thumb, the double pressing his hand to SEND."""
    poster.plate(c, glow_at=(820, 520))
    for x in (90, 1190):                                       # a faint office: the window frame behind them
        c.drawLine(x, 0, x, 720, P(C.LINE_INK, 0.25, stroke=3))
    c.drawLine(0, 250, 1280, 250, P(C.LINE_INK, 0.18, stroke=2))
    S, SD = 2.42, 1.94
    phone = (730, 215, 300, 540)
    poster.glow(c, 240, 330, 260, C.DEMON_GLOW, 0.5)
    poster.figure(c, DOUBLE, (235, 330), SD, SMUG, (1.0, 0.7), ((630, 612), (190, 720)), facing=1)  # round him...
    thumb = (962, 628)
    wrist = (896, 622)
    hands = (thumb, (742, 690))
    hr, r = poster.figure(c, HERO, (560, 400), S, PANIC, (2.0, 1.8), hands)
    send = screen(c, phone, 3, draft="btw no rush on coffee :)")
    send_button(c, send, r=38)
    poster.top_shade(c, hr, r, 0.35)
    poster.underlight(c, hr, r, C.SCREEN_GLOW, 0.12)
    poster.sweat(c, hr, r, [(-0.66, -0.35, 1.0), (0.62, -0.5, 0.8)])
    poster.hands_on_top(c, hands, S)
    black_arm(c, (630, 612), wrist, SD)                         # ...and out, clamped on his wrist
    return (thumb, send)


def package_b(c):
    """Extreme scale: a tiny him under a phone the size of a building. Seen 8:02, and the empty glow under it."""
    poster.plate(c, glow_at=(790, 430))
    c.drawLine(0, 700, 1280, 700, P(C.LINE_INK, 0.4, stroke=3))
    screen(c, (520, 46, 540, 780), -4, scale=1.45, glow_void=True, fill=0.2)
    s = 0.62
    head = (330, 446)
    hr, r = poster.figure(c, HERO, head, s, DREAD, (1.6, -2.6), ((306, 610), (356, 610)))
    poster.sweat(c, hr, r, [(0.6, -0.5, 1.3)])
    return None


def package_c(c):
    """Cutaway: the cafe's front wall sliced open. Outside, him on his phone; inside, ten metres away, Sam."""
    poster.plate(c, glow_at=(380, 480))
    inside = C.mix(C.LINE_FILL_COOL, C.LINE_WARM, 0.22)
    c.drawRect(R(660, 0, 620, 720), P(inside))
    poster.glow(c, 960, 250, 420, C.LINE_WARM, 0.2)
    c.drawLine(960, 0, 960, 225, P(C.LINE_INK, 0.6, stroke=2))
    c.drawCircle(960, 236, 12, P(C.LINE_WARM, 0.7))
    c.drawRect(R(620, 0, 40, 720), P(C.LINE_SMUDGE))               # the wall, cut: a section with hatching
    for k in range(-2, 40):
        c.drawLine(620, k * 22, 660, k * 22 + 40, P(C.STICK_CONTOUR, 0.55, stroke=2))
    c.drawRect(R(620, 0, 40, 720), P(C.STICK_CONTOUR, stroke=4))
    c.drawLine(0, 694, 620, 694, P(C.LINE_INK, 0.45, stroke=3))     # the pavement
    SM = 1.61
    sam_hands = ((990, 548), (905, 552))
    poster.figure(c, SAM, (880, 345), SM, BUSY, (1.0, 1.2), sam_hands, facing=1)
    c.drawRect(R(700, 560, 360, 170), P(C.LINE_PROP_DARK))           # the counter, in front of Sam's legs
    c.drawRect(R(700, 560, 360, 170), P(C.LINE_INK, stroke=4))
    c.drawLine(700, 572, 1060, 572, P(C.LINE_INK, 0.5, stroke=2))
    poster.hands_on_top(c, sam_hands, SM)
    S = 1.77
    HERO.jacket = 1.0
    ph = (440, 520)
    hands = ((ph[0] + 30, ph[1] + 46), (ph[0] - 32, ph[1] + 44))
    hr, r = poster.figure(c, HERO, (330, 345), S, WORRY, (1.4, 2.6), hands)
    HERO.jacket = 0.0
    poster.glow(c, ph[0], ph[1], 220, C.SCREEN_GLOW, 0.45)
    c.save()
    c.rotate(-12, *ph)
    c.drawRoundRect(R(ph[0] - 44, ph[1] - 76, 88, 152), 16, 16, P(C.LINE_PROP_DARK))
    c.drawRoundRect(R(ph[0] - 44, ph[1] - 76, 88, 152), 16, 16, P(C.STICK_CONTOUR, stroke=5))
    c.drawRoundRect(R(ph[0] - 36, ph[1] - 68, 72, 136), 10, 10, P("#FFFFFF"))
    c.restore()
    poster.top_shade(c, hr, r, 0.35)
    poster.underlight(c, hr, r, C.SCREEN_GLOW, 0.12)
    poster.sweat(c, hr, r, [(-0.62, -0.42, 1.0)])
    poster.hands_on_top(c, hands, S)
    return None


PACKAGES = [
    dict(key="A", words="DON'T SEND", zone=TOP_BAND, target=0.20, draw=package_a, centre=(800, 480),
         label="A  freeze-frame before the collision  |  DON'T SEND (command)"),
    dict(key="B", words="14 HOURS", zone=UPPER_LEFT, target=0.24, draw=package_b, centre=(760, 430),
         label="B  extreme scale  |  14 HOURS (quantifier)"),
    dict(key="C", words="10 METRES AWAY", zone=TOP_BAND, target=0.24, draw=package_c, centre=(560, 430),
         label="C  cutaway  |  10 METRES AWAY (quantifier)"),
]


def compose(pkg):
    surf = skia.Surface(W * SS, H * SS)
    c = surf.getCanvas()
    c.scale(SS, SS)
    pkg["draw"](c)
    a = surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[:, :, :3]
    return poster.grade(Image.fromarray(a).resize((W, H), Image.LANCZOS), centre=pkg["centre"], bloom=0.12,
                        vignette=0.15, contrast=1.0)


def main():
    OUT.mkdir(exist_ok=True)
    items, fails = [], 0
    for pkg in PACKAGES:
        im, box = poster.macro_text(compose(pkg), pkg["words"], pkg["zone"], pkg["target"])
        rows = poster.check_package(im, pkg["words"], TITLE, box)
        im.save(OUT / f"thumb_{pkg['key']}.png")
        if pkg["key"] == MAIN:
            im.save(OUT / "THUMBNAIL_MAIN.png")
        items.append((pkg["label"], im, rows, box))
        print(f"\n{pkg['label']}")
        for rule, ok, det in rows:
            print(f"  {'PASS' if ok else 'FAIL'}  {rule}: {det}")
            fails += not ok
    poster.board_abc(items).save(OUT / "thumbnails_board.png")
    print(f"\nsaved publish/thumb_A-C.png, THUMBNAIL_MAIN.png ({MAIN}), thumbnails_board.png; {fails} FAIL")


if __name__ == "__main__":
    main()
