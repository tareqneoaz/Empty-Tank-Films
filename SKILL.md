---
name: make-film
description: Make a new animated short film with the filmkit engine, from my rough seed idea to a QA-clean mp4. Use when I say "new film", "make a film", or paste a SEED.
---

# Make a film (filmkit)

Read CLAUDE.md and docs/ first (director-rules.md FIRST, then style bible, method, audience, film list, ledger).
Apply director-rules.md from the plan on: a caption for every action, three visible attempts, closer cameras,
gamma 0.58, idle motion everywhere, the CTA end card, the channel thumbnail look. Then:

1. **Folder.** Copy `_template/` to `<short-slug>/`. Save my seed as seed.md. Set film_id in timeline.json. Commit.
2. **STOP A: directions.** Three readings of my seed (faithful / sharper / bold). Each: logline, pain, want/need/lie,
   villain line (lower-case, under 6 words, close to my words), device with 5 scores (understood in 2 s; wrong most of the
   film; changes meaning at the turn; he can touch it; simple to draw; reject any score under 4). Say what you changed and why.
   Never invent audience numbers. Wait for my pick.
3. **Concept Pack, no stops inside:** packaging (10 title+thumbnail pairs → 3 most different), hook lab (5 openings → 1),
   turn lab (3 turns scored → 1), beat sheet with therefore/but links, 3 escalating attempts, 6-frame test, captions
   (≤10, never naming the emotion), shot plan, colour script. Write timeline.json (all fields; see _template),
   run `python -m filmkit.qa ../<slug> --animatic`, fix every FAIL in the plan.
   Pre-mortem by a fresh subagent given only timeline.json and the packaging.
   **STOP B:** show logline, packaging, hook, turn, scene table, emotion curve + colour script (qa/emotion_curve.png),
   pre-mortem, my 3 weakest moments.
4. **Style frames + animatic.** Write scenes.py at blocking level. `--frame` stills at hook, turn and payoff (full finish),
   `audio.mix --scratch`, `render --animatic`, `qa --animatic` clean. Show the director the smooth 30 fps preview cut (not only the held animatic). Fresh subagent panel (scroller, target viewer,
   veteran director) from contact sheets + captions only. **STOP C.** Apply approved fixes, tag `animatic-locked`.
5. **Build in 3 batches** (first 30 s / to the turn / to the end). Per scene: props with grips, acting plan, animate, every
   touch through `f.character(..., touch=...)`, preview render, contact sheet, rubric (all 4+), `qa --scenes`.
   **STOP** after each batch with one contact sheet + crops of the 3 weakest moments.
6. **Sound:** set CHORDS/MOTIF/HOME in the film's `sound.py` (it scores scenes by music_role, never by id), `audio.mix`, `qa --audio` clean.
7. **Final:** `render --full`, `qa` on the mp4 (all checks), fresh subagent review against the style frames.
   Update docs/method.md "Mistakes that cost time" and docs/film-list.md. Tag v1.0. **STOP:** I watch on my phone.
8. **Publish pack:** edit CONCEPTS in `thumbnails.py` and run it (angry face + one story element + 1-2 words; board
   shows 5 cm; set TITLE: the title and the main thumbnail must say the exact same words). Fill `publish/text.md` (titles, description, tags from keyword research, pinned comment, bridge).
   No Shorts unless I ask (director-rules.md).

Never say done without the QA table and frames from the final file.
