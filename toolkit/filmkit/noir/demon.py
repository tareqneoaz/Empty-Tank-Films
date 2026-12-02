"""The noir antagonist: a tall, hunched, horned shadow demon with a neon crimson bloom outline.

    demon(c, foot, t, ...)  -> dict with its claw tips, eyes and head (for tendrils, captions, QA)
    tendril(c, a, b, t, ...) a writhing parasitic tether from a claw to the hero (head, chest, wrist)
    sparks(c, at, t, ...)    the cyan burst where a tether snaps

Everything is drawn with skia paths in world space (call inside f.layer()). Facing +1 = toward the right.
Height at grow=1.0 is ~1.6x the hero's standing height. Colours only from filmkit.config.
"""
import math

import skia

from .. import config as C
from ..character import two_bone
from ..rng import hash01, noise1

BASE_H = 740.0                          # standing height in world px at grow=1.0 (hero ~460)


def _paint(col, a=1.0, fill=True, w=0.0, blur=0.0, blend=None):
    p = skia.Paint(AntiAlias=True, Color4f=skia.Color4f(*C.rgb(col, a)))
    if not fill:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(w)
        p.setStrokeJoin(skia.Paint.kRound_Join)
        p.setStrokeCap(skia.Paint.kRound_Cap)
    if blur > 0:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    if blend is not None:
        p.setBlendMode(blend)
    return p


def _poly(pts, smooth=True):
    path = skia.Path()
    path.moveTo(*pts[0])
    if smooth and len(pts) > 2:
        n = len(pts)
        for i in range(n):
            p0, p1 = pts[i], pts[(i + 1) % n]
            mid = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
            path.quadTo(p0[0], p0[1], mid[0], mid[1]) if i else path.moveTo(*mid)
        path.close()
    else:
        for p in pts[1:]:
            path.lineTo(*p)
        path.close()
    return path


def _union(paths):
    """One clean outline: every part simplified first (a limb's joint circles overlap its own quads)."""
    paths = [skia.Simplify(p) or p for p in paths]
    out = paths[0]
    for p in paths[1:]:
        r = skia.Op(out, p, skia.PathOp.kUnion_PathOp)
        out = r if r is not None else out
    return out


def _limb(pts, widths, root_cap=True):
    """A tapered limb along pts (root, joint, end): each bone a round-capped stroke turned into a filled outline,
    unioned, so a joint is one smooth bend (never a ball)."""
    out = None
    for i in range(len(pts) - 1):
        seg = skia.Path()
        seg.moveTo(*pts[i])
        seg.lineTo(*pts[i + 1])
        cap = skia.Paint.kRound_Cap if (i > 0 or root_cap) else skia.Paint.kButt_Cap
        pt = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=(widths[i] + widths[i + 1]) / 2,
                        StrokeCap=cap, StrokeJoin=skia.Paint.kRound_Join)
        filled = skia.Path()
        pt.getFillPath(seg, filled)
        out = filled if out is None else (skia.Op(out, filled, skia.PathOp.kUnion_PathOp) or out)
    return out


def _claws(hand, direction, s, curl=0.4):
    """Three long hooked claws from the hand, fanned along the forearm's direction."""
    paths, tips = [], []
    da = math.atan2(direction[1], direction[0])
    for k, spread in enumerate((-0.42, 0.0, 0.42)):
        a = da + spread
        L = (92 + 14 * (k == 1)) * s
        base_l = (hand[0] + math.cos(a + 1.57) * 10 * s, hand[1] + math.sin(a + 1.57) * 10 * s)
        base_r = (hand[0] - math.cos(a + 1.57) * 10 * s, hand[1] - math.sin(a + 1.57) * 10 * s)
        mid = (hand[0] + math.cos(a) * L * 0.55, hand[1] + math.sin(a) * L * 0.55)
        tip = (hand[0] + math.cos(a + curl) * L, hand[1] + math.sin(a + curl) * L)
        p = skia.Path()
        p.moveTo(*base_l)
        p.quadTo(mid[0] + math.cos(a + 1.57) * 5 * s, mid[1] + math.sin(a + 1.57) * 5 * s, *tip)
        p.quadTo(mid[0] - math.cos(a + 1.57) * 2 * s, mid[1] - math.sin(a + 1.57) * 2 * s, *base_r)
        p.close()
        paths.append(p)
        tips.append(tip)
    paths.append(_poly([(hand[0] + math.cos(a) * 10 * s, hand[1] + math.sin(a) * 10 * s)
                        for a in [da + i * 2.094 for i in range(3)]], smooth=False))
    return paths, tips


