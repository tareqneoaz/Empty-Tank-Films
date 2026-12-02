"""Camera: push-in, pull-out, pan, shake with decay, hold — plus depth parallax.

A camera is (cx, cy, zoom): the world point at screen centre and the zoom.
Layers drawn at depth d (0 = far background, 1 = subject plane, 1.3 = foreground)
move by d times the camera's move, which gives free parallax on every camera move.
"""
import math
from dataclasses import dataclass

import skia

from . import config as C
from .rng import noise1


@dataclass
class Cam:
    cx: float = C.W / 2
    cy: float = C.H / 2
    zoom: float = 1.0
    rot: float = 0.0
    shake: float = 0.0          # pixels of shake right now (already decayed)
    shake_seed: str = "shake"

    def matrix(self, t, depth=1.0):
        base_x, base_y = C.W / 2, C.H / 2
        cx = base_x + (self.cx - base_x) * depth
        cy = base_y + (self.cy - base_y) * depth
        z = 1 + (self.zoom - 1) * depth
        sx = sy = 0.0
        if self.shake > 0:
            sx = noise1(t * 28, self.shake_seed, "x") * self.shake
            sy = noise1(t * 28, self.shake_seed, "y") * self.shake
        m = skia.Matrix()
        m.preTranslate(C.W / 2 + sx, C.H / 2 + sy)
        if self.rot:
            m.preRotate(self.rot)
        m.preScale(z, z)
        m.preTranslate(-cx, -cy)
        return m

    def to_screen(self, x, y, t=0.0, depth=1.0):
        m = self.matrix(t, depth)
        p = m.mapXY(x, y)
        return (p.x(), p.y())


def shake_amount(t, t_hit, strength=C.SHAKE_PX, decay=6.0):
    """Impact shake that decays after t_hit."""
    if t < t_hit:
        return 0.0
    return strength * math.exp(-decay * (t - t_hit))


def framing(target, size, aspect=C.W / C.H, look=0.0):
    """Camera that frames `target` (x, y) as a shot size.

    size: 'wide' | 'medium' | 'close' | 'insert'. look: +1 facing right gives look room.
    """
    zooms = {"wide": 1.0, "medium": 1.6, "close": 2.5, "insert": 3.4}
    z = zooms[size]
    # subject on a third, with look room in the facing direction
    third = (C.W / 6) / z
    return Cam(cx=target[0] + look * third, cy=target[1], zoom=z)
