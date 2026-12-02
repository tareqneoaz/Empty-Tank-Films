"""Props and sets. Every prop a hand touches exposes named grip points.

Rooms are drawn like a slice through a building: a floor line, a back wall, furniture
against it. A dark room needs three things, not forty.
"""
import math

import skia

from . import config as C
from .draw import paint
from .ease import clamp


class Prop:
    """Base: a prop knows where it is and where hands may hold it."""

    def __init__(self, x, y, scale=1.0, name=None):
        self.x, self.y, self.scale = x, y, scale
        self.name = name or type(self).__name__.lower()

    def grips(self):
        return {}

    def grip(self, name):
        g = self.grips()
        if name not in g:
            raise KeyError(f"{self.name} has no grip point '{name}'. Known: {list(g)}")
        return g[name]


# ----------------------------------------------------------------- room shell
def room(pen, floor_y=820, wall_top=150, left=-200, right=2120, key="room"):
    """Floor line + faint back-wall plane."""
    pen.c.drawRect(skia.Rect.MakeLTRB(left, floor_y, right, 2000), paint(fill=C.FLOOR))
    pen.line(left, floor_y, right, floor_y, key + "floor", stroke=C.WALL_LINE, width=3)


class Window(Prop):
    def draw(self, pen, night=1.0, dawn=0.0, w=230, h=260, day=0.0):
        """day 0..1: afternoon sky and a street line (the cafe). Daylight is lamp warm-white, never gold."""
        x, y = self.x, self.y
        c = pen.c
        sky = C.mix(C.SKY_NIGHT, C.SKY_DAY, day)
        if day > 0:
            night = min(night, 1 - day)
        pen.rect(x, y, w, h, self.name + "frame", fill=sky, stroke=C.LINE, width=3)
        if day > 0:
            c.drawRect(skia.Rect.MakeXYWH(x + 4, y + h * 0.68, w - 8, h * 0.32 - 4), paint(fill=C.STREET, alpha=day))
            pen.glow(x + w / 2, y + h / 2, max(w, h) * 1.1, C.LAMP_LIGHT, alpha=0.20 * day)
        if night > 0:
            c.drawCircle(x + w * 0.72, y + h * 0.28, 18, paint(fill=C.MOON, alpha=night))
            pen.glow(x + w * 0.72, y + h * 0.28, 70, C.MOON, alpha=0.12 * night)
        if dawn > 0:
            # first light: gold, only after the turn (qa COLOUR RULE watches this)
            shader = skia.GradientShader.MakeLinear(
                [skia.Point(x, y + h), skia.Point(x, y)],
                [skia.Color4f(*C.rgb(C.FIRST_LIGHT, 0.85 * dawn)), skia.Color4f(*C.rgb(C.FIRST_LIGHT, 0.0))])
            p = skia.Paint(AntiAlias=True)
            p.setShader(shader)
            c.drawRect(skia.Rect.MakeXYWH(x + 4, y + 4, w - 8, h - 8), p)
        pen.line(x + w / 2, y, x + w / 2, y + h, self.name + "m1", stroke=C.LINE, width=3)
        pen.line(x, y + h / 2, x + w, y + h / 2, self.name + "m2", stroke=C.LINE, width=3)


class Desk(Prop):
    W, H = 520, 150

    def top(self):
        return self.y

    def draw(self, pen):
        x, y = self.x, self.y
        pen.rect(x, y - 14, self.W, 18, self.name + "top", fill=C.FURNITURE, stroke=C.LINE, width=3)
        pen.line(x + 24, y + 4, x + 24, y + self.H, self.name + "l1", stroke=C.LINE, width=3)
        pen.line(x + self.W - 24, y + 4, x + self.W - 24, y + self.H, self.name + "l2", stroke=C.LINE, width=3)
        pen.rect(x + self.W - 190, y + 6, 150, 70, self.name + "drawer", fill=C.FURNITURE_DARK,
                 stroke=C.LINE, width=2)


