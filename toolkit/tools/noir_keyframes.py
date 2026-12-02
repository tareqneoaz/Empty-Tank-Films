"""Visual keyframe audit for the noir look: renders sample frames into debug_frames/ for inspection before any
full render (director's directive, problem 6).

    python tools/noir_keyframes.py [out_dir]       (from toolkit/, venv active)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from PIL import Image  # noqa: E402

from filmkit import config as C  # noqa: E402
from filmkit.camera import Cam  # noqa: E402
from filmkit.noir import sets  # noqa: E402

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2] / "debug_frames"


def frame(name, draw):
    s, c = sets.surface()
    draw(c)
    Image.fromarray(sets.finished(s)).save(OUT / f"{name}.png")
    print("saved", OUT / f"{name}.png")


def main():
    OUT.mkdir(exist_ok=True)
    t = 2.3

    def bedroom(c):
        sets.bedroom(c, Cam(cx=1000, cy=560, zoom=1.15), t, {})
        sets.hud(c, 0, "03:17 AM", 24, 1840)
        sets.text(c, "just one more scroll...", 1500, 150, 44, C.DEMON_GLOW, align="center", glow_col=C.DEMON_GLOW)
    frame("01_bedroom_317am", bedroom)

    def bathroom(c):
        sets.bathroom(c, Cam(cx=1040, cy=560, zoom=1.08), t, {})
        sets.hud(c, 4, "11:48 PM", 6, 1902, extra=("WILLPOWER", "0%", C.DEMON_GLOW))
        sets.text(c, "you always come back to me.", 960, 1010, 44, C.DEMON_GLOW, align="center",
                  glow_col=C.DEMON_GLOW)
    frame("02_bathroom_mirror_relapse", bathroom)

    def lockbox(c):
        sets.study(c, Cam(cx=960, cy=560, zoom=1.0), t, {})
        sets.hud(c, 5, "09:30 PM", 31, 1902, accent=C.SYSTEM_CYAN, extra=("PHONE LOCKED", "10:00:00", C.SYSTEM_CYAN))
    frame("03_lockbox_system_override", lockbox)

    def splitscreen(c):
        def left(cc, tt):
            sets.bedroom(cc, Cam(cx=1000, cy=600, zoom=0.92), tt, {})

        def right(cc, tt):
            sets.gym(cc, Cam(cx=650, cy=580, zoom=0.88), tt, {"shatter": 0.0, "done": 23})
        sets.split(c, left, right, t, "THE COMFORT LOOP [03:17 AM]", "THE SYSTEM [05:30 AM]")
    frame("04_split_screen_comparison", splitscreen)

    def gym(c):
        sets.gym(c, Cam(cx=980, cy=540, zoom=1.0), t, {})
        sets.hud(c, 41, "05:30 AM", 78, 1902, accent=C.SYSTEM_CYAN, extra=("STREAK", "41 DAYS", C.SYSTEM_CYAN))
    frame("05_heavy_bag_gym", gym)

    def balcony(c):
        sets.balcony(c, Cam(cx=980, cy=540, zoom=1.0), t, {})
        sets.hud(c, 90, "06:12 AM", 100, 1902, accent=C.SUNRISE)
    frame("06_sunrise_balcony", balcony)

    def couch(c):
        sets.couch(c, Cam(cx=900, cy=560, zoom=1.0), t, {})
        sets.hud(c, 2, "01:40 AM", 19, 1868)
        sets.text(c, "one more episode.", 1200, 140, 44, C.DEMON_GLOW, align="center", glow_col=C.DEMON_GLOW)
    frame("07_couch_tv_light", couch)

    def kitchen(c):
        sets.kitchen(c, Cam(cx=960, cy=560, zoom=1.0), t, {})
        sets.hud(c, 3, "02:12 AM", 14, 1881)
    frame("08_kitchen_fridge", kitchen)

    def subway(c):
        sets.subway(c, Cam(cx=960, cy=540, zoom=1.0), t, {})
        sets.hud(c, 1, "08:05 AM", 21, 1855)
    frame("09_subway_crowd", subway)

    def street(c):
        sets.street(c, Cam(cx=960, cy=560, zoom=1.0), t, {})
        sets.hud(c, 4, "10:58 PM", 9, 1897)
    frame("10_rainy_street", street)


if __name__ == "__main__":
    main()