def bloom(c, path, s=1.0, alpha=1.0, col=C.DEMON_GLOW):
    """The multi-pass neon outline: wide soft halo, tighter glow, hot rim, then the black body and a crisp edge."""
    c.drawPath(path, _paint(col, 0.16 * alpha, fill=False, w=56 * s, blur=34 * s))
    c.drawPath(path, _paint(col, 0.32 * alpha, fill=False, w=24 * s, blur=12 * s))
    c.drawPath(path, _paint(col, 0.85 * alpha, fill=False, w=8 * s, blur=3 * s))
    c.drawPath(path, _paint(C.DEMON_FILL, alpha))
    c.drawPath(path, _paint(col, 0.95 * alpha, fill=False, w=2.6 * s))


def silhouette(foot, t, facing=1, grow=1.0, hunch=0.7, claw_near=None, claw_far=None, head_turn=0.0):
    """Build the demon's body path and its landmarks. Coordinates: world. Returns (path, info)."""
    s = grow * BASE_H / 740.0
    fx, fy = foot
    f = facing
    br = math.sin(t * 1.7) * 6 * s                       # a slow, heavy breath

    def P(lx, ly):
        return (fx + f * lx * s, fy + ly * s)
    hip = P(0, -330)
    chest = P(55 + 40 * hunch, -540 + 30 * hunch + br * 0.5)
    sh = P(75 + 95 * hunch, -585 + 70 * hunch + br)
    head = P(150 + 135 * hunch, -640 + 120 * hunch + br + head_turn * 10)
    parts = []
    # legs: bent, clawed feet planted
    for side, dx in ((1, 34), (-1, -30)):
        knee = P(dx + 46, -170)
        parts.append(_limb([P(dx * 0.6, -300), knee, P(dx - 6, -6)], [78 * s, 50 * s, 32 * s], root_cap=False))
        parts.append(_poly([P(dx - 30, -2), P(dx + 52, -4), P(dx + 64, 2), P(dx - 26, 6)], smooth=False))
    # torso: a hunched mass, ribs pushed forward
    parts.append(_poly([P(-72, -262), P(-70, -470), P(-30 + 60 * hunch, -600 + 60 * hunch),
                        (sh[0] + f * 30 * s, sh[1] - 30 * s), (sh[0] + f * 70 * s, sh[1] + 10 * s),
                        (chest[0] + f * 72 * s, chest[1] + 40 * s), P(70, -340), P(62, -262)]))   # the pelvis
    # swallows the hip joints
    # neck and head, thrust forward
    parts.append(_limb([sh, head], [80 * s, 58 * s]))
    hx, hy = head
    parts.append(_poly([(hx - f * 58 * s, hy - 10 * s), (hx - f * 30 * s, hy - 62 * s), (hx + f * 30 * s, hy - 66 * s),
                        (hx + f * 66 * s, hy - 20 * s), (hx + f * 58 * s, hy + 40 * s), (hx + f * 10 * s, hy + 62 * s),
                        (hx - f * 40 * s, hy + 44 * s)]))
    # horns: two long curved horns sweeping back
    for k, (bx, by, lx, ly, tx, ty) in enumerate(((-18, -52, -90, -150, -40, -210), (24, -58, -10, -175, 60, -235))):
        b0 = (hx + f * (bx - 16) * s, hy + by * s)
        b1 = (hx + f * (bx + 16) * s, hy + (by + 4) * s)
        tip = (hx + f * tx * s, hy + ty * s)
        h = skia.Path()
        h.moveTo(*b0)
        h.quadTo(hx + f * lx * s, hy + ly * s, *tip)
        h.quadTo(hx + f * (lx + 26) * s, hy + (ly + 30) * s, *b1)
        h.close()
        parts.append(h)
    # arms: long, two-bone, ending in claws
    tips = {}
    for name, root_l, target, bend in (("far", (60 + 80 * hunch, -575 + 70 * hunch), claw_far, f),
                                       ("near", (90 + 100 * hunch, -560 + 70 * hunch), claw_near, f)):
        root = P(*root_l)
        if target is None:                                # hanging, claws near the knees
            target = P(root_l[0] + 120, -250 if name == "near" else -270)
        j, end, _ = two_bone(root, target, 230 * s, 240 * s, bend)    # elbows down and back, never up
        parts.append(_limb([root, j, end], [60 * s, 42 * s, 30 * s]))
        claws, ctips = _claws(end, (end[0] - j[0], end[1] - j[1]), s)
        parts.extend(claws)
        tips[name] = ctips[1]
        tips[name + "_hand"] = end
    path = _union(parts)
    return path, dict(head=head, tips=tips, s=s, facing=f, hip=hip, sh=sh)