class Chair(Prop):
    """y = seat line. seat_h = legs down to the floor; ~110 fits the rig's shin, so a seated
    knee bends instead of the leg slanting to reach the floor."""

    def __init__(self, x, y, scale=1.0, name=None, seat_h=150):
        super().__init__(x, y, scale, name)
        self.seat_h = seat_h

    def seat(self):
        return (self.x, self.y)

    def draw(self, pen, facing=1, line=C.LINE):
        x, y = self.x, self.y
        pen.line(x - 60, y, x + 60, y, self.name + "seat", stroke=line, width=4)
        back = x - facing * 60
        pen.line(back, y, back, y - 170, self.name + "back", stroke=line, width=4)
        pen.line(x - 52, y, x - 52, y + self.seat_h, self.name + "l1", stroke=line, width=3)
        pen.line(x + 52, y, x + 52, y + self.seat_h, self.name + "l2", stroke=line, width=3)


class Lamp(Prop):
    """Desk lamp. on: 0..1. flicker handled by the scene."""

    def bulb(self):
        return (self.x + 88, self.y - 128)

    def draw(self, pen, on=1.0, light_to=None):
        x, y = self.x, self.y
        bx, by = self.bulb()
        if on > 0 and light_to is not None:
            pen.cone((bx, by), light_to[0], light_to[1], C.LAMP_LIGHT, alpha=0.22 * on)
        pen.ellipse(x, y, 40, 8, self.name + "base", fill=C.FURNITURE, stroke=C.LINE, width=2.5)
        pen.curve([(x, y), (x - 10, y - 90), (x + 40, y - 150)], self.name + "arm", stroke=C.LINE, width=4)
        pen.poly([(x + 30, y - 160), (x + 110, y - 140), (x + 92, y - 112), (x + 36, y - 128)],
                 self.name + "shade", fill=C.FURNITURE, stroke=C.LINE, width=3)
        if on > 0:
            pen.glow(bx, by, 150, C.LAMP_LIGHT, alpha=0.30 * on)
            pen.c.drawCircle(bx, by, 7, paint(fill=C.LAMP_LIGHT, alpha=on))


class Phone(Prop):
    """Phone lying on the desk. screen 0..1, text optional (exact, never approximate)."""
    W, H = 70, 128

    def grips(self):
        return {"side": (self.x + self.W * 0.15, self.y + self.H * 0.5),
                "bottom": (self.x + self.W * 0.5, self.y + self.H * 0.9)}

    def screen_rect(self):
        return skia.Rect.MakeXYWH(self.x + 6, self.y + 10, self.W - 12, self.H - 20)

    def draw(self, pen, screen=0.0, flat=True, text=None, font=None, face_down=False, leak=0.0, tint=0.0):
        """Lying flat (side view) or held upright. The screen is a plain light, never content.
        face_down: only the back shows; `leak` = light escaping round its edges.
        tint 0..1 mixes the villain's violet into the light (pink-blue) while it lives in the phone."""
        x, y = self.x, self.y
        light = C.mix(C.SCREEN_GLOW, C.VILLAIN, 0.5 * tint)
        if flat:
            if face_down and leak > 0:
                pen.glow(x + self.H / 2, y - 2, 120, light, alpha=0.60 * leak)
                pen.c.drawRect(skia.Rect.MakeXYWH(x + 4, y + 1, self.H - 8, 5), paint(fill=light, alpha=leak))
            pen.rect(x, y - 10, self.H, 14, self.name + "body", fill=C.OUTLINE, stroke=C.LINE, width=2, r=5)
            if face_down and leak > 0:           # light escaping round every edge of a face-down screen
                pen.c.drawRoundRect(skia.Rect.MakeXYWH(x - 3, y - 13, self.H + 6, 20), 7, 7,
                                    paint(stroke=light, width=5, alpha=0.9 * leak, blur=4))
            if screen > 0 and not face_down:
                pen.glow(x + self.H / 2, y - 6, 120, light, alpha=0.35 * screen)
            return
        pen.rect(x, y, self.W, self.H, self.name + "body", fill=C.OUTLINE, stroke=C.LINE, width=2.5, r=10)
        if screen > 0:
            pen.c.drawRoundRect(self.screen_rect(), 6, 6, paint(fill=light, alpha=0.85 * screen))
            pen.glow(x + self.W / 2, y + self.H / 2, 160, light, alpha=0.25 * screen)


