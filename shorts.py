"""Builds the three vertical Shorts (hook, moment, loop) as film folders next to this one:

    python shorts.py        (from this folder, toolkit venv active)

Each Short is a list of pieces cut from this film (film-time ranges). Its timeline.json is those
pieces laid end to end (times from 0), its scenes.py runs THIS film's scene functions at the
mapped film time, and its sound.py slices THIS film's score, so picture and music match the master.
Render each with: python -m filmkit.render "../<folder>" --vertical --full
"""
import copy
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
TL = json.loads((HERE / "timeline.json").read_text(encoding="utf-8"))

# ---- the film's cuts (replace) -------------------------------------------
# pieces: film-time ranges laid end to end. Optional per Short:
#   end_card=(t0, t1, "Watch the full film.")       hold the last frame under a pointer line
#   end_cut=dict(at=t, film_t=T, rate=0.35)           second half of the end card cuts to film time T (slowed)
#   intro_caption=(t, dur, "text")                    a caption added to the first scene
#   tail=dict(film_from=T, cam=(cx, cy, zoom), focus_at=0.0)   loop: from film time T, reframe to the opening
# Defaults below are worked out from the timeline so a fresh template runs; set real ranges per film.
SHORTS = {
    "hook": dict(pieces=[(0.0, 39.0)], loop="bridge",
                 end_card=(39.0, 41.7, "Watch the full film."),
                 note="Hook cut (director 2026-11-24: one Short, on the hook): the alarm, the double's five more "
                      "minutes, the snooze, the room, the foot on the tile, tomorrow's 6:00 note a hand closer, "
                      "'tomorrow you'll be early.' Ends on the open question, then a pointer to the full film."),
}
# -----------------------------------------------------------------------------


def shift(ev, d):
    e = dict(ev)
    e["t"] = round(e["t"] + d, 3)
    if "id" in e:
        e["id"] = f"{e.get('sfx', 'ev')}_{e['t']:g}".replace(".", "_")
    return e


