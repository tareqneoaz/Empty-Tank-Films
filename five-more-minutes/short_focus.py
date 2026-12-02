"""Per-shot horizontal focus for the vertical hook Short (director 2026-11-24: "do not crop the long form video").

The vertical render keeps each shot's scale and grows the frame up and down, but it is 1080 wide against the film's
1920, so a subject off the 16:9 centre falls out. This finds each shot's subject in the 16:9 composition (the hero's
face, else his hands, else the villain), takes the median over the shot, and writes ../five-more-minutes-hook/
focus.json: [[short_start, short_end, dx]], dx in screen px (the Short's VFOCUS). One value per shot: no panning
inside a shot. OVERRIDE names shots whose subject is not a face (the foot on the tile).

    python short_focus.py
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SHORT = HERE.parent / f"{HERE.name}-hook"
sys.path.insert(0, str(HERE.parent / "toolkit"))

from filmkit.film import Film  # noqa: E402

HALF = 540                                  # half the vertical frame's width
OVERRIDE = {"s3:1": 540.0}                  # the foot insert: his foot on the tile (it sits left of the 16:9 centre)
PAN = {"s2:0": (540.0, 1017.0)}             # the room push: eased with the camera, from the hero to the shoes


def main():
    film = Film(HERE)
    pieces = json.loads((SHORT / "pieces.json").read_text())
    out = []
    for s in film.tl["scenes"]:
        for i, sh in enumerate(s["shots"]):
            t0 = sh["start"]
            t1 = s["shots"][i + 1]["start"] if i + 1 < len(s["shots"]) else s["end"]
            piece = next((p for p in pieces if p[2] is not None and p[2] <= t0 < p[2] + (p[1] - p[0])), None)
            if piece is None:
                continue
            o0, o1, a = piece
            key = f"{s['id']}:{i}"
            if key in OVERRIDE:
                fx = OVERRIDE[key]
            else:
                xs = []
                for k in (0.2, 0.5, 0.8):
                    log = film.render(int(round((t0 + (t1 - t0) * k) * film.fps)), scale=0.25)[1]
                    boxes = log.get("protect", [])
                    pick = [b for b in boxes if b["what"] == "face"] or \
                           [b for b in boxes if b["what"].startswith("hand")] or \
                           [b for b in boxes if b["what"] == "villain"]
                    for b in pick:
                        x, y, w, h = b["box"]
                        if -w < x < 1920:
                            xs.append(x + w / 2)
                fx = sorted(xs)[len(xs) // 2] if xs else 960.0
            fx = min(max(fx, HALF), 1920 - HALF)        # never past the 16:9 frame's edge
            s0 = round(t0 - a + o0, 3)
            s1 = round(min(t1, a + (o1 - o0)) - a + o0, 3)
            if key in PAN:                                     # a shot whose camera travels: the focus travels with it
                a0, a1 = PAN[key]
                out.append([s0, s1, round(a0 - 960.0, 1), round(a1 - 960.0, 1)])
                print(f"{key}  short {s0:6.2f}-{s1:6.2f}  pans {a0:.0f} -> {a1:.0f}")
                continue
            out.append([s0, s1, round(fx - 960.0, 1)])
            print(f"{key}  short {s0:6.2f}-{s1:6.2f}  focus x {fx:6.0f}  dx {fx - 960:+.0f}")
    if out:                                               # the end card holds the last shot's framing
        out.append([out[-1][1], 999.0, out[-1][-1]])
    (SHORT / "focus.json").write_text(json.dumps(out) + "\n", encoding="utf-8")
    print("saved", SHORT / "focus.json")


if __name__ == "__main__":
    main()
