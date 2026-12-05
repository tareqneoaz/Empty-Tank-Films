"""USEFUL: scene code (LINE look), blocking level (make-film step 4).
Times, words and shots live in timeline.json; this file only draws. ev(f, "...") finds a beat's time by its words,
G(f, "...") the same beat in film time (water, tools and notes carry across scenes by film time).

Cast: TeeHero (from seen) in the seed's blue-grey sweater (LINE_BOAT). Neighbours: the same stick build in muted
tops, never cyan, crimson or gold. No villain figure: the habit is only its crimson text line, anchored at the crack.
Rules: gold (FIRST_LIGHT) only in Act IV, on his hands and the floor; every touch through f.character(..., touch=...);
colours only from config. The toolkit: a dark tin box, three cutouts (tape, clamp, wrench), notes stuck inside the lid.
"""
import math

import skia

from filmkit import config as C
from filmkit.camera import Cam
from filmkit.character import Character, Pose, seated
from filmkit.ease import clamp, ease_in_out
from filmkit.line import rig, world
from filmkit.line.world import FLOOR, P, R, lined

C.FONT_VILLAIN = C.FONT
C.THESIS_SIZE = 84
C.CAPTION_FONT = "Caveat-Bold.ttf"   # handwritten captions (approved on seen, 2026-12-05)
C.CAPTION_SIZE = 88
C.LINE_VOICE_SIZE = 60
C.TEXT_BACKING = 0.92


def lerp(a, b, u):
    return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)


def win(t, a, b):
    """0 before a, 1 after b, eased between."""
    return ease_in_out(clamp((t - a) / max(1e-6, b - a)))


# ----------------------------------------------------------------- the cast
class TeeHero(rig.Stick):
    def __init__(self, name="hero", tee=C.LINE_BOAT, apron=False):
        super().__init__(name)
        self.tee, self.apron = tee, apron

    def _arm(self, pen, limb, s, key, sleeve, skin, outline=None, hand=True):
        super()._arm(pen, limb, s, key, sleeve, skin, outline, hand)
        root, j = limb[0], limb[1]
        half = lerp(root, j, 0.55)
        col = self.tee if not key.endswith("af") else C.mix(self.tee, C.STICK_CONTOUR, 0.22)
        pen.limb([root, half], key + "slv", outline if self._sil else col, 24 * s, outline=None)

    def _sweater(self, pen, k, sway, key, fill, shade, outline=None, folds=None):
        super()._sweater(pen, k, sway, key, fill, shade, outline, folds)
        s, hip, sh = k["s"], k["hip"], k["sh"]
        dx, dy = sh[0] - hip[0], sh[1] - hip[1]
        ln = math.hypot(dx, dy) or 1
        nx, ny, ux, uy = -dy / ln, dx / ln, dx / ln, dy / ln
        wt, wb = 22 * s, 20 * s
        top = (sh[0] + ux * 4 * s, sh[1] + uy * 4 * s)
        bot = (hip[0] - ux * 14 * s, hip[1] - uy * 14 * s)
        body = skia.Path()
        body.moveTo(top[0] + nx * wt, top[1] + ny * wt)
        body.quadTo(top[0] + ux * 6 * s, top[1] + uy * 6 * s, top[0] - nx * wt, top[1] - ny * wt)
        body.lineTo(bot[0] - nx * wb, bot[1] - ny * wb)
        body.lineTo(bot[0] + nx * wb, bot[1] + ny * wb)
        body.close()
        pen.c.drawPath(body, P(outline if self._sil else self.tee))
        if not self._sil:
            pen.c.drawPath(body, P(C.STICK_CONTOUR, stroke=2.6 * s))
            if self.apron:                                  # the cafe owner's apron: a pale panel down the front
                ap = skia.Path()
                ap.moveTo(top[0] + nx * 12 * s + ux * -30 * s, top[1] + ny * 12 * s + uy * -30 * s)
                ap.lineTo(top[0] - nx * 12 * s + ux * -30 * s, top[1] - ny * 12 * s + uy * -30 * s)
                ap.lineTo(bot[0] - nx * 18 * s - ux * 30 * s, bot[1] - ny * 18 * s - uy * 30 * s)
                ap.lineTo(bot[0] + nx * 18 * s - ux * 30 * s, bot[1] + ny * 18 * s - uy * 30 * s)
                ap.close()
                pen.c.drawPath(ap, P(C.LINE_CARD, 0.85))
                pen.c.drawPath(ap, P(C.STICK_CONTOUR, stroke=2.0 * s))
        return body


HERO = TeeHero("hero", tee=C.LINE_BOAT)                       # the seed's blue-grey sweater
MAILER = TeeHero("mailbox-neighbour", tee=C.AIF_JOSS)
OWNER = TeeHero("cafe-owner", tee=C.LINE_COAT, apron=True)
TRAVELLER = TeeHero("suitcase-neighbour", tee=C.AIF_PIM)
UMBRELLA = TeeHero("umbrella-neighbour", tee=C.AIF_COAT_SLATE)

EYE = dict(brow=0.0, raise_=0.0, lid=0.05, mouth=0.0, open=0.0, bags=0.0, slump=0.0)


def X(**k):
    e = dict(EYE)
    e.update(k)
    return e


def blend(a, b, u):
    u = clamp(u)
    return {k: a[k] + (b[k] - a[k]) * u for k in a}


BRISK = X(brow=0.25, raise_=0.15, lid=0.05, mouth=0.3)
GLOW = X(brow=0.15, lid=0.2, mouth=0.5)
STUNG = X(brow=-0.35, lid=0.3, mouth=-0.3, slump=0.15)
FIRM = X(brow=-0.3, lid=0.15, mouth=-0.05)
STRAIN = X(brow=-0.7, lid=0.4, mouth=-0.35, open=0.15)
PULLED = X(brow=0.35, raise_=0.3, lid=0.05, mouth=-0.05)
FLAT = X(brow=-0.15, lid=0.45, mouth=-0.15, bags=0.5, slump=0.35)
EMPTY = X(brow=-0.1, lid=0.55, mouth=-0.1, bags=0.6, slump=0.5)
SHOCK = X(brow=0.7, raise_=0.7, lid=0.0, mouth=-0.2, open=0.35)
CLEAR = X(brow=-0.05, lid=0.2, mouth=-0.05, bags=0.4)
QUIET = X(brow=0.1, lid=0.3, mouth=0.1, bags=0.4)
NEUTRAL = X(brow=0.0, lid=0.15, mouth=0.0)
SMILE = X(brow=0.2, lid=0.2, mouth=0.45)


# ----------------------------------------------------------------- timing and camera
def ev(f, key):
    for s in [f.scene] + f.film.tl["scenes"]:
        for e in s["new_info_events"]:
            if e["what"].startswith(key):
                return e["t"] - f.scene["start"]
    raise KeyError(f"{f.scene['id']}: no event starting '{key}'")


def cue_t(f, sfx, k=0):
    """Scene time of the k-th cue of this sound in this scene (so picture lands on the sound, from timeline.json)."""
    ts = [c["t"] for c in f.scene["cues"] if c["sfx"] == sfx]
    return ts[k] - f.scene["start"]


def G(f, key):
    """A beat's time in film time."""
    return ev(f, key) + f.scene["start"]


def TT(f):
    """Film time, held like f.time() in the animatic."""
    return f.scene["start"] + f.time()


def shot(f):
    t = f.time()
    st = f.scene["start"]
    starts = [sh["start"] - st for sh in f.scene["shots"]] + [f.scene["end"] - st]
    i = max(k for k in range(len(starts) - 1) if starts[k] <= t + 1e-6)
    return i, t - starts[i], clamp((t - starts[i]) / (starts[i + 1] - starts[i]))


def push_of(f, i):
    mv = f.scene["shots"][i]["move"]
    if "pull-out" in mv:
        return -float(mv.split()[-1].rstrip("%")) / 100
    if "push-in" in mv:
        return float(mv.split()[-1].rstrip("%")) / 100
    return 0.0


def cam(f, cx, cy, z, u, push=0.03, shake=0.0):
    t = f.time()
    sx = shake * math.sin(f.T * 83.0) if shake else 0.0
    sy = shake * math.sin(f.T * 61.0 + 1.3) if shake else 0.0
    f.cam = Cam(cx=cx + 5 * math.sin(t * 0.37) + sx, cy=cy + 3 * math.sin(t * 0.29) + sy,
                zoom=z * (1 + push * ease_in_out(u)))


# ----------------------------------------------------------------- poses
def stand_pose(x, t, expr=NEUTRAL, lean=0.04, walk=0.0, facing=1, look=None, floor_y=FLOOR):
    hip = (x, floor_y - 172 + 2 * math.sin(t * 0.9) + 5 * abs(math.sin(t * 6)) * walk)
    p = Pose(hip=hip, facing=facing, expr=expr, lean=lean + 0.02 * math.sin(t * 0.8), look=look or (facing, 0.3))
    st = 26 * math.sin(t * 6) * walk
    p.foot_near = (hip[0] + facing * 14 + st, floor_y)
    p.foot_far = (hip[0] - facing * 12 - st, floor_y)
    return p


def kneel_pose(x, t, expr=NEUTRAL, lean=0.25, facing=1, look=None):
    """On one knee: the near foot planted ahead, the far knee down on the floor."""
    hip = (x, FLOOR - 104 + 1.5 * math.sin(t * 0.8))
    p = Pose(hip=hip, facing=facing, expr=expr, lean=lean + 0.02 * math.sin(t * 0.7), look=look or (facing, 0.6))
    p.foot_near = (x + facing * 70, FLOOR)
    p.foot_far = (x - facing * 92, FLOOR)
    return p


def low_kneel_pose(x, t, expr=NEUTRAL, lean=0.8, facing=1, look=None):
    """Down on both knees, bent forward over the floor (mopping, sliding the kit): the hands reach the boards."""
    hip = (x, FLOOR - 70 + 1.2 * math.sin(t * 0.8))
    p = Pose(hip=hip, facing=facing, expr=expr, lean=lean + 0.02 * math.sin(t * 0.7), look=look or (facing, 1.0))
    p.foot_near = (x - facing * 60, FLOOR)
    p.foot_far = (x - facing * 90, FLOOR)
    return p


def tiptoe(p, h=14):
    """Up on his toes under the pipe: the hip rises, the feet stay planted."""
    p.hip = (p.hip[0], p.hip[1] - h)
    p.foot_near = (p.foot_near[0], p.foot_near[1] - h)          # heels up: on the balls of the feet
    p.foot_far = (p.foot_far[0], p.foot_far[1] - h)
    return p


def held_kit(fig, p, t, dx=58, dy=30, open_=1.0):
    """The kit held up open in his near hand, at chest height (to show it, or to have a note stuck in the lid).
    Returns (the hand's point, the Kit): the hand holds the box by its near end."""
    k = fig.skeleton(p, t)
    fd = k["f"]
    hand = (k["sh"][0] + fd * dx, k["sh"][1] + dy)
    return hand, Kit(hand[0] + fd * (Kit.W / 2 - 6), hand[1] + Kit.H / 2, open_=open_)


def sit_floor_pose(x, t, expr=NEUTRAL, facing=1, look=None):
    hip = (x, FLOOR - 30 + 1.2 * math.sin(t * 0.8))
    p = Pose(hip=hip, facing=facing, sitting=True, expr=expr, lean=0.18 + 0.02 * math.sin(t * 0.7),
             look=look or (facing, 0.7))
    p.foot_near = (x + facing * 100, FLOOR)                  # near knee up
    p.foot_far = (x + facing * 164, FLOOR - 2)               # far leg out along the floor: two legs, never a knot
    return p


def knee_of(fig, p, t, foot):
    """Where the knee sits (bent upward) between the hip and this foot: the two-circle solve of thigh and shin."""
    k = fig.skeleton(p, t)
    hx, hy = k["hip"]
    a, b = fig.THIGH * k["s"], fig.SHIN * k["s"]
    dx, dy = foot[0] - hx, foot[1] - hy
    d = min(math.hypot(dx, dy), a + b - 0.01)
    m = (a * a - b * b + d * d) / (2 * d)
    h = math.sqrt(max(0.0, a * a - m * m))
    ux, uy = dx / d, dy / d
    c1 = (hx + ux * m - uy * h, hy + uy * m + ux * h)
    c2 = (hx + ux * m + uy * h, hy + uy * m - ux * h)
    return min(c1, c2, key=lambda q: q[1])


def reach_root(fig, p, t, side="hand_near"):
    k = fig.skeleton(p, t)
    s, fd, sh = k["s"], k["f"], k["sh"]
    return (sh[0] + fd * 6 * s, sh[1] + 16 * s) if side == "hand_near" else (sh[0] - fd * 10 * s, sh[1] + 14 * s)


def within_reach(fig, p, t, target, side="hand_near", margin=4.0):
    root = reach_root(fig, p, t, side)
    dx, dy = target[0] - root[0], target[1] - root[1]
    d = math.hypot(dx, dy) or 1.0
    reach = (fig.UPPER_ARM + fig.FORE_ARM) * p.scale - margin
    return target if d <= reach else (root[0] + dx / d * reach, root[1] + dy / d * reach)


def aim(fig, p, t, target, side="hand_near"):
    """A touch target, unchanged: the CONTACT check measures whether the hand really gets there (never clamp it)."""
    return target


def carry_point(fig, p, t, side="hand_far"):
    """Where a hand hangs at his side, carrying something by the handle."""
    root = reach_root(fig, p, t, side)
    fd = fig.skeleton(p, t)["f"]
    return (root[0] - fd * 12 * p.scale, root[1] + 134 * p.scale)


def head_of(fig, p, t):
    return fig.skeleton(p, t)["head"]


# ----------------------------------------------------------------- the toolkit
TOOLS = ("tape", "clamp", "wrench")


