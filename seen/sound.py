"""THE SILENCE AFTER SEEN: the score. Mixing, ducking, levelling and loudness stay automatic (filmkit.audio.mix).
Scored by music_role and act, never by scene id.

A small, dry D-minor day. The motif (A-G-F) is "seen": three notes that stop where an answer should come.
  Act I    the motif hangs on F, left open: a message waiting.
  Act II   the F is cut short: nothing comes back, and he cuts things short.
  Act III  (warm) the motif goes on down to D: he answers people. The phrase closes.
  Act IV   the same three notes land on F#, over D major: an answer, not a resolution.
The turn (after the planned silence) gets one low hit and an open fifth. The last scene: the music stops on his
breath, a beat of nothing, then one low bell under the thesis.
"""
import numpy as np

from filmkit.audio.synth import SR, Bus, bell, hat, kick, music_box, pad, piano

CHORDS = [[50, 57, 62, 65], [46, 53, 58, 62]]          # Dm, Bb: the day
MOTIF = [(69, 0.5), (67, 0.5), (65, 1.5)]             # A G F: "seen", left hanging
CUT = [(69, 0.5), (67, 0.5), (65, 0.35)]              # Act II: the same, cut off
CLOSE = [(69, 0.5), (67, 0.5), (65, 0.5), (62, 2.0)]  # Act III: down to D, the phrase answered
HOME = [(69, 0.5), (67, 0.5), (66, 2.5)]              # A G F#: over D major
HOME_CHORD = [50, 57, 62, 66]
TEMPO = 76
SCORE_LEVEL = 0.6                                      # the score under the foley: actions are heard (-4.4 dB)


def _motif(bus, notes, t, spb, inst, gain, pan=0.1):
    for note, beats in notes:
        bus.place(inst(note, spb * beats + 0.8, 0.5), t, gain, pan=pan)
        t += spb * beats
    return t


def _black_card(s):
    """The start of a scene's black card (the cut to black for the thesis), if it has one."""
    for sh in s.get("shots", []):
        if "black" in sh.get("angle", ""):
            return sh["start"]
    return None


def score(tl):
    total = tl["total_seconds"]
    bus = Bus(total + 3)
    spb = 60 / TEMPO
    for s in tl["scenes"]:
        t0, t1, role, act = s["start"], s["end"], s["music_role"], s.get("act", 1)
        d = t1 - t0
        if role == "quiet":
            bus.place(pad(CHORDS[0], d + 0.4, 0.26, bright=900), t0, 0.55)
            _motif(bus, MOTIF if act == 1 else CUT, t0 + 0.6, spb, music_box, 0.45, pan=0.25)
        elif role == "warm":
            bus.place(pad(CHORDS[0], d + 0.4, 0.26, bright=1200), t0, 0.55)
            _motif(bus, CLOSE if act >= 3 else MOTIF, t0 + 0.6, spb, piano if act >= 3 else music_box, 0.45, pan=0.2)
        elif role == "tired":
            bus.place(pad(CHORDS[1], d + 0.4, 0.24, bright=800), t0, 0.5)
            for n in CHORDS[1][:2]:
                bus.place(piano(n - 12, d, 0.32), t0, 0.45)
            _motif(bus, MOTIF if act == 1 else CUT, t0 + 1.4, spb, piano, 0.38, pan=0.15)
        elif role == "beats":                           # drafting: a pulse to hide behind
            for k in range(int(d / spb)):
                if k % 2 == 0:
                    bus.place(kick(0.3), t0 + k * spb, 0.35)
                bus.place(hat(0.08), t0 + (k + 0.5) * spb, 0.3, pan=0.3)
            bus.place(pad(CHORDS[1], d + 0.2, 0.22, bright=1000), t0, 0.45)
        elif role == "open":
            bus.place(kick(0.5), t0, 0.8)
            bus.place(pad([50, 57, 62, 69], d + 0.4, 0.28, bright=1300), t0 + 0.3, 0.55)
        elif role == "full":
            card = _black_card(s)
            end = (card - 0.25) if card else t1          # the music stops on his breath, before the cut to black
            bus.place(pad(HOME_CHORD, end - t0 + 0.6, 0.30, bright=1400), t0, 0.55)
            _motif(bus, HOME, t0 + 0.4, spb, piano, 0.45)
            if card is None:
                bus.place(bell(86, 3.0, 0.25), t0 + 0.4 + spb, 0.25, pan=-0.2)
    out = bus.trim(total) * SCORE_LEVEL
    for s in tl["scenes"]:                              # the breath: a hard stop, a beat of nothing, one low bell
        card = _black_card(s)
        if card is None:
            continue
        a, b = int((card - 0.25) * SR), int(card * SR)
        k = int(0.06 * SR)
        out[a:a + k] *= np.linspace(1, 0, k)[:, None]
        out[a + k:] = 0.0
        tail = Bus(total + 6)
        tail.place(bell(50, 5.0, 0.35), card + 0.3, 0.5)
        tail.place(pad([50, 57, 62], s["end"] - card, 0.16, bright=700), card + 0.3, 0.35)
        out += tail.trim(total)
    return out
