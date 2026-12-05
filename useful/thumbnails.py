"""USEFUL: the A/B/C thumbnail packages for YouTube's Test & Compare (docs/packaging.md, approved 2026-12-05).
Drawn with the film's own characters and props, never an image generator's guess at them.

    A  freeze-frame before the collision  IT'LL HOLD     a fat drop mid-air over him as he leaves with the kit
    B  evidence close-up                  3 THANK-YOUS   the kit's lid with three thank-you notes, a drop on them
    C  cutaway                            WRONG FLOOR    the building cut open: him fixing the lobby, his desk dripping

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
SURE = Sc.X(brow=0.3, raise_=0.2, lid=0.25, mouth=0.55)          # "it'll hold": pleased with himself
BEAM = Sc.X(brow=0.25, raise_=0.2, lid=0.15, mouth=0.6)           # helping someone else: lit up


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
    """Freeze-frame: the crack bulging over his desk, a fat drop mid-air; he leaves with the kit, sure it'll hold."""
    poster.plate(c, glow_at=(520, 380), glow_col=C.LINE_SKY_DAWN)
    c.drawLine(80, 236, 80, 720, P(C.LINE_INK, 0.3, stroke=3))           # the flat: a door frame on the right
    c.drawLine(80, 236, 0, 236, P(C.LINE_INK, 0.3, stroke=3))
    pipe(c, 262, 0, 1280, 420, bulge=1.25)
    for k in range(3):                                                    # a drip line already worn into the desk
        c.drawCircle(420, 300 + k * 26, 3, P(C.LINE_SKY_DAWN, 0.5))
    c.drawRect(R(150, 600, 560, 22), P(C.LINE_PROP))                      # his desk, papers spread under the leak
    c.drawRect(R(150, 600, 560, 22), P(C.LINE_INK, stroke=3))
    for x, a in ((250, -6), (380, 4), (500, -3)):
        c.save()
        c.rotate(a, x, 590)
        c.drawRect(R(x - 50, 584, 100, 14), P(C.LINE_PAPER))
        c.restore()
    poster.glow(c, 420, 596, 120, C.LINE_SKY_DAWN, 0.35)                 # a wet ring on the papers
    c.drawOval(R(370, 588, 100, 18), P(C.LINE_SKY_DAWN, 0.55))
    S = 1.55
    kit = Sc.Kit(900, 712, scale=1.35)                                    # under his arm, shut, on its way out
    hands = (kit.grip("handle"), (706, 388))                            # a wave back at the leak: it's fine
    hr, r = poster.figure(c, HERO, (830, 400), S, SURE, (-1.6, -1.2), hands, facing=1)
    kit.draw(c)
    poster.hands_on_top(c, hands[:1], S)
    poster.top_shade(c, hr, r, 0.25)
    hot_drop(c, 420, 400, 30)
    return None


def package_b(c):
    """Evidence close-up: the inside of the kit's lid, three thank-you notes on it, a fat drop landing on them."""
    poster.plate(c, glow_at=(620, 470), glow_col=C.LINE_WARM)
    lid = (150, 250, 900, 520)
    c.drawRoundRect(R(*lid), 22, 22, P(C.LINE_PROP))
    c.drawRoundRect(R(*lid), 22, 22, P(C.LINE_INK, stroke=6))
    c.drawRoundRect(R(lid[0] + 26, lid[1] + 26, lid[2] - 52, lid[3]), 14, 14, P(C.LINE_INK, 0.35, stroke=3))
    notes = ((330, 450, -7, "thank you!"), (610, 430, 4, "THANKS!!"), (880, 470, -3, "LIFESAVER"))
    for x, y, a, txt in notes:
        c.save()
        c.rotate(a, x, y)
        c.drawRect(R(x - 120, y - 96, 240, 196), P(C.STICK_CONTOUR, 0.5))
        c.drawRect(R(x - 124, y - 104, 240, 196), P(C.FMM_NOTE))
        c.drawRect(R(x - 70, y - 118, 140, 30), P(C.LINE_LIGHT_GREY, 0.55))       # its strip of tape
        world.text(c, txt, x - 4, y + 14, 38, h=C.LINE_HAND_INK, align="center")
        c.restore()
    c.save()                                                              # the middle note: wet, its ink running
    c.rotate(4, 610, 430)
    c.drawOval(R(540, 420, 150, 80), P(C.LINE_SKY_DAWN, 0.45))
    for dx in (-30, 6, 34):
        c.drawLine(610 + dx, 444, 610 + dx, 506 + abs(dx) * 0.6, P(C.LINE_HAND_INK, 0.55, stroke=4))
    c.restore()
    hy = 672                                                              # the hinge, the box below it
    c.drawRect(R(lid[0] - 10, hy, lid[2] + 20, 80), P(C.LINE_PROP_DARK))
    c.drawLine(lid[0] - 10, hy, lid[0] + lid[2] + 10, hy, P(C.LINE_INK, stroke=6))
    c.drawLine(lid[0] - 10, hy, lid[0] - 10, 720, P(C.LINE_INK, stroke=6))
    c.drawLine(lid[0] + lid[2] + 10, hy, lid[0] + lid[2] + 10, 720, P(C.LINE_INK, stroke=6))
    for hx in (lid[0] + 120, lid[0] + lid[2] - 160):
        c.drawRoundRect(R(hx, hy - 12, 44, 24), 6, 6, P(C.LINE_LIGHT_GREY))
        c.drawRoundRect(R(hx, hy - 12, 44, 24), 6, 6, P(C.LINE_INK, stroke=3))
    S = 2.2                                                               # his hand holding the lid open
    poster.hands_on_top(c, [(lid[0] + 6, lid[1] + 150)], S)
    c.drawLine(0, lid[1] + 190, lid[0] - 14, lid[1] + 160, P(C.STICK_CREAM, stroke=13))
    for k, (x, y) in enumerate(((600, 404), (656, 396), (570, 384))):    # the splash off the last drop
        c.drawCircle(x, y, 6 - k, P("#FFFFFF", 0.85))
    hot_drop(c, 614, 318, 30)
    return None


