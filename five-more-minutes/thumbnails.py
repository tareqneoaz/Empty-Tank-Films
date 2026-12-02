"""FIVE MORE MINUTES thumbnails (1280x720) in the channel look (toolkit/filmkit/poster.py): he holds the film's prop at
his chest, it lights his face from below, the habit's crimson glows behind him, a dim line-art hint of the bedroom
(the lamp, the bed), the fat rounded headline. He wears his blue tee.

    python thumbnails.py      (from this folder, toolkit packages on PYTHONPATH)

Never the twist: no row of notes reaching the shoes, no shoe in his lap. The main thumbnail's word must appear in the
main title. Writes publish/thumb_*.png, THUMBNAIL_MAIN.png and thumbnails_board.png.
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
from filmkit.character import EXPRESSIONS  # noqa: E402
from filmkit.line.world import P, R  # noqa: E402

OUT = HERE / "publish"
W, H, SS = 1280, 720, 3
S = 3.4
TITLE = "SNOOZE. | An Animated Short Film"
EXHAUSTED = dict(EXPRESSIONS["tired"], brow=-0.8, raise_=0.5, lid=0.55, mouth=-0.35, open=0.0, bags=1.0)
WIDE = dict(EXPRESSIONS["shocked"], brow=-0.6, raise_=0.85, lid=0.0, mouth=-0.2, open=0.4, bags=0.7)
SMUG = dict(EXPRESSIONS["happy"], brow=0.25, raise_=0.0, lid=0.5, mouth=0.55, open=0.0, bags=0.4)
SWEAT = [(-0.62, -0.45, 1.0), (0.66, -0.3, 0.8), (0.5, -0.72, 0.6)]


class PosterHero(Sc.TeeHero):
    """Thumbnails only: with a poster-size head a bent elbow loops across his face, so each arm is one straight line."""

    def _arm(self, pen, limb, s, key, sleeve, skin, outline=None, hand=True):
        a, e = limb[0], limb[2]
        return super()._arm(pen, [a, ((a[0] + e[0]) / 2, (a[1] + e[1]) / 2), e], s, key, sleeve, skin, outline, hand)


HERO = PosterHero()


class PosterDouble(Sc.Double):
    def _arm(self, pen, limb, s, key, sleeve, skin, outline=None, hand=True):
        a, e = limb[0], limb[2]
        return super()._arm(pen, [a, ((a[0] + e[0]) / 2, (a[1] + e[1]) / 2), e], s, key, sleeve, skin, outline, hand)


DOUBLE = PosterDouble()


def bedroom(c):
    """A dim hint of the bedroom behind him: the shutter, the bed's edge, the lamp."""
    c.drawRoundRect(R(880, 70, 300, 230), 10, 10, P(C.LINE_INK, 0.28, stroke=3))
    for k in range(1, 8):
        c.drawLine(886, 70 + k * 26, 1174, 70 + k * 26, P(C.LINE_INK, 0.16, stroke=2))
    c.drawLine(0, 610, 1280, 610, P(C.LINE_INK, 0.35, stroke=3))
    poster.lamp(c)


def big_clock(c, at, k=1.0, shake=0.0):
    """The twin-bell wind-up clock, big, at his chest: the light that lights his face."""
    x, y = at
    poster.glow(c, x, y - 40, 320 * k, C.LAMP_LIGHT, 0.55)
    s = 3.2 * k
    c.save()
    c.translate(x, y)
    c.rotate(-6)
    c.scale(s, s)
    for kk in (-1, 1):                                          # bells, shaking
        bx = kk * 26 + shake * kk
        c.drawArc(R(bx - 22, -62, 44, 40), 180, 180, True, P(C.FMM_BRASS))
        c.drawArc(R(bx - 22, -62, 44, 40), 180, 180, False, P(C.STICK_CONTOUR, stroke=3))
    c.drawLine(0, -48, 0, -34, P(C.STICK_CONTOUR, stroke=4))
    c.drawCircle(0, 0, 40, P(C.FMM_BRASS))
    c.drawCircle(0, 0, 40, P(C.STICK_CONTOUR, stroke=3.5))
    c.drawCircle(0, 0, 31, P(C.FMM_NOTE))
    for ang, ln, wd in ((6 + 40 / 60) / 12, 16, 4.5), (40 / 60, 25, 3):
        a = ang * 2 * math.pi - math.pi / 2
        c.drawLine(0, 0, ln * math.cos(a), ln * math.sin(a), P(C.STICK_CONTOUR, stroke=wd))
    c.restore()
    for kk in range(3):                                         # the rattle in the air
        r = 150 * k + 34 * kk
        c.drawArc(R(x - r, y - 60 - r, 2 * r, 2 * r), 215, 110, False, P(C.LINE_TEXT, 0.45 - 0.12 * kk, stroke=5))


