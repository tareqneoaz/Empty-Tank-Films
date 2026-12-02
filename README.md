# filmkit: the film engine

Python + skia-python engine for 2D animated short films directed through Claude Code.
Built to the course's toolkit spec and your style bible. Everything is code: picture, music, sound, checks.

## One-time setup on Windows (Claude Code can do all of this; paste the prompt below)
> Set up the toolkit in this folder. I'm on Windows. Install Python 3.11+ and ffmpeg if missing (winget is fine),
> create a virtual environment in toolkit\.venv, install toolkit\requirements.txt, then run `python tools\proofs.py`
> from the toolkit folder and show me every image in toolkit\proofs plus proofs.md. Then render the demo:
> `python -m filmkit.render ..\the-envelope --preview` and run `python -m filmkit.qa ..\the-envelope`. Never say done without proof.

By hand, if you prefer:
```
winget install Python.Python.3.12
winget install Gyan.FFmpeg
cd films\toolkit
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python tools\proofs.py
python -m filmkit.audio.mix ..\the-envelope
python -m filmkit.render ..\the-envelope --preview
python -m filmkit.qa ..\the-envelope
```
The villain's whisper uses Windows' built-in voice (System.Speech); nothing extra to install.

## What's inside
| Module | What it does |
|---|---|
| `config.py` | Every number from the style bible: colours, sizes, finish, text, sound targets, the theme |
| `draw.py` | The Pen: every outline boils (redrawn every 3 frames), light glows and lamp cones |
| `character.py` | The hero: two-bone IK on all limbs, contact logging, 8 expressions, blinks, curl + sweater secondary motion, no-slide walk cycle, silhouette mode |
| `props.py` | Room slice, desk, chair, lamp, window (night/first light), phone, envelope (grows/opens), book, bed; grip points |
| `villain.py` | Violet cloud born from an on-screen object, breathing, with dot eyes |
| `camera.py` | Push/pull/pan/shake, shot framings, parallax depth layers |
| `text.py` | Captions, villain whispers (drift + tremble), thesis glow, overlap tests |
| `finish.py` | Grain, vignette, letterbox, 3-frame fade-up after cuts |
| `film.py` | Loads a film folder, renders any frame alone (deterministic), logs QA data per frame |
| `render.py` | Parallel render to mp4, previews, animatic, vertical Shorts, stills, contact sheets |
| `audio/` | Instruments from maths, 29-sound kit with phone-safe mid layers, whisper voice, one-theme score, mixer with ducking, leveller, limiter |
| `qa.py` | 22 checks: contact, caption safety, colour rule, loudness, sync, silence, hook, novelty, reading speed, emotion curve, loops, shots, story chain, colour script, more |
| `tools/proofs.py` | Foundation proofs: expressions, silhouettes, walk + foot plot, grip test, determinism, finish, sound kit |

## Honest limits
- Retention numbers in qa.py are heuristics from the plan and the pixels, not audience data. Your ledger is the judge.
- New props, sets and characters are new code: Claude Code writes them per film using the same Pen and grips.
- Vertical Shorts recompose by extending the frame up and down; very wide staging may still need a custom VFOCUS.