def kit_state(f):
    """Which tools are in the box and how many notes are on the lid, at this film time."""
    T = TT(f)
    gone = set()
    if T >= G(f, "the whole roll round the hinge"):
        gone.add("tape")
    if T >= G(f, "the brass clamp round the bracket"):
        gone.add("clamp")
    if T >= G(f, "the wrench in the latch") or G(f, "his hand closes on the wrench") <= T < G(f, "relapse:"):
        gone.add("wrench")
    notes = sum(T >= G(f, k) for k in ("a 'thank you!' note", "a napkin note", "a note: LIFESAVER"))
    if T >= G(f, "the lid swings open"):
        notes = 0
    return [x for x in TOOLS if x not in gone], notes


NOTE_TEXT = ("thank you!", "THANKS!!", "LIFESAVER")


class Kit:
    """The tin toolkit, side view. (x, y) = the middle of its base. Grip 'handle' = the top of the handle."""
    W, H = 170, 78

    def __init__(self, x, y, open_=0.0, tilt=0.0, scale=1.0):
        self.x, self.y, self.open, self.tilt, self.s = x, y, open_, tilt, scale

    def grip(self, name="handle"):
        s = self.s
        if name == "handle":
            return (self.x, self.y - (self.H + 26) * s)
        if name == "lid":
            return (self.x + self.W * 0.42 * s, self.y - self.H * s)
        if name.startswith("note"):                            # the k-th note's place on the open lid
            k = int(name[4:])
            x0, y0 = self.x - self.W / 2 * s, self.y - self.H * s
            lh = self.H * 0.95 * self.open * s
            return (x0 + 36 * s + k * 50 * s, y0 - lh + 30 * s)
        raise KeyError(name)

    def box(self):
        s = self.s
        return (self.x - self.W / 2 * s, self.y - self.H * s, self.W * s, self.H * s)

    def draw(self, c, tools=TOOLS, notes=0, wet=0.0):
        s = self.s
        x0, y0, w, h = self.box()
        c.save()
        c.rotate(math.degrees(self.tilt), self.x, self.y)
        if self.open > 0.02:                                   # the lid, hinged at the back, swung up and over
            lh = h * 0.95 * self.open
            lid = R(x0 + 4 * s, y0 - lh, w - 8 * s, lh)
            lined(c, lid, r=5 * s, fill=C.LINE_PROP, ink=C.LINE_INK, width=2.5 * s)
            for k in range(notes):                             # the thank-you notes, stuck inside the lid
                nx = x0 + 14 * s + k * 50 * s
                ny = y0 - lh + 10 * s
                if lh > 40 * s:
                    c.drawRect(R(nx, ny, 44 * s, min(36 * s, lh - 18 * s)), P(C.FMM_NOTE))
                    world.text(c, NOTE_TEXT[k], nx + 22 * s, ny + 22 * s, 8.5 * s, h=C.LINE_HAND_INK, align="center")
            for tool in tools:                                 # the tops of the tools standing in the tray
                if tool == "tape":
                    c.drawCircle(x0 + 38 * s, y0 + 2 * s, 16 * s, P(C.LINE_SMUDGE))
                    c.drawCircle(x0 + 38 * s, y0 + 2 * s, 7 * s, P(C.LINE_FILL))
                elif tool == "clamp":
                    c.drawArc(R(x0 + 70 * s, y0 - 18 * s, 34 * s, 34 * s), 200, 250, False, P(C.FMM_BRASS, stroke=7 * s))
                else:
                    c.drawLine(x0 + 120 * s, y0 + 8 * s, x0 + 150 * s, y0 - 26 * s, P(C.LINE_LIGHT_GREY, stroke=8 * s))
                    c.drawCircle(x0 + 152 * s, y0 - 28 * s, 9 * s, P(C.LINE_LIGHT_GREY, stroke=5 * s))
        lined(c, R(x0, y0, w, h), r=6 * s, fill=C.LINE_PROP_DARK, ink=C.LINE_INK, width=3 * s)
        c.drawLine(x0 + 8 * s, y0 + 14 * s, x0 + w - 8 * s, y0 + 14 * s, P(C.LINE_INK, 0.6, stroke=2 * s))
        c.drawRect(R(self.x - 10 * s, y0 + 6 * s, 20 * s, 12 * s), P(C.LINE_INK))          # the latch
        if self.open <= 0.02:                                  # the handle, on top of the shut lid
            hp = skia.Path()
            hp.moveTo(self.x - 34 * s, y0)
            hp.cubicTo(self.x - 34 * s, y0 - 34 * s, self.x + 34 * s, y0 - 34 * s, self.x + 34 * s, y0)
            c.drawPath(hp, P(C.LINE_INK, stroke=6 * s))
        if wet > 0:
            c.drawRect(R(x0 + 6 * s, y0 + h * (1 - 0.3 * wet), w - 12 * s, h * 0.3 * wet - 4 * s), P(C.LINE_SKY_DAWN, 0.6))
        c.restore()


def kit_insert(f, tools, notes, u=0.0, push=0.04, hilite=None, wet=0.0, lift=0.0, notes_drift=0.0):
    """The open kit, top down, filling the frame: the foam tray with three tool-shaped cutouts, the lid above it with
    the notes. Drawn in screen space."""
    c = f.c
    c.drawColor(world.col(C.LINE_BG))
    z = 1 + push * ease_in_out(u)
    c.save()
    c.translate(960, 560 + 30 * lift)
    c.scale(z, z)
    c.translate(-960, -560)
    lid = R(420, 262, 1080, 222)
    lined(c, lid, r=18, fill=C.LINE_PROP, ink=C.LINE_INK, width=4)
    for k in range(notes):
        dx, dy = notes_drift * (180 + 140 * k), notes_drift * (520 + 40 * k)
        nx, ny = 500 + k * 330 + dx, 278 + (k % 2) * 16 + dy
        c.save()
        c.rotate(-4 + 5 * k + 40 * notes_drift, nx + 120, ny + 90)
        c.drawRect(R(nx, ny, 240, 140), P(C.FMM_NOTE, 1.0 - 0.6 * notes_drift))
        world.text(c, NOTE_TEXT[k], nx + 120, ny + 84, 40, h=C.LINE_HAND_INK, a=1.0 - 0.5 * notes_drift, align="center")
        c.restore()
    tray = R(420, 500, 1080, 480)
    lined(c, tray, r=18, fill=C.LINE_PROP_DARK, ink=C.LINE_INK, width=4)
    c.drawRoundRect(R(450, 520, 1020, 440), 12, 12, P(C.LINE_FILL))
    cut = P(C.LINE_INK, stroke=4)
    shapes = {"tape": lambda p: c.drawCircle(620, 690, 120, p),
              "clamp": lambda p: c.drawArc(R(830, 560, 260, 260), 120, 300, False, p),
              "wrench": lambda p: (c.drawLine(1230, 850, 1370, 560, p), c.drawCircle(1385, 540, 46, p))}
    for name, draw in shapes.items():                         # the cutouts: always there
        hp = P(C.LINE_LIGHT_GREY if hilite == name else C.LINE_INK, stroke=7 if hilite == name else 4)
        draw(hp)
    for name in tools:                                        # the tools sitting in them
        if name == "tape":
            c.drawCircle(620, 690, 112, P(C.LINE_SMUDGE))
            c.drawCircle(620, 690, 52, P(C.LINE_FILL))
            c.drawCircle(620, 690, 112, P(C.STICK_CONTOUR, stroke=3))
        elif name == "clamp":
            c.drawArc(R(845, 575, 230, 230), 120, 300, False, P(C.FMM_BRASS, stroke=34))
            c.drawRect(R(1040, 640, 70, 26), P(C.FMM_BRASS))
        else:
            c.drawLine(1235, 840, 1365, 570, P(C.LINE_LIGHT_GREY, stroke=36))
            c.drawCircle(1385, 540, 40, P(C.LINE_LIGHT_GREY, stroke=24))
    if wet > 0:
        c.drawRoundRect(R(450, 520 + 440 * (1 - wet * 0.5), 1020, 440 * wet * 0.5), 12, 12, P(C.LINE_SKY_DAWN, 0.45))
    c.restore()


INSERT_AT = {"tape": (536, 776), "clamp": (902, 790), "wrench": (1240, 846), "tape_rim": (536, 776), "clamp_rim": (846, 872)}   # near rims


def carried_note(c, at, text_k=0):
    """A thank-you note in someone's fingers, on its way to the lid."""
    c.save()
    c.rotate(-8, at[0], at[1])
    c.drawRect(R(at[0] - 18, at[1] - 30, 36, 28), P(C.FMM_NOTE))
    c.drawLine(at[0] - 12, at[1] - 18, at[0] + 12, at[1] - 18, P(C.LINE_HAND_INK, stroke=2))
    c.restore()


def insert_draw(c, push, u, fn):
    """Draw in kit_insert's own screen space (its push about (960, 560))."""
    z = 1 + push * ease_in_out(u)
    c.save()
    c.translate(960, 560)
    c.scale(z, z)
    c.translate(-960, -560)
    fn(c)
    c.restore()


def kit_hand(f, u, target, push=0.04, lift=0.0, touching=True, s=12.5):
    """His hand in a kit insert: the real rig drawn huge, the shoulder and head off the nearer side of frame, so only
    the forearm and the round hand come in over the tray. The camera repeats kit_insert's push and lift so hand and kit
    move together. Touches go through f.character (qa CONTACT)."""
    z = 1 + push * ease_in_out(u)
    f.cam = Cam(cx=960, cy=560 - (20 + 30 * lift) / z, zoom=z)
    t = f.time()
    side = 1 if target[0] < 960 else -1                      # in from the left facing right, or from the right
    p = Pose(hip=(0, 0), facing=side, lean=0.0, expr=NEUTRAL, look=(side, 0.0), scale=s)
    k = HERO.skeleton(p, t)
    sh, head = k["sh"], k["head"]
    off = C.HEAD_R * s + abs(sh[0] - head[0]) + 40
    sx = (960 - 980 / z - off) if side == 1 else (960 + 980 / z + off)
    sy = 700 + 0.4 * target[1]
    want = (sx + 6 * math.sin(t * 1.3), sy + 4 * math.sin(t * 0.9))
    p.hip = (want[0] - sh[0], want[1] - sh[1])
    p.hand_far = (want[0] - side * 300, want[1] + 900)
    with f.layer(1.0):
        if touching:
            f.character(HERO, p, touch={"hand_near": target})
        else:
            p.hand_near = target
            f.character(HERO, p)


# ----------------------------------------------------------------- the flat: pipe, desk, water
PIPE_Y = 400
RISER_X = 1300
CRACK = (840, PIPE_Y + 14)
JOINT = (1080, PIPE_Y)
VALVE = (RISER_X, 720)
DESK = (560, 640, 600, 24)
LAMP = (1100, 640)
WIN = (140, 250, 250, 300)
DOOR = (1560, 360, 170, 500)
LATCH = (1584, 640)
PEEP = (1645, 520)
DESK_KIT = (1000, 640)
STOOL = (CRACK[0] - 30, 720)          # s1: he sits drawing at the desk, his head under the crack
S1_KIT = (960, 640)
KIT_LEFT = (720, 640)                # s13-s15: the kit on the desk's left end, by his front hand
FLOOR_KIT = (1170, FLOOR)


def water_state(f):
    """How far the water has got, by film time (one storm day, continuous across scenes)."""
    T = TT(f)
    desk = win(T, 25.0, 34.0) + win(T, 98.0, 100.0)                   # the desk's near end, then the whole desk
    floor = win(T, 62.0, 66.0) * 0.35 + win(T, 72.0, 98.0) * 0.35 + win(T, 110.0, 118.0) * 0.3
    stream = win(T, 64.0, 67.0) * 0.5 + win(T, 79.0, 98.0) * 0.5
    burst = G(f, "the pipe bursts")
    spray = win(T, burst, burst + 0.3) * (1 - win(T, G(f, "the spray drops"), G(f, "the spray drops") + 1.2))
    spray *= 1 - 0.7 * win(T, G(f, "his belt cinched"), G(f, "his belt cinched") + 0.4)      # choked to a few leaks
    shut = G(f, "the valve turns all the way")
    if T >= burst:
        stream = 0.0 if T > G(f, "the spray drops") else stream
    drip_rate = 1.0 if T < shut else max(0.0, 1.0 - (T - shut) / 3.0)
    blister = win(T, G(f, "the plaster blisters"), G(f, "the plaster blisters") + 3.0) * (T < burst)   # it goes with the burst
    lamp = 1.0 - win(T, G(f, "the lamp flickers"), G(f, "the lamp flickers") + 0.6)
    return dict(desk=clamp(desk), floor=clamp(floor), stream=stream, spray=spray, drip=drip_rate, blister=blister,
                lamp=lamp, T=T)


def sky_of(f):
    """The window by film time: storm morning, flat noon, evening, night, grey dawn, then gold (Act IV only)."""
    T = TT(f)
    if f.scene.get("act", 1) >= 4:
        return C.FIRST_LIGHT
    if T < 64:
        return C.mix(C.LINE_SKY_DAWN, C.LINE_SKY_DAY, 0.5)
    if T < 117:
        return C.LINE_SKY_NIGHT if T > 80 else C.LINE_SKY_DUSK
    return C.mix(C.LINE_SKY_NIGHT, C.LINE_SKY_DAWN, win(T, 117, 158))


def floor_line(c):
    c.drawRect(R(-1400, FLOOR, 4800, 600), P(C.FMM_TILE_FILL))
    for j in range(1, 6):
        c.drawLine(-1400, FLOOR + j * 70, 3400, FLOOR + j * 70, P(C.FMM_TILE, stroke=2))
    c.drawLine(-1400, FLOOR, 3400, FLOOR, P(C.LINE_INK, 0.55, stroke=2.5))


