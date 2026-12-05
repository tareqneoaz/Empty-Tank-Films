"""USEFUL: the score. Mixing, ducking, levelling and loudness stay automatic (filmkit.audio.mix).
Scored by music_role and act, never by scene id.

A small, dry A-minor day, plucked like a tool tapped on a pipe. The motif (E-D-C) is "it'll hold": three notes that
step down and stop short of home, like a patch that only holds for now.
  Act I    the motif hangs on C: cheerful, unfinished.
  Act II   the C is cut short: every fix out there leaves one undone in here.
  Act III  (after the planned silence and the burst) one low hit and an open fifth; then the motif goes on down to A:
           he does the repair himself.
  Act IV   the same three notes land on C#, over A major: the valve turns home. Not triumph: the room goes quiet,
           one low bell under the thesis.
"""
from filmkit.audio.synth import Bus, bell, hat, kick, music_box, pad, piano

CHORDS = [[45, 52, 57, 60], [41, 48, 53, 57]]          # Am, F: the day
MOTIF = [(64, 0.5), (62, 0.5), (60, 1.5)]             # E D C: "it'll hold", left hanging
CUT = [(64, 0.5), (62, 0.5), (60, 0.35)]              # Act II: the same, cut off
CLOSE = [(64, 0.5), (62, 0.5), (60, 0.5), (57, 2.0)]  # Act III: down to A, the job done by hand
HOME = [(64, 0.5), (62, 0.5), (61, 2.5)]              # E D C#: over A major
HOME_CHORD = [45, 52, 57, 61]
TEMPO = 84
SCORE_LEVEL = 0.45                                     # the score under the foley: the drips and tools are heard


def _motif(bus, notes, t, spb, inst, gain, pan=0.1):
    for note, beats in notes:
        bus.place(inst(note, spb * beats + 0.8, 0.5), t, gain, pan=pan)
        t += spb * beats
    return t


def score(tl):
    total = tl["total_seconds"]
    bus = Bus(total + 3)
    spb = 60 / TEMPO
    for s in tl["scenes"]:
        t0, t1, role, act = s["start"], s["end"], s["music_role"], s.get("act", 1)
        d = t1 - t0
        if role == "quiet":
            bus.place(pad(CHORDS[0], d + 0.4, 0.24, bright=900), t0, 0.5)
            _motif(bus, MOTIF if act == 1 else (CUT if act == 2 else CLOSE), t0 + 0.6, spb,
                   music_box if act < 3 else piano, 0.42, pan=0.25)
        elif role == "warm":
            bus.place(pad(CHORDS[0], d + 0.4, 0.26, bright=1200), t0, 0.55)
            _motif(bus, CLOSE if act >= 3 else MOTIF, t0 + 0.6, spb, piano if act >= 3 else music_box, 0.45, pan=0.2)
        elif role == "tired":
            bus.place(pad(CHORDS[1], d + 0.4, 0.22, bright=800), t0, 0.5)
            for n in CHORDS[1][:2]:
                bus.place(piano(n - 12, d, 0.3), t0, 0.42)
            _motif(bus, MOTIF if act == 1 else CUT, t0 + 1.4, spb, piano, 0.36, pan=0.15)
        elif role == "beats":                           # running, mopping: a pulse under the work
            for k in range(int(d / spb)):
                if k % 2 == 0:
                    bus.place(kick(0.3), t0 + k * spb, 0.32)
                bus.place(hat(0.08), t0 + (k + 0.5) * spb, 0.28, pan=0.3)
            bus.place(pad(CHORDS[1], d + 0.2, 0.2, bright=1000), t0, 0.42)
        elif role == "open":                            # the burst: one low hit, an open fifth
            bus.place(kick(0.5), t0, 0.8)
            bus.place(pad([45, 52, 57, 64], d + 0.4, 0.28, bright=1300), t0 + 0.3, 0.55)
        elif role == "full":
            bus.place(pad(HOME_CHORD, d + 0.6, 0.30, bright=1400), t0, 0.55)
            if act >= 4 and s.get("retention_role") == "payoff":
                _motif(bus, HOME, t0 + 1.4, spb, piano, 0.45)     # lands on C# as the valve turns home
            else:
                bus.place(bell(45, 5.0, 0.3), t0 + 2.4, 0.35, pan=-0.2)   # one low bell under the thesis
        # "silent": nothing (the pipe's groan alone)
    out = bus.trim(total) * SCORE_LEVEL
    return out * _dips(tl, len(out))[:, None]


def _dips(tl, n, sr=48000, depth_db=-6.0, hold=0.35, ramp=0.03):
    """The score steps back under each planned sound change, so a short click or latch is heard over it."""
    import numpy as np
    g = np.ones(n, np.float32)
    lo = 10 ** (depth_db / 20)
    for s in tl["scenes"]:
        for a in s.get("audio_interrupts", []):
            i0, i1 = int((a["t"] - 0.05) * sr), int((a["t"] + hold) * sr)
            r = int(ramp * sr)
            if i0 - r < 0 or i1 + r > n:
                continue
            g[i0:i1] = np.minimum(g[i0:i1], lo)
            g[i0 - r:i0] = np.minimum(g[i0 - r:i0], np.linspace(1, lo, r))
            g[i1:i1 + r] = np.minimum(g[i1:i1 + r], np.linspace(lo, 1, r))
    return g
