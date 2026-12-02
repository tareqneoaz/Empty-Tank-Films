"""Render a film (or part of it) to mp4, a still, or a contact sheet.

Examples (run from the toolkit folder, with the virtual environment active):
    python -m filmkit.render ../the-envelope --preview
    python -m filmkit.render ../the-envelope --scene s3 --preview
    python -m filmkit.render ../the-envelope --start 10 --end 16 --preview
    python -m filmkit.render ../the-envelope --animatic
    python -m filmkit.render ../the-envelope --full
    python -m filmkit.render ../the-envelope --vertical --start 0 --end 15
    python -m filmkit.render ../the-envelope --frame 12.5
    python -m filmkit.render ../the-envelope --sheet --start 0 --end 6
"""
import argparse
import json
import multiprocessing as mp
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from . import config as C
from .film import Film

_FILM = None
_OPTS = None


def _init(folder, opts):
    global _FILM, _OPTS
    _FILM = Film(folder)
    _OPTS = opts


def _work(n):
    img, log = _FILM.render(n, fps=_OPTS["fps"], scale=_OPTS["scale"], animatic=_OPTS["animatic"],
                            vertical=_OPTS["vertical"])
    log["n"] = n
    return n, img.tobytes(), log


def ffmpeg_bin():
    exe = shutil.which("ffmpeg")
    if not exe:
        sys.exit("ffmpeg not found. Ask Claude Code to install it (setup step).")
    return exe


