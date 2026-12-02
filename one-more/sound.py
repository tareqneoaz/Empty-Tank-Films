"""ONE MORE: the score. Mixing, ducking, levelling, limiting and loudness stay automatic (filmkit.audio.mix).

A small A-minor night. The motif (E-D-C) is "one more": it hangs on C over an unresolved F every time the countdown
wins. The turn has no music, only the thud. At the sunrise the same three notes land home on a C major chord under the
gold thesis. Scored by music_role, never by scene id.
"""
from filmkit.audio.synth import Bus, bell, kick, music_box, pad, piano

CHORDS = [[45, 52, 57, 60], [41, 48, 53, 57]]         # Am, F: the night
MOTIF = [(76, 0.5), (74, 0.5), (72, 1.5)]            # E D C: "one more", left hanging
HOME = [(76, 0.5), (74, 0.5), (72, 2.5)]             # the same notes over C major: home
HOME_CHORD = [48, 55, 60, 64]
TEMPO = 72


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
        if role == "quiet":                       # a cold pad; the motif on a music box, hanging
            bus.place(pad(CHORDS[0], d + 0.4, 0.28, bright=900), t0, 0.6)
            _motif(bus, MOTIF, t0 + 0.5, spb, music_box, 0.5, pan=0.25)
        elif role == "tired":                     # low piano under the whisper; the motif again, lower, as it wins
            bus.place(pad(CHORDS[1], d + 0.4, 0.26, bright=800), t0, 0.55)
            for n in CHORDS[1]:
                bus.place(piano(n - 12, d, 0.36), t0, 0.5)
            _motif(bus, MOTIF, t0 + 1.9, spb, piano, 0.4, pan=0.15)
        elif role == "beats":                     # the turn: one low hit under the thud, then a held breath
            bus.place(kick(0.5), s["start"] + 0.25, 0.9)
            bus.place(pad([45, 52, 57, 64], d + 0.2, 0.26, bright=1100), t0 + 0.25, 0.6)
        elif role in ("open", "full"):            # sunrise: home
            bus.place(pad(HOME_CHORD, d + 0.6, 0.32, bright=1400), t0, 0.6)
            _motif(bus, HOME, t0 + 0.2, spb, piano, 0.5)
            bus.place(bell(84, 3.0, 0.25), t0 + 0.2 + spb, 0.3, pan=-0.2)
    return bus.trim(total)
