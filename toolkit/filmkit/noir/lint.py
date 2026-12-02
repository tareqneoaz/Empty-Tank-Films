"""Hard linter gate for noir and line films (director's directive, problem 6). qa runs it as check 26 when the timeline
says "look": "noir"; a failure blocks the final render like any other qa FAIL.

A noir timeline marks, per scene, "environment" (one of the set names) and "act" (1-4), and somewhere in its
new_info_events a beat starting "relapse:" (Act II, Day 4) and one starting "split:" (Act III split screen).
"""
MIN_SECONDS = 110.0          # director 2026-11-08 (was 150: it padded the middle)
MIN_SCENES = 18             # (was 38)
MIN_ENVIRONMENTS = 5        # (was 7: unexplained places confused viewers)
MAX_WORDS_PER_SHOT = 8


def lint(tl):
    """Return a list of (what, why) failures; empty means the manifest passes the gate."""
    fails = []
    scenes = tl["scenes"]
    if tl["total_seconds"] < MIN_SECONDS:
        fails.append(("length", f"{tl['total_seconds']:.0f} s (needs {MIN_SECONDS:.0f} s or more)"))
    if len(scenes) < MIN_SCENES:
        fails.append(("scenes", f"{len(scenes)} scenes (needs {MIN_SCENES} or more)"))
    envs = {s.get("environment") for s in scenes if s.get("environment")}
    waived = set(tl.get("gate_waivers", []))            # the director can waive a gate line for one film
    if len(envs) < MIN_ENVIRONMENTS and "environments" not in waived:
        fails.append(("environments", f"{len(envs)} distinct environments (needs {MIN_ENVIRONMENTS} or more)"))
    missing = [s["id"] for s in scenes if not s.get("environment")]
    if missing:
        fails.append(("environments", f"scenes with no environment: {', '.join(missing[:6])}"))
    for s in scenes:
        for cap in s.get("captions", []):
            n = len(cap["text"].split())
            if n > MAX_WORDS_PER_SHOT:
                fails.append(("narration", f"{s['id']}: '{cap['text']}' is {n} words (max {MAX_WORDS_PER_SHOT})"))
    beats = [e["what"].lower() for s in scenes for e in s.get("new_info_events", [])]
    if not any(b.startswith("relapse:") for b in beats):
        fails.append(("story", "no Act II Day 4 relapse beat ('relapse: ...')"))
    if tl.get("look") == "line":                         # the line look's system: the stat card, not a split screen
        if not any(b.startswith("stat:") for b in beats) and "stat" not in waived:
            fails.append(("story", "no stat-card beat ('stat: ...', the cost as a number)"))
    elif not any(b.startswith("split:") for b in beats) and "split" not in waived:
        fails.append(("story", "no Act III split-screen beat ('split: ...')"))
    acts = [s.get("act") for s in scenes]
    if any(a is None for a in acts):
        fails.append(("story", "every scene needs an act (1-4)"))
    elif acts != sorted(acts):
        fails.append(("story", "acts out of order: the story must run forward (no flashbacks)"))
    return fails
