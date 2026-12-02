"""The LINE look's stick man (rebuilt 2026-12-02: the original module was not in the upload). It keeps the API the
films call (five-more-minutes TeeHero / Double / Ghost, poster.PosterStick): Stick(name, line_col, shade_col, rim),
self._sil during silhouette passes, _arm/_leg/_sweater/_face overrides, slippers(c, out, s), _figure_bounds(p),
LINE_W and HAND.

The modern stick man: a shaded cream head with a bold dark contour and a small bold face; ONE cream line for the
spine, arms and legs, each with a thin dark edge so it reads over furniture; round cream hands. Pose, IK, touch and
the QA logs all come from filmkit.character.Character.
"""
import skia

from .. import config as C
from ..character import Character
from ..draw import paint

LINE_W = 9.0            # the body line's width at scale 1
HAND = 11.0             # hand radius at scale 1
EDGE = 4.0              # the dark edge round every line (added to the width)


class Stick(Character):
    HAND_R = HAND

    def __init__(self, name="hero", line_col=None, shade_col=None, rim=None):
        super().__init__(name)
        self.line_col = line_col or C.STICK_CREAM
        self.shade_col = shade_col or C.STICK_SHADE
        self.rim = rim
        self._sil = False

    def palette(self, p):
        return dict(top=self.line_col, top_shade=self.shade_col, pants=self.line_col, shoes=self.line_col,
                    skin=C.STICK_CREAM, skin_shade=C.STICK_SHADE, outline=C.STICK_CONTOUR, bags=C.STICK_SHADE)

    def draw(self, pen, p, t=0.0, log=None, sway=0.0, silhouette=False, key=None):
        self._pose = p
        self._silpass = silhouette
        return super().draw(pen, p, t, log=log, sway=sway, silhouette=silhouette, key=key)

    def _edge(self, outline):
        return None if (self._sil or getattr(self, "_silpass", False)) else C.STICK_CONTOUR

    # ---------------------------------------------------------------- parts (called by Character.draw)
    def _arm(self, pen, limb, s, key, sleeve, skin, outline=None, hand=True):
        root, j, end = limb[0], limb[1], limb[2]
        edge = self._edge(outline)
        pen.limb([root, j, end], key, sleeve, LINE_W * s, outline=edge)
        if hand:
            pen.c.drawCircle(end[0], end[1], HAND * s, paint(fill=sleeve))
            if edge:
                pen.c.drawCircle(end[0], end[1], HAND * s, paint(stroke=edge, width=2.2 * s))

    def _leg(self, pen, limb, f, s, key, pants, shoes, outline=None, shade=1.0):
        root, j, end = limb[0], limb[1], limb[2]
        col = pants if (shade >= 1.0 or self._sil or self._silpass) else self.shade_col
        pen.limb([root, j, end], key, col, LINE_W * s, outline=self._edge(outline))

    def _sweater(self, pen, k, sway, key, fill, shade, outline=None, folds=None):
        """No clothes: the spine is one cream line from the hip up into the neck under the head."""
        s, hip, sh, head = k["s"], k["hip"], k["sh"], k["head"]
        neck = (head[0] - k["f"] * 4 * s, head[1] + C.HEAD_R * s * 0.9)
        mid = ((hip[0] + sh[0]) / 2 + sway * 0.3, (hip[1] + sh[1]) / 2)
        return pen.limb([hip, mid, sh, neck], key + "spine", fill, LINE_W * s * 1.1, outline=self._edge(outline))

    def _curl(self, pen, head, r, f, sway, key, ink):
        """No curl on the stick man: his head is shaded instead (the far side falls into shade)."""
        if self._sil or self._silpass:
            return
        pal = self.palette(self._pose)
        if pal["skin"] == pal["skin_shade"]:
            return
        c = pen.c
        clip = skia.Path()
        clip.addCircle(head[0], head[1], r - 1.0)
        c.save()
        c.clipPath(clip, doAntiAlias=True)
        c.drawCircle(head[0] - f * r * 0.62, head[1] - r * 0.05, r * 0.95,
                     paint(fill=pal["skin_shade"], alpha=0.6, blur=r * 0.32))
        c.restore()
        c.drawCircle(head[0], head[1], r, paint(stroke=C.STICK_CONTOUR, width=3.6 * r / C.HEAD_R))


def slippers(c, out, s=1.0):
    """Tomorrow-Me's crimson slippers on his two feet (out: a draw() result or {"limbs": {foot_*: (x, y)}})."""
    for nm in ("foot_far", "foot_near"):
        x, y = out["limbs"][nm]
        c.drawOval(skia.Rect.MakeXYWH(x - 8 * s, y - 6 * s, 34 * s, 14 * s), paint(fill=C.DEMON_GLOW))
        c.drawOval(skia.Rect.MakeXYWH(x - 8 * s, y - 6 * s, 34 * s, 14 * s), paint(stroke=C.STICK_CONTOUR, width=2 * s))


def _figure_bounds(p, pad=40):
    """A generous box round a posed figure (for blurs and glows that must stay local)."""
    s = p.scale
    hx, hy = p.hip
    pts = [(hx - 120 * s, hy - 330 * s), (hx + 120 * s, hy + 200 * s)]
    pts += [q for q in (p.hand_near, p.hand_far, p.foot_near, p.foot_far) if q]
    xs, ys = [q[0] for q in pts], [q[1] for q in pts]
    return skia.Rect.MakeLTRB(min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad)
