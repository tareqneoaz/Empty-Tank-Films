"""timeline.json: the single source of truth for time. Picture, music and sound all read it.

All times are GLOBAL seconds from the start of the film.
"""
import json
from pathlib import Path

TOP_REQUIRED = ["title", "film_id", "promise", "logline", "thesis_line", "hook_type",
                "loop_or_bridge", "total_seconds", "scenes"]
SCENE_REQUIRED = ["id", "start", "end", "beat", "link", "location", "light_source", "colour_temp",
                  "brightness", "emotion", "emotion_intensity", "device_state", "open_loop",
                  "closes_loop", "new_info_events", "audio_interrupts", "cues", "captions",
                  "villain_lines", "music_role", "retention_role", "share_moment", "comment_moment",
                  "accent_allowed", "props", "layers", "shots"]
ROLES = {"hook", "pain", "stakes", "grind", "dip-fix", "turn", "fight", "payoff", "bridge", "rock-bottom",
         "mirror"}
LINKS = {"start", "therefore", "but"}
SIZES = {"wide", "medium", "close", "insert"}
MUSIC_ROLES = {"silent", "quiet", "warm", "tired", "open", "beats", "full"}


def load(path):
    path = Path(path)
    tl = json.loads(path.read_text(encoding="utf-8"))
    tl["_path"] = str(path)
    return tl


def validate(tl):
    """Return a list of human-readable problems (empty = valid)."""
    errs = []
    for k in TOP_REQUIRED:
        if k not in tl:
            errs.append(f"top-level field missing: {k}")
    scenes = tl.get("scenes", [])
    prev_end = 0.0
    ids = set()
    for s in scenes:
        sid = s.get("id", "?")
        for k in SCENE_REQUIRED:
            if k not in s:
                errs.append(f"{sid}: field missing: {k}")
        if sid in ids:
            errs.append(f"{sid}: duplicate scene id")
        ids.add(sid)
        if abs(s.get("start", -1) - prev_end) > 1e-6:
            errs.append(f"{sid}: starts at {s.get('start')} but previous scene ends at {prev_end}")
        if s.get("end", 0) <= s.get("start", 0):
            errs.append(f"{sid}: end must be after start")
        prev_end = s.get("end", prev_end)
        if s.get("link") not in LINKS:
            errs.append(f"{sid}: link must be one of {sorted(LINKS)} (never 'and then')")
        if s.get("retention_role") not in ROLES:
            errs.append(f"{sid}: retention_role '{s.get('retention_role')}' not in {sorted(ROLES)}")
        if s.get("music_role") not in MUSIC_ROLES:
            errs.append(f"{sid}: music_role '{s.get('music_role')}' not in {sorted(MUSIC_ROLES)}")
        for sh in s.get("shots", []):
            if sh.get("size") not in SIZES:
                errs.append(f"{sid}: shot at {sh.get('start')} has size '{sh.get('size')}'")
            if not (s.get("start", 0) - 1e-6 <= sh.get("start", -1) < s.get("end", 0)):
                errs.append(f"{sid}: shot start {sh.get('start')} outside the scene")
        for group in ("captions", "villain_lines", "new_info_events", "audio_interrupts", "cues"):
            for ev in s.get(group, []):
                t = ev.get("t", -1)
                if not (s.get("start", 0) - 1e-6 <= t <= s.get("end", 0) + 1e-6):
                    errs.append(f"{sid}: {group} event at {t}s is outside the scene")
    total = tl.get("total_seconds", 0)
    if scenes and abs(prev_end - total) > 1e-6:
        errs.append(f"scenes end at {prev_end}s but total_seconds is {total}")
    return errs


def scene_at(tl, T):
    for s in tl["scenes"]:
        if s["start"] <= T < s["end"]:
            return s
    return tl["scenes"][-1]


def shot_starts(tl):
    out = []
    for s in tl["scenes"]:
        for sh in s.get("shots", []):
            out.append((sh["start"], sh.get("transition_in", "cut")))
    return sorted(out)


def all_events(tl, group):
    out = []
    for s in tl["scenes"]:
        for ev in s.get(group, []):
            out.append(dict(ev, scene=s["id"]))
    return sorted(out, key=lambda e: e["t"])
