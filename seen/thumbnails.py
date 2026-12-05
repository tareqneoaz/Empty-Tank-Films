"""THE SILENCE AFTER SEEN thumbnails (1280x720) in the channel look (toolkit/filmkit/poster.py): he holds his phone up
at his chest, its screen toward us ("coffee later?", Seen 8:02, nothing under it); the screen lights his face from
below, the habit's crimson glows behind his head, a dim line-art hint of his bedroom at 8:01, the fat headline.

    python thumbnails.py      (from this folder; on Windows for the real headline font)

Never the twist: no sister, no thread seen from the other side, no cafe. The main thumbnail's words open the title.
Writes publish/thumb_*.png, THUMBNAIL_MAIN.png and thumbnails_board.png.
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
S = 3.0
TITLE = "SEEN. | Why Being Left on Read Feels So Personal"
HURT = Sc.X(brow=-0.9, raise_=0.35, lid=0.05, mouth=-0.6, open=0.0, bags=0.15)      # stung, then cross
GLARE = Sc.X(brow=-1.0, raise_=0.0, lid=0.25, mouth=-0.45, open=0.0, bags=0.1)
SMUG = Sc.X(brow=0.25, lid=0.5, mouth=0.55)
SWEAT = [(-0.62, -0.45, 1.0), (0.66, -0.3, 0.8)]


def straight_arms(cls):
    class Poster(cls):
        """With a poster-size head a bent elbow loops across his face: each arm is one straight line."""
        def _arm(self, pen, limb, s, key, sleeve, skin, outline=None, hand=True):
            a, e = limb[0], limb[2]
            mid = ((a[0] + e[0]) / 2, (a[1] + e[1]) / 2)
            return super()._arm(pen, [a, mid, e], s, key, sleeve, skin, outline, hand)
    return Poster


HERO = straight_arms(Sc.TeeHero)()
DOUBLE = straight_arms(Sc.Double)()
PHONE = (700, 290, 330, 600)           # x, y, w, h: held up, screen to us, the bottom runs off the frame


def bedroom(c):
    """A dim hint of his bedroom at 8:01: the window with morning in it, the bed's edge, the lamp."""
    c.drawRoundRect(R(60, 250, 250, 210), 10, 10, P(C.LINE_INK, 0.3, stroke=3))
    c.drawLine(185, 250, 185, 460, P(C.LINE_INK, 0.22, stroke=2))
    c.drawLine(60, 355, 310, 355, P(C.LINE_INK, 0.22, stroke=2))
    c.drawLine(0, 640, 1280, 628, P(C.LINE_INK, 0.3, stroke=3))
    poster.lamp(c, x=1160, y=230)


def phone(c, status=None, typing=False):
    """The phone, screen toward us: Sam's thread, his one message, Seen 8:02, and the empty space under it."""
    x, y, w, h = PHONE
    poster.glow(c, x + w / 2, y + 180, 420, C.SCREEN_GLOW, 0.35)
    c.save()
    c.rotate(4, x + w / 2, y + h / 2)
    c.drawRoundRect(R(x, y, w, h), 40, 40, P(C.LINE_PROP_DARK))
    c.drawRoundRect(R(x, y, w, h), 40, 40, P(C.STICK_CONTOUR, stroke=6))
    sx, sy, sw = x + 16, y + 16, w - 32
    c.drawRoundRect(R(sx, sy, sw, h - 32), 28, 28, P(C.mix(C.LINE_FILL_COOL, C.SCREEN_GLOW, 0.22)))
    c.drawCircle(sx + 46, sy + 46, 22, P(C.LINE_INK, 0.6))
    world.text(c, "Sam", sx + 82, sy + 50 if not status else sy + 42, 34)
    if status:
        c.drawCircle(sx + 88, sy + 64, 5, P(C.LINE_LIGHT_GREY))
        world.text(c, status, sx + 100, sy + 72, 24, h=C.LINE_LIGHT_GREY)
    c.drawLine(sx + 16, sy + 92, sx + sw - 16, sy + 92, P(C.LINE_INK, 0.5, stroke=2))
    txt, size = "coffee later?", 34
    tw = skia.Font(world.FONT, size).measureText(txt)
    bw, bh = tw + 44, size + 34
    bx, by = sx + sw - 18 - bw, sy + 126
    c.drawRoundRect(R(bx, by, bw, bh), 26, 26, P(C.mix(C.LINE_PROP, C.LINE_LIGHT_GREY, 0.18)))
    c.drawRoundRect(R(bx, by, bw, bh), 26, 26, P(C.LINE_INK, 0.6, stroke=2))
    world.text(c, txt, bx + 22, by + bh / 2 + size * 0.36, size)
    world.text(c, "Seen 8:02", sx + sw - 22, by + bh + 52, 40, h=C.LINE_TEXT, align="right")
    if typing:
        for k in range(3):
            c.drawCircle(sx + 50 + 26 * k, by + bh + 130, 9, P(C.LINE_LIGHT_GREY, 0.5))
    c.restore()


CONCEPTS = [
    dict(file="thumb_1_seen.png", lines="SEEN.", main=True, stage="phone",
         label="T1  SEEN.  (main: the phone held up to us, Seen 8:02, nothing under it; he is hurt and cross)"),
    dict(file="thumb_2_online.png", lines="ONLINE.", stage="online",
         label="T2  ONLINE.  (the same, Sam 'online' under the name; he glares)"),
    dict(file="thumb_3_busy.png", lines="BUSY?", stage="double",
         label="T3  BUSY?  (his crimson double at his ear, smug, the phone held up)"),
]


def compose(stage):
    surf = skia.Surface(W * SS, H * SS)
    c = surf.getCanvas()
    c.clear(poster.col(C.LINE_BG))
    c.scale(SS, SS)
    bedroom(c)
    head = (430, 420)
    poster.glow(c, head[0], head[1], 430, C.DEMON_GLOW, 0.42)
    x, y, w, h = PHONE
    hands = ((x + w - 14, y + 350), (x + 18, y + 340))
    if stage == "double":
        side = (175, 300)                                      # the double leans in at his ear: smug, glowing
        poster.glow(c, side[0], side[1], 240, C.DEMON_GLOW, 0.55)
        poster.figure(c, DOUBLE, side, 2.4, SMUG, (1.0, 0.3), ((300, 470), (-60, 760)), facing=1)
    hr, r = poster.figure(c, HERO, head, S, GLARE if stage == "online" else HURT, (0.9, 0.35), hands)
    phone(c, status="online" if stage == "online" else None)
    poster.top_shade(c, hr, r)
    poster.underlight(c, hr, r, C.SCREEN_GLOW, 0.45)
    poster.sweat(c, hr, r, SWEAT)
    poster.hands_on_top(c, hands, S)
    a = surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[:, :, :3]
    return poster.grade(Image.fromarray(a).resize((W, H), Image.LANCZOS), centre=(600, 440))


def main():
    OUT.mkdir(exist_ok=True)
    main_cfg = next(c for c in CONCEPTS if c.get("main"))
    if not TITLE.upper().startswith(main_cfg["lines"].upper()):
        raise SystemExit(f"PACKAGING FAIL: main thumbnail '{main_cfg['lines']}' does not open the title '{TITLE}'")
    print(f"PACKAGING PASS: '{main_cfg['lines']}' opens the title '{TITLE}'")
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