def face(c, info, t, alpha=1.0, fury=0.6, grin=1.0):
    """Angled glowing eyes and a jagged grin."""
    hx, hy = info["head"]
    s, f = info["s"], info["facing"]
    blink = 0.12 if (t * 0.31 + 0.2) % 1 < 0.025 else 1.0
    for side in (-1, 1):
        ex = hx + f * (14 + side * 26) * s
        ey = hy - 8 * s
        c.save()
        c.rotate(math.degrees(f * side * (0.35 + 0.25 * fury)), ex, ey)
        r = skia.Rect.MakeLTRB(ex - 15 * s, ey - 4.5 * s * blink, ex + 15 * s, ey + 4.5 * s * blink)
        c.drawOval(r, _paint(C.DEMON_GLOW, 0.8 * alpha, blur=9 * s))
        c.drawOval(r, _paint(C.DEMON_GLOW, alpha))
        c.drawOval(skia.Rect.MakeLTRB(ex - 7 * s, ey - 1.6 * s * blink, ex + 7 * s, ey + 1.6 * s * blink),
                   _paint(C.NOIR_WHITE, 0.9 * alpha))
        c.restore()
    if grin > 0:                                          # the jagged grin: a zigzag of teeth
        pts = []
        n = 9
        for i in range(n + 1):
            u = i / n
            x = hx + f * (-34 + 74 * u) * s
            y = hy + (24 + 10 * math.sin(math.pi * u)) * s + (7 * s if i % 2 else 0)
            pts.append((x, y))
        g = skia.Path()
        g.moveTo(*pts[0])
        for p in pts[1:]:
            g.lineTo(*p)
        c.drawPath(g, _paint(C.DEMON_GLOW, 0.7 * alpha * grin, fill=False, w=7 * s, blur=6 * s))
        c.drawPath(g, _paint(C.DEMON_GLOW, alpha * grin, fill=False, w=2.6 * s))


def demon(c, foot, t, facing=1, grow=1.0, hunch=0.7, claw_near=None, claw_far=None, alpha=1.0, fury=0.6,
          shatter=0.0, seed="demon"):
    """Draw the demon. shatter 0..1 breaks it into flying shards (Act III). Returns its landmarks."""
    path, info = silhouette(foot, t, facing, grow, hunch, claw_near, claw_far)
    s = info["s"]
    if shatter <= 0:
        bloom(c, path, s, alpha)
        face(c, info, t, alpha, fury)
        return info
    shards(c, path, info, shatter, seed, alpha)
    return info


def shards(c, path, info, k, seed, alpha=1.0):
    """The body cut into triangles that fly outward from its chest, spinning and fading."""
    b = path.computeTightBounds()
    cx, cy = info["sh"]
    cols, rows = 7, 11
    w, h = b.width() / cols, b.height() / rows
    for i in range(cols):
        for j in range(rows):
            x0, y0 = b.left() + i * w, b.top() + j * h
            for tri in (((x0, y0), (x0 + w, y0), (x0, y0 + h)), ((x0 + w, y0), (x0 + w, y0 + h), (x0, y0 + h))):
                tp = _poly([(tx + (hash01(seed, i, j, n) - 0.5) * w * 0.4, ty) for n, (tx, ty) in enumerate(tri)],
                           smooth=False)
                piece = skia.Op(path, tp, skia.PathOp.kIntersect_PathOp)
                if piece is None or piece.isEmpty():
                    continue
                mx, my = sum(p[0] for p in tri) / 3, sum(p[1] for p in tri) / 3
                dx, dy = mx - cx, my - cy
                d = math.hypot(dx, dy) or 1
                fly = k * (180 + 240 * hash01(seed, i, j, "f"))
                c.save()
                c.translate(dx / d * fly, dy / d * fly + 120 * k * k)
                c.rotate(360 * k * (hash01(seed, i, j, "r") - 0.5), mx, my)
                a = alpha * max(0.0, 1 - k * 1.1)
                bloom(c, piece, info["s"] * 0.5, a)
                c.restore()


