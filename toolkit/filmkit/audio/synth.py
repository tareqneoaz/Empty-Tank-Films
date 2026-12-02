"""Instruments from maths (rebuilt 2026-12-02: the original module was not in the upload; same API the films'
sound.py call). Every instrument returns a mono float32 array at SR; a Bus places them in stereo.

    Bus(seconds).place(sig, t, gain, pan=0) ... .trim(seconds) -> stereo (n, 2)
    pad(notes, dur, amp, bright=1000)  piano(note, dur, amp)  bell(note, dur, amp)  music_box(note, dur, amp)
    kick(amp)  hat(amp)
"""
import numpy as np
from scipy.signal import butter, lfilter

from .. import config as C

SR = C.SR


def t_axis(dur):
    return np.arange(int(max(dur, 0.01) * SR)) / SR


def hz(note):
    return 440.0 * 2 ** ((note - 69) / 12)


def env(n, a=0.01, r=0.2, dur=None):
    """Attack / sustain / release envelope over n samples."""
    e = np.ones(n, np.float32)
    na, nr = min(n, int(a * SR)), min(n, int(r * SR))
    if na:
        e[:na] = np.linspace(0, 1, na)
    if nr:
        e[-nr:] *= np.linspace(1, 0, nr)
    return e


def lowpass(x, f):
    b, a = butter(2, min(f, SR / 2 - 100) / (SR / 2), "low")
    return lfilter(b, a, x).astype(np.float32)


def highpass(x, f):
    b, a = butter(2, f / (SR / 2), "high")
    return lfilter(b, a, x).astype(np.float32)


def pad(notes, dur, amp=0.3, bright=1000):
    t = t_axis(dur)
    x = np.zeros_like(t)
    for i, n in enumerate(notes):
        for det in (-0.07, 0.0, 0.07):                          # three detuned saws per note, filtered soft
            ph = (hz(n + det) * t + 0.13 * i) % 1.0
            x += (2 * ph - 1) / 3
    x = lowpass(x / max(1, len(notes)), bright)
    return (amp * x * env(len(t), 0.6, min(1.2, dur / 2))).astype(np.float32)


def piano(note, dur, amp=0.4):
    t = t_axis(dur)
    f = hz(note)
    x = sum(np.sin(2 * np.pi * f * k * t) * (0.6 ** (k - 1)) * np.exp(-t * (1.6 + 0.9 * k)) for k in range(1, 6))
    return (amp * x * env(len(t), 0.004, 0.08)).astype(np.float32)


def bell(note, dur, amp=0.3):
    t = t_axis(dur)
    f = hz(note)
    x = sum(w * np.sin(2 * np.pi * f * r * t) * np.exp(-t * d) for r, w, d in
            ((1.0, 1.0, 2.2), (2.76, 0.45, 4.0), (5.4, 0.25, 7.0), (8.9, 0.1, 10.0)))
    return (amp * x * env(len(t), 0.002, 0.05)).astype(np.float32)


def music_box(note, dur, amp=0.3):
    t = t_axis(dur)
    f = hz(note)
    x = np.sin(2 * np.pi * f * t) * np.exp(-t * 3.0) + 0.3 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 9.0)
    return (amp * x * env(len(t), 0.002, 0.05)).astype(np.float32)


def kick(amp=0.3):
    t = t_axis(0.4)
    f = 45 + 70 * np.exp(-t * 30)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)
    return (amp * x).astype(np.float32)


def hat(amp=0.1):
    t = t_axis(0.08)
    x = highpass(np.random.default_rng(7).standard_normal(len(t)).astype(np.float32), 7000) * np.exp(-t * 60)
    return (amp * x).astype(np.float32)


INSTRUMENTS = {"pad": lambda: pad([57, 60, 64], 2.0), "piano": lambda: piano(60, 2.0), "bell": lambda: bell(72, 2.0),
               "music_box": lambda: music_box(76, 2.0), "kick": kick, "hat": hat}


class Bus:
    """A stereo track. place() adds a mono or stereo signal at a time (s), with gain and pan (-1 left .. 1 right)."""

    def __init__(self, seconds):
        self.x = np.zeros((int(seconds * SR) + 1, 2), np.float32)

    def place(self, sig, t, gain=1.0, pan=0.0):
        i = int(round(t * SR))
        if i >= len(self.x) or sig is None or len(sig) == 0:
            return i
        if i < 0:
            sig, i = sig[-i:], 0
        sig = np.asarray(sig, np.float32)
        if sig.ndim == 1:
            l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
            sig = np.stack([sig * l * 1.414, sig * r * 1.414], 1)
        n = min(len(sig), len(self.x) - i)
        self.x[i:i + n] += sig[:n] * gain
        return i

    def trim(self, seconds):
        n = int(round(seconds * SR))
        out = np.zeros((n, 2), np.float32)
        m = min(n, len(self.x))
        out[:m] = self.x[:m]
        return out
