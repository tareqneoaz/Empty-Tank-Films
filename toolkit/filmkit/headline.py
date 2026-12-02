"""The channel's thumbnail headline (director, 2026-11-07): dry-brush ink lettering in Hey August (Khurasan,
freeware incl. commercial use; LICENSE.txt beside the font), white ink with a soft shadow, centred across the top.
Shared by every film's thumbnails.py (moved here from planner/thumbnails.py)."""
import random
from pathlib import Path

import numpy as np
import skia
from PIL import Image, ImageFilter

BRUSH_FONT = Path(__file__).resolve().parents[1] / "assets" / "fonts" / "hey-august" / "HeyAugust.ttf"


def brush_headline(im, text_, ink=(0.97, 0.96, 0.93), max_size=230.0):
    """Big caps in the brush font, slight per-letter jitter, a clear word gap, fitted to 95% of the width."""
    W, H = im.size
    rnd = random.Random(text_)
    text_ = text_.upper()
    tf = skia.Typeface.MakeFromFile(str(BRUSH_FONT))
    size = max_size

    def layout(sz):
        f = skia.Font(tf, sz)
        ws = [f.measureText(ch) for ch in text_]
        return f, ws, sum(ws) + sz * 0.3 + sz * 0.22 * text_.count(" ")
    f, ws, total = layout(size)
    while total > W * 0.95 and size > 60:
        size -= 3
        f, ws, total = layout(size)
    f.setEdging(skia.Font.Edging.kAntiAlias)
    m = skia.Surface(W, H)                           # the ink mask, white on black
    c = m.getCanvas()
    c.clear(skia.ColorBLACK)
    x = (W - total) / 2 + size * 0.12
    base = size * 0.74 + 22
    pen = skia.Paint(Color=skia.ColorWHITE, AntiAlias=True, Style=skia.Paint.kStrokeAndFill_Style,
                     StrokeWidth=size * 0.01, StrokeJoin=skia.Paint.kRound_Join)
    for ch, w in zip(text_, ws):
        b = skia.TextBlob.MakeFromString(ch, f)
        if b:
            c.save()
            c.translate(x + w / 2, base + rnd.uniform(-6, 6))
            c.rotate(rnd.uniform(-1.5, 1.5))
            c.scale(1.0, rnd.uniform(0.95, 1.05))
            c.drawTextBlob(b, -w / 2, 0, pen)
            c.restore()
        x += w + (size * 0.22 if ch == " " else 0)
    mask = m.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[:, :, 0].astype(np.float32) / 255
    ink_a = np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))) / 255
    shadow = np.asarray(Image.fromarray((ink_a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(9))) / 255
    out = np.asarray(im.convert("RGB")).astype(np.float32) / 255
    out *= 1 - 0.75 * np.roll(np.roll(shadow, 7, 0), 5, 1)[..., None]     # a soft shadow lifts it off the dark
    out = out * (1 - ink_a[..., None]) + np.array(ink, np.float32) * ink_a[..., None]
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))
