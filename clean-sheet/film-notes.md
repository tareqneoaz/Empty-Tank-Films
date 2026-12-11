# CLEAN SHEET: film notes

Folder made 2026-12-11 from the director's seed (seed.md, verbatim: a timed 190 s storyboard). No _template/ in the
repo: built like useful/. Working title CLEAN SHEET (the thing Tomorrow-Me keeps offering him); the director names it.
Status: STOP C answered 2026-12-11: all five panel fixes applied, animatic-locked. Next: step 5, batch 1 (0-30 s).

## STOP A: three directions (2026-12-11)
Seed vs channel rules (need a decision):
1. The seed's hero has "a single curl"; the LINE hero has none (every LINE film, docs/characters/). Rec: no curl.
2. Channel kit: day counter top-left, day label bottom-right, stat card, HUD. USEFUL dropped all four. The seed
   has days (Day 4). Rec: counter + day label only (the deadline is the clock), no HUD, no stat card.
3. CTA end card (director rule) after 3:10: +6 s = 196 s. Rec: yes, as in USEFUL.
4. Captions: the seed says "do not compensate with text"; the channel uses <=10 captions that never name the
   emotion. Rec: ~8, time and place only (e.g. "Deadline: Friday."), the film still reads muted.
5. "Tomorrow-Me's expression weakens" (6.7): his face is fixed by design. Rec: his glow dims and the smirk
   flattens: one new face state, added to the reference sheet.
6. He needs a line (lower-case, under 6 words). The seed has none.

Weak spots in the seed: (a) 0:00-0:06 a still close-up of paper: no conflict in the first 3 s. (b) 0:30-1:33:
63 s of preparing in three places; the reference nook is where a viewer leaves. (c) The whole deadline rides on a
4 s calendar insert (5.1); miss it and Day 4 does not land. (d) Biggest build yet: ~37 shots, 5 places,
2 new characters, reflections in three kinds of glass.

A FAITHFUL: the storyboard as written. Device: the scrap sketch (4/5/5/5/5). Line: "start fresh tomorrow."
B SHARPER (recommended): same scenes, order and ending. Device: the eraser, worn down by every line he takes back
(5/4/5/5/5). Hook at 0:00, three visible attempts, preparation trimmed 63 -> ~48 s, the deadline on screen
all film. Line: "one more reference first."
C BOLD: the reference cards wall him in; Tomorrow-Me looks back from every glossy card; at the turn he draws on
the back of one. Device: a reference card (4/5/5/5/4). Changes the decisive image. Line: "find a better one."

## STOP A answer: A (faithful), 2026-12-11
The six questions went unanswered, so the recommendations stand until STOP B:
no curl; counter LINES KEPT top-left + day bottom-right (no stat card: gate line "stat" waived in timeline.json);
CTA end card (196 s); 9 captions, time and place only; Tomorrow-Me's glow dims and the smirk flattens (s16);
his line "start fresh tomorrow." (s2, s9), cut to "start fresh." at the turn (s14).

## Concept pack (step 3)
- Logline: an illustrator with one empty square to fill in a community zine prepares instead of drawing, until
  edition #1 is printed without him; with his buried first sketch in front of him, he must choose between a fresh
  clean sheet and the flawed line he already made.
