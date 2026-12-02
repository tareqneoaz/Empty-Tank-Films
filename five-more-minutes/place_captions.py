"""Place each caption where it never covers a face, a hand, the villain, the counter or another line of text
(director 2026-11-23: a caption for every action, every text readable on a phone). After ANY IS FINE's tool.

Reads the latest preview's frame logs (every protected box per frame, every text box) and timeline.json, tests each
caption over its whole time on screen at a ladder of heights and centres (the top band first), and writes the chosen
"y" (baseline) and "x" (centre) into the caption in timeline.json. Captions with a "size" (end card) are left alone.

    python place_captions.py        (after a preview render; toolkit packages on PYTHONPATH)
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "toolkit"))

from filmkit import config as C  # noqa: E402
from filmkit.qa import frame_logs  # noqa: E402
from filmkit.text import measure  # noqa: E402

W, H = 1920, 1080
XS = [None, 560, 1360, 460, 1460, 700, 1220]                     # centred first, then left / right of middle
LADDER = [None, 1010, 240, 950, 300, 880, 360, 820]              # the top band (engine default), the bottom, inward
PAD = 6                                                          # a small margin (the engine checks the bare text box)


def overlaps(a, b):
    return a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]


def main():
    frames = frame_logs(HERE)
    path = HERE / "timeline.json"
    tl = json.loads(path.read_text(encoding="utf-8"))
    top_y = C.LETTERBOX + H * C.CAPTION_Y
    placed, stuck = 0, []
    for s in tl["scenes"]:
        if s is tl["scenes"][-1] or s.get("environment") == "endcard":   # the end card is laid out by hand
            continue
        for cap in s["captions"]:
            if cap.get("size"):
                continue
            t0, t1 = cap["t"], cap["t"] + cap["dur"]
            span = [fr for fr in frames if t0 <= fr["T"] < t1]
            if not span:
                continue
            w, asc, desc = measure(cap["text"], C.CAPTION_SIZE)
            protect = [pr["box"] for fr in span for pr in fr.get("protect", [])]
            protect += [tx["box"] for fr in span for tx in fr.get("text", [])
                        if tx["text"] != cap["text"] and tx.get("alpha", 1) > 0.05]
            choice = None
            for xc in XS:
                for yb in LADDER:
                    y = top_y if yb is None else yb
                    cx = W / 2 if xc is None else xc
                    box = (cx - w / 2 - PAD, y - asc - PAD * 0.6, w + 2 * PAD, asc + desc + PAD * 1.2)
                    if box[0] < 30 or box[0] + box[2] > W - 30 or box[1] < 0 or box[1] + box[3] > H:
                        continue
                    if not any(overlaps(box, pb) for pb in protect):
                        choice = (yb, xc)
                        break
                if choice:
                    break
            cap.pop("y", None)
            cap.pop("x", None)
            if choice is None:
                stuck.append((s["id"], cap["t"], cap["text"]))
                continue
            if choice[0] is not None:
                cap["y"] = choice[0]
            if choice[1] is not None:
                cap["x"] = choice[1]
            placed += 1
    path.write_text(json.dumps(tl, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(placed, "captions placed clear;", len(stuck), "with no clear spot:")
    for st in stuck:
        print("  %s %.1f s  %s" % st)


if __name__ == "__main__":
    main()
