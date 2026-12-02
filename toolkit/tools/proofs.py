"""Foundation proofs: run once after setup, and again whenever you change the style.

    python tools/proofs.py            -> toolkit/proofs/*.png, *.wav, proofs.md

Every building block shows a picture or a number, never just "done".
"""
import hashlib
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
import skia  # noqa: E402
import soundfile as sf  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

from filmkit import config as C  # noqa: E402
from filmkit import finish  # noqa: E402
from filmkit.audio import sfx, synth  # noqa: E402
from filmkit.audio.mix import limiter, loudness, phone  # noqa: E402
from filmkit.character import EXPRESSIONS, Character, Pose, seated, walk, walk_arms  # noqa: E402
from filmkit.draw import Pen  # noqa: E402
from filmkit.props import Chair, Desk, Envelope, room  # noqa: E402
from filmkit.render import tile  # noqa: E402
from filmkit.text import draw_text  # noqa: E402

OUT = ROOT / "proofs"
OUT.mkdir(exist_ok=True)
notes = []


def canvas(w=C.W, h=C.H):
    s = skia.Surface(w, h)
    c = s.getCanvas()
    c.clear(skia.Color4f(*C.rgb(C.BG)))
    return s, c


def snap(s):
    return s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[:, :, :3].copy()


def expression_sheet():
    names = list(EXPRESSIONS)
    s, c = canvas(1920, 700)
    pen = Pen(c, 0)
    ch = Character()
    step = 1920 / len(names)
    for i, n in enumerate(names):
        x = step * (i + 0.5) - 10
        ch.draw(pen, Pose(hip=(x, 420), expr=n, scale=1.0), t=1.0)
        draw_text(c, n, x + 10, 668, 28, C.TEXT)
    img = Image.fromarray(snap(s))
    img.save(OUT / "expressions_full.png")
    # phone size: 5 cm wide on a phone is roughly 300 px for a 1920 frame
    img.resize((480, 175), Image.LANCZOS).save(OUT / "expressions_phone.png")
    notes.append("Expression sheet: proofs/expressions_full.png and expressions_phone.png. "
                 "Check the eyebrows: sad/worried = inner ends UP, determined = inner ends DOWN.")


def silhouette_sheet():
    # dark shapes on white: the classic silhouette test
    s, c = canvas(1920, 700)
    c.clear(skia.Color4f(1, 1, 1, 1))
    pen = Pen(c, 0)
    ch = Character()
    poses = {
        "stand": Pose(hip=(150, 430)),
        "reach far arm": Pose(hip=(410, 430), hand_far=(510, 300)),
        "hands over face (far arm)": Pose(hip=(690, 430), hand_far=(790, 245), expr="sad"),
        "slump": Pose(hip=(980, 430), expr="tired", lean=0.3),
        "sit": Pose(hip=(1250, 440), sitting=True, foot_near=(1322, 602), foot_far=(1300, 602)),
        "look up": Pose(hip=(1530, 430), look=(0.3, -1), head_tilt=-0.2, lean=-0.22),
        "near arm raised (WRONG)": Pose(hip=(1775, 430), hand_near=(1795, 250)),
    }
    log = {}
    for name, p in poses.items():
        p.extras["check_silhouette"] = True
        ch.draw(pen, p, t=1.0, log=log, silhouette=True)
        draw_text(c, name, p.hip[0], 670, 20, C.BG)
    Chair(1250, 448).draw(pen)          # on top, so the seat reads against the shape
    Image.fromarray(snap(s)).save(OUT / "silhouettes.png")
    notes.append("Silhouettes: proofs/silhouettes.png. Every pose should read as a solid shape; "
                 f"the deliberately wrong pose was flagged: face_covered={len(log.get('face_covered', []))}.")


