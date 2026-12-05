"""Film runner: loads a film folder (timeline.json + scenes.py) and renders single frames.

A film folder looks like:
    films/my-film/
        seed.md, film-notes.md
        timeline.json          <- times, captions, cues, shots (single source of truth)
        scenes.py              <- SCENES = {"s1": draw_s1, ...}; each draw(f) uses Frame helpers
        sound.py  (optional)   <- score(tl) -> music; defaults come from filmkit.audio
"""
import importlib.util
import math
import sys
from contextlib import contextmanager
from pathlib import Path

import numpy as np
import skia

from . import config as C
from . import finish, text
from .camera import Cam
from .draw import Pen
from .timeline import load, scene_at, shot_starts
from .villain import cloud


class Frame:
    """Everything a scene needs to draw one frame."""

    def __init__(self, canvas, film, n, T, scene, scale, animatic=False, vertical=False):
        self.c = canvas
        self.film = film
        self.n = n
        self.T = T
        self.scene = scene
        self.t = T - scene["start"]
        self.scale = scale
        self.animatic = animatic
        self.vertical = vertical
        self.pen = Pen(canvas, n, film.id, boil=not animatic)
        self.cam = Cam()
        self.log = {"scene": scene["id"], "T": round(T, 4)}
        self._depth = 1.0
        self.villain_anchor = None      # world point where villain lines appear
        self.v_focus = None             # world x to centre on for vertical Shorts
        self.hud = None                 # text for the top-left HUD

    # ------------------------------------------------------------ layers & camera
    @contextmanager
    def layer(self, depth=1.0):
        """Draw in world space at a parallax depth (0 far .. 1 subject .. 1.3 foreground)."""
        self.c.save()
        self.c.concat(self.cam.matrix(self.T, depth))
        prev, self._depth = self._depth, depth
        try:
            yield self.pen
        finally:
            self._depth = prev
            self.c.restore()

    def to_screen(self, x, y, depth=None):
        return self.cam.to_screen(x, y, self.T, self._depth if depth is None else depth)

    def box_to_screen(self, box, depth=None):
        x, y, w, h = box
        a = self.to_screen(x, y, depth)
        b = self.to_screen(x + w, y + h, depth)
        return [min(a[0], b[0]), min(a[1], b[1]), abs(b[0] - a[0]), abs(b[1] - a[1])]

    # ------------------------------------------------------------ character with contact logging
    def character(self, ch, pose, touch=None, sway=0.0, **kw):
        """Draw a character. touch = {"hand_far": (x, y), ...} sets IK targets AND logs the
        real gap between the drawn hand and the point it must touch (CONTACT check)."""
        touch = touch or {}
        for limb, pt in touch.items():
            setattr(pose, limb, pt)
        # reach assist: lean further (max +0.45 rad) rather than let a touching hand float
        t_now = self.t if not self.animatic else self._held_t()
        for limb, pt in touch.items():
            if not limb.startswith("hand"):
                continue
            base = pose.lean
            for _ in range(15):
                k = ch.skeleton(pose, t_now)
                sh = k["sh"]
                s, fdir = k["s"], k["f"]
                root = (sh[0] + fdir * 6 * s, sh[1] + 16 * s) if limb == "hand_near" else \
                    (sh[0] - fdir * 10 * s, sh[1] + 14 * s)
                if math.hypot(pt[0] - root[0], pt[1] - root[1]) <= (ch.UPPER_ARM + ch.FORE_ARM) * s - 2:
                    break
                if pose.lean - base >= 0.45:
                    break
                pose.lean += 0.03 * (1 if (pt[0] - root[0]) * fdir > 0 else -1)
            if pose.lean != base:
                self.log.setdefault("lean_assist", []).append(round(pose.lean - base, 2))
        tmp = {}
        out = ch.draw(self.pen, pose, self.t if not self.animatic else self._held_t(), log=tmp, sway=sway, **kw)
        for p in tmp.get("protect", []):
            self.log.setdefault("protect", []).append({"what": p["what"], "box": self.box_to_screen(p["box"])})
        for k in ("ik_miss", "face_covered", "silhouette"):
            if k in tmp:
                self.log.setdefault(k, []).extend(tmp[k])
        for limb in ("hand_near", "hand_far"):     # where each hand really is (for qa CLIPPING)
            hx, hy = out["limbs"][limb]
            sx, sy = self.to_screen(hx, hy)
            r = abs(self.to_screen(hx + ch.HAND_R * pose.scale, hy)[0] - sx)
            if getattr(ch, "hoodie", False) and pose.pockets > 0.5:
                continue                          # hidden in the pocket: not drawn, can't clip
            self.log.setdefault("hands", []).append({"who": ch.name, "limb": limb, "x": round(sx, 1),
                                                     "y": round(sy, 1), "r": round(r, 1),
                                                     "touching": limb in touch})
        for limb, pt in touch.items():
            end = out["limbs"][limb]
            gap = math.hypot(end[0] - pt[0], end[1] - pt[1])
            self.log.setdefault("contacts", []).append({"who": ch.name, "limb": limb, "gap_px": round(gap, 2)})
        return out

    # ------------------------------------------------------------ solids: props a hand must not pass through
    def solid(self, name, box):
        """Register a prop's solid body (world x, y, w, h). qa CLIPPING fails a hand drawn deep inside it.
        Don't register an object while it is held (a held phone overlaps the hand by design)."""
        self.log.setdefault("solids", []).append({"what": name, "box": self.box_to_screen(box)})

    # ------------------------------------------------------------ villain with caption protection
    def villain(self, source, size, **kw):
        """Draw the villain cloud, place its lines above it, and protect its body from
        captions (CAPTION SAFETY), the same way a face is protected."""
        centre, r = cloud(self.pen, source, size, self.T, **kw)
        if r > 0:
            self.villain_anchor = (centre[0], centre[1] - r - 20)
            body = (centre[0] - r * 0.9, centre[1] - r * 0.9, r * 1.8, r * 1.8)
            self.log.setdefault("protect", []).append({"what": "villain", "box": self.box_to_screen(body)})
        return centre, r

    def _held_t(self):
        return math.floor(self.t * 2) / 2

    def time(self):
        """Scene-local time; in animatic mode it is held in 0.5 s steps (blocking poses)."""
        return self._held_t() if self.animatic else self.t