def render_video(folder, out, start=0.0, end=None, fps=None, scale=1.0, animatic=False, vertical=False,
                 jobs=None, audio=None, crf=17, label="full", quiet=False):
    film = Film(folder)
    fps = fps or film.fps
    end = film.total if end is None else min(end, film.total)
    n0, n1 = int(round(start * fps)), int(round(end * fps))
    if vertical:
        W, H = int(C.VERTICAL[0] * scale), int(C.VERTICAL[1] * scale)
    else:
        W, H = int(C.W * scale), int(C.H * scale)
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = [ffmpeg_bin(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(fps), "-i", "-"]
    if audio and Path(audio).exists():
        cmd += ["-ss", f"{start:.4f}", "-t", f"{end - start:.4f}", "-i", str(audio)]
    cmd += ["-c:v", "libx264", "-preset", "medium" if crf <= 18 else "veryfast", "-crf", str(crf),
            "-tune", "animation",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart"]
    if audio and Path(audio).exists():
        cmd += ["-c:a", "aac", "-b:a", "256k", "-shortest"]
    cmd += [str(out)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    opts = dict(fps=fps, scale=scale, animatic=animatic, vertical=vertical)
    jobs = jobs or max(1, (os.cpu_count() or 2) - 0)
    logs = []
    t0 = time.time()
    frames = range(n0, n1)
    with mp.Pool(jobs, initializer=_init, initargs=(str(folder), opts)) as pool:
        for i, (n, buf, log) in enumerate(pool.imap(_work, frames, chunksize=4)):
            proc.stdin.write(buf)
            logs.append(log)
            if not quiet and (i % max(1, (n1 - n0) // 10) == 0):
                print(f"  rendering frames {i + 1}/{n1 - n0}  ({time.time() - t0:.0f}s)", flush=True)
    proc.stdin.close()
    proc.wait()
    qa_dir = Path(folder) / "qa"
    qa_dir.mkdir(exist_ok=True)
    (qa_dir / f"frame_log_{label}.json").write_text(json.dumps(
        {"fps": fps, "start": start, "end": end, "vertical": vertical, "animatic": animatic, "frames": logs}))
    if not quiet:
        print(f"saved {out}  ({n1 - n0} frames in {time.time() - t0:.0f}s)")
    return out


def render_still(folder, T, out, scale=1.0, vertical=False):
    film = Film(folder)
    img, log = film.render(int(round(T * film.fps)), scale=scale, vertical=vertical)
    Image.fromarray(img).save(out)
    return out, log


def _label_font(size=22):
    try:
        return ImageFont.truetype(str(C.FONTS / "IBMPlexMono-Medium.ttf"), size)
    except OSError:
        return ImageFont.load_default()


def tile(images, labels, cols=4, out=None, pad=8, bg=(10, 12, 18)):
    w, h = images[0].size
    rows = (len(images) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * w + (cols + 1) * pad, rows * (h + 30) + (rows + 1) * pad), bg)
    d = ImageDraw.Draw(sheet)
    f = _label_font(20)
    for i, (im, lab) in enumerate(zip(images, labels)):
        x = pad + (i % cols) * (w + pad)
        y = pad + (i // cols) * (h + 30 + pad)
        sheet.paste(im, (x, y))
        d.text((x + 4, y + h + 4), lab, fill=(220, 220, 220), font=f)
    if out:
        sheet.save(out)
    return sheet


def contact_sheet(folder, start, end, out, n=12, scale=0.25, animatic=False, vertical=False):
    """Twelve frames from a time range in one picture, each labelled with its time."""
    film = Film(folder)
    times = np.linspace(start, end - 1 / film.fps, n)
    ims, labs = [], []
    for T in times:
        img, _ = film.render(int(round(T * film.fps)), scale=scale, animatic=animatic, vertical=vertical)
        ims.append(Image.fromarray(img))
        labs.append(f"{int(T // 60)}:{T % 60:05.2f}")
    return tile(ims, labs, out=out)


def sheet_from_mp4(mp4, out, n=12, width=480):
    """Contact sheet pulled from the FINAL FILE (not from code)."""
    dur = probe_duration(mp4)
    ims, labs = [], []
    for i in range(n):
        T = dur * (i + 0.5) / n
        raw = subprocess.run([ffmpeg_bin(), "-loglevel", "error", "-ss", f"{T:.3f}", "-i", str(mp4),
                              "-frames:v", "1", "-vf", f"scale={width}:-2", "-f", "image2pipe",
                              "-vcodec", "png", "-"], capture_output=True).stdout
        from io import BytesIO
        ims.append(Image.open(BytesIO(raw)).convert("RGB"))
        labs.append(f"{int(T // 60)}:{T % 60:05.2f}")
    return tile(ims, labs, out=out)


def probe_duration(mp4):
    exe = shutil.which("ffprobe") or ffmpeg_bin().replace("ffmpeg", "ffprobe")
    r = subprocess.run([exe, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp4)],
                       capture_output=True, text=True)
    return float(r.stdout.strip())


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("film")
    ap.add_argument("--preview", action="store_true", help="960x540, fast encode")
    ap.add_argument("--full", action="store_true", help="1920x1080, CRF 17 + 720p phone copy")
    ap.add_argument("--animatic", action="store_true", help="blocking poses, no finish, 15 fps, preview size")
    ap.add_argument("--vertical", action="store_true", help="1080x1920 recomposed")
    ap.add_argument("--scene")
    ap.add_argument("--start", type=float)
    ap.add_argument("--end", type=float)
    ap.add_argument("--fps", type=int)
    ap.add_argument("--frame", type=float, help="one full-finish still at this time (style frame)")
    ap.add_argument("--sheet", action="store_true", help="contact sheet of 12 frames")
    ap.add_argument("--jobs", type=int)
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    folder = Path(a.film).resolve()
    film = Film(folder)
    build = folder / "build"
    build.mkdir(exist_ok=True)
    # a film made natively vertical (timeline "format": {"frame": [1080, 1920]}) renders 9:16 everywhere, and its
    # 9:16 file is the master (its own name and frame log, so qa reads it like any final)
    native = (film.tl.get("format") or {}).get("frame") == list(C.VERTICAL)
    a.vertical = a.vertical or native
    start, end = a.start or 0.0, a.end
    if a.scene:
        sc = next(s for s in film.tl["scenes"] if s["id"] == a.scene)
        start, end = sc["start"], sc["end"]
    end = film.total if end is None else end
    if a.frame is not None:
        out = a.out or build / f"frame_{a.frame:06.2f}.png"
        render_still(folder, a.frame, out, vertical=a.vertical)
        print(f"saved {out}")
        return
    if a.sheet:
        out = a.out or build / f"sheet_{start:05.1f}-{end:05.1f}.png"
        contact_sheet(folder, start, end, out, animatic=a.animatic, vertical=a.vertical)
        print(f"saved {out}")
        return
    audio = folder / "build" / "audio.wav"
    tag = a.scene or (f"{start:.1f}-{end:.1f}" if (a.start or a.end) else "film")
    if a.animatic:
        out = a.out or build / "animatic.mp4"
        audio_a = folder / "build" / "scratch.wav"
        render_video(folder, out, start, end, fps=a.fps or 15, scale=C.PREVIEW_SCALE, animatic=True,
                     vertical=a.vertical, jobs=a.jobs, audio=audio_a, crf=26, label="animatic")
    elif a.full:
        # a vertical render never overwrites the master or its frame log (qa reads that log), unless the film is
        # natively vertical: then the 9:16 file is the master
        cut = a.vertical and not native
        out = a.out or build / (f"{film.id}_vertical_{tag}.mp4" if cut else f"{film.id}.mp4")
        render_video(folder, out, start, end, fps=a.fps, scale=1.0, vertical=a.vertical, jobs=a.jobs,
                     audio=audio, crf=18, label=f"full_vertical_{tag}" if cut else "full")
        phone = out.with_name(out.stem + "_phone.mp4")
        subprocess.run([ffmpeg_bin(), "-y", "-loglevel", "error", "-i", str(out),
                        "-vf", "scale=720:-2" if a.vertical else "scale=-2:720",            # 720p either way up
                        "-c:v", "libx264", "-crf", "26", "-preset", "medium", "-c:a", "aac", "-b:a", "128k",
                        str(phone)], check=True)
        print(f"saved {phone}")
    else:
        scale = C.PREVIEW_SCALE
        out = a.out or build / f"preview_{'vertical_' if a.vertical else ''}{tag}.mp4"
        render_video(folder, out, start, end, fps=a.fps, scale=scale, vertical=a.vertical, jobs=a.jobs,
                     audio=audio, crf=23, label=f"preview_{tag}")


if __name__ == "__main__":
    mp.freeze_support()
    main()
