"""qa.py — one command, a PASS/FAIL table (time, scene, reason), saved to qa/report.md.

    python -m filmkit.qa ../the-envelope --animatic        story, timing, shot plan (10-19, 21, 22)
    python -m filmkit.qa ../the-envelope --scenes s2-s3    production checks for those scenes (1-4, 7, 20)
    python -m filmkit.qa ../the-envelope --audio           sound checks (6, 7, 8, 18)
    python -m filmkit.qa ../the-envelope                   everything, on the final mp4

Checks read: timeline.json (the plan), qa/frame_log_*.json (written by every render),
qa/audio_report.json (written by the mixer) and the mp4 itself (never just the code).
Retention numbers are heuristics, not data: your own ledger is the real judge.
"""
import argparse
import json
import shutil
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from . import config as C
from .text import measure, words_per_sec
from .timeline import load, validate

PASS, FAIL, WARN, INFO = "PASS", "FAIL", "WARN", "INFO"


class Report:
    def __init__(self):
        self.rows = []

    def add(self, check, status, reason, t=None, scene=None):
        self.rows.append(dict(check=check, status=status, reason=reason, t=t, scene=scene))

    def failed(self):
        return [r for r in self.rows if r["status"] == FAIL]

    def table(self):
        out = ["| # | Check | Result | Time | Scene | Reason |", "|---|---|---|---|---|---|"]
        for r in self.rows:
            t = "" if r["t"] is None else f"{int(r['t'] // 60)}:{r['t'] % 60:05.2f}"
            out.append(f"| {r['check'].split(' ')[0]} | {r['check']} | {r['status']} | {t} | {r['scene'] or ''} | {r['reason']} |")
        return "\n".join(out)


