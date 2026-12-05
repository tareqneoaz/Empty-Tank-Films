"""Text: narration captions, villain whispers, the thesis line.

Narration: calm, white, centred, top safe zone, half-second fades. Few and short.
Villain: small, violet, lower-case, drifts up and trembles. Born next to the villain.
Thesis: the second accent with a soft glow. Once only.
Text comes out exact: what you type is what is drawn.
"""
import functools
import math

import skia

from . import config as C
from .draw import paint
from .ease import clamp, ease_in_out
from .rng import noise1


@functools.lru_cache(maxsize=16)
def typeface(name):
    tf = skia.Typeface.MakeFromFile(str(C.FONTS / name))
    if tf is None:
        raise FileNotFoundError(f"Font not found: {C.FONTS / name}")
    return tf


@functools.lru_cache(maxsize=64)
def font(name, size):
    f = skia.Font(typeface(name), size)
    f.setEdging(skia.Font.Edging.kAntiAlias)
    f.setSubpixel(True)
    return f


def measure(text, size, name=None):
    f = font(name or C.FONT, size)
    w = f.measureText(text)
    m = f.getMetrics()
    return w, -m.fAscent, m.fDescent


def draw_text(canvas, text, x, y, size=C.CAPTION_SIZE, col=C.TEXT, alpha=1.0, align="center",
              name=None, glow=None, glow_alpha=0.6):
    """Draw one line. (x, y) is the baseline anchor. Returns the bounding box [x, y, w, h]."""
    f = font(name or C.FONT, size)
    w, asc, desc = measure(text, size, name)
    if align == "center":
        x0 = x - w / 2
    elif align == "right":
        x0 = x - w
    else:
        x0 = x
    blob = skia.TextBlob.MakeFromString(text, f)
    if glow:
        canvas.drawTextBlob(blob, x0, y, paint(fill=glow, alpha=glow_alpha * alpha, blur=size * 0.32))
    canvas.drawTextBlob(blob, x0, y, paint(fill=col, alpha=alpha))
    return [x0, y - asc, w, asc + desc]


def fade(t, t0, dur, f=C.CAPTION_FADE):
    if t < t0 or t > t0 + dur:
        return 0.0
    return min(clamp((t - t0) / f), clamp((t0 + dur - t) / f))


def backing(canvas, box, alpha):
    """A dark, soft-edged patch behind a line of text, so it never blends into what is behind it."""
    if C.TEXT_BACKING <= 0 or alpha <= 0:
        return
    import skia
    x, y, w, h = box
    pad = h * 0.35
    canvas.drawRoundRect(skia.Rect.MakeXYWH(x - pad, y - pad * 0.6, w + 2 * pad, h + 1.2 * pad), h * 0.4, h * 0.4,
                         paint(fill=C.OUTLINE, alpha=C.TEXT_BACKING * alpha, blur=h * 0.35))


def text_box(text, x, y, size, align="center", name=None):
    w, asc, desc = measure(text, size, name)
    x0 = x - w / 2 if align == "center" else (x - w if align == "right" else x)
    return [x0, y - asc, w, asc + desc]


def caption(canvas, text, alpha, frame_w=C.W, frame_h=C.H, y=None, line=1, col=C.TEXT, size=None):
    """Narration caption in the top safe zone (below the letterbox), always at the same height; line 2 sits
    just below line 1 (a two-line closing remark)."""
    y = y if y is not None else C.LETTERBOX + frame_h * C.CAPTION_Y + (line - 1) * C.CAPTION_LINE2
    size = size or C.CAPTION_SIZE                          # a caption's "size": large intro / end text
    backing(canvas, text_box(text, frame_w / 2, y, size, name=C.CAPTION_FONT), alpha)
    return draw_text(canvas, text, frame_w / 2, y, size, col, alpha, name=C.CAPTION_FONT)


def villain_line(canvas, text, x, y, t, t0, dur, size=None, col=None):
    """Small, violet, lower-case; drifts up and trembles while on screen. Noir films pass a bigger crimson."""
    size, col = size or C.VILLAIN_SIZE, col or C.VILLAIN_TEXT
    a = fade(t, t0, dur, 0.25)
    if a <= 0:
        return None
    u = clamp((t - t0) / max(dur, 0.01))
    dy = -28 * ease_in_out(u)
    jx = noise1(t * 22, text, "jx") * 1.6
    jy = noise1(t * 22, text, "jy") * 1.6
    backing(canvas, text_box(text.lower(), x + jx, y + dy + jy, size, name=C.FONT_VILLAIN), a)
    return draw_text(canvas, text.lower(), x + jx, y + dy + jy, size, col, a,
                     name=C.FONT_VILLAIN, glow=C.VILLAIN, glow_alpha=0.55)


def thesis(canvas, text, t, t0, dur, frame_w=C.W, frame_h=C.H, y=None, x=None):
    """The gold line. x, y: optional centre-x and baseline (default: centred, mid-frame)."""
    a = fade(t, t0, dur, 0.8)
    if a <= 0:
        return None
    y = y if y is not None else frame_h * 0.5
    x = x if x is not None else frame_w / 2
    lines = [text]
    if measure(text, C.THESIS_SIZE)[0] > frame_w - 80:     # a narrow (vertical) frame: two balanced lines,
        words = text.split()                               # never smaller than the 60 px minimum
        best = min(range(1, len(words)), key=lambda k: max(measure(" ".join(words[:k]), C.THESIS_SIZE)[0],
                                                           measure(" ".join(words[k:]), C.THESIS_SIZE)[0]))
        lines = [" ".join(words[:best]), " ".join(words[best:])]
        if max(measure(ln, C.THESIS_SIZE)[0] for ln in lines) > frame_w - 80:   # still too wide: wrap word by word
            lines, cur = [], ""
            for w in words:
                cand = (cur + " " + w).strip()
                if cur and measure(cand, C.THESIS_SIZE)[0] > frame_w - 80:
                    lines.append(cur)
                    cur = w
                else:
                    cur = cand
            lines.append(cur)
    boxes = []
    for i, line in enumerate(lines):
        ly = y + i * C.THESIS_SIZE * 1.25
        backing(canvas, text_box(line, x, ly, C.THESIS_SIZE), a)
        boxes.append(draw_text(canvas, line, x, ly, C.THESIS_SIZE, C.FIRST_LIGHT, a,
                               glow=C.FIRST_LIGHT, glow_alpha=0.7))
    x0 = min(b[0] for b in boxes)
    y0 = min(b[1] for b in boxes)
    x1 = max(b[0] + b[2] for b in boxes)
    y1 = max(b[1] + b[3] for b in boxes)
    return [x0, y0, x1 - x0, y1 - y0]


def overlaps(a, b):
    return not (a[0] + a[2] < b[0] or b[0] + b[2] < a[0] or a[1] + a[3] < b[1] or b[1] + b[3] < a[1])


def words_per_sec(text, dur):
    return len(text.split()) / max(dur, 0.01)