def pool_of_light(c, centre, radius, col, a):
    g = skia.GradientShader.MakeRadial(skia.Point(*centre), radius, [world.col(col, a), world.col(col, a * 0.35),
                                                                      world.col(col, 0.0)], [0.0, 0.45, 1.0])
    c.drawRect(R(-1400, -800, 4800, 2800), skia.Paint(AntiAlias=True, Shader=g))


def drop(c, x, y, r, paint):
    """A water drop: a teardrop, point up."""
    path = skia.Path()
    path.moveTo(x, y - r * 2.2)
    path.quadTo(x + r * 1.1, y - r * 0.4, x + r, y)
    path.arcTo(R(x - r, y - r, 2 * r, 2 * r), 0, 180, False)
    path.quadTo(x - r * 1.1, y - r * 0.4, x, y - r * 2.2)
    c.drawPath(path, paint)


def drop_y(t, period, top, bottom, phase=0.0):
    """A falling drop: its y at time t, looping each period."""
    u = ((t + phase) % period) / period
    return top + (bottom - top) * u * u, u


def flat(f, papers="spread", mug=False, door_open=0.0, drip=True):
    """His flat: the exposed pipe over the desk, the riser and its valve, the window, the door; the water by film time."""
    c = f.c
    w = water_state(f)
    T, act = w["T"], f.scene.get("act", 1)
    gold = act >= 4
    c.drawColor(world.col(C.LINE_BG))
    sky = sky_of(f)
    if gold:
        pool_of_light(c, (WIN[0] + 400, FLOOR), 1300, C.FIRST_LIGHT, 0.22)
    else:
        pool_of_light(c, (WIN[0] + 125, WIN[1] + 150), 900, sky, 0.14)
    if w["lamp"] > 0 and not gold and T >= 64:                 # the desk lamp: the evening's one warm light
        flick = 1.0 if w["lamp"] >= 1 else (0.5 + 0.5 * math.sin(T * 60)) * w["lamp"]
        pool_of_light(c, (LAMP[0] - 80, LAMP[1] - 40), 520, C.LINE_WARM, 0.16 * flick)
    floor_line(c)
    # the window
    c.drawRoundRect(R(*WIN), 6, 6, P(sky))
    c.drawRoundRect(R(*WIN), 6, 6, P(C.LINE_INK, stroke=3))
    c.drawLine(WIN[0] + WIN[2] / 2, WIN[1], WIN[0] + WIN[2] / 2, WIN[1] + WIN[3], P(C.LINE_INK, stroke=2.5))
    c.drawLine(WIN[0], WIN[1] + WIN[3] / 2, WIN[0] + WIN[2], WIN[1] + WIN[3] / 2, P(C.LINE_INK, stroke=2.5))
    if not gold and T < 158:                                   # rain on the glass
        for k in range(9):
            x = WIN[0] + 20 + k * 26
            y = WIN[1] + ((T * 260 + k * 71) % WIN[3])
            c.drawLine(x, y, x - 4, y + 22, P(C.LINE_INK, 0.5, stroke=1.6))
    lined(c, R(WIN[0] - 14, WIN[1] + WIN[3], WIN[2] + 28, 14), r=4)
    # the door (dark when open)
    dx, dy, dw, dh = DOOR
    lined(c, R(dx, dy, dw, dh), r=6, fill=C.LINE_BG if door_open > 0.5 else C.LINE_FILL)
    if door_open <= 0.5:
        c.drawCircle(LATCH[0], LATCH[1], 8, P(C.LINE_INK))
        c.drawCircle(PEEP[0], PEEP[1], 6, P(C.LINE_INK, stroke=2))
    # the pipe: along the wall over the desk, a joint, then down the riser to the valve
    c.drawLine(440, PIPE_Y, RISER_X, PIPE_Y, P(C.LINE_INK, stroke=22))
    c.drawLine(440, PIPE_Y, RISER_X, PIPE_Y, P(C.LINE_PROP, stroke=16))
    lined(c, R(424, PIPE_Y - 22, 16, 44), r=3)                        # where it comes out of the wall
    c.drawLine(RISER_X, PIPE_Y, RISER_X, FLOOR, P(C.LINE_INK, stroke=22))
    c.drawLine(RISER_X, PIPE_Y, RISER_X, FLOOR, P(C.LINE_PROP, stroke=16))
    faults(c, T, fixed=w["drip"] <= 0)
    if w["blister"] > 0:                                       # the plaster swelling round the pipe: a pale bulge, split
        bx, by, br = CRACK[0] + 30, PIPE_Y - 44, 40 * w["blister"]
        c.drawOval(R(bx - br * 1.5, by - br * 0.8, br * 3.0, br * 1.6), P(C.LINE_LIGHT_GREY, 0.30))
        c.drawOval(R(bx - br * 1.5, by - br * 0.8, br * 3.0, br * 1.6), P(C.LINE_INK, stroke=2.5))
        for k in range(4):
            a = math.radians(-50 + 35 * k)
            c.drawLine(bx, by, bx + br * 1.3 * math.cos(a), by - br * 0.7 * math.sin(a), P(C.STICK_CONTOUR, stroke=2.5))
        for k in range(3):                                     # flakes dropping off it
            fy = by + br * 0.8 + ((T * 70 + k * 37) % 110)
            c.drawRect(R(bx - 20 + k * 18, fy, 7, 4), P(C.LINE_LIGHT_GREY, 0.7 * w["blister"]))
    vx, vy = VALVE                                             # the valve wheel (rusted)
    c.drawCircle(vx, vy, 34, P(C.LINE_GRIME))
    c.drawCircle(vx, vy, 34, P(C.LINE_INK, stroke=4))
    for k in range(4):
        a = math.radians(45 + 90 * k + 90 * valve_turn(f))
        c.drawLine(vx, vy, vx + 30 * math.cos(a), vy + 30 * math.sin(a), P(C.LINE_INK, stroke=3))
    # the desk, the lamp, the drawings
    x, y, dw_, dh_ = DESK
    lined(c, R(x, y, dw_, dh_), r=4)
    for lx in (x + 20, x + dw_ - 20):
        c.drawLine(lx, y + dh_, lx, FLOOR, P(C.LINE_INK, stroke=5))
    f.solid("desk", (x, y, dw_, dh_))
    c.drawLine(LAMP[0], LAMP[1], LAMP[0] + 20, LAMP[1] - 120, P(C.LINE_INK, stroke=4))
    c.drawLine(LAMP[0] + 20, LAMP[1] - 120, LAMP[0] - 40, LAMP[1] - 150, P(C.LINE_INK, stroke=4))
    lamp_on = w["lamp"] > 0.5 and T >= 64 and not gold
    c.drawCircle(LAMP[0] - 46, LAMP[1] - 142, 14, P(C.mix(C.LINE_WARM, C.LINE_LIGHT_GREY, 0.7) if lamp_on else C.LINE_PROP))
    if papers:
        px = 700 if papers == "spread" else 580
        ruined = papers == "ruined"
        for k in range(4):
            c.drawRect(R(px + k * 56, y - 8 - k * 2, 120, 6), P(C.LINE_PAPER, 0.55 if ruined else 0.9))
            if ruined:
                c.drawLine(px + k * 56 + 20, y - 8, px + k * 56 + 50, y + 30, P(C.LINE_HAND_INK, 0.8, stroke=3))
    if mug:                                                    # the mug under the drip: full, running over
        lined(c, R(CRACK[0] - 22, y - 46, 44, 46), r=5, fill=C.LINE_PROP)
        c.drawArc(R(CRACK[0] - 24, y - 54, 48, 18), 180, 180, True, P(C.LINE_SKY_DAY, 0.95))   # bulging over the brim
        for k, sx in enumerate((-25, 25)):                         # running down both sides
            run = (T * 0.9 + k * 0.5) % 1.0
            c.drawLine(CRACK[0] + sx, y - 46, CRACK[0] + sx * 1.04, y - 46 + 44 * min(1.0, run * 2),
                       P(C.LINE_LIGHT_GREY, 0.9, stroke=5))
            c.drawLine(CRACK[0] + sx, y - 46, CRACK[0] + sx * 1.04, y - 4, P(C.LINE_SKY_DAY, 0.6, stroke=3))
        c.drawOval(R(CRACK[0] - 70, y - 5, 140, 8), P(C.LINE_SKY_DAWN, 0.8))           # the pool round its foot
    # water on the desk, the floor, the stream, the drips
    if w["desk"] > 0:
        c.drawRect(R(CRACK[0] - 260 * w["desk"], y - 3, 520 * w["desk"], 5), P(C.LINE_SKY_DAWN, 0.9))
        c.drawLine(x + dw_ - 30, y + 10, x + dw_ - 30, y + 10 + 180 * w["desk"], P(C.LINE_SKY_DAWN, 0.6, stroke=3))
    if w["floor"] > 0:
        width = 200 + 2200 * w["floor"]
        c.drawOval(R(CRACK[0] - width / 2, FLOOR - 6, width, 22), P(C.LINE_SKY_DAWN, 0.55 if not gold else 0.4))
        c.drawLine(CRACK[0] - width / 2, FLOOR + 4, CRACK[0] + width / 2, FLOOR + 4,
                   P(C.FIRST_LIGHT if gold else C.LINE_SKY_DAY, 0.5, stroke=2))
    vp = win(T, 20.0, 64.0)                                    # the puddle under the dripping valve
    if vp > 0:
        pw = 60 + 340 * vp
        c.drawOval(R(VALVE[0] - pw / 2, FLOOR - 5, pw, 16), P(C.LINE_SKY_DAWN, 0.55))
    if w["stream"] > 0:
        c.drawLine(CRACK[0], PIPE_Y + 10, CRACK[0] + 4, y - 4, P(C.LINE_SKY_DAY, 0.6, stroke=2 + 5 * w["stream"]))
        for k in range(5):                                     # water running down it, and the splash on the desk
            yy = PIPE_Y + 10 + ((T * 260 + k * 47) % (y - PIPE_Y - 14))
            c.drawLine(CRACK[0] + 1, yy, CRACK[0] + 2, yy + 14, P(C.LINE_LIGHT_GREY, 0.7, stroke=2 + 3 * w["stream"]))
        sp = 10 + 6 * math.sin(T * 17)
        c.drawLine(CRACK[0] - sp, y - 6, CRACK[0] + sp, y - 6, P(C.LINE_SKY_DAY, 0.7, stroke=2))
    if w["spray"] > 0:
        pool_of_light(c, (CRACK[0], CRACK[1] + 120), 360, C.LINE_SKY_DAY, 0.20 * w["spray"])   # the mist
        for k in range(max(5, int(30 * w["spray"]))):          # fewer jets as it chokes
            a = math.radians(30 + k * 4 + 6 * math.sin(T * 20 + k))
            L = 220 + 220 * ((T * 7 + k * 0.37) % 1.0)
            c.drawLine(CRACK[0], CRACK[1], CRACK[0] + L * math.cos(a) * (1 if k % 2 else -1) * 0.7,
                       CRACK[1] + L * math.sin(a), P(C.LINE_SKY_DAY if k % 3 else C.LINE_LIGHT_GREY, 0.75 * w["spray"],
                                                     stroke=5 if k % 3 else 3))
    elif drip and w["drip"] > 0 and w["stream"] < 0.3:
        bottom = y - 4
        yy, u = drop_y(T, 1.4, CRACK[1], bottom)
        if u < 0.97:
            drop(c, CRACK[0], yy, 9, P(C.LINE_LIGHT_GREY, w["drip"]))
    return w


def faults(c, T, fixed=False):
    """The three faults, each one plainly broken: a gash with a bead of water, a weeping joint with its stain down
    the wall, a rusted valve that drips at the stem."""
    ink = P(C.STICK_CONTOUR, stroke=4)
    cx = CRACK[0]                                              # the crack: a jagged split across the pipe's belly
    pts = [(cx - 30, PIPE_Y - 6), (cx - 18, PIPE_Y + 2), (cx - 8, PIPE_Y - 3), (cx + 4, PIPE_Y + 6), (cx + 14, PIPE_Y + 1)]
    for a, b in zip(pts, pts[1:]):
        c.drawLine(a[0], a[1], b[0], b[1], ink)
    if not fixed:
        c.drawOval(R(cx - 6, PIPE_Y + 6, 12, 14 + 3 * math.sin(T * 3)), P(C.LINE_LIGHT_GREY, 0.9))   # the bead, swelling
    jx = JOINT[0]                                              # the joint: a collar, weeping at the seam
    c.drawRoundRect(R(jx - 16, PIPE_Y - 16, 32, 32), 4, 4, P(C.LINE_INK, stroke=3))
    stain = skia.Path()                                        # the stain down the wall: a tapering streak
    stain.moveTo(jx - 12, PIPE_Y + 16); stain.lineTo(jx + 12, PIPE_Y + 16)
    stain.quadTo(jx + 6, PIPE_Y + 60, jx + 2, PIPE_Y + 96); stain.quadTo(jx - 8, PIPE_Y + 60, jx - 12, PIPE_Y + 16)
    c.drawPath(stain, P(C.LINE_GRIME, 0.55))
    c.drawLine(jx - 16, PIPE_Y, jx + 16, PIPE_Y, P(C.STICK_CONTOUR, stroke=2.5))        # the seam, gaping
    if not fixed:
        for k in range(3):
            yy = PIPE_Y + 20 + ((T * 30 + k * 22) % 60)
            c.drawCircle(jx - 6 + k * 6, yy, 3.5, P(C.LINE_LIGHT_GREY, 0.8))
    vx, vy = VALVE                                             # the valve: rust flecks round the stem, a drip under it
    for k in range(7):
        a = math.radians(k * 51 + 10)
        c.drawCircle(vx + 44 * math.cos(a), vy + 44 * math.sin(a), 4 + (k % 3), P(C.LINE_GRIME, 0.95))
    if not fixed:
        yy = vy + 40 + ((T * 50) % 50)
        c.drawCircle(vx, yy, 4, P(C.LINE_LIGHT_GREY, 0.8))