def walk_proof():
    ch = Character()
    ground = 860
    frames, foot_x = [], []
    for k in range(12):
        t = k * 0.25
        x = 300 + 220 * t                     # 220 px/s ground speed
        hip, fn, ff, swing = walk(300, x, ground)
        s, c = canvas(960, 540)
        c.scale(0.5, 0.5)
        pen = Pen(c, int(t * 30))
        room(pen, ground)
        hn, hf = walk_arms(hip, swing)
        ch.draw(pen, Pose(hip=hip, foot_near=fn, foot_far=ff, hand_near=hn, hand_far=hf), t=t, sway=4 * swing)
        frames.append(Image.fromarray(snap(s)))
    tile(frames, [f"{k * 0.25:.2f}s" for k in range(12)], out=OUT / "walk_sheet.png")
    # reach: every planted and swinging foot must be inside the leg (no IK miss) over a long walk
    reach_log = {}
    probe = Pen(canvas(16, 16)[1], 0)
    for i in range(0, 600, 2):
        hip, fn, ff, swing = walk(300, 300 + i, ground)
        hn, hf = walk_arms(hip, swing)
        ch.draw(probe, Pose(hip=hip, foot_near=fn, foot_far=ff, hand_near=hn, hand_far=hf), t=0, log=reach_log)
    reach_gap = max([m["gap_px"] for m in reach_log.get("ik_miss", [])], default=0.0)
    # foot plot: during stance the foot x must not move (no moonwalk)
    ts = np.linspace(0, 3, 361)
    slide = 0.0
    xs_n, xs_f = [], []
    for t in ts:
        _, fn, ff, _ = walk(300, 300 + 220 * t, ground)
        xs_n.append(fn)
        xs_f.append(ff)
    for xs in (xs_n, xs_f):
        for a, b in zip(xs, xs[1:]):
            if a[1] == ground and b[1] == ground:
                slide = max(slide, abs(b[0] - a[0]))
    im = Image.new("RGB", (900, 320), (18, 22, 32))
    d = ImageDraw.Draw(im)
    d.line([(60, 40), (60, 270), (880, 270)], fill=(110, 118, 135), width=1)
    for sec in range(4):
        gx = 60 + 820 * sec / 3
        d.text((gx - 8, 278), f"{sec} s", fill=(160, 160, 160))
    for px in (0, 300, 600, 900):
        gy = 270 - px / 900 * 220
        d.text((14, gy - 6), f"{px}", fill=(160, 160, 160))
    for xs, colr in ((xs_n, (237, 234, 227)), (xs_f, (120, 170, 230))):
        pts = [(60 + 820 * i / 360, 270 - (p[0] - 300) / 900 * 220) for i, p in enumerate(xs)]
        d.line(pts, fill=colr, width=2)
    d.text((60, 10), "foot x (px) over time: near foot = white, far foot = blue. Flat = planted, slope = swing.",
           fill=(200, 200, 200))
    d.text((60, 298), f"max slide while planted, both feet: {slide:.3f} px", fill=(200, 200, 200))
    im.save(OUT / "walk_foot_plot.png")
    notes.append(f"Walk: proofs/walk_sheet.png + walk_foot_plot.png. Max foot slide while planted: {slide:.3f} px. "
                 f"Worst reach miss (feet and swinging hands): {reach_gap:.2f} px "
                 f"({'PASS' if reach_gap <= 0.5 else 'FAIL'}).")


def grip_proof():
    """Hand on a prop for 5 s while the camera moves: contact gap every frame."""
    from filmkit.camera import Cam
    ch = Character()
    desk = Desk(1000, 640)
    env = Envelope(1000, 626)                 # on the desk top, as in a film

    def frame(n):
        t = n / 30
        size = 1.0 + 0.3 * math.sin(t * 2)
        s, c = canvas()
        cam = Cam(cx=1000 + 80 * math.sin(t), cy=540, zoom=1.0 + 0.3 * t / 5)
        c.concat(cam.matrix(t))
        pen = Pen(c, n)
        room(pen, 820)
        desk.draw(pen)
        env.draw(pen, size=size)
        g = env.grip("edge", size)
        out = ch.draw(pen, Pose(hip=(870, 640), lean=0.3, hand_far=g), t=t, log={})
        e = out["limbs"]["hand_far"]
        return s, math.hypot(e[0] - g[0], e[1] - g[1]), cam.to_screen(*g, t)

    gaps = [frame(n)[1] for n in range(150)]
    worst = int(np.argmax(gaps))
    s, gap, (gx, gy) = frame(worst)
    img = Image.fromarray(snap(s))
    img.save(OUT / "grip_frame.png")
    box = (int(gx) - 60, int(gy) - 60, int(gx) + 60, int(gy) + 60)
    img.crop(box).resize((480, 480), Image.NEAREST).save(OUT / "grip_zoom.png")
    notes.append(f"Grip test: 150 frames, prop resizing + camera moving; worst contact gap {max(gaps):.3f} px "
                 f"(limit 2 px) at frame {worst}. Frames: proofs/grip_frame.png (1080p, worst frame) and "
                 "proofs/grip_zoom.png (hand at 4x).")