# ----------------------------------------------------------------- inputs
def frame_logs(folder, prefer=None):
    """Merged frame logs. Horizontal renders only, unless the film has nothing but vertical renders
    (a Short): then its vertical logs are the ones to check."""
    qa = Path(folder) / "qa"
    files = sorted(qa.glob("frame_log_*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
    if prefer:
        files = [p for p in files if prefer in p.name] or files
    data = [(p, json.loads(p.read_text())) for p in files]
    only_vertical = bool(data) and all(d.get("vertical") for _, d in data)
    merged = {}
    for p, d in reversed(data):  # newest wins
        if d.get("vertical") and not only_vertical:
            continue
        fps = d["fps"]
        for fr in d["frames"]:
            merged[round(fr["T"], 3)] = fr
    return [merged[k] for k in sorted(merged)]


def decode_small(mp4, w=64, h=36, fps=None):
    exe = shutil.which("ffmpeg")
    vf = f"scale={w}:{h},format=rgb24" + (f",fps={fps}" if fps else "")
    raw = subprocess.run([exe, "-loglevel", "error", "-i", str(mp4), "-vf", vf, "-f", "rawvideo", "-"],
                         capture_output=True).stdout
    arr = np.frombuffer(raw, np.uint8)
    return arr.reshape(-1, h, w, 3).astype(np.float32) / 255


def probe(mp4):
    exe = shutil.which("ffprobe")
    r = subprocess.run([exe, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp4)],
                       capture_output=True, text=True)
    return float(r.stdout.strip())


def turn_time(tl):
    s = next((s for s in tl["scenes"] if s["retention_role"] == "turn"), None)
    return s["start"] if s else None


def scene_of(tl, T):
    for s in tl["scenes"]:
        if s["start"] <= T < s["end"]:
            return s
    return tl["scenes"][-1]


# ----------------------------------------------------------------- production checks
def c1_contact(rep, logs, tl):
    bad = [(f["T"], f["scene"], c) for f in logs for c in f.get("contacts", []) if c["gap_px"] > 2.0]
    miss = [(f["T"], f["scene"], m) for f in logs for m in f.get("ik_miss", [])]
    if not logs:
        rep.add("1 CONTACT", WARN, "no frame log yet: render first")
        return
    for T, sc, c in _first_per_run(bad):
        rep.add("1 CONTACT", FAIL, f"{c['who']} {c['limb']} misses its target by {c['gap_px']} px", T, sc)
    for T, sc, m in _first_per_run(miss):
        rep.add("1 CONTACT", FAIL, f"{m['who']} {m['limb']} cannot reach its target ({m['gap_px']} px short)", T, sc)
    if not bad and not miss:
        n = sum(len(f.get("contacts", [])) for f in logs)
        rep.add("1 CONTACT", PASS, f"{n} contact frames checked, 0 misses over 2 px")


def _first_per_run(items, gap=0.2):
    """Collapse frame-by-frame hits into the first frame of each run."""
    out, last = [], {}
    for T, sc, it in items:
        key = (sc, json.dumps({k: v for k, v in it.items() if k != "gap_px"}, sort_keys=True))
        if key not in last or T - last[key] > gap:
            out.append((T, sc, it))
        last[key] = T
    return out


def c2_caption_safety(rep, logs):
    hits = [(f["T"], f["scene"], h) for f in logs for h in f.get("caption_hits", [])]
    for T, sc, h in _first_per_run(hits):
        rep.add("2 CAPTION SAFETY", FAIL, f"'{h['text']}' is over {h['over']}", T, sc)
    if logs and not hits:
        rep.add("2 CAPTION SAFETY", PASS, "no caption over a face, hand, villain, HUD, letterbox or other text; villain lines on screen")


def c23_text_contrast(rep, logs):
    """Readability: every line of text stands out from what is behind it (viewers: violet on violet)."""
    worst = {}
    for f in logs:
        for cp in f.get("text", []):
            c = cp.get("contrast")
            if c is None:
                continue
            k = cp["text"]
            if k not in worst or c < worst[k][0]:
                worst[k] = (c, f["T"], f["scene"])
    low = {k: v for k, v in worst.items() if v[0] < C.MIN_TEXT_CONTRAST}
    for k, (c, T, sc) in sorted(low.items(), key=lambda kv: kv[1][1]):
        rep.add("23 TEXT CONTRAST", FAIL, f"'{k}' contrast {c}:1 against its background (needs "
                f"{C.MIN_TEXT_CONTRAST}:1)", T, sc)
    if worst and not low:
        lo = min(v[0] for v in worst.values())
        rep.add("23 TEXT CONTRAST", PASS, f"{len(worst)} lines of text, lowest contrast {lo}:1 "
                f"(needs {C.MIN_TEXT_CONTRAST}:1); text {C.CAPTION_SIZE} px, villain {C.VILLAIN_SIZE} px")


def c24_clipping(rep, logs):
    """Hands never pass through a solid prop: a hand centre deep inside a registered solid fails."""
    if not logs:
        return
    if not any(f.get("solids") for f in logs):
        rep.add("24 CLIPPING", WARN, "no solids registered: call f.solid(name, box) for desks, tables, phones")
        return
    hits = []
    for f in logs:
        for hnd in f.get("hands", []):
            for so in f.get("solids", []):
                x, y, w, h = so["box"]
                depth = min(hnd["x"] - x, x + w - hnd["x"], hnd["y"] - y, y + h - hnd["y"])
                if depth > hnd["r"] * 0.9:
                    hits.append((f["T"], f["scene"], {"who": hnd["who"], "limb": hnd["limb"], "what": so["what"],
                                                      "gap_px": round(depth, 1)}))
    for T, sc, it in _first_per_run(hits):
        rep.add("24 CLIPPING", FAIL, f"{it['who']} {it['limb']} is inside the {it['what']} ({it['gap_px']} px deep)", T, sc)
    if not hits:
        n = sum(len(f.get("hands", [])) for f in logs)
        rep.add("24 CLIPPING", PASS, f"{n} hand positions checked against solid props: none inside one")


def c4_noir_colour(rep, logs, tl):
    """Noir: sunrise gold only in Act IV (crimson and cyan may appear anywhere: habit and system)."""
    bad = []
    for f in logs:
        s = next(x for x in tl["scenes"] if x["id"] == f["scene"])
        if f.get("gold", 0) > 0.0008 and s.get("act") != 4:
            bad.append((f["T"], s["id"]))
    seen = set()
    for T, sc in bad:
        if sc in seen:
            continue
        seen.add(sc)
        rep.add("4 COLOUR RULE", FAIL, "sunrise gold on screen before Act IV", T, sc)
    if logs and not bad:
        rep.add("4 COLOUR RULE", PASS, "sunrise gold only in Act IV")


def c26_noir_gate(rep, tl):
    """Noir films only: the hard manifest gate (length, scenes, environments, words per shot, the relapse and the
    split screen)."""
    if tl.get("look") not in ("noir", "line"):
        return
    from .noir.lint import lint
    fails = lint(tl)
    for what, why in fails:
        rep.add("26 STORY GATE", FAIL, f"{what}: {why}")
    if not fails:
        extra = "split screen" if tl.get("look") == "noir" else "stat card"
        rep.add("26 STORY GATE", PASS, f"length, scenes, environments, words per shot, relapse and {extra} all in")


def c25_exposure(rep, small, fps, tl):
    """Dark scenes still show detail: each shot's average brightness reaches MIN_SHOT_LUMA (fades and black cards exempt)."""
    if small is None:
        return
    shots = sorted(((sh["start"], sh, s) for s in tl["scenes"] for sh in s["shots"]), key=lambda x: x[0])
    ends = [st for st, _, _ in shots[1:]] + [tl["total_seconds"]]
    lb = max(1, int(small.shape[1] * C.LETTERBOX / C.H))
    look = tl.get("look")
    noir = look in ("noir", "line")
    bar = {"noir": C.MIN_SHOT_LUMA_NOIR, "line": C.MIN_SHOT_LUMA_LINE}.get(look, C.MIN_SHOT_LUMA)
    film_bar = C.MIN_FILM_LUMA_LINE if look == "line" else C.MIN_FILM_LUMA_NOIR
    bad = []
    for (st, sh, s), en in zip(shots, ends):
        if "black" in (sh.get("angle", "") + sh.get("move", "")) or "fade" in sh.get("move", ""):
            continue
        a, b = int((st + 0.2) * fps), int(en * fps)
        if b <= a:
            continue
        luma = float(small[a:b, lb:-lb].mean())
        if luma < bar:
            bad.append((st, s["id"], luma))
    for st, sid, l in bad:
        rep.add("25 EXPOSURE", FAIL, f"shot at {st:.1f} s averages {l:.2f} brightness (needs {bar})", st, sid)
    if not bad:
        rep.add("25 EXPOSURE", PASS, f"every shot averages {bar}+ brightness (fades and black cards exempt)")
    if noir:                                          # the whole film, against the competitors' 0.37-0.56
        avg = float(small[:, lb:-lb].mean())
        rep.add("25 EXPOSURE", PASS if avg >= film_bar else FAIL,
                f"whole film averages {avg:.2f} brightness (needs {film_bar})")


def c3_black_frozen(rep, small, fps, tl):
    if small is None:
        return
    luma = small.mean((1, 2, 3))
    black = np.where(luma < 0.02)[0]
    if len(black):
        rep.add("3 BLACK/FROZEN", FAIL, f"{len(black)} near-black frames", black[0] / fps, scene_of(tl, black[0] / fps)["id"])
    # frozen = nothing changes within half a second. Frame-to-frame differences can't tell a slow, smooth camera
    # push (a clean film with no boil or grain: ~0.0005 per frame) from a dead picture; half a second apart can.
    gap = max(1, int(round(fps * 0.5)))
    diff = np.abs(small[gap:] - small[:-gap]).mean((1, 2, 3))
    frozen_run, start = 0, None
    planned = [(sh["start"], s["end"]) for s in tl["scenes"] for sh in s["shots"] if sh.get("move") == "frozen"]
    found = False
    for i, d in enumerate(diff):
        if d < 0.0015:
            frozen_run += 1
            start = start if start is not None else i
        else:
            frozen_run += gap if frozen_run else 0              # the window hides its own half second
            if frozen_run / fps > 2.0 and not any(a <= start / fps <= b for a, b in planned):
                rep.add("3 BLACK/FROZEN", FAIL, f"picture frozen for {frozen_run / fps:.1f} s", start / fps,
                        scene_of(tl, start / fps)["id"])
                found = True
            frozen_run, start = 0, None
    if not len(black) and not found:
        rep.add("3 BLACK/FROZEN", PASS, "no unplanned black or frozen frames")


def c4_colour_rule(rep, logs, tl):
    if tl.get("look") in ("noir", "line"):
        return c4_noir_colour(rep, logs, tl)
    turn = turn_time(tl)
    bad = []
    for f in logs:
        s = next(x for x in tl["scenes"] if x["id"] == f["scene"])
        allowed = s.get("accent_allowed", [])
        if f.get("violet", 0) > 0.0008 and "villain" not in allowed:
            bad.append((f["T"], s["id"], f"villain violet on screen ({f['violet'] * 100:.2f}% of pixels) where it is not allowed"))
        if f.get("gold", 0) > 0.0008 and ("first_light" not in allowed or (turn is not None and f["T"] < turn)):
            bad.append((f["T"], s["id"], f"first-light gold on screen ({f['gold'] * 100:.2f}% of pixels) before the turn"))
    seen = set()
    for T, sc, why in bad:
        k = (sc, why.split(" (")[0])
        if k in seen:
            continue
        seen.add(k)
        rep.add("4 COLOUR RULE", FAIL, why, T, sc)
    if logs and not bad:
        rep.add("4 COLOUR RULE", PASS, "violet only on the villain; gold never before the turn")


def c5_duration(rep, mp4, tl, fps):
    if not mp4:
        return
    d = probe(mp4)
    ok = abs(d - tl["total_seconds"]) <= 1 / fps + 0.03
    rep.add("5 DURATION", PASS if ok else FAIL, f"mp4 is {d:.3f} s, timeline says {tl['total_seconds']:.3f} s")


def c6_loudness(rep, ar):
    if not ar:
        rep.add("6 LOUDNESS", WARN, "no audio report: run python -m filmkit.audio.mix")
        return
    L, tp = ar["integrated_lufs"], ar["true_peak_dbtp"]
    rep.add("6 LOUDNESS", PASS if -16 <= L <= -14 else FAIL, f"integrated {L} LUFS (target -16..-14)")
    rep.add("6 LOUDNESS", PASS if tp < C.TRUE_PEAK else FAIL, f"true peak {tp} dBTP (must be below {C.TRUE_PEAK})")
    if ar.get("clipping"):
        rep.add("6 LOUDNESS", FAIL, "clipping")
    vals = {k: v["phone_lufs"] for k, v in ar["scenes_phone_lufs"].items() if not v["silent_planned"]}
    spread = max(vals.values()) - min(vals.values())
    lo = min(vals, key=vals.get)
    rep.add("6 LOUDNESS", PASS if spread <= C.SCENE_SPREAD_DB else FAIL,
            f"phone-simulated scenes within {spread:.1f} dB (quietest: {lo})")


def c7_sync(rep, ar, tl, fps):
    if not ar:
        return
    worst = max([c["err_ms"] for c in ar["cues"]] + [v["err_ms"] for v in ar["villain_lines"]] + [0])
    frame_ms = 1000 / fps
    rep.add("7 SYNC", PASS if worst <= frame_ms else FAIL,
            f"{len(ar['cues'])} cues + {len(ar['villain_lines'])} villain lines; worst offset {worst:.2f} ms (1 frame = {frame_ms:.1f} ms)")


def c7b_voice_fit(rep, ar):
    """The villain's voice starts with its on-screen line and ends before the line leaves."""
    if not ar or not ar.get("villain_lines"):
        return
    bad = []
    for v in ar["villain_lines"]:
        td = v.get("text_dur")
        if td and (v["dur"] > td + 0.15 or v["dur"] < 0.55 * td):
            bad.append(v)
    for v in bad:
        rep.add("7 SYNC", FAIL, f"villain voice '{v['text']}' lasts {v['dur']} s but its text is on screen "
                f"{v['text_dur']} s", v["t"])
    if not bad:
        rep.add("7 SYNC", PASS, f"all {len(ar['villain_lines'])} villain voices start with their text and end "
                "while it is still on screen")


def c8_silence(rep, ar, tl, audio_path):
    silent = [s for s in tl["scenes"] if s["music_role"] == "silent"]
    if not silent:
        rep.add("8 SILENCE", FAIL, "no planned near-silence before the biggest hit")
        return
    s = silent[0]
    if "biggest_hit" in tl:
        hit = {"t": tl["biggest_hit"]}
    else:
        later = [c for x in tl["scenes"] if x["start"] >= s["start"] for c in x["cues"] if c["t"] > s["start"] + 0.9]
        hit = max(later, key=lambda c: c.get("gain", 1.0)) if later else None
    if not hit:
        rep.add("8 SILENCE", FAIL, "silent scene has no hit after it", s["start"], s["id"])
        return
    gap = hit["t"] - s["start"]
    status = PASS if 1.0 <= gap <= 3.0 else WARN
    msg = f"{gap:.1f} s of near-silence before the hit at {hit['t']:.2f} s"
    if audio_path and Path(audio_path).exists():
        import soundfile as sf
        x, sr = sf.read(str(audio_path), dtype="float32", always_2d=True)
        m = x.mean(1)
        hop = int(0.1 * sr)

        def med_db(a):
            n = len(a) // hop
            e = 10 * np.log10((a[: n * hop].reshape(n, hop) ** 2).mean(1) + 1e-12)
            return float(np.median(e))
        # median of 100 ms windows: a lone heartbeat is allowed, a bed of sound is not
        r1 = med_db(m[int((s["start"] + 0.3) * sr): int(hit["t"] * sr)])
        r0 = med_db(m[: int(tl["total_seconds"] * sr)])
        msg += f"; background {r1 - r0:.1f} dB below the film's median level"
        if r1 - r0 > -10:
            status = FAIL
            msg += " (not quiet enough)"
    rep.add("8 SILENCE", status, msg, s["start"], s["id"])


# ----------------------------------------------------------------- retention checks
def c10_hook(rep, tl, small, fps):
    s1 = tl["scenes"][0]
    ev = sorted(e["t"] for e in s1["new_info_events"])
    motion = ev and ev[0] <= 0.3
    if small is not None and len(small) > int(0.3 * fps):
        motion = motion or np.abs(small[int(0.3 * fps)] - small[0]).mean() > 0.004
    rep.add("10 HOOK", PASS if motion else FAIL, "motion within 0.3 s" if motion else "nothing moves in the first 0.3 s", 0, "s1")
    cues = sorted(c["t"] for c in s1["cues"])
    rep.add("10 HOOK", PASS if cues and cues[0] <= 0.5 else FAIL, f"first sound at {cues[0] if cues else 'none'} s (by 0.5 s)", 0, "s1")
    texts = sorted([c["t"] for c in s1["captions"]] + [v["t"] for v in s1["villain_lines"]]
                   + ([s1["title_card"]["t"]] if s1.get("title_card") else []))     # a title card first counts
    rep.add("10 HOOK", PASS if texts and texts[0] <= 1.5 else FAIL, f"first text at {texts[0] if texts else 'none'} s (by 1.5 s)", 0, "s1")
    pain = [c for s in tl["scenes"] for c in s["captions"] if c["t"] < 5.0] +         [v for s in tl["scenes"] for v in s["villain_lines"] if v.get("states_pain") and v["t"] < 5.0]   # e.g. a text from ME
    rep.add("10 HOOK", PASS if pain else FAIL, f"pain stated by 5 s: '{pain[0]['text']}'" if pain else "no caption states the pain by 5 s")
    if small is not None:
        rep.add("10 HOOK", PASS if small[0].mean() > 0.03 else FAIL, "first frame is not black")


def c11_novelty(rep, tl, small, fps):
    ev = sorted(e["t"] for s in tl["scenes"] for e in s["new_info_events"])
    ev += [sh["start"] for s in tl["scenes"] for sh in s["shots"]]
    ev = sorted(set(ev))
    flagged = 0
    for w0 in np.arange(0, min(30, tl["total_seconds"]), 2.0):
        has = any(w0 <= t < w0 + 2.0 for t in ev)
        vis = False
        if small is not None:
            a, b = int(w0 * fps), min(len(small) - 1, int((w0 + 2) * fps))
            vis = np.abs(small[b] - small[a]).mean() > 0.02
        if not has and not vis:
            rep.add("11 NOVELTY", FAIL, "2 s with no new information in the first 30 s", float(w0), scene_of(tl, w0)["id"])
            flagged += 1
    after = [t for t in ev if t >= 30] + [tl["total_seconds"]]
    prev = max([t for t in ev if t < 30] + [0])
    for t in after:
        if t - prev > 6.0:
            rep.add("11 NOVELTY", FAIL, f"{t - prev:.1f} s with nothing new after 30 s", prev, scene_of(tl, prev)["id"])
            flagged += 1
        prev = t
    if not flagged:
        gaps = np.diff([0] + [t for t in ev if t < 30])
        rep.add("11 NOVELTY", PASS, f"new information every {gaps.max():.1f} s at most in the first 30 s")


def c12_reading(rep, tl):
    ok = True
    for s in tl["scenes"]:
        for c in s["captions"]:
            wps = words_per_sec(c["text"], c["dur"])
            if wps > C.MAX_WORDS_PER_SEC:
                rep.add("12 READING SPEED", FAIL, f"'{c['text']}' is {wps:.1f} words/s (max {C.MAX_WORDS_PER_SEC:g})",
                        c["t"], s["id"])
                ok = False
            if c["dur"] < C.MIN_CAPTION_SEC:
                rep.add("12 READING SPEED", FAIL, f"'{c['text']}' is on screen {c['dur']} s (min {C.MIN_CAPTION_SEC:g})",
                        c["t"], s["id"])
                ok = False
        for v in s.get("villain_lines", []):
            if v["dur"] < C.MIN_VILLAIN_SEC:
                rep.add("12 READING SPEED", FAIL, f"villain line '{v['text']}' is on screen {v['dur']} s "
                        f"(min {C.MIN_VILLAIN_SEC:g})", v["t"], s["id"])
                ok = False
    th = tl.get("thesis_line")
    if th and th["t"] < tl["total_seconds"] and words_per_sec(th["text"], th["dur"]) > C.MAX_WORDS_PER_SEC:
        rep.add("12 READING SPEED", FAIL, f"thesis '{th['text']}' is {words_per_sec(th['text'], th['dur']):.1f} words/s "
                f"(max {C.MAX_WORDS_PER_SEC:g})", th["t"])
        ok = False
    if C.CAPTION_SIZE < 60 or C.VILLAIN_SIZE < 60:
        rep.add("12 READING SPEED", FAIL, f"text size {C.CAPTION_SIZE}/{C.VILLAIN_SIZE} px is below 60 px at 1080p")
        ok = False
    n = sum(len(s["captions"]) for s in tl["scenes"])
    if n > 10:
        rep.add("12 READING SPEED", WARN, f"{n} captions; a whole film needs about 10")
    if ok:
        rep.add("12 READING SPEED", PASS, f"{n} captions, all under {C.MAX_WORDS_PER_SEC:g} words/s and on screen "
                f"{C.MIN_CAPTION_SEC:g} s or more; villain lines {C.MIN_VILLAIN_SEC:g} s or more; thesis readable")


def c13_mute(rep, tl):
    lines = []
    for s in tl["scenes"]:
        for c in s["captions"]:
            lines.append((c["t"], c["text"]))
        for v in s["villain_lines"]:
            lines.append((v["t"], f"[villain] {v['text']}"))
    th = tl.get("thesis_line")
    if th:
        lines.append((th["t"], f"[thesis] {th['text']}"))
    lines.sort()
    story = " / ".join(t for _, t in lines)
    rep.add("13 MUTE TEST", INFO, f"read in order, sound off: {story}")
    turn = turn_time(tl)
    if turn and not any(t >= turn for t, _ in lines):
        rep.add("13 MUTE TEST", FAIL, "nothing on screen explains the turn with the sound off", turn)


def c14_emotion(rep, tl, folder):
    sc = tl["scenes"]
    total = tl["total_seconds"]
    vals = [s["emotion_intensity"] for s in sc]
    turn_i = next((i for i, s in enumerate(sc) if s["retention_role"] == "turn"), None)
    low_i = int(np.argmin(vals))
    peak_i = int(np.argmax(vals))
    if turn_i is not None:
        rep.add("14 EMOTION CURVE", PASS if low_i == turn_i - 1 else FAIL,
                f"lowest point is {sc[low_i]['id']} ({vals[low_i]}); the turn is {sc[turn_i]['id']}")
    p0, p1 = sc[peak_i]["start"] / total, sc[peak_i]["end"] / total
    inside = p0 <= 0.85 and p1 >= 0.70
    rep.add("14 EMOTION CURVE", PASS if inside else FAIL,
            f"peak {vals[peak_i]} in {sc[peak_i]['id']} spans {p0 * 100:.0f}-{p1 * 100:.0f}% of runtime (target 70-85%)")
    last = vals[-1]
    rep.add("14 EMOTION CURVE", PASS if 4 <= last <= 6 else FAIL, f"ending intensity {last} (warm = 4-6)")
    _plot_curve(tl, Path(folder) / "qa" / "emotion_curve.png")


def _plot_curve(tl, out, strip=None):
    W, H, pad = 900, 300, 40
    im = Image.new("RGB", (W, H + (60 if strip is not None else 0)), (18, 22, 32))
    d = ImageDraw.Draw(im)
    total = tl["total_seconds"]
    X = lambda t: pad + (W - 2 * pad) * t / total   # noqa: E731
    Y = lambda v: H - pad - (H - 2 * pad) * v / 10  # noqa: E731
    d.rectangle([X(0.70 * total), pad, X(0.85 * total), H - pad], fill=(40, 46, 60))
    pts = []
    for s in tl["scenes"]:
        pts += [(X(s["start"]), Y(s["emotion_intensity"])), (X(s["end"]), Y(s["emotion_intensity"]))]
        d.text((X(s["start"]) + 3, H - pad + 6), s["id"], fill=(160, 170, 190))
    d.line(pts, fill=(237, 234, 227), width=3)
    turn = turn_time(tl)
    if turn is not None:
        d.line([(X(turn), pad), (X(turn), H - pad)], fill=(160, 124, 255), width=2)
        d.text((X(turn) + 4, pad), "turn", fill=(160, 124, 255))
    d.text((pad, 10), "emotion curve (1-10); shaded = 70-85% of runtime", fill=(200, 200, 200))
    if strip is not None:
        for i, col in enumerate(strip):
            x0 = X(total * i / len(strip))
            x1 = X(total * (i + 1) / len(strip))
            d.rectangle([x0, H + 10, x1, H + 50], fill=tuple(int(c * 255) for c in col))
    out.parent.mkdir(exist_ok=True)
    im.save(out)


def c15_loops(rep, tl):
    opened = {}
    ok = True
    for s in tl["scenes"]:
        closes = s.get("closes_loop") or []
        closes = [closes] if isinstance(closes, str) else closes
        for q in closes:
            if q not in opened:
                rep.add("15 OPEN LOOPS", FAIL, f"closes a loop never opened: '{q}'", s["start"], s["id"])
                ok = False
            opened.pop(q, None)
        if s.get("open_loop"):
            opened[s["open_loop"]] = s["id"]
        elif s["retention_role"] not in ("payoff", "mirror", "bridge") and not s.get("closes_loop"):
            rep.add("15 OPEN LOOPS", FAIL, "scene opens no question", s["start"], s["id"])
            ok = False
    for q, sid in opened.items():
        rep.add("15 OPEN LOOPS", FAIL, f"loop never closed: '{q}'", None, sid)
        ok = False
    if ok:
        rep.add("15 OPEN LOOPS", PASS, "every question opened is answered")


def story_scenes(tl):
    """The story's scenes: a title card that opens the film (scene["title_card"]) stands outside the chain."""
    return [s for s in tl["scenes"] if not s.get("title_card")]


def c16_promise(rep, tl):
    s1 = story_scenes(tl)[0]
    on = s1.get("device_state") and s1["start"] < 15
    rep.add("16 PROMISE DELIVERY", PASS if on else FAIL,
            f"device on screen from {s1['start']} s ({s1['device_state']}); promise: {tl['promise']}")


def c17_loop_bridge(rep, tl, small):
    lb = tl["loop_or_bridge"]
    if lb["type"] == "loop":
        if small is None:
            rep.add("17 LOOP/BRIDGE", WARN, "loop planned; render the film to compare first and last frames")
            return
        a, b = small[0], small[-1]
        colour = 1 - np.abs(a.mean((0, 1)) - b.mean((0, 1))).mean() * 4
        ga, gb = a.mean(2), b.mean(2)
        ga, gb = ga - ga.mean(), gb - gb.mean()
        shape = float((ga * gb).sum() / (np.sqrt((ga ** 2).sum() * (gb ** 2).sum()) + 1e-9))
        ok = shape > 0.6 and colour > 0.7
        rep.add("17 LOOP/BRIDGE", PASS if ok else FAIL,
                f"last frame vs first frame: composition match {shape:.2f} (>0.6), colour match {colour:.2f} (>0.7)")
    elif lb["type"] == "mirror":
        first = sorted((c for c in story_scenes(tl)[0]["cues"]), key=lambda c: c["t"])
        last = tl["scenes"][-1]
        echo = first and any(c["sfx"] == first[0]["sfx"] for c in last["cues"])
        ok = last["retention_role"] == "mirror" and echo
        rep.add("17 LOOP/BRIDGE", PASS if ok else FAIL,
                "mirror ending repeats the opening action ('" + (first[0]["sfx"] if first else "?") + "') in the last scene"
                if ok else "mirror ending does not repeat the opening action in the last scene")
    else:
        last = tl["scenes"][-1]
        dur = last["end"] - last["start"]
        rep.add("17 LOOP/BRIDGE", PASS if last["retention_role"] == "bridge" and dur >= 15 else FAIL,
                f"bridge segment {dur:.1f} s (needs 15 s+)")


def c18_audio_interrupts(rep, tl, audio_path):
    ev = sorted(e["t"] for s in tl["scenes"] for e in s["audio_interrupts"] if e["t"] < 60)
    ev = [0.0] + ev + [min(60.0, tl["total_seconds"])]
    gaps = np.diff(ev)
    worst = int(np.argmax(gaps))
    if gaps[worst] > 8.0:
        rep.add("18 AUDIO PATTERN INTERRUPTS", FAIL, f"{gaps[worst]:.1f} s with no sonic change", ev[worst])
    else:
        rep.add("18 AUDIO PATTERN INTERRUPTS", PASS, f"a planned sonic change at least every {gaps.max():.1f} s")
    if audio_path and Path(audio_path).exists():
        import soundfile as sf
        x, sr = sf.read(str(audio_path), dtype="float32", always_2d=True)
        m = x.mean(1)
        hop = int(0.1 * sr)
        n = len(m) // hop
        e = 10 * np.log10((m[: n * hop].reshape(n, hop) ** 2).mean(1) + 1e-10)
        heard = 0
        planned = ev[1:-1]
        for t in planned:
            i = int(t / 0.1)
            before = e[max(0, i - 6): max(1, i - 1)].mean()
            after = e[i: i + 4].max() if i + 4 <= len(e) else e[i:].max()
            if abs(after - before) >= 3.0:
                heard += 1
        rep.add("18 AUDIO PATTERN INTERRUPTS", PASS if heard >= 0.7 * len(planned) else WARN,
                f"{heard}/{len(planned)} planned changes are audible as a 3 dB+ jump")


# ----------------------------------------------------------------- craft checks
def c19_shots(rep, tl):
    shots = [(sh, s) for s in tl["scenes"] for sh in s["shots"]]
    ok = True
    for i in range(2, len(shots)):
        if shots[i][0]["size"] == shots[i - 1][0]["size"] == shots[i - 2][0]["size"]:
            rep.add("19 SHOT VARIETY", FAIL, f"3 {shots[i][0]['size']} shots in a row", shots[i][0]["start"], shots[i][1]["id"])
            ok = False
    peak = max(tl["scenes"], key=lambda s: s["emotion_intensity"])
    emo = [s for s in tl["scenes"] if s["emotion_intensity"] >= peak["emotion_intensity"] - 1 or s["retention_role"] == "turn"]
    for s in emo:
        if not any(sh["size"] in ("close", "insert") for sh in s["shots"]):
            rep.add("19 SHOT VARIETY", WARN, "emotional peak with no close-up", s["start"], s["id"])
    ends = [sh["start"] for sh, _ in shots[1:]] + [tl["total_seconds"]]
    for (sh, s), e in zip(shots, ends):
        if e - sh["start"] > 6.0 and sh.get("move") in ("hold", "frozen"):
            rep.add("19 SHOT VARIETY", FAIL, f"{e - sh['start']:.1f} s shot with no camera move", sh["start"], s["id"])
            ok = False
    if ok:
        sizes = [sh["size"] for sh, _ in shots]
        rep.add("19 SHOT VARIETY", PASS, f"{len(shots)} shots: " + ", ".join(f"{k} {sizes.count(k)}" for k in ("wide", "medium", "close", "insert")))


def c20_silhouette(rep, logs):
    sil = [(f["T"], f["scene"], s) for f in logs for s in f.get("silhouette", [])]
    face = [(f["T"], f["scene"], s) for f in logs for s in f.get("face_covered", [])]
    for T, sc, s in _first_per_run(sil):
        rep.add("20 SILHOUETTE", FAIL, f"{s['who']} {s['limb']} disappears into the body shape", T, sc)
    for T, sc, s in _first_per_run(face):
        rep.add("20 SILHOUETTE", FAIL, f"{s['who']}'s near arm covers the face (raise the far arm)", T, sc)
    if logs and not sil and not face:
        rep.add("20 SILHOUETTE", PASS, "no lost limbs, no covered faces")


def c21_story(rep, tl):
    ok = True
    for s in story_scenes(tl)[1:]:
        if s["link"] not in ("therefore", "but"):
            rep.add("21 STORY CHAIN", FAIL, f"link is '{s['link']}' (use therefore / but)", s["start"], s["id"])
            ok = False
    turn_i = next((i for i, s in enumerate(tl["scenes"]) if s["retention_role"] == "turn"), None)
    if turn_i is None:
        rep.add("21 STORY CHAIN", FAIL, "no scene is marked as the turn")
        return
    plants = [s for s in tl["scenes"][:turn_i] if s.get("device_state")]
    if len(plants) < 2:
        rep.add("21 STORY CHAIN", FAIL, "the device is planted fewer than twice before the turn")
        ok = False
    att = tl.get("attempts", [])
    if att:
        kinds = [a["fails_how"] for a in att]
        if len(set(kinds)) < len(kinds):
            rep.add("21 STORY CHAIN", FAIL, "two attempts fail the same way")
            ok = False
    else:
        rep.add("21 STORY CHAIN", WARN, "no 'attempts' list in the timeline to check escalation")
    if ok:
        rep.add("21 STORY CHAIN", PASS, f"every beat links with therefore/but; device planted {len(plants)}x before the turn; {len(att)} attempts fail differently")


def c22_colour_script(rep, tl, folder, small):
    turn = turn_time(tl)
    ok = True
    first = story_scenes(tl)[0]["brightness"]
    for s in tl["scenes"]:
        if turn is not None and s["start"] < turn:
            if s["colour_temp"] == "warm" or s["brightness"] > first + 2:
                rep.add("22 COLOUR SCRIPT", FAIL, f"{s['colour_temp']} / brightness {s['brightness']} before the turn", s["start"], s["id"])
                ok = False
    pre = [s for s in story_scenes(tl) if turn is not None and s["end"] <= turn]
    if pre:
        darkest = min(pre, key=lambda s: s["brightness"])
        low = min(pre, key=lambda s: s["emotion_intensity"])
        if darkest["id"] != low["id"]:
            rep.add("22 COLOUR SCRIPT", WARN, f"darkest scene ({darkest['id']}) is not the emotional low ({low['id']})")
    strip = None
    if small is not None:
        k = 40
        strip = [small[int(i * len(small) / k): int((i + 1) * len(small) / k)].mean((0, 1, 2)) for i in range(k)]
    _plot_curve(tl, Path(folder) / "qa" / "emotion_curve.png", strip)
    if ok:
        rep.add("22 COLOUR SCRIPT", PASS, "light follows the emotion; no warmth before the turn (plot: qa/emotion_curve.png)")


# ----------------------------------------------------------------- runner
def run(folder, mode="all", scenes=None, mp4=None):
    folder = Path(folder).resolve()
    tl = load(folder / "timeline.json")
    fps = tl.get("fps", C.FPS)
    rep = Report()
    errs = validate(tl)
    for e in errs:
        rep.add("0 TIMELINE", FAIL, e)
    if not errs:
        rep.add("0 TIMELINE", PASS, "timeline.json is valid")
    ar_path = folder / "qa" / "audio_report.json"
    ar = json.loads(ar_path.read_text()) if ar_path.exists() else None
    audio = folder / "build" / "audio.wav"
    mp4 = Path(mp4) if mp4 else (folder / "build" / f"{tl['film_id']}.mp4")
    if not mp4.exists():
        cands = sorted((folder / "build").glob("preview_film.mp4"))
        mp4 = cands[0] if cands else None
    small = decode_small(mp4, fps=fps) if (mp4 and mode == "all") else None

    if mode == "animatic":
        anim = folder / "build" / "animatic.mp4"
        small_a = decode_small(anim, fps=fps) if anim.exists() else None
        for fn in (c10_hook, c11_novelty):
            fn(rep, tl, small_a, fps)
        c12_reading(rep, tl)
        c13_mute(rep, tl)
        c14_emotion(rep, tl, folder)
        c15_loops(rep, tl)
        c16_promise(rep, tl)
        c17_loop_bridge(rep, tl, small_a)
        c18_audio_interrupts(rep, tl, None)
        c19_shots(rep, tl)
        c21_story(rep, tl)
        c22_colour_script(rep, tl, folder, small_a)
        c26_noir_gate(rep, tl)                     # the manifest gate runs before any build, too
    elif mode == "scenes":
        logs = frame_logs(folder)
        if scenes:
            a, b = scenes
            ids = [s["id"] for s in tl["scenes"]]
            keep = ids[ids.index(a): ids.index(b) + 1]
            logs = [f for f in logs if f["scene"] in keep]
        c1_contact(rep, logs, tl)
        c2_caption_safety(rep, logs)
        c4_colour_rule(rep, logs, tl)
        c7_sync(rep, ar, tl, fps)
        c20_silhouette(rep, logs)
        c23_text_contrast(rep, logs)
        c24_clipping(rep, logs)
    elif mode == "audio":
        c6_loudness(rep, ar)
        c7_sync(rep, ar, tl, fps)
        c7b_voice_fit(rep, ar)
        c8_silence(rep, ar, tl, audio)
        c18_audio_interrupts(rep, tl, audio)
    else:
        logs = frame_logs(folder, prefer="full")
        c1_contact(rep, logs, tl)
        c2_caption_safety(rep, logs)
        c3_black_frozen(rep, small, fps, tl)
        c4_colour_rule(rep, logs, tl)
        c5_duration(rep, mp4, tl, fps)
        c6_loudness(rep, ar)
        c7_sync(rep, ar, tl, fps)
        c8_silence(rep, ar, tl, audio)
        if mp4:
            from .render import sheet_from_mp4
            sheet_from_mp4(mp4, folder / "qa" / "final_contact_sheet.png")
            rep.add("9 OUTPUT", INFO, "12 frames pulled from the mp4: qa/final_contact_sheet.png")
        c10_hook(rep, tl, small, fps)
        c11_novelty(rep, tl, small, fps)
        c12_reading(rep, tl)
        c13_mute(rep, tl)
        c14_emotion(rep, tl, folder)
        c15_loops(rep, tl)
        c16_promise(rep, tl)
        c17_loop_bridge(rep, tl, small)
        c18_audio_interrupts(rep, tl, audio)
        c19_shots(rep, tl)
        c20_silhouette(rep, logs)
        c21_story(rep, tl)
        c22_colour_script(rep, tl, folder, small)
        c7b_voice_fit(rep, ar)
        c23_text_contrast(rep, logs)
        c24_clipping(rep, logs)
        c25_exposure(rep, small, fps, tl)
        c26_noir_gate(rep, tl)

    md = f"# QA report: {tl['title']} ({mode})\n\n" + rep.table() + "\n"
    (folder / "qa").mkdir(exist_ok=True)
    (folder / "qa" / "report.md").write_text(md, encoding="utf-8")
    return rep


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("film")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--animatic", action="store_true")
    g.add_argument("--scenes", help="e.g. s2-s4")
    g.add_argument("--audio", action="store_true")
    ap.add_argument("--mp4")
    a = ap.parse_args(argv)
    mode = "animatic" if a.animatic else "scenes" if a.scenes else "audio" if a.audio else "all"
    sc = tuple(a.scenes.split("-")) if a.scenes else None
    rep = run(a.film, mode, sc, a.mp4)
    print(rep.table())
    nf = len(rep.failed())
    print(f"\n{nf} FAIL" + ("" if nf else " - clean run"))
    raise SystemExit(1 if nf else 0)


if __name__ == "__main__":
    main()