def package_c(c):
    """Cutaway: the building sliced open. Downstairs he tapes a stranger's mailbox; upstairs his desk drips."""
    poster.plate(c, glow_at=(560, 560), glow_col=C.LINE_WARM)
    up = C.mix(C.LINE_FILL_COOL, C.LINE_SKY_DAWN, 0.10)
    c.drawRect(R(0, 0, 1280, 330), P(up))                                # upstairs: his flat, cold
    c.drawRect(R(0, 330, 1280, 42), P(C.LINE_SMUDGE))                      # the floor slab, cut: hatched
    for k in range(-2, 64):
        c.drawLine(k * 22, 330, k * 22 + 40, 372, P(C.STICK_CONTOUR, 0.55, stroke=2))
    c.drawRect(R(0, 330, 1280, 42), P(C.STICK_CONTOUR, stroke=4))
    pipe(c, 72, 520, 1280, 860, bulge=1.0)                                # his flat: pipe, desk, the leak
    c.drawRect(R(640, 250, 460, 18), P(C.LINE_PROP))
    c.drawRect(R(640, 250, 460, 18), P(C.LINE_INK, stroke=3))
    c.drawLine(670, 268, 670, 330, P(C.LINE_INK, stroke=3))
    c.drawLine(1070, 268, 1070, 330, P(C.LINE_INK, stroke=3))
    for x, a in ((740, -5), (980, 6)):
        c.save()
        c.rotate(a, x, 244)
        c.drawRect(R(x - 46, 238, 92, 12), P(C.LINE_PAPER))
        c.restore()
    c.drawOval(R(790, 238, 140, 16), P(C.LINE_SKY_DAWN, 0.7))            # the puddle on his papers
    c.drawLine(860, 250, 860, 330, P(C.LINE_SKY_DAWN, 0.5, stroke=3))     # running off the desk edge
    c.drawOval(R(800, 316, 120, 14), P(C.LINE_SKY_DAWN, 0.5))
    hot_drop(c, 860, 176, 24)
    lobby = C.mix(C.LINE_FILL_COOL, C.LINE_WARM, 0.18)                     # downstairs: the lobby, warm
    c.drawRect(R(0, 372, 1280, 348), P(lobby))
    poster.glow(c, 520, 420, 360, C.LINE_WARM, 0.25)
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
    roll = (420, 660)
    c.drawCircle(*roll, 24, P(C.LINE_LIGHT_GREY))                       # the tape roll in his other hand
    c.drawCircle(*roll, 10, P(lobby))
    c.drawCircle(*roll, 24, P(C.LINE_INK, stroke=3))
    hands = ((350, 626), (roll[0] + 6, roll[1] + 20))
    hr, r = poster.figure(c, HERO, (560, 500), S, BEAM, (-1.6, 0.6), hands, facing=-1)
    poster.hands_on_top(c, hands, S)
    return None


PACKAGES = [
    dict(key="A", words="IT'LL HOLD", zone=TOP_BAND, target=0.22, draw=package_a, centre=(520, 420),
         label="A  freeze-frame before the collision  |  IT'LL HOLD (his own words)"),
    dict(key="B", words="3 THANK-YOUS", zone=TOP_BAND, target=0.22, draw=package_b, centre=(614, 380),
         label="B  evidence close-up  |  3 THANK-YOUS (quantifier)"),
    dict(key="C", words="WRONG FLOOR", zone=UPPER_LEFT, target=0.22, draw=package_c, centre=(760, 260),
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
