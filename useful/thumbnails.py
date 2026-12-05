"""USEFUL: the A/B/C thumbnail packages for YouTube's Test & Compare (docs/packaging.md, approved 2026-12-05).
Drawn with the film's own characters and props, never an image generator's guess at them.

    A  freeze-frame before the collision  IT'LL HOLD     a fat drop a hand's width over his head; he leaves
    B  evidence close-up                  3 THANK-YOUS   he stares at three thank-you notes as a drop hits them
    C  cutaway                            WRONG FLOOR    the building cut open: he fixes the lobby under his leak

    python thumbnails.py      (from this folder; on Windows for the real headline font)

Never the twist: the kit is never shown empty, no burst, no bare-hand repair. The words never repeat the title.
Writes publish/thumb_A.png, thumb_B.png, thumb_C.png, THUMBNAIL_MAIN.png and thumbnails_board.png (each package
full size, at 160x90 on dark and light mode, as a silhouette, with its checks).
"""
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
from filmkit.line import world  # noqa: E402
from filmkit.line.world import P, R  # noqa: E402

OUT = HERE / "publish"
W, H, SS = 1280, 720, 3
TITLE = "Everyone's Handyman Can't Fix His Own Pipe"
MAIN = "C"
TOP_BAND = (60, 22, 1160, 190)
UPPER_LEFT = (40, 34, 440, 210)
SURE = Sc.X(brow=0.4, raise_=0.25, lid=0.3, mouth=0.7)          # "it'll hold": pleased with himself
BEAM = Sc.X(brow=0.3, raise_=0.3, lid=0.1, mouth=0.75)           # helping someone else: lit up
DREAD = Sc.X(brow=-0.8, raise_=0.9, lid=0.0, mouth=-0.45, open=0.3)   # what the notes are costing


def straight_arms(cls):
    class Poster(cls):
        """With a poster-size head a bent elbow loops across the face: each arm is one straight line."""
        def _arm(self, pen, limb, s, key, sleeve, skin, outline=None, hand=True):
            a, e = limb[0], limb[2]
            mid = ((a[0] + e[0]) / 2, (a[1] + e[1]) / 2)
            return super()._arm(pen, [a, mid, e], s, key, sleeve, skin, outline, hand)
    return Poster


HERO = straight_arms(Sc.TeeHero)("hero", tee=C.LINE_BOAT)


def hot_drop(c, x, y, r):
    """The one peak of a package: a fat drop, white-hot at its core, ringed in the pipe's cold blue."""
    poster.glow(c, x, y - r * 0.6, r * 4.2, C.LINE_SKY_DAWN, 0.55)
    Sc.drop(c, x, y, r * 1.12, P(C.LINE_SKY_DAWN))
    Sc.drop(c, x, y, r, P("#FFFFFF"))


def pipe(c, y, x0, x1, crack_x, bulge=1.0):
    """The ceiling pipe, with the crack bulging and wet under its bead of water."""
    c.drawRect(R(x0, y - 22, x1 - x0, 44), P(C.LINE_PROP_DARK))
    c.drawLine(x0, y - 22, x1, y - 22, P(C.LINE_INK, stroke=4))
    c.drawLine(x0, y + 22, x1, y + 22, P(C.LINE_INK, stroke=4))
    c.drawOval(R(crack_x - 46 * bulge, y - 30 * bulge, 92 * bulge, 60 * bulge), P(C.LINE_PROP_DARK))
    c.drawOval(R(crack_x - 46 * bulge, y - 30 * bulge, 92 * bulge, 60 * bulge), P(C.LINE_INK, stroke=4))
    zig = skia.Path()
    zig.moveTo(crack_x - 30, y - 6)
    for k, dx in enumerate((-16, -4, 8, 20, 32)):
        zig.lineTo(crack_x + dx, y + (8 if k % 2 == 0 else -8))
    c.drawPath(zig, P(C.LINE_SKY_DAWN, stroke=4))


