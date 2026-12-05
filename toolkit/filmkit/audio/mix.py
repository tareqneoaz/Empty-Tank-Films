"""The mixer (rebuilt 2026-12-02: the original module was not in the upload). Reads timeline.json and the film's
sound.py, builds four buses (music, effects, ambience, voices), ducks music and ambience under the voice, levels
the scenes as a phone hears them, normalises to the loudness target and limits the true peak.

    python -m filmkit.audio.mix ../<film>            -> build/audio.wav  + qa/audio_report.json
    python -m filmkit.audio.mix ../<film> --scratch  -> build/scratch.wav (the same mix, for the animatic)

Film sound.py (optional): score(tl) -> stereo array (the music); extra(tl, music, fx, amb, vox) adds to the buses.
Cue: {"t", "sfx", "gain"} from the sound kit. Scene "ambience": kit names looped under the scene (none if silent).
"""
import argparse
import importlib.util
import json
from pathlib import Path

import numpy as np
import pyloudnorm as pyln
import soundfile as sf
from scipy.signal import resample_poly

from .. import config as C
from ..timeline import load
from . import sfx
from .synth import SR, Bus, highpass, lowpass
from .voice import villain_voice


def phone(x):
    """A phone speaker: mono, nothing under 300 Hz, little over 8 kHz."""
    m = x.mean(1) if x.ndim > 1 else x
    return lowpass(highpass(m, C.PHONE_HPF), 8000)


def loudness(x):
    meter = pyln.Meter(SR)
    if len(x) < int(0.45 * SR):
        x = np.concatenate([x, np.zeros((int(0.45 * SR) - len(x),) + x.shape[1:], np.float32)])
    return float(meter.integrated_loudness(x))


def true_peak(x):
    up = resample_poly(x, 4, 1, axis=0)
    return 20 * np.log10(np.abs(up).max() + 1e-12)


