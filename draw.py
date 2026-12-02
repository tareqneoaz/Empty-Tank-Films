"""The Pen: every shape is drawn with line boil (outlines redrawn slightly differently
every BOIL_EVERY frames) so the picture breathes like a hand-drawn film.

All coordinates are 1080p units. Shapes take a `key` so their wobble is stable
between boil steps and different from every other shape.
"""
import math

import skia

from . import config as C
from .rng import rng


def color(hexstr, a=1.0):
    return skia.Color4f(*C.rgb(hexstr, a))


def paint(fill=None, stroke=None, width=None, alpha=1.0, blur=0.0):
    p = skia.Paint(AntiAlias=True)
    if fill is not None:
        p.setColor4f(color(fill, alpha))
        p.setStyle(skia.Paint.kFill_Style)
    else:
        p.setColor4f(color(stroke, alpha))
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(width or C.LINE_W)
        p.setStrokeCap(skia.Paint.kRound_Cap)
        p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur > 0:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p


def catmull(points, closed):
    """Smooth path through points (Catmull-Rom -> cubic Bezier)."""
    path = skia.Path()
    n = len(points)
    if n < 2:
        return path
    pts = list(points)
    path.moveTo(*pts[0])
    rng_ = range(n) if closed else range(n - 1)
    for i in rng_:
        p0 = pts[(i - 1) % n] if closed or i > 0 else pts[i]
        p1 = pts[i]
        p2 = pts[(i + 1) % n]
        p3 = pts[(i + 2) % n] if closed or i + 2 < n else pts[(i + 1) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        path.cubicTo(*c1, *c2, *p2)
    if closed:
        path.close()
    return path


class Pen:
    """Wraps a skia canvas for one frame."""

    BOIL_ON = True                                # a film can switch the line boil off (timeline "boil": false)

    def __init__(self, canvas, frame, film_id="film", boil=True):
        boil = boil and Pen.BOIL_ON
        self.c = canvas
        self.frame = frame
        self.phase = frame / C.BOIL_EVERY if boil else 0.0      # continuous: the wobble glides, never steps
        self.film_id = film_id
        self.boil = boil

    # ------------------------------------------------------------ wobble
    def wobble(self, pts, key, amp=None):
        if not self.boil:
            return pts
        amp = C.BOIL_PX if amp is None else amp
        p0 = math.floor(self.phase)
        u = self.phase - p0
        u = u * u * (3 - 2 * u)                                   # smoothstep between two boil shapes
        j0 = rng(self.film_id, key, p0).uniform(-amp, amp, size=(len(pts), 2))
        j1 = rng(self.film_id, key, p0 + 1).uniform(-amp, amp, size=(len(pts), 2))
        j = j0 * (1 - u) + j1 * u
        return [(x + j[i, 0], y + j[i, 1]) for i, (x, y) in enumerate(pts)]

    def _shape(self, pts, closed, key, fill, stroke, width, alpha, amp=None, blur=0.0):
        path = catmull(self.wobble(pts, key, amp), closed)
        if fill:
            self.c.drawPath(path, paint(fill=fill, alpha=alpha, blur=blur))
        if stroke:
            self.c.drawPath(path, paint(stroke=stroke, width=width, alpha=alpha, blur=blur))
        return path

    # ------------------------------------------------------------ primitives
    def ellipse(self, cx, cy, rx, ry, key, fill=None, stroke=None, width=None, alpha=1.0,
                rot=0.0, n=None, blur=0.0):
        n = n or max(10, min(18, int((rx + ry) / 8)))
        cr, sr = math.cos(rot), math.sin(rot)
        pts = []
        for i in range(n):
            a = 2 * math.pi * i / n
            x, y = rx * math.cos(a), ry * math.sin(a)
            pts.append((cx + x * cr - y * sr, cy + x * sr + y * cr))
        return self._shape(pts, True, key, fill, stroke, width, alpha, amp=C.BOIL_PX * 0.7,
                           blur=blur)

    def circle(self, cx, cy, r, key, **kw):
        return self.ellipse(cx, cy, r, r, key, **kw)

    def rect(self, x, y, w, h, key, fill=None, stroke=None, width=None, alpha=1.0, r=4):
        """Rectangle with slightly rounded, wobbly corners."""
        r = min(r, w / 2, h / 2)
        pts = []
        for (cx, cy, a0) in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0),
                             (x + r, y + h - r, 90), (x + r, y + r, 180)):
            for k in range(3):
                a = math.radians(a0 + 45 * k)
                pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
            # add mid-edge points so long edges also wobble
        dense = []
        for i, p in enumerate(pts):
            q = pts[(i + 1) % len(pts)]
            dense.append(p)
            d = math.hypot(q[0] - p[0], q[1] - p[1])
            steps = int(d // 60)
            for s in range(1, steps + 1):
                u = s / (steps + 1)
                dense.append((p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u))
        return self._shape(dense, True, key, fill, stroke, width, alpha)

    def poly(self, pts, key, fill=None, stroke=None, width=None, alpha=1.0, closed=True):
        """Polygon / polyline with straight-ish edges (densified so it boils, not curves)."""
        dense = []
        m = len(pts) if closed else len(pts) - 1
        for i in range(m):
            p, q = pts[i], pts[(i + 1) % len(pts)]
            d = math.hypot(q[0] - p[0], q[1] - p[1])
            steps = max(1, int(d // 40))
            for s in range(steps):
                u = s / steps
                dense.append((p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u))
        if not closed:
            dense.append(pts[-1])
        # sharp corners: draw as polyline path, not catmull
        w = self.wobble(dense, key)
        path = skia.Path()
        path.moveTo(*w[0])
        for p in w[1:]:
            path.lineTo(*p)
        if closed:
            path.close()
        if fill:
            self.c.drawPath(path, paint(fill=fill, alpha=alpha))
        if stroke:
            self.c.drawPath(path, paint(stroke=stroke, width=width, alpha=alpha))
        return path

    def line(self, x0, y0, x1, y1, key, stroke=C.LINE, width=None, alpha=1.0):
        return self.poly([(x0, y0), (x1, y1)], key, stroke=stroke, width=width, alpha=alpha,
                         closed=False)

    def curve(self, pts, key, stroke=C.LINE, width=None, alpha=1.0, fill=None, closed=False):
        return self._shape(pts, closed, key, fill, stroke, width, alpha)

    def limb(self, pts, key, col, width, outline=C.OUTLINE):
        """A thick round-capped stroke through points (arms, legs), with a thin outline
        so a sleeve still reads in front of the same-coloured sweater."""
        path = catmull(self.wobble(pts, key, C.BOIL_PX * 0.6), False)
        if outline:
            self.c.drawPath(path, paint(stroke=outline, width=width + 4.5))
        self.c.drawPath(path, paint(stroke=col, width=width))
        return path

    # ------------------------------------------------------------ light
    def glow(self, cx, cy, r, col, alpha=0.5):
        """Soft radial light. Light only comes from lamps, windows, screens and glows."""
        c0 = color(col, alpha)
        c1 = color(col, 0.0)
        shader = skia.GradientShader.MakeRadial(skia.Point(cx, cy), r, [c0, c1])
        p = skia.Paint(AntiAlias=True)
        p.setShader(shader)
        self.c.drawCircle(cx, cy, r, p)

    def cone(self, apex, left, right, col, alpha=0.25):
        """Lamp light cone fading away from the apex."""
        path = skia.Path()
        path.moveTo(*apex)
        path.lineTo(*left)
        path.lineTo(*right)
        path.close()
        mid = ((left[0] + right[0]) / 2, (left[1] + right[1]) / 2)
        shader = skia.GradientShader.MakeLinear(
            [skia.Point(*apex), skia.Point(*mid)], [color(col, alpha), color(col, 0.0)])
        p = skia.Paint(AntiAlias=True)
        p.setShader(shader)
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 12))
        self.c.drawPath(path, p)

    def fill_screen(self, col, alpha=1.0):
        self.c.drawRect(skia.Rect.MakeXYWH(-4000, -4000, 12000, 12000), paint(fill=col, alpha=alpha))
