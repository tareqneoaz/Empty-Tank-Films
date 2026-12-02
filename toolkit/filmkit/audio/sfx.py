"""The sound kit: the recorded/generated effects in toolkit/assets/sfx/*.wav (48 kHz mono), by name."""
import functools

import numpy as np
import soundfile as sf

from .. import config as C

DIR = C.TOOLKIT / "assets" / "sfx"
KIT = sorted(p.stem for p in DIR.glob("*.wav"))


@functools.lru_cache(maxsize=64)
def get(name):
    x, sr = sf.read(str(DIR / f"{name}.wav"), dtype="float32", always_2d=False)
    if x.ndim > 1:
        x = x.mean(1)
    if sr != C.SR:
        from scipy.signal import resample_poly
        x = resample_poly(x, C.SR, sr).astype(np.float32)
    return x


def heartbeat():
    return get("heartbeat")