class Envelope(Prop):
    """The device. Sealed for most of the film; grows heavier each day; opens at the turn.

    size: visual scale (1 = normal letter). open_: 0..1 flap. seal: wax-dot visible.
    """
    W, H = 150, 96

    def dims(self, size):
        return self.W * size, self.H * size

    def grips(self, size=1.0):
        w, h = self.dims(size)
        return {"corner": (self.x + w * 0.92, self.y - h * 0.15),
                "flap": (self.x + w * 0.5, self.y - h * 0.9),
                "edge": (self.x + w * 0.08, self.y - h * 0.4)}

    def grip(self, name, size=1.0):
        return self.grips(size)[name]

    def top_center(self, size=1.0):
        w, h = self.dims(size)
        return (self.x + w / 2, self.y - h)

    def draw(self, pen, size=1.0, open_=0.0, letter=0.0, sag=0.0, tint=0.0, key=None):
        key = key or self.name
        w, h = self.dims(size)
        x, y0 = self.x, self.y - h          # sits on the desk at y
        # weight: the desk sags and a shadow grows under it as it gets heavier
        pen.c.drawOval(skia.Rect.MakeXYWH(x - 10, self.y - 6, w + 20, 14 + sag * 10),
                       paint(fill="#000000", alpha=0.25 + 0.25 * sag, blur=6))
        body = "#D9D3C6"
        pen.rect(x, y0, w, h, key + "body", fill=body, stroke=C.OUTLINE, width=2.2, r=3)
        if tint > 0:  # violet cast while the villain lives in it
            pen.c.drawRect(skia.Rect.MakeXYWH(x, y0, w, h), paint(fill=C.VILLAIN, alpha=0.18 * tint))
        # lower V folds
        pen.poly([(x, y0 + h), (x + w / 2, y0 + h * 0.48), (x + w, y0 + h)], key + "fold",
                 stroke="#A9A295", width=2, closed=False)
        # flap: closed points down, open flips up
        o = clamp(open_)
        tipy = y0 + h * 0.55 - o * h * 1.15
        pen.poly([(x, y0), (x + w / 2, tipy), (x + w, y0)], key + "flap",
                 fill="#E6E0D3" if o > 0.5 else body, stroke=C.OUTLINE, width=2.2, closed=o < 0.999)
        if o < 0.2:
            pen.c.drawCircle(x + w / 2, y0 + h * 0.55, 7 * size, paint(fill="#8C8577"))
        if letter > 0:
            ly = y0 - letter * h * 0.55
            pen.rect(x + w * 0.1, ly, w * 0.8, h * 0.7, key + "letter", fill="#F4F1EA", stroke=C.OUTLINE,
                     width=1.6, r=2)
            if not getattr(self, "has_text", False):
                pen.line(x + w * 0.22, ly + h * 0.3, x + w * 0.58, ly + h * 0.3, key + "ink", stroke=C.INK, width=2)


class Book(Prop):
    def draw(self, pen, angle=0.0, key=None):
        key = key or self.name
        pen.c.save()
        pen.c.translate(self.x, self.y)
        pen.c.rotate(angle)
        pen.rect(-80, -26, 160, 26, key + "b", fill="#4A5266", stroke=C.OUTLINE, width=2, r=3)
        pen.line(-70, -13, 60, -13, key + "p", stroke="#8A93A6", width=2)
        pen.c.restore()

    def grips(self):
        return {"spine": (self.x - 70, self.y - 14), "top": (self.x, self.y - 26)}


