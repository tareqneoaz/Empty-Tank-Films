"""Fixes from the fresh review of the final (director 2026-11-24: "fix all three"), applied to timeline.json once.

1. End card: "Tell us in the comments." back under the question (y 620); place_captions.py now leaves the end card
   alone (it had moved this line to the top band).
2. The thesis lands: on screen 164.0-167.95 at full strength for over 2 s (it was 3.4 s with 0.8 s fades), and larger
   (scenes.py sets THESIS_SIZE 84). The score's HOME follows it (sound.py reads the thesis time).
3. Three centimetres short: the villain's line moves from the insert (2:03) to the close after it (2:05.6), so his
   cloud no longer rises over the shoes in the insert (scenes.py: the gap shot is wider, his note hand is back behind
   him, the hand stops at 80% of the way).
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    path = HERE / "timeline.json"
    tl = json.loads(path.read_text(encoding="utf-8"))
    if tl.get("review_fixes"):
        print("already applied")
        return
    S = {s["id"]: s for s in tl["scenes"]}
    for c in S["s19"]["captions"]:
        if c["text"] == "Tell us in the comments.":
            c.pop("x", None)
            c["y"] = 620
    tl["thesis_line"].update(t=164.0, dur=3.95)
    for v in S["s14"]["villain_lines"]:
        v.update(t=125.6, dur=2.3)
    tl["review_fixes"] = "applied 2026-11-24"
    path.write_text(json.dumps(tl, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(S["s19"]["captions"], tl["thesis_line"], S["s14"]["villain_lines"])


if __name__ == "__main__":
    main()
