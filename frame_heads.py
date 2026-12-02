"""Headroom for every shot (director 2026-11-23: closer cameras, and every caption readable, never over a face).

Renders each shot (not inserts: an insert frames an object, never a face) at three moments at a small size, reads
the logged face boxes, and works out the camera move that puts every face below the caption band (top 300 px) and
inside the frame. Writes qa/headroom.json ({"s3:1": dy}), which scenes.py's cam() adds to that shot's camera.

    python frame_heads.py        (from the film folder or anywhere; toolkit packages on PYTHONPATH)
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "toolkit"))

from filmkit.film import Film  # noqa: E402

TOP, BOTTOM = 300.0, 1040.0        # faces live between the caption band and the frame's bottom edge


def main():
    out_path = HERE / "qa" / "headroom.json"
    if out_path.exists():
        out_path.unlink()                                     # measure the raw framing, not last run's
    film = Film(HERE)
    out, report = {}, []
    for s in film.tl["scenes"]:
        shots = s["shots"]
        for i, sh in enumerate(shots):
            if s["id"] == "s19" or f"{s['id']}:{i}" in OBJECT_SHOTS:
                continue
            t0 = sh["start"]
            t1 = shots[i + 1]["start"] if i + 1 < len(shots) else s["end"]
            tops, bots, zooms = [], [], []
            for k in (0.2, 0.5, 0.85):
                T = t0 + (t1 - t0) * k
                f = film.render(int(round(T * film.fps)), scale=0.25)[1]
                for pr in f.get("protect", []):
                    if pr["what"] in ("face",):
                        x, y, w, h = pr["box"]
                        vis = max(0.0, min(x + w, 1920) - max(x, 0)) * max(0.0, min(y + h, 1080) - max(y, 0))
                        if vis < 0.4 * w * h:                        # a face mostly out of frame: not framed for
                            continue
                        tops.append(y)
                        bots.append(y + h)
                        zooms.append(h / (2 * 62.0))                 # face box = the head's diameter x zoom
            if not tops:
                continue
            need_down = max(0.0, TOP - min(tops))                  # screen px the faces must move down
            room = BOTTOM - max(bots)                              # ... and how far they can
            move = min(need_down, max(0.0, room))
            if move <= 0:
                continue
            zoom = sorted(zooms)[len(zooms) // 2]
            out[f"{s['id']}:{i}"] = -round(move / zoom, 1)
            report.append((s["id"], i, sh["size"], round(min(tops)), round(move)))
    out_path.write_text(json.dumps(out, indent=1), encoding="utf-8")
    for r in report:
        print("%s shot %d (%s): face top at %d px, moved down %d px" % r)
    print("saved", out_path, len(out), "shots adjusted")


ZOOMS = {"wide": 1.5, "medium": 2.2, "close": 3.2}
OBJECT_SHOTS = {"s14:1", "s16:0", "s18:1"}       # inserts that frame a hand on an object: never moved to a face

if __name__ == "__main__":
    main()