def build(name, spec):
    out_tl = {k: copy.deepcopy(v) for k, v in TL.items() if k != "scenes"}
    out_tl["title"] = f"{TL['title']} ({name} Short)"
    out_tl["film_id"] = f"{TL['film_id']}-{name}"
    out_tl["loop_or_bridge"] = {"type": spec["loop"], "note": spec["note"]}
    scenes, pieces_map, t_out = [], [], 0.0
    for (a, b) in spec["pieces"]:
        d = t_out - a
        pieces_map.append([round(t_out, 3), round(t_out + b - a, 3), a])
        for s in TL["scenes"]:
            lo, hi = max(a, s["start"]), min(b, s["end"])
            if hi - lo < 0.2:
                continue
            n = copy.deepcopy(s)
            n["id"] = f"{s['id']}_{len(scenes)}"
            n["orig_id"] = s["id"]
            n["start"], n["end"] = round(lo + d, 3), round(hi + d, 3)
            for g in ("new_info_events", "audio_interrupts", "cues"):
                n[g] = [shift(e, d) for e in s[g] if lo - 1e-6 <= e["t"] < hi - 1e-6]
            for g in ("captions", "villain_lines"):    # only whole lines, never half a caption
                n[g] = [shift(e, d) for e in s[g] if e["t"] >= lo - 1e-6 and e["t"] + e["dur"] <= hi + 1e-6]
            shots = [sh for sh in s["shots"] if sh["start"] < hi - 1e-6]
            keep = [sh for sh in shots if sh["start"] >= lo - 1e-6]
            before = [sh for sh in shots if sh["start"] < lo - 1e-6]
            if before:                             # the shot already running at the cut starts the piece
                first = dict(before[-1], start=lo)
                keep = [first] + keep
            n["shots"] = [dict(sh, start=round(sh["start"] + d, 3)) for sh in keep]
            if not n["open_loop"] and not n["closes_loop"] and n["retention_role"] not in ("payoff", "mirror", "bridge"):
                n["open_loop"] = None
            scenes.append(n)
        t_out += b - a
    th = TL["thesis_line"]
    out_tl["thesis_line"] = dict(th, t=999.0, dur=1.0)       # off unless the thesis is inside a piece
    for (o0, o1, a) in pieces_map:
        if a <= th["t"] and th["t"] + th["dur"] <= a + (o1 - o0) + 1e-6:
            out_tl["thesis_line"] = dict(th, t=round(th["t"] - a + o0, 3))
    if spec.get("end_card"):
        c0, c1, text = spec["end_card"]
        last = scenes[-1]
        card = copy.deepcopy(last)
        card.update(id="endcard", orig_id="endcard", start=c0, end=c1, beat="End card: a pointer to the full film.",
                    new_info_events=[{"t": c0, "what": "end card"}], audio_interrupts=[{"t": c0, "what": "music holds"}],
                    cues=[{"id": "tick_endcard", "t": c0 + 0.2, "sfx": "tick", "gain": 0.2}],
                    captions=[{"t": round((spec.get("end_cut") or {}).get("at", c0) + 0.05, 3),
                               "dur": round(c1 - (spec.get("end_cut") or {}).get("at", c0) - 0.1, 3), "text": text}],
                    villain_lines=[],
                    retention_role="bridge", open_loop=None, closes_loop=None,
                    shots=[dict(last["shots"][-1], start=c0, size="medium", move="slow push-in 4%",
                                note="the last frame held under the pointer")])
        if spec.get("end_cut"):
            ec = spec["end_cut"]
            card["shots"].append(dict(card["shots"][0], start=ec["at"], size="insert", move="push-in 3%",
                                      note="the open question"))
            card["new_info_events"].append({"t": ec["at"], "what": "the open question"})
            card["cues"].append({"id": "tick_endcut", "t": ec["at"] + 0.1, "sfx": "tick", "gain": 0.3})
            out_tl["end_cut"] = ec
        scenes.append(card)
        pieces_map.append([c0, c1, None])
        t_out = c1
    if spec.get("intro_caption"):
        t0, dur, text = spec["intro_caption"]
        scenes[0]["captions"].insert(0, {"t": t0, "dur": dur, "text": text})
    out_tl["scenes"] = scenes
    out_tl["total_seconds"] = round(t_out, 3)
    hits = [h for (o0, o1, a) in pieces_map if a is not None for h in [TL["biggest_hit"]] if a <= h < a + (o1 - o0)]
    out_tl["biggest_hit"] = round(hits[0] - next(a for (o0, o1, a) in pieces_map if a is not None and a <= hits[0] < a + (o1 - o0)) +
                                  next(o0 for (o0, o1, a) in pieces_map if a is not None and a <= hits[0] < a + (o1 - o0)), 3) \
        if hits else round(t_out / 2, 3)
    if spec.get("tail"):
        tail = spec["tail"]
        o0, o1, a = pieces_map[-1]
        at = round(o0 + tail["film_from"] - a, 3)
        last = scenes[-1]
        last["shots"].append(dict(last["shots"][-1], start=at, size="insert", move="hold",
                                  note="the opening insert's framing: the loop's last frame is its first"))
        last["new_info_events"].append({"t": at, "what": "the opening framing, as at the start"})
        out_tl["loop_tail"] = dict(tail, at=at, dur=round(o1 - at, 3))
        last["cues"].append({"id": "whoosh_tail", "t": round(at + 0.1, 3), "sfx": "whoosh", "gain": 0.25})
    folder = HERE.parent / f"{HERE.name}-{name}"
    folder.mkdir(exist_ok=True)
    (folder / "timeline.json").write_text(json.dumps(out_tl, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    (folder / "pieces.json").write_text(json.dumps(pieces_map) + "\n", encoding="utf-8")
    (folder / "scenes.py").write_text(SCENES_PY.format(film=HERE.name), encoding="utf-8")
    (folder / "sound.py").write_text(SOUND_PY.format(film=HERE.name), encoding="utf-8")
    (folder / "seed.md").write_text(f"Vertical Short cut from ../{HERE.name}. {spec['note']}\n", encoding="utf-8")
    print("built", folder.name, f"{t_out:.1f} s,", len(scenes), "scenes")


SCENES_PY = '''"""A vertical Short cut from ../{film}: runs that film's scene functions at the mapped film time.
Built by ../{film}/shorts.py; edit there, not here."""
import importlib.util
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILM = HERE.parent / "{film}"
sys.path.insert(0, str(FILM))
_spec = importlib.util.spec_from_file_location("film_{{0}}_src".format(abs(hash(str(FILM)))), FILM / "scenes.py")
SRC = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(SRC)
from filmkit.timeline import load, scene_at  # noqa: E402

ORIG = load(FILM / "timeline.json")
PIECES = json.loads((HERE / "pieces.json").read_text())
TAIL = load(HERE / "timeline.json").get("loop_tail")
END_CUT = load(HERE / "timeline.json").get("end_cut")


class _Film:
    """What a scene function may read through f.film: the source film's timeline."""
    tl = ORIG


def film_time(T):
    for o0, o1, a in PIECES:
        if o0 - 1e-6 <= T < o1 + 1e-6:
            return a + (T - o0) if a is not None else None
    return None


def f_short_T(f):
    return f.short_T


def _run(f):
    f.short_T = f.T
    f.vdx = VFOCUS(f.T)                          # where the vertical frame is centred (titles drawn by scenes use it)
    T = film_time(f.T)
    if T is None and END_CUT and f.T >= END_CUT["at"] - 1e-6:   # end card, second half: cut to the open question
        T = END_CUT["film_t"] + END_CUT.get("rate", 1.0) * (f.T - END_CUT["at"])
    if T is None:                                # end card: hold the last film frame, slowly pushing in
        o0, o1, _ = PIECES[-1]
        prev = [p for p in PIECES if p[2] is not None][-1]
        T = prev[2] + (prev[1] - prev[0]) - 1 / 30
        push = (f.T - o0) / max(0.1, o1 - o0)
    else:
        push = None
    sc = scene_at(ORIG, T)
    f.T, f.scene, f.t, f.film = T, sc, T - sc["start"], _Film
    if TAIL and f_short_T(f) >= TAIL["at"] - 1e-6:   # loop tail: the opening framing
        real = SRC.camera

        def framed(f_, frames):
            r = real(f_, frames)
            cx, cy, z = TAIL["cam"]
            f_.cam = SRC.Cam(cx=cx, cy=cy, zoom=z)
            return r
        real_room = getattr(SRC, "bedroom", None)    # if the film paints its set with bedroom(st): the villain sinks away
        k = SRC.ease_in_out(SRC.clamp((f.short_T - TAIL["at"]) / max(0.1, TAIL["dur"] - 1 / 30)))

        def sinking(f_, st):
            st["cloud"] = st.get("cloud", 0.0) * (1 - k)
            st["fury"] = st.get("fury", 0.0) * (1 - k)
            return real_room(f_, st)
        SRC.camera = framed
        if real_room:
            SRC.bedroom = sinking
        try:
            SRC.SCENES[sc["id"]](f)
        finally:
            SRC.camera = real
            if real_room:
                SRC.bedroom = real_room
        return
    if push is None:
        SRC.SCENES[sc["id"]](f)
        return
    name = "camera" if hasattr(SRC, "camera") else "cam"   # films name their camera helper either way
    real = getattr(SRC, name)

    def pushed(f_, *a, **kw):                    # the held frame keeps moving: a slow push-in
        r = real(f_, *a, **kw)
        f_.cam.zoom *= 1 + 0.05 * push
        return r
    setattr(SRC, name, pushed)
    try:
        SRC.SCENES[sc["id"]](f)
    finally:
        setattr(SRC, name, real)
    import skia                                  # the held frame dims under the pointer line
    f.pen.c.drawRect(skia.Rect.MakeXYWH(-4000, -4000, 12000, 12000), SRC.paint(fill=SRC.C.BG, alpha=0.45))


SRC.hud = lambda f: None                         # the counter sits in 16:9 screen space: not in the vertical frame

SCENES = {{s["id"]: _run for s in load(HERE / "timeline.json")["scenes"]}}


_FOCUS = json.loads((HERE / "focus.json").read_text()) if (HERE / "focus.json").exists() else None


def VFOCUS(T):
    if _FOCUS:                                   # per-shot subject centring (../{film}/short_focus.py)
        for e in _FOCUS:
            s0, s1 = e[0], e[1]
            if s0 - 1e-6 <= T < s1:
                if len(e) == 4:                  # a travelling camera: the focus eases along with it
                    u = SRC.ease_in_out(SRC.clamp((T - s0) / max(0.01, s1 - s0)))
                    return e[2] + (e[3] - e[2]) * u
                return e[2]
    if TAIL and T >= TAIL["at"] - 1e-6:
        return SRC.VFOCUS(TAIL["focus_at"])
    if END_CUT and T >= END_CUT["at"] - 1e-6:
        return SRC.VFOCUS(END_CUT["film_t"])
    t = film_time(T)
    if t is None:
        t = [p for p in PIECES if p[2] is not None][-1][2] + 1
    return SRC.VFOCUS(t)
'''

SOUND_PY = '''"""Music for a Short cut from ../{film}: the film's own score, sliced to the same pieces."""
import importlib.util
import json
from pathlib import Path

import numpy as np

from filmkit.audio.synth import SR, Bus
from filmkit.timeline import load

HERE = Path(__file__).resolve().parent
FILM = HERE.parent / "{film}"
_spec = importlib.util.spec_from_file_location("film_sound_src", FILM / "sound.py")
SRC = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(SRC)


def score(tl):
    full = SRC.score(load(FILM / "timeline.json")).x
    bus = Bus(tl["total_seconds"] + 2)
    for o0, o1, a in json.loads((HERE / "pieces.json").read_text()):
        if a is None:
            continue
        seg = full[int(a * SR): int((a + o1 - o0) * SR)]
        n = min(len(seg), len(bus.x) - int(o0 * SR))
        ramp = np.minimum(1, np.minimum(np.arange(n), n - np.arange(n)) / (0.04 * SR))[:, None]
        bus.x[int(o0 * SR): int(o0 * SR) + n] += seg[:n] * ramp
    return bus.trim(tl["total_seconds"])


def extra(tl, music, fx, amb, vox):
    """The film's own extra sounds (the clock's bell rattle), on the Short's scenes by their film id."""
    if not hasattr(SRC, "extra"):
        return
    import copy
    t2 = copy.deepcopy(tl)
    for s in t2["scenes"]:
        s["id"] = s.get("orig_id", s["id"])
    SRC.extra(t2, music=music, fx=fx, amb=amb, vox=vox)
'''

if __name__ == "__main__":  # builds ../<this folder>-hook
    for name, spec in SHORTS.items():
        build(name, spec)
