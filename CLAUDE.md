# Films: how we work here

Animated short films drawn in Python (skia-python) with the `filmkit` engine in `toolkit/`.
I am the director: I write the story, decide, and check. You are the animator: you write scene
code, render, look at the result, and fix it. I never need to read code.

## Session start (read these yourself, never ask me to paste them)
- docs/director-rules.md (my standing notes: they override the rest), docs/style-bible.md, docs/method.md,
  docs/film-list.md, docs/performance-ledger.md, docs/audience.md, docs/packaging.md (titles + thumbnails, approved method)
- Inside a film folder: seed.md, film-notes.md, timeline.json

## Channel (one line each)
- English, horizontal 16:9 films + vertical Shorts cut from them. Production machine: Windows.
- Feeling we own: recognition, the uncomfortable "that's me" smile. Mood: dry, intimate, knowing.
- Angle: everyday self-sabotage in small moments.
- Look: LINE (default since 2026-11-13; filmkit/line/). Near-black world, rooms as thin grey line art, one warm light per scene,
  one place per day, counter top-left, day label bottom-right, a stat card; 5+ environments per film (each one explained).
  Crimson #FF1A1A = the habit. Cyan #00F0FF = the system. Gold #FFB800 = sunrise, Act IV only. NOIR films keep their look.
- Hero: the modern stick man (shaded cream head, bold small face, one cream line for body and limbs). Villain: TOMORROW-ME,
  the same stick man in crimson lines and slippers, relaxed and smug; out of the room he texts as the contact ME (style bible).
- Story: 4 acts, chronological: the trap / the false Day 1 and the Day 4 relapse / the system / the sunrise.
- Font: IBM Plex Mono SemiBold. Biometric HUD top-left. Older films keep the night-slate look.

## Core rules
1. Plan first. Wait for me only at the STOPS a prompt names; between stops, keep working.
2. Never say "done" without proof: frames, contact sheets, numbers. Check the final FILE, not the code.
3. timeline.json is the single source of truth for time. Picture and sound both read it. No hard-coded times in scenes.py.
4. Fix causes, never hide them. When qa.py fails, fix the reason, re-run, show the clean table.
5. Commit at every milestone. Run qa.py before every final render.
6. When I give a note, change only what I named.
7. Be honest. If something is weak, say so first. "Where would a viewer get bored?" beats "is it good?".
8. Iterate at preview size. Full 1080p only for style frames and the final render.
9. Fresh-eyes reviews use a subagent that gets only the files named, never your reasoning.
10. Stay true to the film's seed. If you change its core image, feeling or situation, say what and why.
11. Keep docs under one page each. Only add lessons true for every film.

## Engine commands (run inside toolkit/, venv active)
| What | Command |
|---|---|
| Validate + all checks | `python -m filmkit.qa ../<film>` |
| Animatic (blocking, 15 fps) + its checks | `python -m filmkit.audio.mix ../<film> --scratch` then `python -m filmkit.render ../<film> --animatic` then `python -m filmkit.qa ../<film> --animatic` |
| One scene, preview | `python -m filmkit.render ../<film> --scene s3` then `python -m filmkit.qa ../<film> --scenes s3-s3` |
| Contact sheet (12 frames) | `python -m filmkit.render ../<film> --sheet --start 10 --end 16` |
| Style frame / still | `python -m filmkit.render ../<film> --frame 24.5` |
| Sound | `python -m filmkit.audio.mix ../<film>` then `python -m filmkit.qa ../<film> --audio` |
| Final film + phone copy | `python -m filmkit.render ../<film> --full` then `python -m filmkit.qa ../<film>` |
| Vertical Short | `python -m filmkit.render ../<film> --vertical --start 0 --end 20` |
| Foundation proofs | `python tools/proofs.py` |
| Thumbnails A/B/C + their checks (in the film folder) | `python thumbnails.py` (method: docs/packaging.md) |
| Keyframe audit (before any full render) | line: `--frame` stills into `../debug_frames/`; noir: `python tools/noir_keyframes.py` |

## How scene code is written
- A new film starts as a copy of `_template/`. scenes.py has one function per scene id: `def s1(f): ...`.
- Use `f.time()` (held in 0.5 s steps in animatic mode), `f.cam = Cam(...)`, `with f.layer(depth):` for parallax.
- Every hand that touches something goes through `f.character(hero, pose, touch={"hand_far": prop.grip("edge")})`.
  That logs the real gap; qa CONTACT fails anything over 2 px. Never fake a touch by drawing a hand on top.
- Colours only from `filmkit.config`. Never hex codes in scenes.py.
- Captions, villain lines and the thesis live in timeline.json; the engine draws them.

## Rules the checks enforce (details: docs/method.md)
- Story S1-S8, visual V1-V6 and retention R1-R10 are in docs/method.md. qa.py checks 0-25 enforce them
  (23 text contrast, 24 hands clipping through props, 25 exposure; 7 also checks the villain voice fits its text).
- Register solid props with `f.solid(name, box)` (desks, tables, phones lying down) so qa 24 can check hands.

## Notes from me
Format: "At [time], [what], [wrong how]." Fix only that. Show full-size crops at three moments in the shot, re-run qa.py for that scene.

## When a chat gets slow
Save progress to film-notes.md and commit. In the new chat: read the film's seed.md, film-notes.md and timeline.json, sum up where we are in 5 lines, continue.
