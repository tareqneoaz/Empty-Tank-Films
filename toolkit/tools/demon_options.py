"""Option sheet: four versions of the inner demon built on the hero's own shape, each beside him.

    python tools/demon_options.py        (from toolkit/, venv active) -> ../debug_frames/demon_options.png
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import skia  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

from filmkit import config as C  # noqa: E402
from filmkit.camera import Cam  # noqa: E402
from filmkit.character import Character, Pose  # noqa: E402
from filmkit.noir import sets  # noqa: E402
from filmkit.noir.demon import tendril  # noqa: E402
from filmkit.noir.shadow_self import VARIANTS, pose_for, shadow_self  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "debug_frames"
LABELS = {"twin": "A  TWIN: his exact shape, taller, hunched over him",
          "hooded": "B  HOODED: hood up, horns through the hood, claws",
          "smoke": "C  SMOKE: his upper body, dissolving below the waist",
          "stretched": "D  STRETCHED: pulled tall and thin, the curl grown into a horn"}


def panel(variant, t=2.3):
    s, c = sets.surface()
    cam = Cam(cx=900, cy=520, zoom=0.92)
    with sets.Layer(c, cam, t, 0.35) as bg:
        sets.vgrad(bg, (-800, -400, 3600, sets.FLOOR + 400), C.NOIR_MASS, C.NOIR_MASS_DEEP)
    with sets.Layer(c, cam, t, 1.0) as m:
        sets.vgrad(m, (-800, sets.FLOOR, 3600, 600), C.NOIR_MASS, C.NOIR_BG)
        stand = sets.FLOOR - (Character.THIGH + Character.SHIN - 8)
        hero = Pose(hip=(1080, stand), facing=-1, lean=0.2, expr="tired", look=(-0.5, 0.9), head_drop=12, hood=0.0)
        k = sets.HERO.skeleton(hero, t)
        ph = (k["sh"][0] - 60, k["sh"][1] + 86)
        hero.hand_near, hero.hand_far = (ph[0] + 6, ph[1] + 22), (ph[0] - 10, ph[1] + 18)
        sp = pose_for(variant, hero, behind=-1, floor_y=sets.FLOOR)
        kk = Character("hero", hoodie=True).skeleton(sp, t)   # its far hand rests on his shoulder
        sp.hand_far = (k["sh"][0] - 10, k["sh"][1] - 6)                  # a hand on his shoulder
        sp.hand_near = (kk["sh"][0] + 110 * sp.scale, kk["sh"][1] + 60 * sp.scale)   # the other reaching past him
        info = shadow_self(m, sp, variant, t)
        out = sets.hero(m, hero, t)
        sets.phone_in_hands(m, ph, face=out["head"])
    img = Image.fromarray(sets.finished(s))
    return img.crop((240, 0, 1680, 1080))


def main():
    OUT.mkdir(exist_ok=True)
    ims = [(v, panel(v)) for v in VARIANTS]
    w, h = 700, 520
    sheet = Image.new("RGB", (w * 2 + 30, (h + 46) * 2 + 10), (12, 14, 20))
    d = ImageDraw.Draw(sheet)
    for i, (v, im) in enumerate(ims):
        x, y = 10 + (i % 2) * (w + 10), 10 + (i // 2) * (h + 46)
        d.text((x, y), LABELS[v], fill=(230, 230, 230))
        sheet.paste(im.resize((w, h)), (x, y + 22))
        im.save(OUT / f"demon_option_{'ABCD'[i]}_{v}.png")
    sheet.save(OUT / "demon_options.png")
    print("saved", OUT / "demon_options.png")


if __name__ == "__main__":
    main()
