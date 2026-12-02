"""Sound-step fixes (2026-11-24), applied to timeline.json once, kept as a record.

1. qa 7: "you've earned it." was too short to fill its 2.6 s on screen; the line is now "go on. you've earned it."
2. qa 8: the planned silence belongs right before the biggest hit. The turn's held reaction ends in a new 2 s silent
   beat (s15b, 137.0-139.0: the same close, one heartbeat), and the biggest hit is his fingers closing on the shoe
   (139.2, with a soft thud under the click). The stat card (s11) gets low piano instead of silence.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    path = HERE / "timeline.json"
    tl = json.loads(path.read_text(encoding="utf-8"))
    if tl.get("sound_fixes"):
        print("already applied")
        return
    S = {s["id"]: s for s in tl["scenes"]}
    for v in S["s7"]["villain_lines"]:
        if v["text"] == "you've earned it.":
            v["text"] = "go on. you've earned it."
    S["s11"]["music_role"] = "tired"
    s15 = S["s15"]
    s15["end"] = 137.0
    s15b = {k: v for k, v in s15.items()}
    s15b.update({
        "id": "s15b", "start": 137.0, "end": 139.0, "link": "therefore", "retention_role": "stakes",
        "music_role": "silent", "emotion": "held breath", "emotion_intensity": 5,
        "beat": "The held reaction, in silence: he looks from the last note down to the shoes. One heartbeat.",
        "device_state": "the row of notes ends above the shoes", "open_loop": "Will he pick it up?",
        "closes_loop": None, "captions": [], "villain_lines": [], "share_moment": False,
        "new_info_events": [{"t": 137.1, "what": "the silence"}, {"t": 138.0, "what": "his eyes drop to the shoes"}],
        "cues": [{"id": "heartbeat_137_1", "t": 137.1, "sfx": "heartbeat", "gain": 0.3}],
        "audio_interrupts": [{"t": 137.1, "what": "a sonic change: silence"}],
        "shots": [{"start": 137.0, "size": "close", "angle": "eye level", "move": "slow push-in 2%",
                   "note": "the same close, held: his eyes drop to the shoes", "transition_in": "none"}],
    })
    s15["new_info_events"] = [e for e in s15["new_info_events"] if e["t"] < 137.0]
    s15["cues"] = [c for c in s15["cues"] if c["t"] < 137.0]
    s15["audio_interrupts"] = [a for a in s15["audio_interrupts"] if a["t"] < 137.0]
    s16 = S["s16"]
    closes = s16["closes_loop"] if isinstance(s16["closes_loop"], list) else [s16["closes_loop"]]
    s16["closes_loop"] = closes + ["Will he pick it up?"]
    s16["cues"].append({"id": "thud_139_2", "t": 139.2, "sfx": "thud", "gain": 0.4})
    s16["audio_interrupts"].append({"t": 139.2, "what": "a sonic change: thud"})
    tl["biggest_hit"] = 139.2
    i = tl["scenes"].index(s15)
    tl["scenes"].insert(i + 1, s15b)
    tl["sound_fixes"] = "applied 2026-11-24"
    path.write_text(json.dumps(tl, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print([(s["id"], s["start"], s["end"], s["music_role"]) for s in tl["scenes"][13:18]])


if __name__ == "__main__":
    main()