class Bed(Prop):
    W = 420

    def top(self):
        """The mattress surface (where a sitting hip rests)."""
        return self.y - 100

    def draw(self, pen, head_left=False):
        x, y = self.x, self.y
        pen.rect(x, y - 70, 420, 70, self.name + "frame", fill=C.FURNITURE, stroke=C.LINE, width=3)
        pen.rect(x + 10, y - 100, 400, 34, self.name + "blanket", fill=C.BLANKET, stroke=C.LINE, width=2, r=12)
        px = x + 10 if head_left else x + 330
        pen.rect(px, y - 120, 80, 30, self.name + "pillow", fill=C.PILLOW, stroke=C.LINE, width=2, r=12)
        hx, fx = (x, x + 420) if head_left else (x + 420, x)
        pen.line(hx, y - 70, hx, y - 200, self.name + "head", stroke=C.LINE, width=4)
        pen.line(fx, y - 70, fx, y - 150, self.name + "foot", stroke=C.LINE, width=4)


class BedsideClock(Prop):
    """The device: a small digital clock. Digits are screen-light; the colons dim on the half second
    (never vanish: "2 14" would misread at phone size). seconds=None shows hours:minutes only."""
    W, H = 220, 62

    def grips(self):
        return {"top": (self.x + self.W * 0.5, self.y - self.H), "side": (self.x, self.y - self.H * 0.5)}

    def draw(self, pen, text="2:14", t=0.0, glow=1.0, seconds=None, key=None):
        from .text import draw_text, measure
        key = key or self.name
        x, y = self.x, self.y - self.H
        pen.rect(x, y, self.W, self.H, key + "body", fill=C.FURNITURE_DARK, stroke=C.LINE, width=2.5, r=10)
        pen.glow(x + self.W / 2, y + self.H / 2, 130, C.CLOCK_DIGITS, alpha=0.18 * glow)
        parts = text.split(":") + ([f"{seconds:02d}"] if seconds is not None else [])
        size = 40
        colon_a = 1.0 if (t % 1.0) < 0.5 else 0.45
        pieces = []
        for i, part in enumerate(parts):
            if i:
                pieces.append((":", colon_a))
            pieces.append((part, 1.0))
        total = sum(measure(s, size)[0] for s, _ in pieces)
        cx = x + (self.W - total) / 2
        for s, a in pieces:
            draw_text(pen.c, s, cx, y + self.H * 0.74, size=size, col=C.CLOCK_DIGITS, alpha=glow * a, align="left")
            cx += measure(s, size)[0]


class Door(Prop):
    """Bedroom door seen flat on the back wall. x = left edge, y = floor line. lock 0..1 turns the latch."""
    W, H = 170, 400

    def grips(self):
        return {"lock": (self.x + self.W - 26, self.y - 205)}

    def draw(self, pen, lock=0.0, key=None):
        key = key or self.name
        x, y = self.x, self.y
        pen.rect(x, y - self.H, self.W, self.H, key + "door", fill=C.FURNITURE_DARK, stroke=C.LINE, width=3, r=3)
        pen.rect(x + 22, y - self.H + 30, self.W - 44, 140, key + "panel", stroke=C.WALL_LINE, width=2, r=3)
        kx, ky = self.grip("lock")
        pen.circle(kx, ky + 26, 9, key + "knob", fill=C.LINE, stroke=C.OUTLINE, width=1.5)
        a = math.pi / 2 * (1 - clamp(lock))         # the thumb-turn: upright = open, flat = locked
        pen.line(kx - 11 * math.cos(a), ky - 11 * math.sin(a), kx + 11 * math.cos(a), ky + 11 * math.sin(a),
                 key + "turn", stroke=C.LINE, width=5)