- Want: a perfect page in the zine. Need: an imperfect page that exists. Lie: ready enough = the line comes out right.
- Structure: the seed's 8 scenes split at its own shot boundaries into 20 (line gate: 18+). Shot times unchanged.
  Act I s1-s3 bedroom (trap); Act II s4-s13 studio Day 2 to Day 4 (relapse s12, rock bottom s13);
  Act III s14-s18 (turn, eraser down, #2 folder); Act IV s19-s20 sunrise + end card.
- Places (6): bedroom, studio entrance, reference nook, worktable, display, end card. Explained by caption or action.
- Hook lab: H1 flyer slides in beside the sketch + caption "One empty square. Due Day 3." PICKED (goal in 1 s).
  H2 pencil hover alone (goal unknown); H3 villain first (no want yet); H4 flash-forward to the printed edition
  (spoils, breaks chronology); H5 eraser first (spends the climax prop).
- Turn lab (clear / surprising / earned): T1 he puts the eraser down and draws past the flawed line 5/5/5 PICKED;
  T2 he submits the old scrap sketch 4/3/5; T3 he snaps the eraser 4/2/4 (a gesture, not a choice).
- Attempts: (1) 24 s pencil up at home, never touches paper, opens the notebook; (2) 75.6 s one line, erased at
  once, rearranges cards; (3) 106 s arrives Day 4 with a bag of preparation: the square is closed.
- 6-frame test: flyer square beside the sketch / Tomorrow-Me in the window pointing at the notebook / cards in rows,
  sheet blank / edition #1 bound / the sketch at the bottom of the bag / eraser put down beside a flawed line.
- Counter LINES KEPT: 0 all film; 1 then 0 at s8 (drawn, erased); 1, 2 at the fight; 14, 37 as he finishes;
  back to 0 on Day 5, then 1 at the first mark (the mirror).
- Captions (9): One empty square. Due Day 3. / Day 2. The shared studio. / Day 3. The deadline. / Day 4. Edition #1
  is out. / Three hours later. / Edition #2. Open. / Day 5. 6:12 a.m. / end card x2. Thesis 184 s: "Getting ready
  felt safer than starting badly."
- Colour script: cool lamp-at-night s1-s3 (4); grey daylight studio 5 -> nook 3 -> worktable 4 -> Day 4 3 ->
  bag 2 (darkest = lowest); neutral lamp 4-6 after the turn; gold sunrise only s19-s20 (Act IV).
- Packaging: publish/packaging.md (trio E1r / A2 / D2; thumbnails F1 START FRESH main, F2 0 DRAWN, F4 ERASE IT?).
- qa --animatic (plan checks): 0 FAIL. Emotion curve: qa/emotion_curve.png.
- New foley for step 4: eraser, eraser_slide, sharpener, page_turn, card_slide, zipper, binding_press, book_close,
  notebook_tap, pencil_down, hum, slipper (check which exist; make the rest with tools/make_foley.py).

## My 3 weakest moments (before the pre-mortem)
1. 48-93 s: 45 s at intensity 3 in two studio places, preparing. The flattest stretch; a phone viewer leaves here.
2. 93-97 s: the whole deadline rides on a 4 s calendar insert + one caption. Miss it and Day 4 does not land.
3. 151-175 s: three payoff scenes in a row after the peak (finish, folder, cabinet) at 5-6; the ending is long.

## Pre-mortem (fresh subagent, timeline.json + packaging.md only), 2026-12-11
1. Packaging speaks only to artists; D2 promises an explainer the film is not; A2 (54) truncates on phones.
   Fix: swap D2 for a universal "getting ready instead of starting" title, 50 or fewer characters; E1r leads.
2. 30-39 s: s4 re-shows the flyer and the square from 1.6 s, right after the title. Fix: open on the other names
   pencilled into the other squares.
3. 48-93 s: the same beat five times; the villain line at 86.6 repeats 12.8 word for word. Fix: merge s6+s7
   (~10 s); give s9 a new, worse line.
4. 113-159 s: no goal on screen after the square closes; "Edition #2. Open." comes only after the climax.
   Fix: the Assembler's blank sheet at 121.6 s carries a visible "#2".
5. 159-175 s: 16 s of walking and filing after the peak; viewers leave before the comment question.
   Fix: merge s17+s18 into about 6 s.
- First phone boredom: about 19 s (the second of three slow tidy inserts). Muted risks: the sketch is never seen
  going into the bag (57 s); a crossed-off DAY 3 reads "done" (94 s); CLOSED must be a readable word (108.6 s);
  "pushes it closer" at 147.4 s could read as the sheet.
- Packaging: F1 used the wrong words (fixed to START FRESH); F2's pile promises cards not seen until 58 s and
  brushes the bag reveal; F4 is the climax image. No twist leak.
- Must not cut: the eraser hold in s15 (141.6-146 s).

## STOP B answer (2026-12-11): apply pre-mortem fixes 2, 4, 5; keep the six defaults
- Fix 2: s4 (34-39 s) shows the rivals (names in the other squares, one already drawn), not the empty square again.
- Fix 4: the Assembler's blank sheet at 121.6 s is marked "#2" (readable in close-up): the climax has a target.
- Fix 5: s17+s18 merged into s17 (159-165 s). Act IV moves 10 s earlier: sunrise s18 165-180, end card s19
  180-186; thesis at 174 s. Film 186 s, 19 scenes. qa --animatic: 0 FAIL; peak at 75-81 %.
- Not applied (director's call): fix 1 (titles), fix 3 (merge s6+s7, new s9 line).

## Step 4: blocking + animatic (2026-12-11)
- scenes.py (19 scenes, blocking), sound.py (D-minor music box; motif A-G-F-E, home on F# in Act IV), 12 new foley.
- qa --animatic 0 FAIL; qa --scenes s1-s19 0 FAIL (after fixing reflection feet, two reaches, arms across faces,
  and "start fresh." over white paper). Style frames: qa/animatic/frame_002, 144, 176.5. Preview: build/preview_film.mp4.

## Panel (fresh subagent: 4 contact sheets + the words only)
- Scroller leaves at 0:22: the 0:17 / 0:21 inserts don't read; 0:25-0:29 repeats the 0:12 desk shot.
- Target viewer: "that's me" at 0:55-1:03 (the bird cards), 1:16-1:20 (one line, erased), 2:20-2:28. Lost at
  1:33-1:50: can't tell he missed the deadline. Would comment ("40 practice sketches of one bird...").
- Director's top 5: (1) 1:33-1:50 missed deadline doesn't read (calendar prop shows DAY 2 under the DAY 3 label:
  confirmed bug; edition #1's bird muddies whose square shipped); (2) who is who: the Starter and Assembler share
  the hero's build, the Assembler fills his framing at 1:37-1:45; (3) inserts unreadable at 0:17, 0:21, 1:54, 2:20
  (the red arm reads as a laser); (4) LINES KEPT not taught until 1:16, and 0:47-1:03 stalls; (5) Tomorrow-Me doesn't
  visibly lose; the 37 -> 0 reset on Day 5 reads as a relapse.
- Muted retelling: "...the first edition goes out (without him?), and for the second he finally keeps his bad lines
  and finishes." The "(without him?)" is the hole.

## STOP C answer (2026-12-11): apply all five panel fixes
- (1) Missed deadline: calendar now shows DAY 3 then DAY 4 (bug fixed); s11 is a top-down insert of the printed
  page with a gap where his square was; s12 adds a close on his face with the CLOSED square behind him.
- (2) Who is who: the Starter has a bun; the Assembler is seen only as apron hands at the press (s11).
- (3) Inserts: the 0:17 notebook squared to the desk edge, the 0:21 paper squared, the bag drawn from above with
  zip and handles; the ghost's arm ends in a real hand (palm + fingers, black sleeve).
- (4) The Day 5 reset: the counter no longer drops 37 -> 0; it carries on 37 -> 38 at 173 s.
- (5) Tomorrow-Me visibly loses: in s16 his chair slides back 160 px and he fades to half strength.
- Not changed: the 0:47-1:03 stall and teaching LINES KEPT earlier (panel note 4) stay as weak spots for batch 2.
- qa --animatic 0 FAIL; qa --scenes s1-s19 0 FAIL; preview re-rendered; sheets in qa/animatic/.
