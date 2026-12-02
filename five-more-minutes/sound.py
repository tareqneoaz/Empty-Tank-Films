"""FIVE MORE MINUTES: the score. Mixing, ducking, levelling, limiting and loudness stay automatic (filmkit.audio.mix).

A sleepy D-major morning. The motif (F#-E-C#) is "five more min-": it stops on the leading note every time he snoozes
and never resolves until the gold thesis line, where the same three notes land home on D and ring through the end
card (method: HOME lands ON the thesis, found by its time; scenes after it stay resolved). Scored by music_role,
never by scene id. extra() adds the wind-up clock's twin-bell rattle wherever the bells ring (the effects library
only has a phone buzz), and lets it run down, slowing, when the spring dies.
"""
from filmkit.audio.synth import Bus, bell, hat, kick, music_box, pad, piano

# ---- film-specific choices -----------------------------------------------------------------
CHORDS = [[50, 54, 57, 61], [47, 50, 54, 57], [43, 47, 50, 54], [45, 49, 52, 55]]   # Dmaj7 Bm7 Gmaj7 A7: a soft morning
MOTIF = [(78, 1.0), (76, 0.5), (73, 2.5)]            # F# E C#: "five more min-", left hanging
HOME = [(78, 1.0), (76, 0.5), (73, 1.0), (74, 3.0)]  # the same three notes, answered: home on D
TEMPO = 66
BELLS = (88, 91)                                      # the twin bells: E7 and G7, struck in turn
# ---------------------------------------------------------------------------------------------


def _every(t0, t1, step):
    k, t = 0, t0
    while t < t1 - 1e-6:
        yield k, t
        k += 1
        t = t0 + k * step


def _motif(bus, notes, t, spb, inst, gain, pan=0.1):
    for note, beats in notes:
        bus.place(inst(note, spb * beats + 0.6, 0.5), t, gain, pan=pan)
        t += spb * beats
    return t


def score(tl):
    bus = Bus(tl["total_seconds"] + 2)
    spb = 60 / TEMPO
    th = tl.get("thesis_line") or {}
    home_at = th.get("t")
    home_scene = next((s for s in tl["scenes"] if home_at is not None and s["start"] <= home_at < s["end"]),
                      tl["scenes"][-1])
    if home_at is None:
        home_at = home_scene["start"] + 1.0
    resolved = False
    for idx, s in enumerate(tl["scenes"]):
        t0, t1, role = s["start"], s["end"], s["music_role"]
        if s is home_scene:
            resolved = True
            pre = max(t0, home_at - spb * 3.5)
            bus.place(pad(CHORDS[-1], pre - t0 + spb * 3.5, 0.3, bright=1200), t0, 0.5)
            for k, t in _every(t0, pre, 1.0):
                bus.place(kick(0.28), t, 0.4)
            _motif(bus, HOME[:-1], pre, spb, piano, 0.45)
            home_chord = [HOME[-1][0] - 24, HOME[-1][0] - 12, HOME[-1][0] - 8, HOME[-1][0] - 5]
            bus.place(pad(home_chord, t1 - home_at + 0.5, 0.34, bright=1400), home_at, 0.6)
            bus.place(piano(HOME[-1][0], t1 - home_at, 0.5), home_at, 0.75, pan=0.1)
            bus.place(bell(HOME[-1][0] + 12, 3.5, 0.28), home_at, 0.3, pan=-0.2)
            continue
        if resolved:                              # after the thesis: the home chord, held, warm (the end card)
            for k, t in _every(t0, t1, spb * 4):
                bus.place(pad([50, 57, 62, 66], spb * 4.4, 0.3, bright=1300), t, 0.5)
                bus.place(music_box(74 + (7 if k % 2 else 0), 1.6, 0.4), t + spb * 2, 0.3, pan=0.2)
            continue
        if role == "silent":
            continue
        if role == "quiet":                       # cold pad; the motif on a music box at the hook and at the turn
            for k, t in _every(t0, t1, spb * 4):
                bus.place(pad(CHORDS[k % len(CHORDS)], spb * 4.4, 0.25, bright=900), t, 0.55)
            if idx == 0 or s["retention_role"] == "turn":
                _motif(bus, MOTIF, t0 + 1.2, spb, music_box, 0.5, pan=0.25)
        elif role == "warm":                      # the false victory: soft piano, the motif sounding sure of itself
            for k, t in _every(t0, t1, spb * 4):
                for i, n in enumerate(CHORDS[(k + 1) % len(CHORDS)][:3]):
                    bus.place(piano(n, spb * 3.8, 0.38), t + i * 0.03, 0.6)
            _motif(bus, MOTIF, t0 + spb * 4, spb, piano, 0.38)
        elif role == "beats":                     # the snooze routine: a lazy pulse and a faint hat
            for k, t in _every(t0, t1, 60 / 88 / 2):
                bus.place(piano(CHORDS[0][0] - 12, 0.25, 0.3), t, 0.42)
                if k % 2:
                    bus.place(hat(0.1), t, 0.22, pan=0.3)
            for k, t in _every(t0, t1, spb * 4):
                bus.place(pad(CHORDS[k % len(CHORDS)], spb * 4.2, 0.22, bright=800), t, 0.4)
        elif role == "tired":                     # low piano, motif fragments that stop short
            for k, t in _every(t0, t1, spb * 4):
                for n in CHORDS[k % len(CHORDS)]:
                    bus.place(piano(n - 12, spb * 3.5, 0.38), t, 0.6)
                bus.place(piano(MOTIF[k % 2][0] - 12, spb * 1.4, 0.3), t + spb * 2, 0.5, pan=0.15)
        elif role in ("open", "full"):            # after the turn: the suspended chord, a heartbeat-slow pulse
            for k, t in _every(t0, t1, 1.0):
                bus.place(kick(0.3), t, 0.42)
            for k, t in _every(t0, t1, spb * 4):
                bus.place(pad(CHORDS[-1], spb * 4.4, 0.3, bright=1100), t, 0.55)
    return bus.trim(tl["total_seconds"])


def _event(s, key):
    for e in s["new_info_events"]:
        if e["what"].startswith(key):
            return e["t"]
    return None


def _rattle(fx, t0, t1, gain=0.32, slow_from=None):
    """The hammer between the twin bells: strikes alternating bells, about 22 a second; from `slow_from` the spring
    runs down and the strikes space out and soften."""
    t, k = t0, 0
    while t < t1:
        dt = 0.045
        g = gain
        if slow_from is not None and t > slow_from:
            u = min(1.0, (t - slow_from) / max(t1 - slow_from, 0.01))
            dt = 0.045 + 0.35 * u * u
            g = gain * (1 - 0.8 * u)
        fx.place(bell(BELLS[k % 2], 0.25, 0.5), t, g, pan=-0.25 if k % 2 else -0.15)
        t += dt
        k += 1


def extra(tl, music, fx, amb, vox):
    for s in tl["scenes"]:
        sid = s["id"]
        if sid == "s1":
            _rattle(fx, s["start"] + 0.12, _event(s, "the first slap"))
        elif sid == "s5":
            _rattle(fx, s["start"] + 0.2, _event(s, "two quick slaps"))
        elif sid == "s6":
            _rattle(fx, s["start"] + 0.05, _event(s, "slap, slap"))
        elif sid == "s8":                         # the relapse: the bells start, then the spring runs down
            r = _event(s, "relapse:")
            _rattle(fx, s["start"] + 0.2, r + 1.2, gain=0.26, slow_from=r)
