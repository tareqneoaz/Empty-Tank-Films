"""THE SILENCE AFTER SEEN: the score (placeholder for the animatic; step 6 sets it properly).
Mixing, ducking, levelling and loudness stay automatic (filmkit.audio.mix). Scored by music_role, never by scene id.

A small, dry D-minor day. The motif (A-G-F) is "seen": it stops on F every time nothing comes back. The turn gets
one low hit and an open fifth. In the cafe the same three notes land on D major: an answer, not a resolution.
"""
from filmkit.audio.synth import Bus, bell, kick, music_box, pad, piano

CHORDS = [[50, 57, 62, 65], [46, 53, 58, 62]]          # Dm, Bb: the day
MOTIF = [(69, 0.5), (67, 0.5), (65, 1.5)]             # A G F: "seen", left hanging
HOME = [(69, 0.5), (67, 0.5), (66, 2.5)]              # A G F#: over D major
HOME_CHORD = [50, 57, 62, 66]
TEMPO = 76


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
        t0, t1, role = s["start"], s["end"], s["music_role"]
        d = t1 - t0
        if role in ("quiet", "warm"):
            bus.place(pad(CHORDS[0], d + 0.4, 0.26, bright=900 if role == "quiet" else 1200), t0, 0.55)
            _motif(bus, MOTIF, t0 + 0.6, spb, music_box, 0.45, pan=0.25)
        elif role == "tired":
            bus.place(pad(CHORDS[1], d + 0.4, 0.24, bright=800), t0, 0.5)
            for n in CHORDS[1][:2]:
                bus.place(piano(n - 12, d, 0.32), t0, 0.45)
            _motif(bus, MOTIF, t0 + 1.4, spb, piano, 0.38, pan=0.15)
        elif role == "beats":
            for k in range(int(d / (spb * 2))):
                bus.place(kick(0.3), t0 + k * spb * 2, 0.35)
            bus.place(pad(CHORDS[1], d + 0.2, 0.22, bright=1000), t0, 0.45)
        elif role == "open":
            bus.place(kick(0.5), t0, 0.8)
            bus.place(pad([50, 57, 62, 69], d + 0.4, 0.28, bright=1300), t0 + 0.3, 0.55)
        elif role == "full":
            bus.place(pad(HOME_CHORD, d + 0.6, 0.30, bright=1400), t0, 0.55)
            _motif(bus, HOME, t0 + 0.4, spb, piano, 0.45)
            bus.place(bell(86, 3.0, 0.25), t0 + 0.4 + spb, 0.25, pan=-0.2)
    return bus.trim(total)