class Film:
    def __init__(self, folder):
        self.folder = Path(folder).resolve()
        self.tl = load(self.folder / "timeline.json")
        self.id = self.tl["film_id"]
        from .draw import Pen as _Pen
        _Pen.BOIL_ON = self.tl.get("boil", True)  # a film can switch the line boil off (director 2026-11-10: smoother)
        self.fps = self.tl.get("fps", C.FPS)
        self.total = self.tl["total_seconds"]
        spec = importlib.util.spec_from_file_location(f"film_{self.id}_scenes", self.folder / "scenes.py")
        mod = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = mod
        spec.loader.exec_module(mod)
        self.scenes = mod.SCENES
        self.vfocus = getattr(mod, "VFOCUS", None)
        self.shots = shot_starts(self.tl)

    def n_frames(self, fps=None):
        return int(round(self.total * (fps or self.fps)))

    def fade_factor(self, T, fps):
        """3-frame fade up from black after every hard cut (not in the line look: its cuts are hard, and on its
        near-black frames the dip read as a flicker and failed qa 3)."""
        if self.tl.get("look") == "line":
            return 1.0
        for st, kind in self.shots:
            if kind == "cut" and st <= T < st + C.FADE_UP_FRAMES / fps and st > 0:
                k = int(round((T - st) * fps))
                return (k + 1) / (C.FADE_UP_FRAMES + 1)
        return 1.0

    def render(self, n, fps=None, scale=1.0, animatic=False, vertical=False, finish_on=True):
        fps = fps or self.fps
        T = n / fps
        scene = scene_at(self.tl, T)
        if vertical:
            vw, vh = C.VERTICAL
            W, H = int(vw * scale), int(vh * scale)
        else:
            W, H = int(C.W * scale), int(C.H * scale)
        surf = skia.Surface(W, H)
        c = surf.getCanvas()
        c.clear(skia.Color4f(*C.rgb(C.BG)))
        c.save()
        c.scale(scale, scale)
        frame_n = int(round(T * C.FPS))     # boil/grain phase in real 30 fps frames
        f = Frame(c, self, frame_n, T, scene, scale, animatic, vertical)
        if vertical:
            # recomposition, not crop-and-blur: the 16:9 shot keeps its scale, the frame grows
            # upward and downward (more wall, more floor = room for captions), and scenes.py may
            # define VFOCUS(T) -> horizontal offset in screen px to keep the subject centred.
            dx = self.vfocus(T) if self.vfocus else 0.0
            c.save()
            c.translate(C.VERTICAL[0] / 2 - C.W / 2 - dx, C.VERTICAL[1] / 2 - C.H / 2)
            self.scenes[scene["id"]](f)
            c.restore()
            f._vshift = (C.VERTICAL[0] / 2 - C.W / 2 - dx, C.VERTICAL[1] / 2 - C.H / 2)
        else:
            self.scenes[scene["id"]](f)
        f._bg = surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[:, :, :3]   # what text sits on
        f._bg_scale = scale
        self._overlay_text(f, T, vertical)
        c.restore()
        img = surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[:, :, :3].copy()
        if finish_on and not animatic:
            look = {"noir": {"letterbox": 0, "gamma": C.NOIR_GAMMA, "vignette": 0.2},
                    "line": {"letterbox": 0, "gamma": C.LINE_GAMMA, "vignette": 0.25, "grain": 0.02}}.get(
                self.tl.get("look"), {})
            if "grain" in self.tl:                       # a film can set its own grain (0 = a clean, still image)
                look["grain"] = self.tl["grain"]
            if "gamma" in self.tl:                       # a film can lift its own mid-darks (lower = brighter)
                look["gamma"] = self.tl["gamma"]
            img = finish.apply(img, frame_n, scale, fade_up=self.fade_factor(T, fps), vertical=vertical, **look)
        elif animatic:
            img = finish.apply(img, frame_n, scale, grain=0, vignette=0, fade_up=1.0, vertical=vertical)
        f.log.update(accent_scan(img))
        return img, f.log

    # ------------------------------------------------------------ screen-space text
    @staticmethod
    def _vertical_caption_y(f, txt, fw, fh, size=C.CAPTION_SIZE, thesis=False):
        """Vertical frames have empty bands above and below the picture: use the top one, or the bottom
        one when the top would cover a face, a hand or the villain."""
        w, asc, desc = text.measure(txt, size, None if thesis else C.CAPTION_FONT)
        # a film made natively vertical can move the bands (C.VERTICAL_CAPTION_BANDS), e.g. above the Shorts title overlay
        bands = getattr(C, "VERTICAL_CAPTION_BANDS", (0.15, 0.86))
        for y in (fh * b for b in bands):
            box = [fw / 2 - w / 2, y - asc, w, asc + desc]
            if not any(text.overlaps(box, pr["box"]) for pr in f.log.get("protect", [])):
                return y
        return fh * bands[0]

    def _overlay_text(self, f, T, vertical):
        c = f.c
        fw, fh = (C.VERTICAL if vertical else (C.W, C.H))
        if vertical:                             # faces, hands, villain: into the vertical frame's coordinates
            vx, vy = f._vshift
            for pr in f.log.get("protect", []):
                x, y, w, h = pr["box"]
                pr["box"] = [x + vx, y + vy, w, h]
        caps = []
        for s in self.tl["scenes"]:
            for cap in s.get("captions", []):
                a = text.fade(T, cap["t"], cap["dur"])
                if a > 1 / 255:                  # below one 8-bit step nothing is drawn (float ends: 4.4 + 2.2 > 6.6)
                    # y: a title card; vy: its place in a vertical frame (a native 9:16 film lays out its end card)
                    y = (cap.get("vy") or self._vertical_caption_y(f, cap["text"], fw, fh)) if vertical else cap.get("y")
                    csize = cap.get("size", C.CAPTION_SIZE)          # a caption may be large (intro / end text)
                    size_ok = text.measure(cap["text"], csize, C.CAPTION_FONT)[0] < fw - 80
                    col = getattr(C, cap["col"]) if cap.get("col") else C.TEXT
                    cw = 2 * cap["x"] if cap.get("x") else fw            # x: centre the caption there (clear of faces)
                    box = text.caption(c, cap["text"], a, cw, fh, y, cap.get("line", 1), col, csize) if size_ok else \
                        text.draw_text(c, cap["text"], fw / 2, y or C.LETTERBOX + fh * C.CAPTION_Y,
                                       csize * (fw - 80) / text.measure(cap["text"], csize, C.CAPTION_FONT)[0],
                                       name=C.CAPTION_FONT)
                    caps.append({"text": cap["text"], "box": box, "alpha": round(a, 2), "col": col})
            for vl in s.get("villain_lines", []):
                if vl["t"] <= T <= vl["t"] + vl["dur"]:
                    ax, ay = f.villain_anchor or (C.W * 0.5, C.H * 0.4)
                    ax, ay = f.cam.to_screen(ax, ay, T)
                    if vertical:
                        ax, ay = ax + f._vshift[0], ay + f._vshift[1]
                    lk = self.tl.get("look")
                    noir = lk in ("noir", "line")
                    vsize = (C.LINE_VOICE_SIZE or C.CAPTION_SIZE) if lk == "line" else (C.VILLAIN_SIZE_NOIR if noir else C.VILLAIN_SIZE)
                    # line look: voices in the habit's own red, lowercase, beside the speaker (reads 5:1 on near-black)
                    vcol = C.LINE_VOICE if lk == "line" else (C.VILLAIN_TEXT_NOIR if noir else C.VILLAIN_TEXT)
                    if vl.get("style") == "me_text":         # Tomorrow-Me texting: a lock-screen notification from ME
                        from .noir import tomorrow
                        # like a real notification: always opaque (text always readable), it slides in and out
                        a_n = 1.0
                        k_in, k_out = min(1.0, (T - vl["t"]) / 0.25), min(1.0, (vl["t"] + vl["dur"] - T) / 0.25)
                        slide = (1 - min(k_in, k_out)) * 60       # a short slide, always inside the frame
                        box = tomorrow.notification(c, fw / 2, fh * 0.66 + slide, vl["text"], vl.get("when", "now"),
                                                    a_n, size=round(min(fh * 0.058, fw * 0.045)))   # vertical: fits the width
                        vcol = C.NOIR_INK
                    else:
                        half = text.measure(vl["text"].lower(), vsize, C.FONT_VILLAIN)[0] / 2 + 40
                        ax = min(max(ax, half), fw - half)   # the whole line stays inside the frame
                        ay = min(max(ay, vsize * 2.4), fh - vsize * 1.4)   # ... top to bottom too (close shots)
                        box = text.villain_line(c, vl["text"], ax, ay, T, vl["t"], vl["dur"], vsize, vcol)
                    if box:
                        a_v = text.fade(T, vl["t"], vl["dur"], 0.25)
                        caps.append(dict({"text": vl["text"], "box": box, "villain": True, "alpha": round(a_v, 2),
                                          "col": vcol}, **({"backing_col": C.NOIR_WHITE}
                                                           if vl.get("style") == "me_text" else {})))
        th = self.tl.get("thesis_line")
        if th:
            ty = (th.get("vy") or self._vertical_caption_y(f, th["text"], fw, fh, C.THESIS_SIZE, thesis=True)) if vertical else th.get("y")
            box = text.thesis(c, th["text"], T, th["t"], th["dur"], fw, fh, ty, None if vertical else th.get("x"))
            if box:
                caps.append({"text": th["text"], "box": box, "thesis": True, "col": C.FIRST_LIGHT,
                             "alpha": round(text.fade(T, th["t"], th["dur"], 0.8), 2)})
        if f.hud and not vertical:
            box = text.draw_text(c, f.hud, 70, C.LETTERBOX + 80, C.HUD_SIZE, C.TEXT, 0.92, align="left")
            f.log.setdefault("protect", []).append({"what": "HUD", "box": box})
        if caps:
            for cp in caps:                       # readability: the text colour against what is behind it
                if cp.get("alpha", 1.0) >= 0.85 or cp.get("villain") or cp.get("thesis"):
                    cp["contrast"] = text_contrast(f, cp)
            f.log["text"] = caps
            hits = []
            # villain lines: inside the frame, never on other text
            fw_, fh_ = (C.VERTICAL if vertical else (C.W, C.H))
            for i, cp in enumerate(caps):
                for other in caps[i + 1:]:
                    if text.overlaps(cp["box"], other["box"]):
                        hits.append({"text": cp["text"], "over": f"text '{other['text']}'"})
                if cp.get("villain"):
                    x, y, w, h = cp["box"]
                    top = 0 if vertical or self.tl.get("look") in ("noir", "line") else C.LETTERBOX   # no bars in these looks
                    if x < 0 or x + w > fw_ or y < top or y + h > fh_ - top:
                        hits.append({"text": cp["text"], "over": "the frame edge (off screen)"})
                    for pr in f.log.get("protect", []):
                        if pr["what"] == "HUD" and text.overlaps(cp["box"], pr["box"]):
                            hits.append({"text": cp["text"], "over": "HUD"})
                    continue
                x, _, w, _ = cp["box"]
                if x < 0 or x + w > fw_:                    # any line running off the side of the frame
                    hits.append({"text": cp["text"], "over": "the frame edge (off screen)"})
                for pr in f.log.get("protect", []):
                    if text.overlaps(cp["box"], pr["box"]):
                        hits.append({"text": cp["text"], "over": pr["what"]})
                bottom = cp["box"][1] + cp["box"][3]
                lb = 0 if self.tl.get("look") in ("noir", "line") else C.LETTERBOX   # those looks draw no bars
                if not vertical and (cp["box"][1] < lb or bottom > C.H - lb):
                    hits.append({"text": cp["text"], "over": "letterbox"})
            if hits:
                f.log["caption_hits"] = hits


