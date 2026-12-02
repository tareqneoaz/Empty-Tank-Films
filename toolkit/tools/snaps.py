"""Smoothness check (director 2026-11-23: smooth like the reference). Reads the newest frame logs and flags every hand
that jumps more than LIMIT px (1080p) between two frames inside one shot: an eased move never does, a pose that
switches does. Also reports each scene's typical hand speed (alive = 1.3-4 px a frame).

    python snaps.py [s1-s4]
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "toolkit"))

from filmkit.qa import frame_logs  # noqa: E402

LIMIT = 25.0


def main():
    tl = json.loads((HERE / "timeline.json").read_text(encoding="utf-8"))
    ids = [s["id"] for s in tl["scenes"]]
    keep = ids
    if len(sys.argv) > 1:
        a, b = sys.argv[1].split("-")
        keep = ids[ids.index(a): ids.index(b) + 1]
    cuts = sorted(sh["start"] for s in tl["scenes"] for sh in s["shots"])
    frames = sorted((fr for fr in frame_logs(HERE) if fr["scene"] in keep), key=lambda fr: fr["T"])
    prev, snaps, speeds = {}, [], {}
    for fr in frames:
        T = fr["T"]
        shot = max([c for c in cuts if c <= T + 1e-6] or [0])
        for h in fr.get("hands", []):
            key = (h["who"], h["limb"])
            d = None
            if key in prev:
                pT, pshot, px, py, pd = prev[key]
                if pshot == shot and T - pT < 0.05:
                    d = ((h["x"] - px) ** 2 + (h["y"] - py) ** 2) ** 0.5
                    speeds.setdefault(fr["scene"], []).append(d)
                    # a snap is a sudden change of speed (a pose switching), not a fast eased move
                    if pd is not None and d > LIMIT and d - pd > LIMIT * 0.8:
                        snaps.append((T, fr["scene"], h["who"], h["limb"], round(d)))
            prev[key] = (T, shot, h["x"], h["y"], d)
    for sid in keep:
        v = sorted(speeds.get(sid, []))
        if v:
            print(f"{sid}: median hand speed {v[len(v) // 2]:.1f} px/frame, 90th pct {v[int(len(v) * 0.9)]:.1f}")
    last = None
    for s in snaps:
        if last and s[0] - last[0] < 0.2 and s[1:4] == last[1:4]:
            continue
        print("SNAP %.2f s %s %s %s: %d px in one frame" % s)
        last = s
    print(len(snaps), "frames with a snap")


if __name__ == "__main__":
    main()