def valve_turn(f):
    """The valve wheel's turn (0..1) by film time: stiff all day; it gives a little at 157, home at 159.4."""
    T = TT(f)
    return 0.15 * win(T, G(f, "it gives a little"), G(f, "it gives a little") + 0.8) + \
        0.85 * win(T, G(f, "the valve turns all the way"), G(f, "the valve turns all the way") + 1.6)


def anchor_voice(f):
    f.villain_anchor = (CRACK[0] - 260, PIPE_Y - 110)          # the habit's line: up by the pipe, clear of his face


# ----------------------------------------------------------------- other places
def stairwell(f):
    c = f.c
    c.drawColor(world.col(C.LINE_BG))
    pool_of_light(c, (960, 200), 700, C.LINE_WARM, 0.10)
    world.bulb(c, 960, 160, r=260, a=0.6)
    c.drawLine(940, 130, 980, 130, P(C.LINE_INK, stroke=3))
    for back in (1, 0):                                       # a flight behind (the floor below), then his flight
        dy = 300 * back
        x = 0
        while x < 1900:
            y = stair_y(x) + dy
            c.drawLine(x, y, x + 60, y, P(C.LINE_INK, 0.45 if back else 1.0, stroke=3))
            c.drawLine(x + 60, y, x + 60, stair_y(x + 60) + dy, P(C.LINE_INK, 0.45 if back else 1.0, stroke=3))
            x += 60
    c.drawLine(0, stair_y(0) - 120, 1900, stair_y(1900) - 120, P(C.LINE_INK, 0.6, stroke=4))      # the rail