def wardrobe_proof():
    """Hoodie, pockets, drained, ember, pupils, the girl, and sitting with a bent knee."""
    s, c = canvas(1920, 760)
    pen = Pen(c, 0)
    floor = 640
    room(pen, floor)
    hero, girl = Character("hero", hoodie=True), Character("girl")
    stand = floor - 176
    cells = [
        ("hood down", hero, Pose(hip=(130, stand))),
        ("hood up", hero, Pose(hip=(330, stand), hood=1)),
        ("pulled tight", hero, Pose(hip=(530, stand), hood=1, hood_tight=1, expr="tired",
                                    screen_glow=0.9, glow_tint=1)),
        ("pockets", hero, Pose(hip=(730, stand), pockets=1, expr="determined")),
        ("drained", hero, Pose(hip=(930, stand), drained=1, expr="sad", hood=1, hood_tight=0.5)),
        ("ember", hero, Pose(hip=(1130, stand), drained=1, ember=1, pockets=1, expr="determined")),
        ("girl", girl, Pose(hip=(1330, stand), expr="happy", facing=-1)),
    ]
    log = {}
    for name, ch, p in cells:
        ch.draw(pen, p, t=1.0, log=log)
        draw_text(c, name, p.hip[0], 720, 24, C.TEXT)
    # chair with a seat that fits the shin, and the floor
    Chair(1560, floor - 108, seat_h=108).draw(pen)
    hip = (1560, floor - 116)
    fn, ff = seated(hip, floor)
    hero.draw(pen, Pose(hip=hip, sitting=True, foot_near=fn, foot_far=ff, hood=1), t=1, log=log)
    draw_text(c, "chair", 1560, 720, 24, C.TEXT)
    hip = (1730, floor - 24)
    fn, ff = seated(hip, floor)
    hero.draw(pen, Pose(hip=hip, sitting=True, foot_near=fn, foot_far=ff, pockets=1, expr="determined"),
              t=1, log=log)
    draw_text(c, "floor", 1760, 720, 24, C.TEXT)
    img = Image.fromarray(snap(s))
    img.save(OUT / "wardrobe_full.png")
    img.resize((640, 253), Image.LANCZOS).save(OUT / "wardrobe_phone.png")
    misses = log.get("ik_miss", [])
    notes.append("Wardrobe: proofs/wardrobe_full.png + wardrobe_phone.png (hood down/up/tight, pockets, drained, "
                 f"ember, pupils, the girl, chair and floor sitting). Seated feet out of reach: {len(misses)} "
                 f"(worst gap {max([m['gap_px'] for m in misses], default=0):.1f} px).")


def new_props_proof():
    """Clock, door, cafe table + cup, day window, phone states, black glass, villain extras."""
    from filmkit.props import BedsideClock, CafeTable, Cup, Door, Phone, Window, black_glass
    from filmkit.villain import cloud, neon, wisp
    s, c = canvas(1920, 760)
    pen = Pen(c, 0)
    floor = 640
    room(pen, floor)
    Door(60, floor).draw(pen, lock=1.0)
    draw_text(c, "door (locked)", 145, 720, 24, C.TEXT)
    for i, txt in enumerate(("2:14", "2:15", "2:16")):
        BedsideClock(300 + i * 170, 420).draw(pen, text=txt, t=0.2)
    draw_text(c, "bedside clock", 530, 720, 24, C.TEXT)
    Window(830, 180).draw(pen, day=1.0)
    table = CafeTable(800, 520)
    table.draw(pen, floor_y=floor)
    Cup(880, 508).draw(pen)
    draw_text(c, "cafe: day window, wood, cup", 990, 720, 24, C.TEXT)
    Phone(1250, 420).draw(pen, face_down=True, leak=1.0, flat=True)
    draw_text(c, "face-down leak", 1315, 470, 20, C.TEXT)
    ph = Phone(1290, 500)
    ph.draw(pen, screen=0.0, flat=False)
    black_glass(pen, ph.screen_rect(), lambda p: Character("hero", hoodie=True).draw(
        p, Pose(hip=(1325, 640), hood=1, hood_tight=1, drained=1, expr="tired", scale=0.45), t=1), strength=0.45)
    draw_text(c, "black glass", 1325, 720, 24, C.TEXT)
    cloud(pen, (1640, 600), 1.0, 1.0, fury=1.0)
    wisp(pen, (1640, 470), (1800, 560), 1.0, ring=1.0)
    neon(pen, 1790, 300, 120, 90, 1.0)
    draw_text(c, "fury, wisp + cuff, neon", 1700, 720, 24, C.TEXT)
    img = Image.fromarray(snap(s))
    img.save(OUT / "new_props_full.png")
    img.resize((640, 253), Image.LANCZOS).save(OUT / "new_props_phone.png")
    notes.append("New props + villain extras: proofs/new_props_full.png + new_props_phone.png. "
                 "Check: the clock digits read at phone size; the screen never shows content.")


