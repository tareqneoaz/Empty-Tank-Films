"""Character reference sheets for the channel's two characters, drawn by the engine itself (never an image
generator's guess): the hero (the modern stick man in his tee) and the villain TOMORROW-ME (his exact double in the
ghost's black, a crimson glow, crimson slippers, sleepy lens eyes and a smirk; director 2026-11-23).

    python tools/character_refs.py        (from toolkit/)

Writes docs/characters/hero_reference.png, tomorrow_me_reference.png and lineup.png (1920x1080 each).
The classes come from one-more/scenes.py, the latest film that has both characters.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "toolkit"))
sys.path.insert(0, str(ROOT / "one-more"))

import skia  # noqa: E402
from PIL import Image  # noqa: E402

import scenes as Sc  # noqa: E402  (one-more)
from filmkit import config as C  # noqa: E402
from filmkit.character import Pose  # noqa: E402
from filmkit.draw import Pen  # noqa: E402
from filmkit.line import rig, world  # noqa: E402
from filmkit.line.world import P, R  # noqa: E402

OUT = ROOT / "docs" / "characters"
W, H, SS = 1920, 1080, 2
BG = C.mix(C.LINE_BG, C.LINE_FILL_COOL, 0.55)


def X(**k):
    e = dict(brow=0.0, raise_=0.0, lid=0.05, mouth=0.0, open=0.0, bags=0.0, slump=0.0)
    e.update(k)
    return e


HERO_FACES = [
    ("neutral", X(lid=0.15)),
    ("pleased", X(brow=0.2, lid=0.2, mouth=0.5)),
    ("smug / sure", X(brow=0.15, raise_=0.1, lid=0.4, mouth=0.65)),
    ("determined", X(brow=0.45, lid=0.2, mouth=-0.1)),
    ("strain", X(brow=-0.7, lid=0.4, mouth=-0.35, open=0.15)),
    ("dread", X(brow=-0.8, raise_=0.9, lid=0.0, mouth=-0.45, open=0.3)),
    ("shock", X(brow=-0.15, raise_=1.0, lid=0.0, mouth=-0.2, open=0.6)),
    ("drained", X(brow=-0.1, lid=0.55, mouth=-0.1, bags=0.6, slump=0.5)),
]


def stand(c, fig, x, floor, s, expr=None, look=(1.0, 0.0), facing=1, hands=None, t=1.0, lean=0.0):
    """A figure standing on `floor` at x; returns its pose."""
    p = Pose(hip=(x, floor - 172 * s), facing=facing, scale=s, expr=expr or X(lid=0.15), look=look, lean=lean)
    p.breathe = 0.0
    p.foot_near = (x + facing * 18 * s, floor)
    p.foot_far = (x - facing * 16 * s, floor)
    if hands:
        p.hand_near, p.hand_far = hands
    fig.draw(Pen(c, t, "ref-" + fig.name + str(x)), p, t)
    if isinstance(fig, Sc.Double):
        rig.slippers(c, {"limbs": {"foot_far": p.foot_far, "foot_near": p.foot_near}}, s=s)
    return p


def head_only(c, fig, at, s, expr, look=(1.0, 0.0), facing=1, label=None):
    """A head-and-shoulders crop: the figure drawn whole, clipped to a box round the head."""
    p = Pose(hip=(0, 0), facing=facing, scale=s, expr=expr, look=look)
    p.breathe = 0.0
    k = fig.skeleton(p, 1.0)
    hip = (at[0] - k["head"][0], at[1] - k["head"][1])
    r = C.HEAD_R * s
    box = R(at[0] - r * 1.45, at[1] - r * 1.4, r * 2.9, r * 2.75)
    c.save()
    c.clipRect(box)
    stand(c, fig, hip[0], hip[1] + 172 * s, s, expr, look, facing)
    c.restore()
    c.drawRect(box, P(C.LINE_INK, 0.35, stroke=1.5))
    if label:
        world.text(c, label, at[0], box.bottom() + 26, 20, h=C.LINE_INK, align="center")


def floor_line(c, x0, x1, y):
    c.drawLine(x0, y, x1, y, P(C.LINE_INK, 0.5, stroke=2))


def swatches(c, x, y, rows):
    for k, (name, hexv) in enumerate(rows):
        yy = y + k * 40
        c.drawRoundRect(R(x, yy, 56, 30), 5, 5, P(hexv))
        c.drawRoundRect(R(x, yy, 56, 30), 5, 5, P(C.LINE_INK, 0.6, stroke=1.5))
        world.text(c, f"{hexv}  {name}", x + 72, yy + 22, 20, h=C.LINE_TEXT)


def notes(c, x, y, lines, size=21, gap=31):
    for k, ln in enumerate(lines):
        world.text(c, ln, x, y + k * gap, size, h=C.LINE_TEXT if not ln.startswith("-") else C.LINE_INK)


def heading(c, title, sub):
    world.text(c, title, 60, 78, 44, h=C.LINE_TEXT)
    world.text(c, sub, 60, 116, 22, h=C.LINE_INK)
    c.drawLine(60, 136, W - 60, 136, P(C.LINE_INK, 0.4, stroke=2))


def sheet_hero(c):
    c.clear(world.col(BG))
    heading(c, "THE HERO  |  character reference", "the modern stick man: every LINE film (Empty Tank Films)")
    hero = Sc.TeeHero()
    fl = 1000
    floor_line(c, 60, 840, fl)
    stand(c, hero, 330, fl, 1.45, look=(1.0, 0.0), facing=1)                  # main: standing, facing right
    world.text(c, "facing right (main)", 330, fl + 40, 20, h=C.LINE_INK, align="center")
    stand(c, hero, 620, fl, 0.9, look=(-1.0, 0.0), facing=-1)
    world.text(c, "facing left", 620, fl + 40, 20, h=C.LINE_INK, align="center")
    reach = stand(c, hero, 760, fl, 0.9, X(brow=0.25, raise_=0.15, mouth=0.3), (1.0, -0.6), 1,
                  hands=((870, fl - 300), (800, fl - 170)))
    del reach
    world.text(c, "reaching", 790, fl + 40, 20, h=C.LINE_INK, align="center")
    for k, (name, e) in enumerate(HERO_FACES):                                  # the expression row(s)
        col, row = k % 4, k // 4
        head_only(c, hero, (1000 + col * 230, 260 + row * 250), 1.35, e, look=(0.8, 0.1), label=name)
    swatches(c, 900, 700, [("cream: head, body", C.STICK_CREAM), ("shade: head, far limbs", C.STICK_SHADE),
                           ("contour, face ink", C.STICK_CONTOUR), ("tee: channel default", C.FMM_TEE),
                           ("tee: USEFUL", C.LINE_BOAT)])
    notes(c, 1430, 720, ["Big round cream head, bold dark outline,",
                         "far side shaded. Small bold face: dot eyes,",
                         "short thick brows, one mouth line.",
                         "No nose, ears or hair.",
                         "ONE cream line for spine, arms, legs,",
                         "each with a thin dark edge. Round hands.",
                         "Plain short-sleeve tee (colour per film).",
                         "- never crimson (the habit), cyan (the",
                         "- system) or gold (sunrise) on him."], size=19, gap=29)


def sheet_villain(c):
    c.clear(world.col(BG))
    heading(c, "TOMORROW-ME  |  villain reference", "the hero's exact double, all in black, glowing crimson: "
                                                   "relaxed, smug, never in a hurry")
    ghost = Sc.Double()
    fl = 1000
    floor_line(c, 60, 840, fl)
    stand(c, ghost, 330, fl, 1.45, look=(1.0, 0.0), facing=1, lean=-0.05)
    world.text(c, "facing right (main)", 330, fl + 40, 20, h=C.LINE_INK, align="center")
    stand(c, ghost, 600, fl, 0.9, look=(-1.0, 0.0), facing=-1, lean=-0.1)
    world.text(c, "leaning back", 600, fl + 40, 20, h=C.LINE_INK, align="center")
    stand(c, ghost, 790, fl, 0.9, look=(1.0, 0.3), facing=1, lean=0.22, hands=((900, fl - 250), (840, fl - 170)))
    world.text(c, "leaning in", 810, fl + 40, 20, h=C.LINE_INK, align="center")
    for k, (lk, fc, name) in enumerate((((1.0, 0.0), 1, "the smirk (his only face)"),
                                         ((-1.0, 0.1), -1, "facing left"))):
        head_only(c, ghost, (1060 + k * 300, 290), 1.6, X(), look=lk, facing=fc, label=name)
    sx, sy = 1660, 300                                                          # the slippers, close up
    c.drawRect(R(sx - 130, sy - 80, 260, 170), P(C.LINE_INK, 0.35, stroke=1.5))
    rig.slippers(c, {"limbs": {"foot_far": (sx - 60, sy + 10), "foot_near": (sx + 20, sy + 20)}}, s=2.6)
    world.text(c, "crimson slippers (always)", sx, sy + 116, 20, h=C.LINE_INK, align="center")
    swatches(c, 940, 520, [("body, head, tee (ghost black)", C.FMM_GHOST), ("glow, eyes, smirk, slippers",
                                                                             C.DEMON_GLOW),
                            ("his words on screen", C.LINE_VOICE), ("contour", C.STICK_CONTOUR)])
    notes(c, 940, 730, ["Same rig, height, head, thin limbs, round hands and tee as the hero:",
                        "all in black. A soft crimson glow round the whole figure, a hot edge.",
                        "Face: heavy flat-lidded sleepy lens eyes and a wide crescent smirk,",
                        "one corner higher, glowing red. He never changes expression.",
                        "Body language: relaxed, leaning back, hands slow. Never runs.",
                        "Out of the room he texts as the contact ME. Lines: lower-case, < 6 words.",
                        "- crimson #FF1A1A belongs to him and the habit only."], size=19, gap=31)


def lineup(c):
    c.clear(world.col(BG))
    heading(c, "LINE-UP  |  hero and TOMORROW-ME at the same scale", "the same man: one is him, one is the later "
                                                                       "he keeps leaving things to")
    fl = 960
    floor_line(c, 200, 1720, fl)
    stand(c, Sc.TeeHero(), 700, fl, 1.5, X(brow=-0.1, lid=0.2), (1.0, 0.0), 1)
    stand(c, Sc.Double(), 1200, fl, 1.5, X(), (-1.0, 0.0), -1, lean=-0.06)
    world.text(c, "THE HERO", 700, fl + 50, 28, h=C.LINE_TEXT, align="center")
    world.text(c, "TOMORROW-ME", 1200, fl + 50, 28, h=C.LINE_VOICE, align="center")


def render(fn, name):
    surf = skia.Surface(W * SS, H * SS)
    c = surf.getCanvas()
    c.scale(SS, SS)
    fn(c)
    a = surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[:, :, :3]
    Image.fromarray(a).resize((W, H), Image.LANCZOS).save(OUT / name)
    print("saved", OUT / name)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    render(sheet_hero, "hero_reference.png")
    render(sheet_villain, "tomorrow_me_reference.png")
    render(lineup, "lineup.png")