def stair_y(x):
    """The tread under x (60 px steps)."""
    return 300 + (int(x // 60) * 60) * 0.34


def lobby(f):
    c = f.c
    c.drawColor(world.col(C.LINE_BG))
    pool_of_light(c, (1000, 300), 900, C.LINE_SKY_DAY, 0.10)
    c.drawLine(700, 220, 1300, 220, P(C.LINE_LIGHT_GREY, 0.8, stroke=6))      # the strip light
    floor_line(c)
    for r_ in range(4):
        for k in range(6):
            bx, by = 700 + k * 100, 380 + r_ * 80
            lined(c, R(bx, by, 92, 72), r=3, fill=C.LINE_PROP_DARK)
            c.drawRect(R(bx + 30, by + 30, 32, 6), P(C.LINE_INK))


HINGE = (1000, 668)              # the hanging mailbox door's loose hinge (bottom row, kneeling height)


def hanging_door(c, fixed, swing=0.0, lift=0.0):
    """The squeaky mailbox door: hanging off one hinge until it is taped (lift: pushed up shut by a hand);
    then it swings true on the tape."""
    ang = -55 * swing if fixed else 28 * (1 - lift) + 4 * math.sin(1.0)
    c.save()
    c.rotate(ang, 1000, 620)
    lined(c, R(1000, 620, 92, 72), r=3, fill=C.LINE_PROP)
    c.restore()


def street(f):
    c, T = f.c, TT(f)
    c.drawColor(world.col(C.LINE_BG))
    pool_of_light(c, (1200, 560), 800, C.LINE_SKY_DAY, 0.12)
    floor_line(c)
    lined(c, R(150, 300, 700, 560), r=4, fill=C.LINE_FILL)              # the hardware shop
    for k in range(14):
        c.drawLine(190, 420 + k * 30, 810, 420 + k * 30, P(C.LINE_INK, 0.7, stroke=2))   # its shutter
    c.drawRect(R(380, 560, 240, 110), P(C.LINE_PAPER, 0.9))
    world.text(c, "CLOSED", 500, 606, 34, h=C.STICK_CONTOUR, align="center")
    world.text(c, "STORM", 500, 650, 34, h=C.STICK_CONTOUR, align="center")
    world.text(c, "HARDWARE", 500, 360, 40, h=C.LINE_INK, align="center")
    lined(c, R(900, 260, 700, 600), r=4, fill=C.LINE_FILL)              # the cafe
    c.drawRect(R(980, 420, 420, 260), P(C.LINE_FILL_COOL))
    c.drawRect(R(980, 420, 420, 260), P(C.LINE_INK, stroke=3))
    lined(c, R(1430, 420, 120, 440), r=4)                                # its door
    lined(c, R(1060, FLOOR - 110, 90, 110), r=6, fill=C.LINE_PROP_DARK)  # the bin he climbs
    f.solid("bin", (1060, FLOOR - 110, 90, 110))
    for k in range(40):                                                  # rain
        x = (k * 97 + T * 30) % 1900
        y = (k * 53 + T * 900) % 1000
        c.drawLine(x, y, x - 6, y + 34, P(C.LINE_INK, 0.45, stroke=1.6))


BRACKET = (1180, 330)


def cafe_sign(c, T, fixed, clamp_on=False):
    """The sign on its bracket: swinging and banging from one bracket until the clamp holds it."""
    swing = 0.0 if fixed else 14 * math.sin(T * 3.4)
    c.save()
    c.rotate(swing, BRACKET[0], BRACKET[1])
    c.drawLine(BRACKET[0], BRACKET[1], BRACKET[0] + 60, BRACKET[1], P(C.LINE_INK, stroke=6))
    lined(c, R(BRACKET[0] - 20, BRACKET[1] + 10, 220, 80), r=6, fill=C.LINE_PROP)
    world.text(c, "CAFE", BRACKET[0] + 90, BRACKET[1] + 66, 40, h=C.LINE_LIGHT_GREY, align="center")
    c.restore()
    if fixed or clamp_on:                                      # the brass clamp, on from the moment it is fitted
        c.drawRoundRect(R(BRACKET[0] - 14, BRACKET[1] - 12, 34, 30), 6, 6, P(C.FMM_BRASS))
        c.drawLine(BRACKET[0] + 20, BRACKET[1] + 3, BRACKET[0] + 34, BRACKET[1] + 3, P(C.FMM_BRASS, stroke=5))   # its screw


def hallway(f, light=1.0):
    c = f.c
    c.drawColor(world.col(C.LINE_BG))
    pool_of_light(c, (900, 240), 800, C.LINE_WARM, 0.12 * light)
    world.bulb(c, 900, 200, r=240, a=0.5 * light)
    floor_line(c)
    for dx in (250, 1150):
        lined(c, R(dx, 360, 170, 500), r=6)
        c.drawCircle(dx + 24, 640, 7, P(C.LINE_INK))
    lined(c, R(NB_LATCH[0] - 14, NB_LATCH[1] - 34, 28, 68), r=5, fill=C.LINE_PROP)   # the neighbour's lock plate
    c.drawCircle(NB_LATCH[0], NB_LATCH[1] - 8, 6, P(C.LINE_INK))
    c.drawRect(R(NB_LATCH[0] - 2.5, NB_LATCH[1] - 6, 5, 18), P(C.LINE_INK))
    c.drawRect(R(1500, 560, 30, 40), P(C.LINE_INK, stroke=2))           # the timer switch


NB_LATCH = (1174, 640)


# ----------------------------------------------------------------- scenes
def s1(f):
    """A drop on his head; the pipe, the drawings; the kit, each tool match-cut to its fault; a squeak; he bolts."""
    i, ts, u = shot(f)
    t = f.time()
    tools, notes = kit_state(f)
    if i == 2:                                               # the insert: tool, then its fault, three times
        pairs = [("tape", CRACK, ev(f, "the tape in")), ("clamp", JOINT, ev(f, "the clamp")),
                 ("wrench", VALVE, ev(f, "the wrench, match"))]
        name, fault, t0 = [p for p in pairs if t >= p[2] - 1e-6][-1]
        if t < t0 + 0.7:
            uu = win(t, t0, t0 + 0.7)
            kit_insert(f, tools, notes, push=0.02, hilite=name, u=uu)
            reach = win(t, t0, t0 + 0.35)                    # his finger comes in and lands on the tool
            tgt = INSERT_AT[name]
            side = 1 if tgt[0] < 960 else -1
            kit_hand(f, uu, lerp((tgt[0] - side * 260, tgt[1] + 220), tgt, reach), push=0.02, touching=reach >= 1)
        else:
            cam(f, fault[0], fault[1] + 10, 3.4, win(t, t0 + 0.7, t0 + 1.4), 0.04)
            with f.layer(1.0):
                flat(f)
                pool_of_light(f.c, (fault[0], fault[1] + 10), 240, C.LINE_SKY_DAY, 0.22)   # the fault, lit
                faults(f.c, TT(f))
                ghost_tool(f.c, name, fault, a=0.85 * win(t, t0 + 0.7, t0 + 0.9) * (1 - 0.6 * win(t, t0 + 1.0, t0 + 1.3)))
        return
    cam(f, *{0: (820, 470, 2.4), 1: (880, 520, 1.5), 3: (1000, 540, 1.0)}[i], u, push_of(f, i))
    bolt = ev(f, "he snaps the kit shut")
    squeak = ev(f, "a squeak echoes")
    up = ev(f, "a squeak echoes") + 0.3                         # he gets up off the stool on the squeak
    with f.layer(1.0):
        flat(f, papers="spread", drip=False)
        anchor_voice(f)
        hitt = ev(f, "it hits his head")
        lined(f.c, R(STOOL[0] - 40, STOOL[1], 80, 14), r=4)          # the stool
        for lx in (STOOL[0] - 30, STOOL[0] + 30):
            f.c.drawLine(lx, STOOL[1] + 14, lx, FLOOR, P(C.LINE_INK, stroke=4))
        f.solid("stool", (STOOL[0] - 40, STOOL[1], 80, 14))
        expr = blend(blend(X(brow=0.5, raise_=0.5, lid=0.0, mouth=-0.1), FIRM, win(t, 1.0, 2.4)), BRISK,
                     win(t, squeak, squeak + 0.4))
        look = (0.3, -1.0) if hitt < t < squeak else ((1.0, 0.1) if t >= squeak else (1.0, 0.8))
        flinch = math.exp(-((t - hitt - 0.12) / 0.16) ** 2) if t > hitt - 0.1 else 0.0
        if flinch > 0.05:                                        # the drop: eyes screwed shut, head ducked
            expr = blend(expr, X(brow=-0.6, lid=0.95, mouth=-0.4, open=0.0), flinch)
        if t < up:
            p = Pose(hip=(STOOL[0], STOOL[1] - 4 + 1.2 * math.sin(t * 0.8)), facing=1, sitting=True, expr=expr,
                     lean=0.22 + 0.02 * math.sin(t * 0.7) + 0.08 * flinch, look=look)
            p.head_tilt = 0.25 * flinch
            p.foot_near, p.foot_far = seated(p.hip, FLOOR, 1)
        else:
            x = STOOL[0] + 30 + 740 * win(t, bolt + 0.3, 10.0)
            walking = 1.0 if t > bolt + 0.3 else 0.0
            p = stand_pose(x, t, expr, walk=walking, look=look, lean=0.04 + 0.1 * walking)
        hd = head_of(HERO, p, t)
        if t < bolt:                                             # the kit on the desk, open; his hands on it
            kit = Kit(*S1_KIT, open_=1.0 - win(t, bolt - 0.3, bolt))
            kit.draw(f.c, tools, notes)
            if t > up:
                touch = {"hand_near": kit.grip("lid")}
            else:                                                # the pencil: small strokes on the drawing till the hit
                stroke = 16 * math.sin(t * 9) * (t < hitt) + 6 * math.sin(t * 0.6)
                pen = (STOOL[0] + 110 + stroke, DESK[1] - 6)
                f.c.drawLine(pen[0] - 6, pen[1] - 34, pen[0] + 4, pen[1] + 2, P(C.LINE_HAND_INK, stroke=4))
                touch = {"hand_near": pen}
            f.character(HERO, p, touch=touch)
        else:
            hand = carry_point(HERO, p, t)
            Kit(hand[0], hand[1] + (Kit.H + 26), open_=0.0).draw(f.c, tools, notes)
            f.character(HERO, p, touch={"hand_far": hand})
        # the drop, drawn in front of him: from the crack onto the top of his head
        if t < hitt + 0.4:                                       # straight down from the crack to his scalp
            dx = min(abs(CRACK[0] - hd[0]), C.HEAD_R * 0.8)
            top = hd[1] - math.sqrt(C.HEAD_R ** 2 - dx ** 2)
            if t < hitt:
                yy = CRACK[1] + (top - 8 - CRACK[1]) * win(t, -0.05, hitt)
                drop(f.c, CRACK[0], yy, 11, P(C.LINE_LIGHT_GREY))
            else:
                for k in (-1, 1):
                    f.c.drawCircle(CRACK[0] + k * 22 * win(t, hitt, hitt + 0.3), top - 4, 5, P(C.LINE_LIGHT_GREY))
        elif t >= up:
            yy, uu = drop_y(t, 1.4, CRACK[1], DESK[1] - 4)
            drop(f.c, CRACK[0], yy, 9, P(C.LINE_LIGHT_GREY))


def ghost_tool(c, name, at, a=0.85):
    """The match-cut: the tool's outline from the insert, landing on its fault in pale line, then thinning away."""
    p = P(C.LINE_LIGHT_GREY, a, stroke=3)
    x, y = at
    if name == "tape":
        c.drawCircle(x, y, 34, p)
    elif name == "clamp":
        c.drawArc(R(x - 36, y - 36, 72, 72), 120, 300, False, p)
    else:
        c.drawLine(x - 60, y + 60, x - 10, y + 10, p)
        c.drawCircle(x, y, 18, p)


def s2(f):
    """Down the stairwell two at a time, the kit swinging; the squeak louder each floor."""
    i, ts, u = shot(f)
    t = f.time()
    tools, notes = kit_state(f)
    x = 360 + 900 * clamp(t / 4.0)
    cam(f, *({0: (960, 520, 1.0), 1: (x + 40, stair_y(x) - 170, 2.0)}[i]), u, push_of(f, i))
    with f.layer(1.0):
        stairwell(f)
        fy = stair_y(x)
        p = stand_pose(x, t, BRISK, walk=1.0, lean=0.12, look=(1, 0.5), floor_y=fy + 172 - 172)
        st = 30 * math.sin(t * 6)
        p.foot_near = (x + 14 + st, stair_y(x + 14 + st))
        p.foot_far = (x - 12 - st, stair_y(x - 12 - st))
        low = max(p.foot_near[1], p.foot_far[1])                 # the hip rides over the lower foot's tread
        p.hip = (x, low - 176 + 4 * abs(math.sin(t * 6)))
        hand = carry_point(HERO, p, t)
        swing = 0.15 * math.sin(t * 6)
        Kit(hand[0], hand[1] + (Kit.H + 26), tilt=swing).draw(f.c, tools, notes)
        f.character(HERO, p, touch={"hand_far": hand})
    ov = f.scene.get("title_overlay")                            # the intro: the title rides over the stairs, never stops
    if ov:
        tt = TT(f) - ov["t"]
        a = clamp(tt / 0.25) * clamp((ov["dur"] - tt) / 0.4)
        if a > 0:
            f.c.drawRect(R(-2000, -2000, C.W + 4000, C.H + 4000), P(C.LINE_BG, 0.55 * a))
            world.text(f.c, f.film.tl["title"], C.W / 2, C.H / 2 + 40, 140, a=a, align="center")


def s3(f):
    """The lobby: the mailbox door hangs and squeaks; he kneels, tapes the hinge with the whole roll; the nod; a note."""
    i, ts, u = shot(f)
    t = f.time()
    tools, notes = kit_state(f)
    kneel, roll, holds = ev(f, "he kneels"), ev(f, "the whole roll"), ev(f, "it holds")
    nod, note = ev(f, "the neighbour's nod"), ev(f, "a 'thank you!' note")
    if i == 3:                                                   # the close: the kit held open, the note going in
        hk = held_kit(HERO, kneel_pose(920, t, GLOW, lean=0.3, look=(1, 0.3)), t)[1]
        cam(f, hk.x + 40, hk.y - Kit.H, 3.0, u, push_of(f, i))
    else:
        cam(f, *{0: (1060, 600, 1.6), 1: (1000, 745, 4.0), 2: (1060, 520, 1.9)}[i], u, push_of(f, i))
    with f.layer(1.0):
        lobby(f)
        fixed = t >= holds
        shut = nod                                               # the test: it swings open and clicks shut on the nod
        lift = win(t, 0.05, 0.3) * (1 - win(t, 0.4, 0.5))     # the neighbour pushes it shut; it drops back, squeaking
        hanging_door(f.c, fixed, swing=win(t, holds + 0.2, holds + 0.6) * (1 - win(t, shut - 0.4, shut)), lift=lift)
        if t >= roll:                                            # the tape round the hinge, turn on turn
            turns = int(10 * clamp((t - roll) / (holds - roll)))
            for k in range(turns):
                f.c.drawLine(992, 650 + k * 3, 1012, 650 + k * 3, P(C.LINE_SMUDGE, stroke=5))
        nx = 1140 + 90 * win(t, 0.8, 1.4)                        # at the door, then a step back to make room
        np_ = stand_pose(nx, t, blend(blend(PULLED, STUNG, win(t, 0.45, 0.7)), SMILE, win(t, nod, nod + 0.5)), facing=-1,
                         walk=1.0 if 0.8 < t < 1.4 else 0.0, look=(-1, 0.4 + 0.3 * (t < nod)))
        np_.head_tilt = 0.1 * math.exp(-((t - nod - 0.3) / 0.25) ** 2)      # the nod
        ntouch = {}
        if t < 0.55:                                             # their hand on the door's free corner
            a = math.radians(28 * (1 - lift) + 4 * math.sin(1.0))
            ntouch["hand_near"] = aim(MAILER, np_, t, (1000 + 90 * math.cos(a), 620 + 90 * math.sin(a)))
        kit = Kit(1080, FLOOR, open_=win(t, kneel, kneel + 0.4))
        if t < kneel:
            hx = 860 + 60 * win(t, 0.0, kneel)
            p = stand_pose(hx, t, BRISK, walk=1.0 if t < kneel - 0.2 else 0.0, look=(1, 0.2))
            hand = carry_point(HERO, p, t)
            Kit(hand[0], hand[1] + Kit.H + 26).draw(f.c, tools, notes)
            f.character(MAILER, np_, touch=ntouch)
            f.character(HERO, p, touch={"hand_far": hand})
        else:
            p = kneel_pose(920, t, blend(FIRM, GLOW, win(t, nod, nod + 0.5)), lean=0.3, look=(1, 0.3))
            touch = {}
            if roll - 0.4 <= t < holds:                          # both hands at the hinge, winding the roll
                wobble = 6 * math.sin(t * 9)
                rp = (HINGE[0] + 4 + 10 * math.cos(t * 9), HINGE[1] - 14 + wobble)
                left = 1 - clamp((t - roll) / (holds - roll))   # the roll shrinks as it goes on
                f.c.drawLine(rp[0], rp[1], HINGE[0] - 4, HINGE[1] - 8, P(C.LINE_SMUDGE, stroke=6))
                f.c.drawCircle(rp[0] + 14, rp[1] - 10, 10 + 14 * left, P(C.LINE_SMUDGE))
                f.c.drawCircle(rp[0] + 14, rp[1] - 10, 8, P(C.LINE_FILL))
                touch = {"hand_near": rp, "hand_far": (HINGE[0] - 6, HINGE[1] + 8)}
            if t >= nod - 0.2:                                   # he holds the kit up open; the note goes in the lid
                hand, kit = held_kit(HERO, p, t)
                touch["hand_near"] = hand
                if note - 1.2 <= t < note + 0.3:                 # the note, carried from their chest into the lid
                    k = MAILER.skeleton(np_, t)
                    chest = (k["sh"][0] - 36, k["sh"][1] + 50)
                    nh = aim(MAILER, np_, t, lerp(chest, kit.grip("lid"), win(t, note - 0.9, note)))         # lands on its paper slap
                    ntouch["hand_near"] = nh
            kit.draw(f.c, tools, notes)
            f.character(MAILER, np_, touch=ntouch)
            if note - 1.2 <= t < note:
                f.c.save()
                f.c.rotate(-8, nh[0], nh[1])
                f.c.drawRect(R(nh[0] - 18, nh[1] - 30, 36, 28), P(C.FMM_NOTE))
                f.c.drawLine(nh[0] - 12, nh[1] - 18, nh[0] + 12, nh[1] - 18, P(C.LINE_HAND_INK, stroke=2))
                f.c.restore()
            f.character(HERO, p, touch=touch)


def s4(f):
    """Home: water on the desk, the mug spilling; he opens the kit for tape: the tape cutout is empty."""
    i, ts, u = shot(f)
    t = f.time()
    tools, notes = kit_state(f)
    opens, empty = ev(f, "he opens the kit"), ev(f, "the tape cutout")
    if i == 2:
        kit_insert(f, tools, notes, push=push_of(f, i), u=u, hilite="tape" if t > empty else None)
        reach = win(t, empty - 0.5, empty) * (1 - win(t, empty + 1.4, empty + 1.9))     # his finger finds the empty cutout
        if reach > 0:
            kit_hand(f, u, lerp((360, 900), INSERT_AT["tape_rim"], reach), push=push_of(f, i), touching=reach >= 1)
        return
    cam(f, *{0: (1000, 540, 1.0), 1: (CRACK[0], DESK[1] - 80, 3.2), 3: (900, 500, 1.6)}[i], u, push_of(f, i))
    with f.layer(1.0):
        flat(f, papers="spread", mug=True)
        x = 1500 - 560 * win(t, 0.0, 1.8)
        p = stand_pose(x, t, blend(BRISK, STUNG, win(t, empty, empty + 0.6)), walk=1.0 if t < 1.8 else 0.0,
                       facing=-1 if t < 1.8 else 1, look=(-1, 0.2) if t < 3.0 else (0.3, -0.8 if i == 3 else 0.6))
        if t < opens - 0.6:
            hand = carry_point(HERO, p, t)
            Kit(hand[0], hand[1] + Kit.H + 26).draw(f.c, tools, notes)
            f.character(HERO, p, touch={"hand_far": hand})
        else:
            kit = Kit(*DESK_KIT, open_=win(t, opens - 0.3, opens + 0.1))
            kit.draw(f.c, tools, notes)
            f.character(HERO, p, touch={"hand_near": kit.grip("lid")})


def s5(f):
    """He decides: drawings to the dry end, sleeves up, on his knees at the valve; stiff by hand; the wrench."""
    i, ts, u = shot(f)
    t = f.time()
    tools, notes = kit_state(f)
    knees, stiff, wrench = ev(f, "sleeves up"), ev(f, "the valve: stiff"), ev(f, "his hand closes")
    if i == 2:                                                   # his hand closes on the wrench and draws it out
        pu = push_of(f, i)
        kit_insert(f, [x for x in tools if x != "wrench"], notes, push=pu, u=u, hilite="wrench" if t > wrench + 0.3 else None)
        grip = (1300, 705)
        reach = win(t, wrench - 0.9, wrench)
        out = win(t, wrench + 0.3, wrench + 1.3)
        hand = lerp(lerp((1700, 980), grip, reach), (1480, 120), out)
        held = lerp(grip, (1480, 120), out)                       # the wrench stays in its cutout till he pulls
        dx, dy = held[0] - grip[0], held[1] - grip[1]

        def wr(c):
            c.drawLine(1235 + dx, 840 + dy, 1365 + dx, 570 + dy, P(C.LINE_LIGHT_GREY, stroke=36))
            c.drawCircle(1385 + dx, 540 + dy, 40, P(C.LINE_LIGHT_GREY, stroke=24))
        insert_draw(f.c, pu, u, wr)
        kit_hand(f, u, hand, push=pu, touching=reach >= 1)
        return
    cam(f, *{0: (960, 520, 1.4), 1: (VALVE[0] - 60, VALVE[1] - 100, 2.4)}[i], u, push_of(f, i))
    with f.layer(1.0):
        flat(f, papers="spread" if t < 1.0 else "aside")
        kit = Kit(VALVE[0] - 230, FLOOR, open_=1.0)
        if t < knees:
            p = stand_pose(780, t, FIRM, look=(-1 if t < 1.2 else 1, 0.6), facing=1)
            kit = Kit(*DESK_KIT, open_=1.0)
            kit.draw(f.c, tools, notes)
            touch = {"hand_near": (700 - 100 * win(t, 0.1, 1.0), DESK[1] - 8)} if t < 1.2 else {}
            f.character(HERO, p, touch=touch)
        else:
            kit.draw(f.c, tools, notes)
            p = low_kneel_pose(VALVE[0] - 110, t, blend(FIRM, STRAIN, win(t, stiff, stiff + 0.4)), lean=0.3, look=(1, 0.4))
            strain = 3 * math.sin(t * 14) * win(t, stiff, stiff + 0.3)
            touch = {"hand_near": (VALVE[0] - 30, VALVE[1] - 8 + strain)}
            if t < stiff:
                touch["hand_far"] = (VALVE[0] - 26, VALVE[1] + 22)
            f.character(HERO, p, touch=touch)


def s6(f):
    """The hiss; a bang outside; he looks from the wrench to the window; puts it back, shuts the kit, goes."""
    i, ts, u = shot(f)
    t = f.time()
    tools, notes = kit_state(f)
    bang, back, gone = ev(f, "a bang outside"), ev(f, "relapse:"), ev(f, "the door closes")
    cam(f, *{0: (VALVE[0] - 100, VALVE[1] - 120, 2.8), 1: (VALVE[0] - 150, 700, 2.0), 2: (1000, 540, 1.0)}[i], u,
        push_of(f, i))
    with f.layer(1.0):
        flat(f, papers="aside", door_open=1.0 if t > gone - 0.6 else 0.0)
        anchor_voice(f)
        kit = Kit(VALVE[0] - 230, FLOOR, open_=1.0 - win(t, back + 0.4, back + 0.8))
        if t < back + 1.0:
            kit.draw(f.c, tools, notes)
            p = low_kneel_pose(VALVE[0] - 110, t, blend(STRAIN, PULLED, win(t, bang, bang + 0.4)), lean=0.3,
                           look=(-1.0, -0.2) if bang < t < back else (1, 0.4))
            hand_wrench = lerp((VALVE[0] - 60, VALVE[1] - 10), (kit.x + 40, kit.y - Kit.H), win(t, back - 0.2, back + 0.3))
            if t < back + 0.4:
                f.c.drawLine(hand_wrench[0] - 30, hand_wrench[1] + 30, hand_wrench[0] + 20, hand_wrench[1] - 20,
                             P(C.LINE_LIGHT_GREY, stroke=9))
                f.character(HERO, p, touch={"hand_near": hand_wrench})
            else:
                f.character(HERO, p, touch={"hand_near": kit.grip("lid")})
        else:
            x = VALVE[0] - 120 + 300 * win(t, back + 1.0, gone)
            p = stand_pose(x, t, PULLED, walk=1.0, look=(1, 0.2))
            hand = carry_point(HERO, p, t)
            Kit(hand[0], hand[1] + Kit.H + 26).draw(f.c, tools, notes)
            f.character(HERO, p, touch={"hand_far": hand})


def s7(f):
    """The cafe street: the sign banging; next door CLOSED, STORM; he climbs the bin, clamps the bracket; thumbs-up."""
    i, ts, u = shot(f)
    t = f.time()
    tools, notes = kit_state(f)
    climb, clamp_t, tight = ev(f, "he climbs"), ev(f, "the brass clamp"), ev(f, "cranked tight")
    thumbs, note = ev(f, "the owner's thumbs"), ev(f, "a napkin note")
    if i == 3:                                                   # the close: the kit held open, the napkin going in
        hk = held_kit(HERO, stand_pose(1130, t, GLOW, look=(1, 0.1)), t)[1]
        cam(f, hk.x + 50, hk.y - Kit.H, 2.8, u, push_of(f, i))
    else:
        cam(f, *{0: (900, 520, 1.0), 1: (BRACKET[0] - 60, BRACKET[1] + 10, 3.2), 2: (1150, 520, 1.6)}[i], u, push_of(f, i))
    with f.layer(1.0):
        street(f)
        cafe_sign(f.c, TT(f), t >= tight, clamp_on=t >= clamp_t)
        on_bin = climb + 0.6 <= t < thumbs - 0.4
        kit = Kit(980, FLOOR, open_=1.0 if t >= climb - 0.4 else 0.0)
        back = win(t, climb - 0.2, climb + 0.4) * (1 - win(t, thumbs - 1.0, thumbs - 0.4))    # out of his way, then back
        ox = 1380 + 120 * back
        moving = (climb - 0.2 < t < climb + 0.4) or (thumbs - 1.0 < t < thumbs - 0.4)
        op = stand_pose(ox, t, blend(PULLED, SMILE, win(t, thumbs, thumbs + 0.4)), facing=-1, walk=1.0 if moving else 0.0,
                        look=(-1, -0.6 if t < tight else 0.1))
        otouch = {}
        thumb_at = None
        if thumbs <= t < note - 1.2:
            k = OWNER.skeleton(op, t)
            op.hand_near = (k["sh"][0] - 72, k["sh"][1] + 34)              # the thumbs-up, held out at chest height
            thumb_at = op.hand_near
        if t < climb - 0.4:
            x = 600 + 380 * win(t, 0.0, climb - 0.6)
            p = stand_pose(x, t, BRISK, walk=1.0, look=(1, -0.6))
            hand = carry_point(HERO, p, t)
            Kit(hand[0], hand[1] + Kit.H + 26).draw(f.c, tools, notes)
            f.character(OWNER, op, touch=otouch)
            f.character(HERO, p, touch={"hand_far": hand})
            return
        if t < thumbs:
            kit.draw(f.c, tools, notes)
        if on_bin:
            p = stand_pose(1105, t, FIRM, floor_y=FLOOR - 110, look=(1, -1.0), lean=0.0)
            crank = 6 * math.sin(t * 8) * win(t, clamp_t, clamp_t + 0.3) * (1 - win(t, tight, tight + 0.2))
            touch = {"hand_near": aim(HERO, p, t, (BRACKET[0] - 6, BRACKET[1] + 6 + crank))}
            f.character(OWNER, op, touch=otouch)
            f.character(HERO, p, touch=touch)
        else:
            p = stand_pose(1130, t, blend(FIRM, GLOW, win(t, thumbs, thumbs + 0.5)), look=(1, 0.1))
            touch = {}
            if t >= thumbs:                                      # he holds the kit up; the napkin goes in the lid
                hand, hk = held_kit(HERO, p, t)
                touch["hand_near"] = hand
                hk.draw(f.c, tools, notes)
                if note - 1.2 <= t < note + 0.3:                 # the napkin, from their chest into the lid
                    k = OWNER.skeleton(op, t)
                    chest = (k["sh"][0] - 36, k["sh"][1] + 50)
                    nh = aim(OWNER, op, t, lerp(chest, hk.grip("note1"), win(t, note - 0.9, note)))         # lands on its paper slap
                    otouch["hand_near"] = nh
            f.character(OWNER, op, touch=otouch)
            if thumb_at is not None:                             # the thumb, up
                f.c.drawRoundRect(R(thumb_at[0] - 7, thumb_at[1] - 44, 14, 38), 7, 7, P(C.STICK_CREAM))
                f.c.drawRoundRect(R(thumb_at[0] - 7, thumb_at[1] - 44, 14, 38), 7, 7, P(C.STICK_CONTOUR, stroke=3))
            if note - 1.2 <= t < note and t >= thumbs:
                carried_note(f.c, nh)
            f.character(HERO, p, touch=touch)


def s8(f):
    """Evening: the floor squelches; he shakes the kit: hollow; the open kit holds only the wrench."""
    i, ts, u = shot(f)
    t = f.time()
    tools, notes = kit_state(f)
    shake = ev(f, "he shakes the kit")
    if i == 2:
        kit_insert(f, tools, notes, push=push_of(f, i), u=u, hilite="clamp")
        reach = win(ts, 0.3, 0.8)                                # his finger finds the empty clamp cutout
        kit_hand(f, u, lerp((420, 1000), INSERT_AT["clamp_rim"], reach), push=push_of(f, i), touching=reach >= 1)
        return
    cam(f, *{0: (VALVE[0] + 40, FLOOR - 70, 3.0), 1: (1150, 560, 1.8)}[i], u, push_of(f, i))
    with f.layer(1.0):
        flat(f, papers="aside")
        x = 1440 - 170 * win(t, 0.0, 1.6)
        p = stand_pose(x, t, blend(NEUTRAL, STUNG, win(t, shake, shake + 0.5)), walk=1.0 if t < 1.6 else 0.0,
                       facing=-1, look=(-1, 0.6))
        if i == 0:                                               # the squelch: rings and flicks round the shoe
            for foot in (p.foot_near, p.foot_far):
                if abs(foot[0] - VALVE[0]) < 200:
                    for k in range(2):
                        r = 20 + 50 * ((t * 1.6 + k * 0.5) % 1.0)
                        f.c.drawOval(R(foot[0] - r, FLOOR - r * 0.18, 2 * r, r * 0.36),
                                     P(C.LINE_LIGHT_GREY, 0.7 * (1 - (r - 20) / 50), stroke=2.5))
                    for k in (-1, 1):
                        f.c.drawCircle(foot[0] + k * (18 + 10 * math.sin(t * 7)), FLOOR - 16 - 8 * abs(math.sin(t * 7)), 3.5,
                                       P(C.LINE_LIGHT_GREY, 0.8))
        k = HERO.skeleton(p, t)
        jig = 14 * math.sin(t * 18) * (shake <= t < shake + 1.2)
        hold = (k["sh"][0] - 60, k["sh"][1] + 40 + jig)
        kit = Kit(hold[0], hold[1] + Kit.H + 26, tilt=0.1 * math.sin(t * 18) * (shake <= t < shake + 1.2))
        kit.draw(f.c, tools, notes)
        f.character(HERO, p, touch={"hand_near": hold})


def s9(f):
    """Towels; the notes on the lid; a drop on a note, he wipes the note; the plaster blisters; a thump; he goes."""
    i, ts, u = shot(f)
    t = f.time()
    tools, notes = kit_state(f)
    wipe, thump, takes = ev(f, "he wipes the note"), ev(f, "a rattle and a thump"), ev(f, "he takes the kit")
    dl, blis = ev(f, "a drop lands"), ev(f, "the plaster blisters")
    cam(f, *{0: (760, 640, 1.8), 1: (735, 700, 3.0), 2: (790, 560, 1.9), 3: (900, 560, 1.6)}[i], u, push_of(f, i))
    with f.layer(1.0):
        flat(f, papers="aside")
        anchor_voice(f)
        for k in range(3):                                   # towels on the floor
            f.c.drawRoundRect(R(560 + k * 140, FLOOR - 10, 110, 14), 6, 6, P(C.LINE_CLOTH))
        if t < takes - 0.4:
            look = (1, 0.8) if t < blis else ((0.4, -1.0) if t < thump else (1, -0.1))
            p = sit_floor_pose(640, t, blend(blend(QUIET, PULLED, win(t, blis, blis + 0.3)), PULLED, win(t, thump, thump + 0.3)),
                               look=look)
            kit = Kit(770, FLOOR - 40, open_=1.0, scale=0.8)
            kit.draw(f.c, tools, notes)
            nx, ny = kit.x - Kit.W * 0.4 * 0.8 + 14 * 0.8 + 18, kit.y - Kit.H * 0.8 - Kit.H * 0.8 * 0.95 + 26
            if dl - 0.6 <= t < dl:                               # a drop falls onto the first note
                drop(f.c, nx, ny - 160 * (1 - win(t, dl - 0.6, dl)), 6, P(C.LINE_LIGHT_GREY))
            elif dl <= t < wipe + 0.6:                           # the wet spot, until he wipes it
                f.c.drawOval(R(nx - 12, ny - 4, 24, 10), P(C.LINE_SKY_DAWN, 0.8 * (1 - win(t, wipe, wipe + 0.6))))
            kn = knee_of(HERO, p, t, p.foot_near)                  # at rest: near hand on the raised knee, far hand
            touch = {"hand_near": aim(HERO, p, t, (kn[0], kn[1] - 10))}   # far hand at his hip, behind him
            p.hand_far = within_reach(HERO, p, t, (p.hip[0] + 14, p.hip[1] - 8), side="hand_far")
            if wipe <= t < wipe + 1.2:
                touch["hand_near"] = (nx + 12 * math.sin(t * 10), ny + 8)          # wiping the note, not the pipe
            f.character(HERO, p, touch=touch)
        else:
            x = 760 + 500 * win(t, takes, 14.0)
            p = stand_pose(x, t, PULLED, walk=1.0, look=(1, 0.2))
            hand = carry_point(HERO, p, t)
            Kit(hand[0], hand[1] + Kit.H + 26).draw(f.c, tools, notes)
            f.character(HERO, p, touch={"hand_far": hand})


def s10(f):
    """The hallway, 11:40 p.m.: the suitcase neighbour's jammed lock; the wrench works it; he gives them the wrench."""
    i, ts, u = shot(f)
    t = f.time()
    tools, notes = kit_state(f)
    works, click, gives, note, go = (ev(f, "the wrench in the latch"), ev(f, "click: it locks"),
                                     ev(f, "he gives them the wrench"), ev(f, "a note: LIFESAVER"),
                                     ev(f, "they go, with the wrench"))
    cam(f, *{0: (960, 540, 1.0), 1: (1170, 610, 2.2), 2: (1150, 600, 2.2), 3: (960, 540, 1.0)}[i], u,
        push_of(f, i))
    with f.layer(1.0):
        hallway(f)
        lined(f.c, R(1300, FLOOR - 120, 80, 120), r=8, fill=C.LINE_PROP)             # the suitcase
        tx = 1290 + 650 * win(t, go, go + 2.0)
        tp = stand_pose(tx, t, blend(PULLED, SMILE, win(t, click, click + 0.4)), facing=-1,
                        walk=1.0 if t > go else 0.0, look=(-1, 0.2))
        ttouch = {}
        wrench_with = "him"
        if t >= gives + 0.4:
            wrench_with = "them"
        kit = Kit(900, FLOOR, open_=1.0)
        hp = stand_pose(1080, t, blend(FIRM, GLOW, win(t, click, click + 0.5)), look=(1, 0.3))
        htouch = {}
        if note - 0.8 <= t < go + 1.0:                             # he holds the kit up for the note
            hand, kit = held_kit(HERO, hp, t, dy=90)                  # low, so the lid is clear of their face
            htouch["hand_near"] = hand
        kit.draw(f.c, tools, notes)
        if works <= t < gives:
            jig = 5 * math.sin(t * 12) * (t < click)
            htouch["hand_near"] = (NB_LATCH[0] - 4, NB_LATCH[1] + jig)
            f.c.drawLine(NB_LATCH[0] - 40, NB_LATCH[1] + 30, NB_LATCH[0], NB_LATCH[1], P(C.LINE_LIGHT_GREY, stroke=9))
        elif gives <= t < gives + 0.8:                             # the hand-over, between them
            mid = (1184, 630)
            htouch["hand_near"] = mid
            ttouch["hand_near"] = aim(TRAVELLER, tp, t, (mid[0] + 22, mid[1]))
            f.c.drawLine(mid[0] - 30, mid[1] + 20, mid[0] + 30, mid[1] - 20, P(C.LINE_LIGHT_GREY, stroke=9))
        if wrench_with == "them" and t < go + 2.0:
            wp = carry_point(TRAVELLER, tp, t)
            ttouch["hand_far"] = wp
            f.c.drawLine(wp[0], wp[1], wp[0] + 6, wp[1] + 60, P(C.LINE_LIGHT_GREY, stroke=9))
        nh = None
        if note - 1.2 <= t < note + 0.3:                           # the note, from their chest into the lid
            k = TRAVELLER.skeleton(tp, t)
            chest = (k["sh"][0] + 36, k["sh"][1] + 50)
            nh = aim(TRAVELLER, tp, t, lerp(chest, kit.grip("note2"), win(t, note - 0.9, note)))         # lands on its paper slap
            ttouch["hand_near"] = nh
        f.character(TRAVELLER, tp, touch=ttouch)
        if nh is not None and t < note:
            carried_note(f.c, nh)
        f.character(HERO, hp, touch=htouch)


def s11(f):
    """Back inside: water across the whole desk; the drawings soaked; a page tears; the stat card over it."""
    i, ts, u = shot(f)
    t = f.time()
    tools, notes = kit_state(f)
    tears = ev(f, "he lifts a page")
    cam(f, *{0: (1000, 540, 1.0), 1: (830, 500, 2.2), 2: (780, 560, 2.4), 3: (900, 560, 1.7)}[i], u,
        push_of(f, i))
    with f.layer(1.0):
        flat(f, papers="ruined")
        kit = Kit(*DESK_KIT, open_=1.0)
        kit.draw(f.c, tools, notes)
        x = 1500 - 590 * win(t, 0.0, 1.8)
        p = stand_pose(x, t, blend(NEUTRAL, FLAT, win(t, 1.8, 3.0)), walk=1.0 if t < 1.8 else 0.0,
                       facing=-1, look=(-1, 0.7))
        touch = {}
        k = HERO.skeleton(p, t)
        desk_pt, hold = (806, DESK[1] - 8), (k["sh"][0] - 60, k["sh"][1] + 20)
        if tears - 0.8 <= t:                                     # he lifts a page off the wet desk; it tears in two
            lift = win(t, tears, tears + 0.9)
            pg = lerp(desk_pt, hold, lift) if t >= tears else lerp(lerp(hold, desk_pt, 0.5), desk_pt, win(t, tears - 0.8, tears))
            touch["hand_near"] = pg
        f.character(HERO, p, touch=touch)
        if tears <= t:                                           # the page in front of him, so the tear reads
            lift = win(t, tears, tears + 0.9)
            pg = touch["hand_near"]
            f.c.drawRect(R(desk_pt[0] - 90, desk_pt[1] - 4, 70, 5), P(C.LINE_PAPER))                   # the half left behind
            f.c.save()
            f.c.rotate(-70 * lift, pg[0], pg[1])
            f.c.drawRect(R(pg[0] - 10, pg[1] - 6, 70, 8 + 80 * lift), P(C.LINE_PAPER))                 # solid paper
            f.c.drawRect(R(pg[0] - 10, pg[1] - 6, 70, 8 + 80 * lift), P(C.LINE_INK, stroke=2))         # its edge
            f.c.drawLine(pg[0] - 10, pg[1] - 6, pg[0] - 18, pg[1] + 2 + 80 * lift, P(C.LINE_HAND_INK, 0.8, stroke=3))   # the ragged edge
            f.c.drawLine(pg[0] + 10, pg[1] + 10, pg[0] + 40, pg[1] + 30 + 60 * lift, P(C.LINE_HAND_INK, 0.6, stroke=3))  # running ink
            f.c.restore()
    st = f.film.tl["stat_card"]
    if st["t"] <= TT(f) < st["t"] + 3.4:                          # the card, then back to the room
        f.c.drawRect(R(-200, -200, C.W + 400, C.H + 400), P(C.LINE_BG, 0.35 * win(TT(f), st["t"], st["t"] + 0.5)))
        world.stat_card(f.c, st["lines"][0], st["lines"][1], TT(f) - st["t"])


def s12(f):
    """3 a.m.: he mops, wrings, mops; the stream outruns him; the lamp dies; he never looks up."""
    i, ts, u = shot(f)
    t = f.time()
    cam(f, *{0: (960, 540, 1.0), 1: (760, FLOOR - 170, 2.5), 2: (760, 620, 1.8)}[i], u, push_of(f, i))
    with f.layer(1.0):
        flat(f, papers="ruined")
        lined(f.c, R(CRACK[0] - 22, DESK[1] - 46, 44, 46), r=5, fill=C.LINE_PROP)
        cloth = C.mix(C.LINE_CLOTH, C.LINE_LIGHT_GREY, 0.45)
        if i == 1:                                               # he kneels up and wrings the towel out: water pours
            p = kneel_pose(720, t, FLAT, lean=0.15, look=(1, 0.6))
            top, bot = (800, FLOOR - 190), (800, FLOOR - 120)
            tw = 6 * math.sin(t * 6)
            for k in range(5):                                   # the twisted towel between his fists
                y0 = top[1] + k * 14
                f.c.drawLine(top[0] - 14 + tw, y0, top[0] + 14 - tw, y0 + 14, P(cloth, stroke=14))
            for k in range(4):                                   # the water running out of it
                yy = bot[1] + 10 + ((t * 260 + k * 30) % (FLOOR - bot[1] - 10))
                f.c.drawLine(bot[0] + 2, yy, bot[0] + 2, yy + 12, P(C.LINE_LIGHT_GREY, 0.8, stroke=3))
            f.character(HERO, p, touch={"hand_near": aim(HERO, p, t, (top[0] + tw, top[1])),
                                        "hand_far": aim(HERO, p, t, (bot[0] - tw, bot[1]), side="hand_far")})
            return
        x = 700 + 40 * math.sin(t * 2.2)
        p = low_kneel_pose(x, t, FLAT, lean=0.9, look=(1, 1.0))
        root = reach_root(HERO, p, t)
        sw = 30 * math.sin(t * 4.4)
        towel = (root[0] + 70 + sw, FLOOR - 8)
        f.c.drawRoundRect(R(towel[0] - 60, towel[1] - 8, 120, 18), 6, 6, P(cloth))
        f.character(HERO, p, touch={"hand_near": aim(HERO, p, t, towel), "hand_far": aim(HERO, p, t, (towel[0] - 40, towel[1]), side="hand_far")})


def s13(f):
    """5:40 a.m.: a knock; the peephole: a bent umbrella; his hand on the kit's handle."""
    i, ts, u = shot(f)
    t = f.time()
    tools, notes = kit_state(f)
    handle = ev(f, "his hand on the kit")
    if i == 1:                                           # through the peephole: the neighbour, the bent umbrella
        f.c.drawColor(world.col(C.LINE_BG))
        cx, cy = 960, 540
        f.c.save()
        clip = skia.Path()
        clip.addCircle(cx, cy, 380)
        f.c.clipPath(clip, doAntiAlias=True)
        f.c.drawColor(world.col(C.LINE_FILL))
        cam(f, 1000, 520, 2.2, u, 0.0)
        with f.layer(1.0):
            hallway(f, light=0.6)
            up = stand_pose(1000, t, PULLED, facing=-1, look=(-1, 0.1))
            k = UMBRELLA.skeleton(up, t)
            top = (k["sh"][0] - 40, k["sh"][1] - 150)
            f.c.drawLine(top[0], top[1], top[0] + 6, top[1] + 190, P(C.LINE_INK, stroke=5))
            arc = skia.Path()
            arc.moveTo(top[0] - 120, top[1] + 40)
            arc.quadTo(top[0] - 40, top[1] - 60, top[0] + 30, top[1] - 10)
            arc.lineTo(top[0] + 120, top[1] + 70)                # the bent rib
            f.c.drawPath(arc, P(C.LINE_INK, stroke=5))
            f.character(UMBRELLA, up, touch={"hand_near": (top[0] + 6, top[1] + 150)})
        f.c.restore()
        f.c.drawCircle(cx, cy, 380, P(C.STICK_CONTOUR, stroke=30))
        return
    cam(f, *{0: (1000, 520, 1.6), 2: (740, 560, 3.0)}[i], u, push_of(f, i))
    with f.layer(1.0):
        flat(f, papers="ruined")
        p = stand_pose(800, t, blend(FLAT, PULLED, win(t, 0.0, 0.4)), look=(1, 0.0), facing=1)
        kit = Kit(*KIT_LEFT)
        kit.draw(f.c, tools, notes)
        touch = {}
        if t >= handle - 0.4:
            touch["hand_far"] = kit.grip("handle")
        f.character(HERO, p, touch=touch)


def s14(f):
    """Silence. The pipe groans; the crack bulges. His hand stays on the handle."""
    i, ts, u = shot(f)
    t = f.time()
    cam(f, CRACK[0], CRACK[1] + 10, 3.6, u, push_of(f, i))
    with f.layer(1.0):
        flat(f, papers="ruined", drip=False)
        bulge = 1 + 0.4 * win(t, 0.0, 2.0)
        f.c.drawOval(R(CRACK[0] - 30 * bulge, PIPE_Y - 14 * bulge, 60 * bulge, 28 * bulge), P(C.LINE_INK, stroke=3))


def s15(f):
    """The burst. Bare hands on the pipe; the valve out of reach while he holds it; the kit weighs nothing; the notes
    float away."""
    i, ts, u = shot(f)
    t = f.time()
    tools, notes = kit_state(f)
    grips, valve, lifts, swings, floats = (ev(f, "he grips the pipe"), ev(f, "the valve: out of reach"),
                                           ev(f, "his free hand lifts"), ev(f, "the lid swings"), ev(f, "the three notes"))
    if i == 3:                                               # the kit, top down: it lifts too easily, the lid swings,
        kit_insert(f, [], 3, push=push_of(f, i), u=u,           # the three notes peel off and float out of frame
                   lift=-0.6 * win(t, lifts, lifts + 0.4) + 0.6 * win(t, swings, swings + 0.3),
                   notes_drift=win(t, swings + 0.3, floats + 1.2))
        return
    shake = 8 * math.exp(-3 * t) if t < 2 else 0.0
    cam(f, *{0: (960, 520, 1.0), 1: (CRACK[0] + 20, 440, 3.0), 2: (1060, 560, 1.4), 4: (880, 380, 2.8)}[i], u,
        push_of(f, i), shake=shake)
    with f.layer(1.0):
        flat(f, papers="ruined")
        if t < grips - 0.6:
            p = stand_pose(800 + 70 * win(t, 0.3, grips - 0.6), t, SHOCK, walk=1.0 if 0.3 < t < grips - 0.6 else 0.0, facing=-1,
                           look=(-0.6, -1.0))
            Kit(*KIT_LEFT).draw(f.c, tools, notes)
            f.character(HERO, p)
            return
        lifted = win(t, lifts, lifts + 0.4) * (1 - win(t, swings + 0.6, swings + 1.2))
        kit = Kit(KIT_LEFT[0], KIT_LEFT[1] - 50 * lifted, open_=win(t, swings, swings + 0.3))
        kit.draw(f.c, tools, notes)
        p = stand_pose(CRACK[0] + 30, t, blend(blend(SHOCK, STRAIN, win(t, grips, grips + 0.5)), CLEAR,
                                                win(t, floats + 1.0, floats + 2.5)),
                       facing=-1, lean=-0.05, look=(-0.3, -1.0) if t < floats else (-0.6, 0.6))
        tiptoe(p, 10)
        touch = {"hand_near": aim(HERO, p, t, (CRACK[0] - 2, CRACK[1] + 8))}
        if valve - 0.3 <= t < lifts - 0.3:                       # the other hand stretches for the valve: short of it
            k = HERO.skeleton(p, t)
            sh = k["sh"]
            d = (VALVE[0] - sh[0], VALVE[1] - sh[1])
            n = math.hypot(*d)
            p.hand_far = (sh[0] + d[0] / n * 150, sh[1] + d[1] / n * 150 + 3 * math.sin(t * 20))
            touch = {"hand_near": touch["hand_near"]}
            f.character(HERO, p, touch=touch)
            return
        if lifts - 0.3 <= t < swings + 0.2:                      # by reflex his front hand goes for the kit on the desk
            touch = {"hand_far": aim(HERO, p, t, (CRACK[0] + 26, CRACK[1] + 8), side="hand_far"),
                     "hand_near": aim(HERO, p, t, kit.grip("handle") if kit.open < 0.05 else (kit.x - 60, kit.y - Kit.H))}
        elif t >= floats + 1.0:                                  # he looks at his hand on the pipe: the far one holds
            touch = {"hand_far": aim(HERO, p, t, (CRACK[0] + 26, CRACK[1] + 8), side="hand_far")}
        else:
            touch["hand_far"] = aim(HERO, p, t, (CRACK[0] + 26, CRACK[1] + 8), side="hand_far")
        f.character(HERO, p, touch=touch)


def patch(c, wrap=1.0, belt=1.0, strap_from=None):
    """The repair with nothing: a cloth wound round the crack, his belt cinched over it, the buckle catching the light."""
    if wrap > 0:
        w = 84 * wrap
        c.drawRoundRect(R(CRACK[0] - w / 2, PIPE_Y - 19, w, 38), 8, 8, P(C.LINE_CLOTH))
        for k in range(int(4 * wrap)):                         # the turns of cloth
            x = CRACK[0] - w / 2 + 12 + k * 20
            c.drawLine(x, PIPE_Y - 19, x + 10, PIPE_Y + 19, P(C.LINE_INK, 0.45, stroke=2))
    if strap_from is not None and belt < 1:                    # the belt on its way from his waist to the pipe
        end = lerp(strap_from, (CRACK[0], PIPE_Y), belt)
        c.drawLine(strap_from[0], strap_from[1], end[0], end[1], P(C.LINE_HAIR, stroke=9))
    elif belt >= 1:
        c.drawRect(R(CRACK[0] - 7, PIPE_Y - 22, 14, 44), P(C.LINE_HAIR))
        c.drawRect(R(CRACK[0] - 9, PIPE_Y + 8, 18, 12), P(C.LINE_LIGHT_GREY, stroke=2.5))   # the buckle


BESIDE = CRACK[0] + 64                   # where he stands to work on the crack: beside it, his head clear of it


def s16(f):
    """Cloth round the crack, his belt cinched over it, he lets go: it holds; the kit slid under as a catch-tray."""
    i, ts, u = shot(f)
    t = f.time()
    belt, lets, slides = ev(f, "his belt cinched"), ev(f, "he lets go"), ev(f, "he slides the kit")
    cam(f, *{0: (CRACK[0] + 50, CRACK[1] + 50, 2.8), 1: (880, 480, 1.7), 2: (960, 540, 1.0)}[i], u, push_of(f, i))
    with f.layer(1.0):
        flat(f, papers="ruined")
        kx = KIT_LEFT[0] + (CRACK[0] - KIT_LEFT[0]) * win(t, slides, slides + 0.8)     # along the desk, under the leak
        Kit(kx, DESK[1], open_=1.0).draw(f.c, [], 0, wet=win(t, slides + 1.0, 8.0))
        p = tiptoe(stand_pose(BESIDE, t, blend(STRAIN, CLEAR, win(t, lets, lets + 0.6)), facing=-1, lean=-0.05,
                              look=(-0.8, -0.8)), 20)
        hip = HERO.skeleton(p, t)["hip"]
        strap = win(t, belt - 0.8, belt)                         # the belt pulled off and up to the pipe
        patch(f.c, wrap=win(t, 0.0, 1.2), belt=strap, strap_from=(hip[0], hip[1] - 10))
        if t < lets:
            wind = 8 * math.sin(t * 9) * (t < 1.2)               # winding the cloth round
            if belt - 0.8 <= t < belt:                           # the near hand carries the belt end up
                near = lerp((hip[0] - 20, hip[1] - 10), (CRACK[0] - 4, PIPE_Y + 18), strap)
            else:
                near = (CRACK[0] - 24, CRACK[1] + wind)
            touch = {"hand_near": aim(HERO, p, t, near),
                     "hand_far": aim(HERO, p, t, (CRACK[0] + 24, CRACK[1] - wind), side="hand_far")}
            f.character(HERO, p, touch=touch)
        else:
            p = stand_pose(BESIDE + 40, t, CLEAR, facing=-1, lean=0.1, look=(-1, 0.5))
            if slides - 0.6 <= t < slides + 1.0:                 # his hand on the kit's end, drawing it under the leak
                grab = (kx + Kit.W / 2 - 4, DESK[1] - 40)
                k = HERO.skeleton(p, t)
                rest = (k["sh"][0] - 10, DESK[1] - 60)               # in from above the desk
                f.character(HERO, p, touch={"hand_near": aim(HERO, p, t, lerp(rest, grab, win(t, slides - 0.6, slides)))})
            else:
                f.character(HERO, p)


def s17(f):
    """A squeak outside; he turns to the door, his hand rises toward the latch; stops; turns back; the valve, raw hands."""
    i, ts, u = shot(f)
    t = f.time()
    turns, rises, stops, back, strain, gives = (ev(f, "he stands and turns"), ev(f, "his hand rises"), ev(f, "he stops"),
                                                ev(f, "he turns back"), ev(f, "raw hands"), ev(f, "it gives a little"))
    cam(f, *{0: (1300, 520, 1.7), 1: (LATCH[0] - 100, 560, 2.2), 2: (1380, 600, 1.7), 3: (VALVE[0] - 60, VALVE[1] - 70, 2.6)}[i],
        u, push_of(f, i))
    with f.layer(1.0):
        flat(f, papers="ruined")
        patch(f.c)
        Kit(CRACK[0], DESK[1], open_=1.0).draw(f.c, [], 0, wet=0.5)                # the catch-tray, under the leak
        if t < back:
            x = 1180 + 220 * win(t, turns, rises)
            p = stand_pose(x, t, blend(CLEAR, PULLED, win(t, 0.0, 0.5)), walk=1.0 if turns < t < rises else 0.0,
                           look=(1, 0.1))
            reach = win(t, rises, rises + 0.8) * (1 - win(t, stops + 0.3, back))
            k = HERO.skeleton(p, t)
            rest = (k["sh"][0] + 22, k["hip"][1] + 6)
            short = within_reach(HERO, p, t, (LATCH[0] - 30, LATCH[1] + 4))      # stops short: never touches the latch
            p.hand_near = lerp(rest, short, reach)
            f.character(HERO, p)
        else:
            p = low_kneel_pose(VALVE[0] - 110, t, blend(FIRM, STRAIN, win(t, strain, strain + 0.4)), lean=0.3, look=(1, 0.4))
            tremble = 3 * math.sin(t * 16) * win(t, strain, strain + 0.3)
            touch = {}
            if t >= strain - 0.5:
                touch = {"hand_near": (VALVE[0] - 30, VALVE[1] - 10 + tremble), "hand_far": (VALVE[0] - 24, VALVE[1] + 22)}
            f.character(HERO, p, touch=touch)
            if t >= strain:                                      # raw knuckles
                for side in ("hand_near",):
                    f.c.drawCircle(VALVE[0] - 30, VALVE[1] - 10 + tremble, 5, P(C.STICK_RAW))


def s18(f):
    """6:10 a.m. Gold reaches his hands as the valve turns home; the drip slows; the last drop; the neighbour passes."""
    i, ts, u = shot(f)
    t = f.time()
    home, last, passes = ev(f, "the valve turns all"), ev(f, "the last drop"), ev(f, "the umbrella neighbour passes")
    cam(f, *{0: (960, 540, 1.0), 1: (VALVE[0] - 60, VALVE[1] - 70, 2.6), 2: (RISER_X - 60, 500, 2.6),
             3: (930, 540, 1.12)}[i], u, push_of(f, i))
    with f.layer(1.0):
        flat(f, papers="ruined")
        patch(f.c)
        Kit(CRACK[0], DESK[1], open_=1.0).draw(f.c, [], 0, wet=0.6)
        if t >= passes - 0.5:                                    # the umbrella neighbour outside the window, managing
            ux = WIN[0] + 10 + 280 * win(t, passes - 0.5, passes + 3.6)
            f.c.save()
            f.c.clipRect(R(*WIN))
            ink = P(C.STICK_CONTOUR, 0.75, stroke=6)
            hy = WIN[1] + 150 + 4 * math.sin(t * 7)                   # a walking bob
            f.c.drawCircle(ux, hy, 24, P(C.STICK_CONTOUR, 0.75))       # head, in silhouette
            f.c.drawLine(ux, hy + 24, ux - 4, WIN[1] + WIN[3], ink)     # body
            f.c.drawLine(ux, hy + 50, ux + 26, hy + 30, ink)            # arm up to the handle
            f.c.drawLine(ux + 26, hy + 30, ux + 22, hy - 70, P(C.STICK_CONTOUR, 0.75, stroke=4))   # the shaft
            can = skia.Path()                                          # the bent canopy: one side folded down
            can.moveTo(ux - 60, hy - 50)
            can.quadTo(ux + 10, hy - 120, ux + 80, hy - 70)
            can.lineTo(ux + 70, hy - 30)
            f.c.drawPath(can, ink)
            f.c.restore()
        front = WIN[0] + 300 + (VALVE[0] - 340 - WIN[0]) * win(t, 0.0, home)          # first light creeps across the floor
        beam = skia.Path()
        beam.moveTo(WIN[0] + 40, FLOOR)
        beam.lineTo(front, FLOOR)
        beam.lineTo(front + 120, FLOOR + 90)
        beam.lineTo(WIN[0] + 140, FLOOR + 90)
        beam.close()
        f.c.drawPath(beam, P(C.FIRST_LIGHT, 0.16))
        up = home + 2.6                                          # across the cut he is up, standing by the riser
        if t < up:
            p = low_kneel_pose(VALVE[0] - 110, t, blend(STRAIN, QUIET, win(t, home + 1.0, home + 2.0)), lean=0.3,
                               look=(1, 0.4))
        else:
            p = stand_pose(RISER_X - 120, t, QUIET, look=(1, -0.2) if t < passes else (-1, -0.3))
        ang = math.radians(90 * valve_turn(f))
        rim = (VALVE[0] - 30 * math.cos(ang) , VALVE[1] - 30 * math.sin(ang) + 20 * (1 - math.cos(ang)) - 10)
        if t < up:                                               # his hand stays on the wheel; then flat on the pipe: dry
            touch = {"hand_near": (VALVE[0] - 30, VALVE[1] - 10)}
        else:
            touch = {"hand_near": aim(HERO, p, t, (RISER_X - 12, 510)),        # both palms flat on it: dry
                     "hand_far": aim(HERO, p, t, (RISER_X - 12, 570), side="hand_far")}
        if last - 0.5 <= t < last + 0.1:                         # the last drop, off the valve stem
            drop(f.c, VALVE[0], VALVE[1] + 44 + 90 * win(t, last - 0.5, last + 0.1), 6, P(C.LINE_LIGHT_GREY))
        f.character(HERO, p, touch=touch)
        pool_of_light(f.c, (VALVE[0] - 40, VALVE[1] - 60), 240, C.FIRST_LIGHT, 0.25 * win(t, 0.0, home + 0.5))


def s19(f):
    """The final image: his wet hands on the cloth-wrapped pipe over the empty kit, a last drop, in gold. The thesis."""
    i, ts, u = shot(f)
    t = f.time()
    lastd = ev(f, "a last drop lands")
    cam(f, *{0: (CRACK[0] + 50, 520, 2.2), 1: (960, 540, 1.1)}[i], u, push_of(f, i))
    with f.layer(1.0):
        flat(f, papers="ruined", drip=False)
        patch(f.c)
        Kit(CRACK[0], DESK[1], open_=1.0).draw(f.c, [], 0, wet=0.6)
        if t < lastd - ev(f, "the final image"):
            pass
        first = cue_t(f, "drip")                                 # one drip into the tray, then the last one swells and falls
        if t < first:
            drop(f.c, CRACK[0], CRACK[1] + 20 + (DESK[1] - 50 - CRACK[1] - 20) * win(t, first - 0.4, first), 7,
                 P(C.LINE_LIGHT_GREY))
        elif t < lastd - 0.8:
            sw = win(t, first + 0.5, lastd - 0.8)                # the last drop swells, wobbling on the cloth
            drop(f.c, CRACK[0] + 1.5 * math.sin(t * 5), CRACK[1] + 22 + 4 * sw + 1.5 * math.sin(t * 3.1), 3 + 6 * sw,
                 P(C.FIRST_LIGHT))
        if lastd - 0.8 <= t < lastd:
            yy = CRACK[1] + 20 + (DESK[1] - 50 - CRACK[1] - 20) * win(t, lastd - 0.8, lastd)
            drop(f.c, CRACK[0], yy, 8, P(C.FIRST_LIGHT))                                   # gold, into the tray
        ease = win(t, ev(f, "his hands ease"), ev(f, "his hands ease") + 1.0)
        p = tiptoe(stand_pose(BESIDE, t, blend(CLEAR, QUIET, win(t, 0.0, 3.0)), facing=-1,
                              lean=-0.05 + 0.03 * math.sin(t * 1.4),          # a slow breath: the picture never freezes
                              look=(-0.8, -0.8)), 20)
        touch = {"hand_near": aim(HERO, p, t, (CRACK[0] - 18, CRACK[1] - 2)),
                 "hand_far": aim(HERO, p, t, (CRACK[0] + 18, CRACK[1] - 2), side="hand_far")}
        if ease > 0:                                             # his hands come down to rest on the desk; the patch holds
            k = HERO.skeleton(p, t)
            touch = {"hand_near": aim(HERO, p, t, lerp(touch["hand_near"], (k["sh"][0] - 30, DESK[1] - 2), ease)),
                     "hand_far": aim(HERO, p, t, lerp(touch["hand_far"], (k["sh"][0] + 20, DESK[1] - 2), ease),
                                     side="hand_far")}
        f.character(HERO, p, touch=touch)
        k = HERO.skeleton(p, t)
        pool_of_light(f.c, (CRACK[0], CRACK[1] + 10), 220, C.FIRST_LIGHT, 0.3)


def s20(f):
    """The CTA end card: the patched pipe across the top, the open empty kit below with its three notes, gold; one drop
    falls into the kit; the question and "Tell us in the comments." come from timeline.json; SUBSCRIBE lands and settles."""
    t = f.time()
    span = f.scene["end"] - f.scene["start"]
    lands, button = ev(f, "end card: a drop") + 0.5, ev(f, "the subscribe button")
    f.cam = Cam(cx=CRACK[0], cy=PIPE_Y + 247, zoom=1.7 + 0.05 * clamp(t / span))   # pipe near the top, kit at the foot
    f.c.drawColor(world.col(C.LINE_BG))
    kit_y = PIPE_Y + 557                                          # the kit's base, at the foot of the frame
    with f.layer(1.0):
        pool_of_light(f.c, (CRACK[0], PIPE_Y + 60), 520, C.FIRST_LIGHT, 0.18)
        pool_of_light(f.c, (CRACK[0], kit_y - 80), 300, C.FIRST_LIGHT, 0.14)
        for k in range(14):                                       # dust drifting in the light
            dx = 900 * (((k * 0.618) % 1.0) - 0.5) + 12 * math.sin(t * 0.5 + k)
            dy = PIPE_Y + 30 + 520 * ((((k * 0.377) % 1.0) + t * 0.025) % 1.0)
            f.c.drawCircle(CRACK[0] + dx, dy, 2.2, P(C.FIRST_LIGHT, 0.45))
        c = f.c
        c.drawLine(CRACK[0] - 1200, PIPE_Y, CRACK[0] + 1200, PIPE_Y, P(C.LINE_INK, stroke=22))
        c.drawLine(CRACK[0] - 1200, PIPE_Y, CRACK[0] + 1200, PIPE_Y, P(C.LINE_PROP, stroke=16))
        patch(c)
        Kit(CRACK[0], kit_y, open_=1.0).draw(c, [], 3, wet=0.6)
        top = CRACK[1] + 22
        if t < lands:                                             # one drop, into the kit
            drop(c, CRACK[0], top + (kit_y - 60 - top) * win(t, lands - 0.5, lands), 8, P(C.FIRST_LIGHT))
        else:                                                     # the next one swells on the cloth, wobbling
            sw = win(t, lands + 0.4, span)
            drop(c, CRACK[0] + 1.5 * math.sin(t * 5), top + 3 * sw + 1.5 * math.sin(t * 3.1), 3 + 5 * sw,
                 P(C.FIRST_LIGHT))
    u = win(t, button, button + 0.35)
    if u > 0:                                                     # SUBSCRIBE lands and settles
        k = 1.0 + 0.12 * (1 - u) + 0.03 * math.sin(t * 2.4) * u
        f.c.save()
        f.c.translate(960, 714)
        f.c.scale(k, k)
        f.c.drawRoundRect(R(-210, -50, 420, 100), 50, 50, P(C.DEMON_GLOW, u))
        world.text(f.c, "SUBSCRIBE", 0, 19, 54, h=C.LINE_TEXT, a=u, align="center")
        f.c.restore()


SCENES = {f"s{k}": globals()[f"s{k}"] for k in range(1, 21)}


def VFOCUS(T):
    return 0.0