CONCEPTS = [
    dict(file="thumb_1_snooze.png", lines="SNOOZE.", main=True, stage="clock",
         label="T1  SNOOZE.  (main: the ringing clock at his chest, exhausted eyes, sweat)"),
    dict(file="thumb_2_slow.png", lines="TOO SLOW.", stage="shoe",
         label="T2  TOO SLOW.  (a running shoe clutched at his chest, eyes wide)"),
    dict(file="thumb_3_tomorrow.png", lines="TOMORROW.", stage="double",
         label="T3  TOMORROW.  (his dark double at his ear, smug, the clock at his chest)"),
]


def compose(stage):
    surf = skia.Surface(W * SS, H * SS)
    c = surf.getCanvas()
    c.clear(poster.col(C.LINE_BG))
    c.scale(SS, SS)
    bedroom(c)
    head = (640, 395)
    poster.glow(c, head[0], head[1], 470, C.DEMON_GLOW, 0.42)
    hands = ((470, 640), (810, 640))
    light = C.LAMP_LIGHT
    if stage == "clock":
        h, r = poster.figure(c, HERO, head, S, EXHAUSTED, (0.0, 2.0), hands)
        big_clock(c, (640, 650), 0.6, shake=1.5)
    elif stage == "shoe":
        h, r = poster.figure(c, HERO, head, S, WIDE, (0.0, 1.6), hands)
        poster.glow(c, 640, 620, 280, C.LAMP_LIGHT, 0.5)
        Sc.shoe(c, 470, 700, 3.0, rot=-6)
    else:
        side = (1080, 330)                                      # the double leans in at his ear: smug, glowing
        poster.glow(c, side[0], side[1], 260, C.DEMON_GLOW, 0.55)
        poster.figure(c, DOUBLE, side, 2.8, SMUG, (-1.0, 0.3), ((900, 420), (1240, 760)), facing=-1)
        h, r = poster.figure(c, HERO, (580, 405), S, EXHAUSTED, (0.8, 0.6), hands)
        big_clock(c, (590, 655), 0.58, shake=1.0)
    poster.top_shade(c, h, r)
    poster.underlight(c, h, r, light, 0.4)
    poster.sweat(c, h, r, SWEAT)
    poster.hands_on_top(c, hands, S)
    a = surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[:, :, :3]
    return poster.grade(Image.fromarray(a).resize((W, H), Image.LANCZOS))


def main():
    OUT.mkdir(exist_ok=True)
    main_cfg = next(c for c in CONCEPTS if c.get("main"))
    word = main_cfg["lines"].strip(".").lower()
    if word not in TITLE.lower():
        raise SystemExit(f"PACKAGING FAIL: main thumbnail '{main_cfg['lines']}' is not in the title '{TITLE}'")
    print(f"PACKAGING PASS: '{main_cfg['lines']}' is in the title '{TITLE}'")
    items = []
    for cfg in CONCEPTS:
        im = poster.headline(compose(cfg["stage"]), cfg["lines"])
        im.save(OUT / cfg["file"])
        items.append((cfg["label"], im))
        if cfg.get("main"):
            im.save(OUT / "THUMBNAIL_MAIN.png")
        print("saved", OUT / cfg["file"])
    poster.board(items).save(OUT / "thumbnails_board.png")
    print("saved", OUT / "thumbnails_board.png")


if __name__ == "__main__":
    main()