class CafeTable(Prop):
    """Wooden cafe table in profile. y = table top."""
    W = 380

    def top(self):
        return self.y

    def grips(self):
        return {"left": (self.x + 60, self.y - 6), "right": (self.x + self.W - 60, self.y - 6),
                "mid": (self.x + self.W / 2, self.y - 6)}

    def draw(self, pen, floor_y=820, key=None):
        key = key or self.name
        x, y = self.x, self.y
        cx = x + self.W / 2
        pen.line(cx, y + 8, cx, floor_y - 10, key + "leg", stroke=C.WOOD_EDGE, width=8)
        pen.ellipse(cx, floor_y - 6, 70, 8, key + "foot", fill=C.WOOD, stroke=C.OUTLINE, width=2)
        pen.rect(x, y - 12, self.W, 20, key + "top", fill=C.WOOD, stroke=C.OUTLINE, width=2.5, r=4)
        pen.line(x + 8, y - 8, x + self.W - 8, y - 8, key + "grain", stroke=C.WOOD_EDGE, width=2)


class Cup(Prop):
    """Coffee cup on a table. y = the surface it stands on."""

    def grips(self):
        return {"handle": (self.x + 34, self.y - 26)}

    def draw(self, pen, key=None):
        key = key or self.name
        x, y = self.x, self.y
        pen.poly([(x - 24, y - 50), (x + 24, y - 50), (x + 19, y), (x - 19, y)], key + "body", fill=C.CUP,
                 stroke=C.OUTLINE, width=2)
        pen.curve([(x + 22, y - 40), (x + 36, y - 30), (x + 22, y - 16)], key + "handle", stroke=C.OUTLINE, width=3)


def lap_blanket(pen, hip, knee, facing=1, scale=1.0, key="lapblanket"):
    """A blanket over a seated lap: from behind the hip to just past the knee."""
    s = scale
    x0, x1 = hip[0] - facing * 40 * s, knee[0] + facing * 30 * s
    lo, hi = min(x0, x1), max(x0, x1)
    top = min(hip[1], knee[1]) - 22 * s
    pen.rect(lo, top, hi - lo, 70 * s, key, fill=C.BLANKET, stroke=C.LINE, width=2, r=22 * s)
    # cloth, not a cushion: a drape hanging over the knee, and two soft folds
    kx = knee[0] + facing * 18 * s
    pen.curve([(kx - facing * 30 * s, top + 60 * s), (kx + facing * 4 * s, top + 96 * s),
               (kx + facing * 16 * s, top + 128 * s), (kx + facing * 30 * s, top + 70 * s)],
              key + "drape", stroke=C.LINE, width=2, fill=C.BLANKET, closed=True)
    for i, u in enumerate((0.35, 0.65)):
        fx = lo + (hi - lo) * u
        pen.curve([(fx, top + 14 * s), (fx + 8 * s, top + 34 * s), (fx + 2 * s, top + 56 * s)],
                  key + f"fold{i}", stroke=C.WALL_LINE, width=2)


def black_glass(pen, rect, draw_reflection, strength=0.35):
    """A screen gone dark: the black glass shows a dim reflection. draw_reflection(pen) draws the
    reflected scene; it is clipped to the glass and dimmed to `strength`."""
    c = pen.c
    c.save()
    c.clipRect(rect, doAntiAlias=True)
    c.drawRect(rect, paint(fill=C.OUTLINE))
    draw_reflection(pen)
    c.drawRect(rect, paint(fill=C.OUTLINE, alpha=1 - strength))
    c.restore()


def hud_day(pen, text, x=110, y=130, font=None, alpha=1.0):
    """Small HUD: a day counter in the top-left, inside the safe area."""
    from .text import draw_text
    draw_text(pen.c, text, x, y, size=34, col=C.LINE, alpha=alpha, align="left")