def tendril(c, a, b, t, thick=1.0, alpha=1.0, seed="t", snap=0.0):
    """A writhing parasitic tether from a (claw) to b (his head, chest, wrist): a cubic Bezier whose control
    points squirm. snap 0..1 breaks it at the middle; the two ends whip back and fade."""
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    d = math.hypot(dx, dy) or 1
    nx, ny = -dy / d, dx / d
    w1 = noise1(t * 1.3, seed, "1") * 0.30 * d
    w2 = noise1(t * 1.1 + 4, seed, "2") * 0.12 * d          # calmer near him: it lands where it is aimed
    c1 = (ax + dx * 0.33 + nx * w1, ay + dy * 0.33 + ny * w1)
    c2 = (ax + dx * 0.66 + nx * w2, ay + dy * 0.66 + ny * w2)

    def bez(u):
        m = 1 - u
        return (m ** 3 * ax + 3 * m * m * u * c1[0] + 3 * m * u * u * c2[0] + u ** 3 * bx,
                m ** 3 * ay + 3 * m * m * u * c1[1] + 3 * m * u * u * c2[1] + u ** 3 * by)
    n = 40
    gap = 0.12 * snap
    for half in (0, 1):
        pts = []
        for i in range(n + 1):
            u = i / n
            if snap > 0 and ((half == 0 and u > 0.5 - gap) or (half == 1 and u < 0.5 + gap)):
                continue
            if half == 1 and snap <= 0:
                continue
            x, y = bez(u)
            if snap > 0:                                  # the broken ends whip back toward their roots
                back = snap * (0.5 - abs(u - 0.5)) * 2
                rx, ry = (ax, ay) if u < 0.5 else (bx, by)
                x, y = x + (rx - x) * 0.4 * back, y + (ry - y) * 0.4 * back + 30 * back
            pts.append((x, y))
        if len(pts) < 2:
            continue
        path = skia.Path()
        path.moveTo(*pts[0])
        for p in pts[1:]:
            path.lineTo(*p)
        a_ = alpha * (1 - 0.8 * snap)
        c.drawPath(path, _paint(C.DEMON_GLOW, 0.30 * a_, fill=False, w=30 * thick, blur=14 * thick))
        c.drawPath(path, _paint(C.DEMON_GLOW, 0.95 * a_, fill=False, w=11 * thick, blur=3 * thick))
        c.drawPath(path, _paint(C.DEMON_FILL, a_, fill=False, w=5 * thick))
        # it pulses: small bright beads travel along it toward him
        if snap <= 0:
            for k in range(3):
                u = (t * 0.6 + k / 3) % 1
                x, y = bez(u)
                c.drawCircle(x, y, 4 * thick, _paint(C.DEMON_GLOW, 0.9 * alpha, blur=3))
    if snap > 0:
        sparks(c, bez(0.5), t, snap, seed)
    return bez(0.5)


def sparks(c, at, t, k, seed="s", col=C.SYSTEM_CYAN):
    """The cyan burst where a tether snaps."""
    x, y = at
    c.drawCircle(x, y, 60 * (0.4 + k), _paint(col, 0.35 * (1 - k * 0.6), blur=26))
    c.drawCircle(x, y, 8 * (1 - k) + 2, _paint(C.NOIR_WHITE, 1 - k))
    for i in range(14):
        a = 2 * math.pi * hash01(seed, i, "a")
        L = (30 + 90 * hash01(seed, i, "l")) * (0.3 + k)
        r0 = L * 0.35
        p0 = (x + math.cos(a) * r0, y + math.sin(a) * r0)
        p1 = (x + math.cos(a) * L, y + math.sin(a) * L + 40 * k * k)
        c.drawLine(*p0, *p1, _paint(col, 0.9 * (1 - k * 0.7), fill=False, w=3, blur=1.5))