def _lum(rgb):
    """Relative luminance (WCAG) of an RGB array in 0..1."""
    import numpy as np
    c = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    return 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]


def text_contrast(f, cp):
    """Contrast ratio between a line's colour and the median of what is drawn behind it (incl. its backing)."""
    import numpy as np
    x, y, w, h = cp["box"]
    s = f._bg_scale
    bg = f._bg
    x0, y0 = int(max(0, x * s)), int(max(0, y * s))
    x1, y1 = int(min(bg.shape[1], (x + w) * s)), int(min(bg.shape[0], (y + h) * s))
    if x1 <= x0 or y1 <= y0:
        return None
    if cp.get("backing_col"):                   # text on its own opaque card (a notification): the card is behind it
        lb = float(_lum(np.array(C.rgb(cp["backing_col"])[:3])))
    else:
        patch_ = bg[y0:y1, x0:x1].astype(np.float32) / 255
        backed = patch_ * (1 - C.TEXT_BACKING) + np.array(C.rgb(C.OUTLINE)[:3]) * C.TEXT_BACKING
        lb = float(np.median(_lum(backed)))
    lt = float(_lum(np.array(C.rgb(cp.get("col", C.TEXT))[:3])))
    hi, lo = max(lb, lt), min(lb, lt)
    return round((hi + 0.05) / (lo + 0.05), 2)


def accent_scan(img):
    """Share of pixels that read as the villain violet or the first-light gold."""
    small = img[::6, ::6].astype(np.float32) / 255
    r, g, b = small[..., 0], small[..., 1], small[..., 2]
    mx = small.max(-1)
    mn = small.min(-1)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    hue = np.zeros_like(mx)
    d = np.maximum(mx - mn, 1e-6)
    hue = np.where(mx == r, ((g - b) / d) % 6, hue)
    hue = np.where(mx == g, (b - r) / d + 2, hue)
    hue = np.where(mx == b, (r - g) / d + 4, hue)
    hue *= 60
    gold = (hue > 32) & (hue < 56) & (sat > 0.30) & (mx > 0.55)
    violet = (hue > 245) & (hue < 285) & (sat > 0.28) & (mx > 0.35)
    return {"gold": round(float(gold.mean()), 5), "violet": round(float(violet.mean()), 5),
            "luma": round(float(small.mean()), 4)}
