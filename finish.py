"""Film finish, applied to the rendered pixels: grain, vignette, letterbox, fade-up.

Code draws perfect pixels; these four imperfections make it feel like film.
(Line boil lives in draw.Pen.)
"""
import functools

import numpy as np

from . import config as C
from .rng import seed_of


@functools.lru_cache(maxsize=8)
def _grain_tiles(w, h, n=6):
    """Grain at half resolution, smoothly upscaled: it reads as film grain on a phone and
    compresses ~6x better than per-pixel noise (which balloons the mp4)."""
    from PIL import Image
    tiles = []
    gw, gh = max(2, w // 2), max(2, h // 2)
    for i in range(n):
        r = np.random.default_rng(seed_of("grain", w, h, i))
        g = r.normal(0.0, 1.0, size=(gh, gw)).astype(np.float32)
        im = Image.fromarray(g, mode="F").resize((w, h), Image.BILINEAR)
        tiles.append(np.asarray(im, np.float32) * 1.25)
    return tiles


@functools.lru_cache(maxsize=8)
def _vignette(w, h, strength):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    nx = (x - w / 2) / (w / 2)
    ny = (y - h / 2) / (h / 2)
    d = np.sqrt(nx * nx * 0.8 + ny * ny)
    m = 1.0 - strength * np.clip((d - 0.45) / 0.85, 0, 1) ** 1.6
    return m[..., None].astype(np.float32)


def apply(img, frame, scale=1.0, grain=C.GRAIN, vignette=C.VIGNETTE, letterbox=C.LETTERBOX,
          fade_up=1.0, vertical=False, gamma=C.EXPOSURE_GAMMA):
    """img: HxWx3 uint8 -> HxWx3 uint8."""
    h, w = img.shape[:2]
    f = img.astype(np.float32)
    if gamma != 1.0:                   # lift the mid-darks (detail in dark scenes); black stays black
        # on brightness only: every channel scaled by the same factor, so hue and saturation don't move
        # (a per-channel curve saturates warm-white lamp light into gold, which the colour rule forbids)
        lum = f.max(axis=2, keepdims=True) / 255.0
        gain = np.where(lum > 1e-4, np.power(np.maximum(lum, 1e-4), gamma - 1.0), 1.0)
        f = np.minimum(f * gain, 255.0)
    if vignette > 0:
        f *= _vignette(w, h, vignette)
    if grain > 0:
        tiles = _grain_tiles(w, h)
        g = tiles[frame % len(tiles)]                     # fresh grain every frame, like film (a stepped grain read as lag)
        f += (g * grain * 255 * 0.6)[..., None]
    if fade_up < 1.0:
        f *= fade_up
    np.clip(f, 0, 255, out=f)
    out = f.astype(np.uint8)
    lb = int(round(letterbox * scale))
    if lb > 0 and not vertical:
        out[:lb] = 0
        out[h - lb:] = 0
    return out
