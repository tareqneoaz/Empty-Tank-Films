"""The villain's whisper. On Windows the original used System.Speech; this rebuild (2026-12-02) uses espeak-ng's
whisper voice where it is installed (Linux), lowered, softened and given a little room. Returns mono float32 at SR
or None when no speech engine is available."""
import shutil
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

from .. import config as C
from .synth import highpass, lowpass


def villain_voice(text, fit=None):
    exe = shutil.which("espeak-ng") or shutil.which("espeak")
    if not exe:
        return None
    speed = 125
    for _ in range(6):                                      # slow it or speed it until it fits its time on screen
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "v.wav"
            subprocess.run([exe, "-v", "en-us+whisper", "-s", str(speed), "-p", "28", "-w", str(out), text],
                           check=True, capture_output=True)
            x, sr = sf.read(str(out), dtype="float32")
        x = resample_poly(x, C.SR, sr).astype(np.float32)
        nz = np.where(np.abs(x) > 0.01)[0]
        x = x[max(0, nz[0] - 200): nz[-1] + 2000] if len(nz) else x
        dur = len(x) / C.SR
        if not fit or 0.7 * fit <= dur <= 0.95 * fit:
            break
        speed = int(speed * dur / (0.85 * fit))
    x = lowpass(highpass(x, 160), 6500)
    room = np.zeros(len(x) + int(0.25 * C.SR), np.float32)  # a short, close room
    room[:len(x)] += x
    for d, g in ((0.023, 0.25), (0.041, 0.15), (0.067, 0.08)):
        k = int(d * C.SR)
        room[k:k + len(x)] += g * x
    return room / (np.abs(room).max() + 1e-9) * 0.7