def package_a(c):
    """Freeze-frame: a fat drop leaving the bulging crack, a hand's width over his head. He glances up at it,
    smug, the kit in his hand, on his way out: it'll hold."""
    poster.plate(c, glow_at=(640, 380), glow_col=C.LINE_SKY_DAWN)
    c.drawLine(1180, 236, 1180, 560, P(C.LINE_INK, 0.3, stroke=3))         # the flat: a door frame behind him
    c.drawLine(1180, 236, 1280, 236, P(C.LINE_INK, 0.3, stroke=3))
    pipe(c, 262, 0, 1280, 640, bulge=1.3)
    c.drawRect(R(60, 600, 520, 22), P(C.LINE_PROP))                       # his desk, papers spread, already wet
    c.drawRect(R(60, 600, 520, 22), P(C.LINE_INK, stroke=3))
    for x, a in ((150, -6), (280, 4), (410, -3)):
        c.save()
        c.rotate(a, x, 590)
        c.drawRect(R(x - 50, 584, 100, 14), P(C.LINE_PAPER))
        c.restore()
    c.drawOval(R(330, 588, 130, 18), P(C.LINE_SKY_DAWN, 0.6))
    S = 1.3
    kit = Sc.Kit(880, 770, scale=1.3)                                     # in his hand, shut, on its way out
    hands = (kit.grip("handle"), (480, 330))                             # the other hand waves it off: it's fine
    hr, r = poster.figure(c, HERO, (650, 452), S, SURE, (-0.2, -2.4), hands, facing=1)
    kit.draw(c)
    poster.hands_on_top(c, hands[:1], S)
    poster.top_shade(c, hr, r, 0.2)
    hot_drop(c, 640, 330, 22)
    return None


def package_b(c):
    """Evidence close-up: he holds the kit's lid open on three thank-you notes as a drop lands on them; dread."""
    poster.plate(c, glow_at=(760, 420), glow_col=C.LINE_WARM)
    lid = (500, 250, 560, 380)
    c.drawRoundRect(R(*lid), 18, 18, P(C.LINE_PROP))
    c.drawRoundRect(R(*lid), 18, 18, P(C.LINE_INK, stroke=6))
    c.drawRoundRect(R(lid[0] + 20, lid[1] + 20, lid[2] - 40, lid[3]), 12, 12, P(C.LINE_INK, 0.35, stroke=3))
    notes = ((600, 420, -7, "thank you!"), (780, 404, 4, "THANKS!!"), (960, 428, -3, "LIFESAVER"))
    for x, y, a, txt in notes:
        c.save()
        c.rotate(a, x, y)
        c.drawRect(R(x - 74, y - 64, 160, 136), P(C.STICK_CONTOUR, 0.5))
        c.drawRect(R(x - 80, y - 70, 160, 136), P(C.FMM_NOTE))
        c.drawRect(R(x - 46, y - 82, 92, 22), P(C.LINE_LIGHT_GREY, 0.55))       # its strip of tape
        world.text(c, txt, x, y + 8, 25, h=C.LINE_HAND_INK, align="center")
        c.restore()
    c.save()                                                              # the middle note: wet, its ink running
    c.rotate(4, 780, 404)
    c.drawOval(R(726, 396, 110, 56), P(C.LINE_SKY_DAWN, 0.45))
    for dx in (-22, 4, 26):
        c.drawLine(780 + dx, 414, 780 + dx, 460 + abs(dx) * 0.5, P(C.LINE_HAND_INK, 0.55, stroke=3))
    c.restore()
    hy = 630                                                              # the hinge, the box below it
    c.drawRect(R(lid[0] - 10, hy, lid[2] + 20, 100), P(C.LINE_PROP_DARK))
    c.drawLine(lid[0] - 10, hy, lid[0] + lid[2] + 10, hy, P(C.LINE_INK, stroke=6))
    c.drawLine(lid[0] - 10, hy, lid[0] - 10, 720, P(C.LINE_INK, stroke=6))
    c.drawLine(lid[0] + lid[2] + 10, hy, lid[0] + lid[2] + 10, 720, P(C.LINE_INK, stroke=6))
    for hx in (lid[0] + 90, lid[0] + lid[2] - 130):
        c.drawRoundRect(R(hx, hy - 12, 40, 24), 6, 6, P(C.LINE_LIGHT_GREY))
        c.drawRoundRect(R(hx, hy - 12, 40, 24), 6, 6, P(C.LINE_INK, stroke=3))
    S = 1.45                                                              # him, holding the lid, staring at it
    hands = ((506, 380), (512, 520))
    hr, r = poster.figure(c, HERO, (300, 410), S, DREAD, (2.2, 0.5), hands, facing=1)
    poster.hands_on_top(c, hands, S)
    poster.underlight(c, hr, r, C.LINE_WARM, 0.12)
    poster.sweat(c, hr, r, [(0.62, -0.45, 1.1)])
    for k, (x, y) in enumerate(((768, 382), (812, 374), (744, 366))):    # the splash off the last drop
        c.drawCircle(x, y, 5 - k, P("#FFFFFF", 0.85))
    hot_drop(c, 784, 300, 26)
    return None


