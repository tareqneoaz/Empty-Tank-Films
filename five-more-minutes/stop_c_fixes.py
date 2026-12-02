"""STOP C fixes 1-4 (director 2026-11-23, "1-4, keep the ending"), applied to timeline.json once, kept as a record.

1. The turn as a picture: a close on his face as the light finds the row, his view panning the note trail to the
   shoes, a held reaction; one caption, after the hold ("The notes made it. He didn't.").
2. A faster opening: the title is an overlay over one wide of the room (no title shot); the room is one 8 s push-in.
3. A shorter decline: the spring dying, the sleep and the waking from 27 s to 18 s; the stat card on a clean frame.
4. The villain readable from the first shot (scenes.py: a medium on the bells); the two empty captions rewritten.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def cue(t, sfx, g):
    return {"id": f"{sfx}_{str(t).replace('.', '_')}", "t": t, "sfx": sfx, "gain": g}


def shift(s, d):
    s["start"] = round(s["start"] + d, 2)
    s["end"] = round(s["end"] + d, 2)
    for grp in ("captions", "villain_lines", "new_info_events", "audio_interrupts", "cues"):
        for e in s[grp]:
            e["t"] = round(e["t"] + d, 2)
    for sh in s["shots"]:
        sh["start"] = round(sh["start"] + d, 2)


def rebuild(s, start, end, shots, caps, events, cues):
    s["start"], s["end"] = start, end
    s["shots"] = [{"start": t, "size": size, "angle": "eye level", "move": mv, "note": note, "transition_in": "cut"}
                  for t, size, mv, note in shots]
    s["captions"] = [{"t": t, "dur": d, "text": x} for t, d, x in caps]
    s["new_info_events"] = [{"t": t, "what": w} for t, w in events]
    s["cues"] = [cue(*c) for c in cues]
    s["audio_interrupts"] = [{"t": c[0], "what": f"a sonic change: {c[1]}"} for c in cues]


def main():
    path = HERE / "timeline.json"
    tl = json.loads(path.read_text(encoding="utf-8"))
    if tl.get("stop_c_fixes"):
        print("already applied")
        return
    S = {s["id"]: s for s in tl["scenes"]}

    # 4. the hook: the first shot shows the bells, the double rising and his face (a medium, not an insert)
    s1 = S["s1"]
    s1["shots"][0].update(size="medium", note="the bells shudder; the double rises out of them beside his face")
    # 2. no title shot: s1 ends at 10.0
    s1["shots"] = [sh for sh in s1["shots"] if sh["start"] < 10.0]
    s1["new_info_events"] = [e for e in s1["new_info_events"] if e["t"] < 10.0]
    s1["cues"] = [c for c in s1["cues"] if c["t"] < 10.0]
    s1["audio_interrupts"] = [a for a in s1["audio_interrupts"] if a["t"] < 10.0]
    s1["end"] = 10.0
    s1["beat"] = s1["beat"].replace(" Title card.", "")
    for c in s1["captions"]:
        c["dur"] = round(min(c["dur"], 10.0 - 0.05 - c["t"]), 2)
    # 2. the room: one wide push-in, the title over its first 2 s
    rebuild(S["s2"], 10.0, 18.0,
            [(10.0, "wide", "push-in 10% toward the shoes", "the whole room under the title, then on to the shoes")],
            [(12.15, 2.55, "Old alarms, crossed out."), (14.8, 3.15, "His shoes, by the door.")],
            [(10.0, "title card"), (12.2, "the crossed-out notes"), (13.4, "the bib, pinned straight"),
             (14.8, "the shoes in a bow"), (16.4, "the small shadow under them")],
            [(10.0, "tick", 0.35), (12.2, "paper_rustle", 0.3), (14.8, "tick", 0.3)])
    S["s2"]["title_overlay"] = {"t": 10.0, "dur": 2.0}
    S["s2"]["beat"] = ("The title over the narrow Lisbon room: the camera pushes past the crossed-out notes and the "
                       "bib to the running shoes by the door, a small shadow under them.")
    for sid in ("s3", "s4", "s5", "s6", "s7"):
        shift(S[sid], -3.0)
    # 3. the decline, shorter
    rebuild(S["s8"], 75.0, 81.0,
            [(75.0, "insert", "push-in 2%", "a weak shudder, slowing"),
             (78.0, "medium", "push-in 2%", "him asleep, the dead clock, the cloud coming apart")],
            [(75.4, 2.5, "The spring runs out."), (78.3, 2.6, "Nothing calls him.")],
            [(75.2, "the bells shudder weakly"), (75.8, "relapse: the spring runs down; the alarm dies"),
             (76.8, "the cloud sags"), (78.2, "he sleeps")],
            [(75.2, "phone_buzz", 0.35), (75.8, "tick", 0.3), (76.8, "exhale", 0.3), (78.3, "breath", 0.3)])
    rebuild(S["s9"], 81.0, 85.0,
            [(81.0, "wide", "time-lapse push 3%", "the strip slides off the wall; runners, then vans in the gap")],
            [(81.3, 3.6, "Runners. Then vans.")],
            [(81.2, "the strip slides off"), (82.0, "the notes go dark"), (82.2, "runners' legs"), (83.4, "van wheels")],
            [(81.2, "whoosh", 0.3), (82.2, "footstep", 0.3), (83.4, "street_air", 0.35)])
    rebuild(S["s10"], 85.0, 93.0,
            [(85.0, "close", "push-in 2%", "his eyes open"),
             (87.8, "insert", "static drift", "slap, slap on the dead clock: nothing"),
             (90.4, "wide", "push-in 3%", "the pool up the doorframe")],
            [(85.15, 2.55, "Late morning."), (87.85, 2.5, "Slap, slap. Nothing."), (90.45, 2.5, "The shadow climbs the door.")],
            [(85.2, "his eyes open"), (86.4, "white late light"), (88.0, "slap, slap"), (89.0, "no ripple"),
             (90.5, "the pool up the doorframe")],
            [(85.2, "breath", 0.35), (88.0, "thud", 0.4), (88.4, "thud", 0.4), (90.5, "fear_drone", 0.35)])
    for sid in ("s11", "s12", "s13", "s14"):
        shift(S[sid], -12.0)
    # 1. the turn as a picture
    rebuild(S["s15"], 128.0, 139.0,
            [(128.0, "close", "push-in 2%", "the white light crosses his face; he looks up"),
             (130.4, "medium", "pan along the row to the shoes", "his view: the note trail, note by note, to the shoes"),
             (135.4, "close", "slow push-in 3%", "the held reaction")],
            [(135.6, 3.3, "The notes made it. He didn't.")],
            [(128.2, "the light reaches the row"), (129.2, "the light on his face"), (130.5, "his eyes follow the row"),
             (132.6, "the row runs to the door"), (134.4, "the last note above the shoes"), (135.5, "his brows lift"),
             (137.0, "note eight has nowhere to go")],
            [(128.2, "whoosh", 0.3), (134.4, "paper_rustle", 0.35), (135.5, "breath", 0.35)])
    S["s15"]["beat"] = ("The turn, without words: the white light reaches the row and his face; his view follows the "
                        "notes, note by note, across the wall to the door, ending one hand above the shoes; the note "
                        "in his hand has nowhere left to go. A held reaction, then one caption.")
    for sid in ("s16", "s17", "s18", "s19"):
        shift(S[sid], -10.0)
    # 4. the two captions that meant nothing
    for c in S["s16"]["captions"]:
        if c["text"] == "Just a shadow again.":
            c["text"] = "The shadow shrinks back."
    for c in S["s17"]["captions"]:
        if c["text"] == "Same hand. Face down.":
            c["text"] = "He turns the clock over."
    # the clean stat frame lives in scenes.py; top-level times
    tl["total_seconds"] = S["s19"]["end"]
    tl["thesis_line"]["t"] = round(tl["thesis_line"]["t"] - 10.0, 2)
    tl["biggest_hit"] = round(tl["biggest_hit"] - 10.0, 2)
    tl["attempts"][0]["t"] = round(tl["attempts"][0]["t"] - 3.0, 2)
    tl["attempts"][1]["t"] = round(tl["attempts"][1]["t"] - 3.0, 2)
    tl["attempts"][2]["t"] = round(tl["attempts"][2]["t"] - 12.0, 2)
    for s in tl["scenes"]:                                   # placements are re-made after the next render
        for c in s["captions"]:
            if not c.get("size"):
                c.pop("y", None)
                c.pop("x", None)
    tl["stop_c_fixes"] = "1-4 applied 2026-11-23"
    path.write_text(json.dumps(tl, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print("total", tl["total_seconds"], "s;", [(s["id"], s["start"], s["end"]) for s in tl["scenes"]])


if __name__ == "__main__":
    main()
