"""Captions end on the cut (method: a caption running past a cut lands on the next shot's face). For every caption
that crosses a shot start, trim it to end 0.05 s before that cut when it can keep 2.5 s or more on screen.

    python end_on_cuts.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
MIN = 2.5


def main():
    path = HERE / "timeline.json"
    tl = json.loads(path.read_text(encoding="utf-8"))
    cuts = sorted(sh["start"] for s in tl["scenes"] for sh in s["shots"])
    n, left = 0, []
    for s in tl["scenes"]:
        for cap in s["captions"]:
            t0, t1 = cap["t"], cap["t"] + cap["dur"]
            inside = [c for c in cuts if t0 + 0.05 < c < t1 - 1e-6]
            if not inside:
                continue
            new = round(inside[0] - 0.05 - t0, 2)
            if new >= MIN:
                cap["dur"] = new
                n += 1
            else:
                left.append((s["id"], t0, cap["text"], inside[0]))
    path.write_text(json.dumps(tl, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(n, "captions now end on their cut;", len(left), "cross a cut and cannot be trimmed:")
    for x in left:
        print("  %s %.2f %s (cut %.2f)" % x)


if __name__ == "__main__":
    main()
