"""CLEAN SHEET: the score. Mixing, ducking, levelling and loudness stay automatic (filmkit.audio.mix).
Scored by music_role and act, never by scene id.

A small D-minor music box, dry as pencil on paper. The motif (A-G-F-E) is "getting ready": four notes that step down
and stop one short of home, like a line he never finishes.
  Act I    the motif hangs on E: pleasant, unfinished.
  Act II   the same four notes, the last one cut short: another day of getting ready.
  Act III  near silence for the eraser; then the motif goes on down to D on the piano: he draws past the mistake.
  Act IV   the same notes land on F#, over D major: the first mark at sunrise. Not triumph, a beginning.
"""
from filmkit.audio.synth import Bus, bell, hat, kick, music_box, pad, piano

CHORDS = [[50, 57, 62, 65], [46, 53, 58, 62]]          # Dm, Bb: the getting ready
MOTIF = [(69, 0.5), (67, 0.5), (65, 0.5), (64, 1.5)]   # A G F E: left hanging
CUT = [(69, 0.5), (67, 0.5), (65, 0.5), (64, 0.3)]     # Act II: the same, cut off
CLOSE = [(69, 0.5), (67, 0.5), (65, 0.5), (64, 0.5), (62, 2.0)]   # Act III: down to D, the line kept
HOME = [(69, 0.5), (67, 0.5), (66, 2.5)]              # A G F#: over D major
HOME_CHORD = [50, 57, 62, 66]
TEMPO = 80
SCORE_LEVEL = 0.42                                     # the score under the foley: pencil and paper are heard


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
            if act >= 4:                                # sunrise: the motif lands on F#, over D major
                bus.place(pad(HOME_CHORD, d + 0.6, 0.28, bright=1400), t0, 0.55)
                if s.get("retention_role") == "payoff":
                    _motif(bus, HOME, t0 + 8.0, spb, piano, 0.45)
                else:
                    bus.place(bell(50, 5.0, 0.3), t0 + 0.6, 0.3, pan=-0.2)
            else:
                bus.place(pad(CHORDS[0], d + 0.4, 0.26, bright=1200), t0, 0.55)
                _motif(bus, CLOSE if act >= 3 else MOTIF, t0 + 0.6, spb, piano if act >= 3 else music_box, 0.45)
        elif role == "tired":
            bus.place(pad(CHORDS[1], d + 0.4, 0.22, bright=800), t0, 0.5)
            for n in CHORDS[1][:2]:
                bus.place(piano(n - 12, d, 0.3), t0, 0.42)
            _motif(bus, MOTIF if act == 1 else CUT, t0 + 1.4, spb, piano, 0.36, pan=0.15)
        elif role == "beats":                           # the getting ready: a soft pulse, busy and going nowhere
            for k in range(int(d / spb)):
                if k % 2 == 0:
                    bus.place(kick(0.3), t0 + k * spb, 0.32)
                bus.place(hat(0.08), t0 + (k + 0.5) * spb, 0.28, pan=0.3)
            bus.place(pad(CHORDS[1], d + 0.2, 0.2, bright=1000), t0, 0.42)
        elif role == "open":                            # after the eraser: an open fifth, the motif home to D
            bus.place(pad([50, 57, 62, 69], d + 0.4, 0.26, bright=1300), t0, 0.5)
            if s.get("act", 1) == 3 and s["start"] < tl["biggest_hit"] + 15:
                _motif(bus, CLOSE, t0 + 1.0, spb, piano, 0.42)
        elif role == "full":
            bus.place(pad(HOME_CHORD, d + 0.6, 0.30, bright=1400), t0, 0.55)
            if act >= 4 and s.get("retention_role") == "payoff":
                _motif(bus, HOME, t0 + 1.4, spb, piano, 0.45)     # lands on C# as the valve turns home
            else:
                bus.place(bell(45, 5.0, 0.3), t0 + 2.4, 0.35, pan=-0.2)   # one low bell under the thesis
        # "silent": nothing (the bag, the eraser: pencil and paper alone)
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