def limiter(x, ceiling_db=-1.6, release=0.08):
    """Look-ahead peak limiter (5 ms) on the 4x-oversampled peak envelope; smooth gain recovery."""
    ceil = 10 ** (ceiling_db / 20)
    pk = np.abs(resample_poly(x, 4, 1, axis=0)).max(1).reshape(-1, 4).max(1)[: len(x)]
    from scipy.ndimage import minimum_filter1d
    look = int(0.005 * SR)
    need = np.minimum(1.0, ceil / np.maximum(pk, 1e-9))
    g = np.ones(len(x), np.float32)
    a = np.exp(-1.0 / (release * SR))
    cur = 1.0
    # the smallest gain needed in the next 5 ms: the gain is already down when the peak arrives
    win_min = minimum_filter1d(need, size=look, origin=-(look // 2))
    for i in range(len(x)):
        target = win_min[i]
        cur = target if target < cur else target + (cur - target) * a
        g[i] = cur
    return x * g[:, None]


def _film_module(folder):
    p = Path(folder) / "sound.py"
    if not p.exists():
        return None
    spec = importlib.util.spec_from_file_location("film_sound", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _ramp(n, k):
    k = max(1, min(k, n // 2))
    e = np.ones(n, np.float32)
    e[:k] = np.linspace(0, 1, k)
    e[-k:] = np.linspace(1, 0, k)
    return e


def mix(folder, scratch=False):
    folder = Path(folder).resolve()
    tl = load(folder / "timeline.json")
    total = tl["total_seconds"]
    n = int(round(total * SR))
    mod = _film_module(folder)
    music = mod.score(tl) if mod and hasattr(mod, "score") else np.zeros((n, 2), np.float32)
    music = Bus(total + 2).trim(total) + (music[:n] if len(music) >= n else np.pad(music, ((0, n - len(music)), (0, 0))))
    fx, amb, vox = Bus(total + 3), Bus(total + 2), Bus(total + 4)
    report = {"cues": [], "villain_lines": []}
    for s in tl["scenes"]:
        for c in s.get("cues", []):
            i = fx.place(sfx.get(c["sfx"]), c["t"], c.get("gain", 1.0), pan=c.get("pan", 0.0))
            report["cues"].append({"id": c.get("id"), "sfx": c["sfx"], "t": c["t"],
                                   "err_ms": round(float(abs(i / SR - c["t"]) * 1000), 3)})
        if s["music_role"] != "silent":
            card = [sh["start"] for sh in s.get("shots", []) if "black" in sh.get("angle", "")]
            for name in s.get("ambience", []):              # the room goes with the picture: none under a black card
                x = sfx.get(name)
                d = (card[0] if card else s["end"]) - s["start"]
                k = int(np.ceil(d * SR / len(x))) + 1
                loop = np.tile(x, k)[: int(d * SR)] * _ramp(int(d * SR), int(0.15 * SR))
                amb.place(loop, s["start"], 0.35)
        for v in s.get("villain_lines", []):
            if tl.get("silent_film") or v.get("voice") is False:     # a silent film: his lines are text only
                continue
            y = villain_voice(v["text"], fit=v["dur"])
            if y is None:
                continue
            i = vox.place(y, v["t"] + 0.05, 1.0, pan=-0.15)
            report["villain_lines"].append({"text": v["text"], "t": v["t"], "dur": round(float(len(y) / SR - 0.25), 2),
                                            "text_dur": v["dur"], "err_ms": round(float(abs(i / SR - v["t"] - 0.05) * 1000), 3)})
    fx_x, amb_x, vox_x = fx.trim(total), amb.trim(total), vox.trim(total)
    for s in tl["scenes"]:                     # a planned silence: the music stops (0.15 s fade), tails included
        if s["music_role"] == "silent":
            a0, b0 = int(s["start"] * SR), int(s["end"] * SR)
            k = int(0.15 * SR)
            music[a0:b0] *= np.concatenate([np.linspace(1, 0, k), np.zeros(max(0, b0 - a0 - k))])[: b0 - a0, None]
    if mod and hasattr(mod, "extra"):
        mb, fb, ab, vb = Bus(total + 2), Bus(total + 2), Bus(total + 2), Bus(total + 2)
        mod.extra(tl, mb, fb, ab, vb)
        music, fx_x, amb_x, vox_x = music + mb.trim(total), fx_x + fb.trim(total), amb_x + ab.trim(total), vox_x + vb.trim(total)
    # ducking: music and ambience 7 dB down under the voice, smoothly
    ve = np.abs(vox_x).max(1)
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    duck = uniform_filter1d((maximum_filter1d(ve, int(0.2 * SR)) > 0.02).astype(np.float32), int(0.15 * SR))
    g = 1 - (1 - 10 ** (-7 / 20)) * duck
    out = (music + amb_x) * g[:, None] + fx_x + vox_x * 1.4
    # the leveller: each scene (not the planned silences) toward the median phone loudness, eased at the cuts
    sc = [s for s in tl["scenes"] if s["music_role"] != "silent"]
    lv = {s["id"]: loudness(phone(out[int(s["start"] * SR): int(s["end"] * SR)])) for s in sc}
    med = float(np.median(list(lv.values())))
    gain = np.ones(n, np.float32)
    for s in tl["scenes"]:
        a, b = int(s["start"] * SR), int(s["end"] * SR)
        if s["id"] in lv and np.isfinite(lv[s["id"]]):
            gain[a:b] = 10 ** (np.clip(med - lv[s["id"]], -8, 8) / 20)
        elif s["music_role"] == "silent":
            gain[a:b] = 1.0
    gain = uniform_filter1d(gain, int(0.06 * SR))
    out = out * gain[:, None]
    # loudness to target, then the limiter, then a final trim so the target holds after limiting
    for _ in range(3):
        L = loudness(out)
        out = out * 10 ** ((C.LUFS_TARGET - L) / 20)
        out = limiter(out, -1.6)
    L, tp = loudness(out), true_peak(out)
    report.update({"integrated_lufs": round(float(L), 2), "true_peak_dbtp": round(float(tp), 2),
                   "clipping": bool(np.abs(out).max() >= 1.0)})
    report["scenes_phone_lufs"] = {
        s["id"]: {"phone_lufs": round(loudness(phone(out[int(s["start"] * SR): int(s["end"] * SR)])), 2),
                  "silent_planned": s["music_role"] == "silent"} for s in tl["scenes"]}
    (folder / "build").mkdir(exist_ok=True)
    (folder / "qa").mkdir(exist_ok=True)
    wav = folder / "build" / ("scratch.wav" if scratch else "audio.wav")
    sf.write(str(wav), out, SR, subtype="PCM_24")
    if not scratch:
        (folder / "qa" / "audio_report.json").write_text(json.dumps(report, indent=1))
    return wav, report


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("film")
    ap.add_argument("--scratch", action="store_true")
    a = ap.parse_args(argv)
    wav, rep = mix(a.film, a.scratch)
    print(f"saved {wav}: {rep['integrated_lufs']} LUFS, true peak {rep['true_peak_dbtp']} dBTP")
    for k, v in rep["scenes_phone_lufs"].items():
        print(f"  {k}: phone {v['phone_lufs']} LUFS{' (planned silence)' if v['silent_planned'] else ''}")


if __name__ == "__main__":
    main()