def package_c(c):
    """Cutaway: the building sliced open. Downstairs he beams as he tapes a stranger's mailbox; right above his
    head, through the floor, his own pipe drips onto his desk and the water is coming through."""
    poster.plate(c, glow_at=(560, 560), glow_col=C.LINE_WARM)
    up = C.mix(C.LINE_FILL_COOL, C.LINE_SKY_DAWN, 0.10)
    c.drawRect(R(0, 0, 1280, 330), P(up))                                # upstairs: his flat, cold
    pipe(c, 72, 440, 1280, 580, bulge=1.0)                                # his flat: pipe, desk, the leak
    c.drawRect(R(430, 250, 440, 18), P(C.LINE_PROP))
    c.drawRect(R(430, 250, 440, 18), P(C.LINE_INK, stroke=3))
    c.drawLine(460, 268, 460, 330, P(C.LINE_INK, stroke=3))
    c.drawLine(840, 268, 840, 330, P(C.LINE_INK, stroke=3))
    for x, a in ((500, -5), (760, 6)):
        c.save()
        c.rotate(a, x, 244)
        c.drawRect(R(x - 46, 238, 92, 12), P(C.LINE_PAPER))
        c.restore()
    c.drawOval(R(500, 238, 160, 16), P(C.LINE_SKY_DAWN, 0.7))            # the puddle on his papers
    c.drawLine(580, 268, 580, 330, P(C.LINE_SKY_DAWN, 0.5, stroke=3))     # dripping off, onto the floor
    c.drawOval(R(520, 318, 120, 12), P(C.LINE_SKY_DAWN, 0.6))
    hot_drop(c, 580, 176, 24)
    c.drawRect(R(0, 330, 1280, 42), P(C.LINE_SMUDGE))                      # the floor slab, cut: hatched
    for k in range(-2, 64):
        c.drawLine(k * 22, 330, k * 22 + 40, 372, P(C.STICK_CONTOUR, 0.55, stroke=2))
    c.drawRect(R(0, 330, 1280, 42), P(C.STICK_CONTOUR, stroke=4))
    c.drawOval(R(510, 324, 140, 56), P(C.LINE_SKY_DAWN, 0.55))           # the wet coming through the slab
    lobby = C.mix(C.LINE_FILL_COOL, C.LINE_WARM, 0.18)                     # downstairs: the lobby, warm
    c.drawRect(R(0, 372, 1280, 348), P(lobby))
    poster.glow(c, 520, 420, 360, C.LINE_WARM, 0.25)
    c.drawRect(R(530, 372, 100, 10), P(C.LINE_SKY_DAWN, 0.5))             # the stain on the lobby ceiling...
    Sc.drop(c, 580, 400, 8, P(C.LINE_SKY_DAWN))                          # ...and a drop forming over his head
    for row in range(3):                                                  # the mailboxes
        for col in range(3):
            x, y = 110 + col * 104, 420 + row * 86
            if (row, col) == (2, 2):
                continue                                          # the broken one, drawn hanging below
            c.drawRect(R(x, y, 92, 72), P(C.LINE_PROP))
            c.drawRect(R(x, y, 92, 72), P(C.LINE_INK, stroke=3))
    c.save()                                                              # the broken one, taped
    c.rotate(14, 318, 592)
    c.drawRect(R(318, 592, 92, 72), P(C.LINE_PROP))
    c.drawRect(R(318, 592, 92, 72), P(C.LINE_INK, stroke=3))
    c.restore()
    for k in range(3):                                                    # strips of tape over the hinge
        c.drawRect(R(300, 596 + k * 18, 44, 12), P(C.LINE_LIGHT_GREY, 0.85))
    S = 1.05
    roll = (430, 660)
    c.drawCircle(*roll, 24, P(C.LINE_LIGHT_GREY))                       # the tape roll in his other hand
    c.drawCircle(*roll, 10, P(lobby))
    c.drawCircle(*roll, 24, P(C.LINE_INK, stroke=3))
    hands = ((350, 626), (roll[0] + 6, roll[1] + 20))
    hr, r = poster.figure(c, HERO, (580, 500), S, BEAM, (-1.6, 0.6), hands, facing=-1)
    poster.hands_on_top(c, hands, S)
    return None


PACKAGES = [
    dict(key="A", words="IT'LL HOLD", zone=TOP_BAND, target=0.22, draw=package_a, centre=(640, 400),
         label="A  freeze-frame before the collision  |  IT'LL HOLD (his own words)"),
    dict(key="B", words="3 THANK-YOUS", zone=TOP_BAND, target=0.22, draw=package_b, centre=(700, 380),
         label="B  evidence close-up  |  3 THANK-YOUS (quantifier)"),
    dict(key="C", words="WRONG FLOOR", zone=UPPER_LEFT, target=0.22, draw=package_c, centre=(580, 300),
         label="C  cutaway  |  WRONG FLOOR (judgement)"),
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