def wordless_voice_proof():
    from filmkit.audio.voice import villain_voice
    x = villain_voice("it's only a minute.", wordless=True)
    full = (x ** 2).sum() + 1e-12
    share = (phone(x) ** 2).sum() / full * 100
    sf.write(str(OUT / "villain_wordless.wav"), x, C.SR, subtype="PCM_16")
    notes.append(f"Wordless villain voice: proofs/villain_wordless.wav, {len(x) / C.SR:.2f} s, "
                 f"phone-band share {share:.0f}% ({'PASS' if share >= 20 else 'FAIL'} the 20% phone rule).")


def determinism_proof():
    sys.path.insert(0, str(ROOT))
    from filmkit.film import Film
    film_dir = next((p for p in ROOT.parent.iterdir() if (p / "timeline.json").exists()), None)
    if not film_dir:
        notes.append("Determinism: no film folder found to test.")
        return
    f = Film(film_dir)
    a, _ = f.render(100, scale=0.5)
    b, _ = f.render(100, scale=0.5)
    ha, hb = hashlib.sha256(a.tobytes()).hexdigest()[:16], hashlib.sha256(b.tobytes()).hexdigest()[:16]
    notes.append(f"Determinism: frame 100 rendered twice -> {ha} / {hb} -> {'IDENTICAL' if ha == hb else 'DIFFERENT'}")


def finish_proof():
    s, c = canvas()
    pen = Pen(c, 0)
    room(pen, 820)
    for x in (480, 1440):               # one figure per half, so the face is compared whole
        Character().draw(pen, Pose(hip=(x, 640)), t=1)
    raw = snap(s)
    done = finish.apply(raw.copy(), 0)
    half = raw.copy()
    half[:, 960:] = done[:, 960:]
    Image.fromarray(half).save(OUT / "finish_before_after.png")
    notes.append("Finish: proofs/finish_before_after.png (left raw, right with grain, vignette, letterbox).")


def sound_kit():
    sfx_dir = C.SFX_DIR
    sfx_dir.mkdir(parents=True, exist_ok=True)
    rows = ["| sound | seconds | peak dBFS | phone-band share | phone rule (20%+) |", "|---|---|---|---|---|"]
    weak = []
    for name in sfx.KIT:
        x = sfx.get(name)
        x = x / (np.abs(x).max() + 1e-9) * 0.7
        sf.write(str(sfx_dir / f"{name}.wav"), x, C.SR, subtype="PCM_16")
        full = (x ** 2).sum() + 1e-12
        mid = (phone(x) ** 2).sum()
        share = mid / full * 100
        if share < 20:
            weak.append(name)
        rows.append(f"| {name} | {len(x) / C.SR:.2f} | {20 * np.log10(np.abs(x).max()):.1f} | {share:.0f}% | "
                    f"{'PASS' if share >= 20 else 'FAIL'} |")
    for name, fn in synth.INSTRUMENTS.items():
        bus = synth.Bus(5.5)
        for i, n in enumerate([60, 64, 67, 72]):
            sig = fn([60, 64, 67], 4.0) if name == "pad" else fn(n, 1.0)
            if name == "pad" and i:
                continue
            bus.place(sig, i * 1.0, 0.8)
        sf.write(str(OUT / f"instrument_{name}.wav"), bus.x, C.SR, subtype="PCM_16")
    (OUT / "sound_kit.md").write_text("\n".join(rows))
    notes.append(f"Sound kit: {len(sfx.KIT)} sounds in assets/sfx (table: proofs/sound_kit.md); "
                 "instrument demos: proofs/instrument_*.wav. 'Phone-band share' shows each low sound still "
                 "has energy above 300 Hz.")
    notes.append("Phone rule, every sound 20%+ in the phone band: "
                 + ("PASS" if not weak else "FAIL: " + ", ".join(weak)))
    # heartbeat proof from the course: thump only vs thump + knock, through a phone
    t = synth.t_axis(0.6)
    thump = np.sin(2 * np.pi * 55 * t) * np.exp(-14 * t)
    both = sfx.heartbeat()
    a = 20 * np.log10(np.sqrt((phone(thump / np.abs(thump).max()) ** 2).mean()) + 1e-9)
    b = 20 * np.log10(np.sqrt((phone(both / np.abs(both).max()) ** 2).mean()) + 1e-9)
    notes.append(f"Phone rule: heartbeat with a mid 'knock' is {b - a:.1f} dB louder through a phone than the "
                 "low thump alone (same peak level).")


def main():
    for fn in (expression_sheet, silhouette_sheet, walk_proof, grip_proof, wardrobe_proof, new_props_proof,
               finish_proof, determinism_proof, sound_kit, wordless_voice_proof):
        fn()
        print("ok:", fn.__name__)
    (OUT / "proofs.md").write_text("# Foundation proofs\n\n" + "\n".join(f"- {n}" for n in notes) + "\n")
    print("\n".join(notes))


if __name__ == "__main__":
    main()
