# THE SILENCE AFTER SEEN: film notes

Folder made 2026-12-04. No _template/ or docs/ in the repo, so the plan follows CLAUDE.md, the make-film skill,
and what five-more-minutes and one-more established (LINE look, TeeHero + Double).
Status: **approved 2026-12-05** (v3, build/seen.mp4, seen_phone.mp4), qa on the mp4 0 FAIL; publish pack in publish/. Direction A, "one day, five places", picked at STOP A.

## Concept Pack (2026-12-04)
- **Logline:** he texts Sam at 8:01, it is Seen at 8:02, and all day he reads Sam's silence as a verdict, while he
  leaves his own sister on Seen, until his own excuse to her shows him the double standard and he walks to Sam's cafe.
- **Lie / need:** their silence is about me, mine is just a busy day / say it out loud, face to face.
- **Hook lab (5 → 1):** send → Seen in 1.2 s on an insert (chosen) | the 54 counter cold open | the cafe door hand |
  the split screen as a flash-forward (gives the turn away) | the black screen with the double (no device yet).
- **Turn lab (3 scored, surprise/inevitable/visual/seed-true):** T1 split-screen mirror 5/5/5/4; T2 Maya's "no worries"
  4/4/4/3; T3 typing his own "got busy" 5/5/4/5. **Chosen: T3 leading into T1** (his own words, then the picture).
- **Attempts:** hand toward the cafe door (stops) → honest draft (deleted, sends casual) → phone face down (2 s).
- **6-frame test:** Seen 8:02 insert / hand stopped at the door / phone in the drawer / draft four / the split / two cups.
- **Colour script:** cool morning grey → neutral office → cooler, darker bus and kitchen (2, then 1 in the silence) →
  the cyan divider at the turn → gold cafe window from s16, gold only in Act IV.
- **Silent film:** `"silent_film": true`; the double's lines are red text only (mix.py skips the voice).
- **Seed changes:** none to the core. Added: the double as a reflection (channel rule), the drawer (relapse beat),
  the stat card. Sam's motive stays unknown: the film never says why Sam didn't reply.

## Pre-mortem fixes applied
- Sam's thread reads Seen 10:32 at the turn (his last message), not 8:02.
- No second cup slid across at the end (they already sit with two cups).
- Maya's "?" banner on the bus home (108.8) so she is fresh at the turn; Maya's phone at the split is in her hand
  with his name in the header, both stamps land on the same frame.

## STOP B decisions (director 2026-12-05: "Proceed with your recommendations")
- Bus home cut 7 → 3.5 s (Maya's "?" banner kept); the split held 6.4 s with both Seen stamps on one frame.
- Ending: at the counter, his pocket glows, his hands stay flat, Sam's face unreadable, cut to black; thesis on black.
- Caption "He'll answer her later." cut (9 captions). Packaging B. Runtime 176.5 s.
- Blocking changes of mine: Sam wipes the counter at closing (not stacking chairs); Maya's reply is text
  ("yay. see u x"), not a thumbs-up emoji (the font has no emoji); Maya's phone header reads "little bro".

## Step 4 (2026-12-05)
- scenes.py at blocking level: 7 sets (bedroom, bus, cafe front, office, kitchen, night street, cafe inside), phone
  inserts face on (no thumb: a drawn thumb would be a faked touch), the split, reflections in black glass.
- Sam = the stick build in LINE_COAT (muted rose-brown). sound.py is a placeholder score (step 6 sets it).
- qa --animatic clean; frame checks clean on the 30 fps preview; exposure: film 0.175, no shot under 0.10.

## Open at STOP B (resolved above)
- The 86-121 s sag; the thesis over the last shot vs on black; caption 99.4 "He'll answer her later." (explains the clue).
- Sam needs a design (not cyan, crimson or gold). Director rule "caption for every action" vs silent + ≤10 captions.

## STOP C (director 2026-12-05: "Fix all")
Panel (scroller, target viewer, veteran director) on contact sheets + words only. Applied:
- The split is human: him (left) and Maya (right, light blue-grey tee, her own kitchen) facing each other across
  the cyan line, each checking a phone; then a push-in until "Seen 10:32 | Seen 15:10" fill the frame together.
- Tighter: morning bus 12 -> 9 s, drawer 10 -> 7 s (his head in frame), relapse 8 -> 6 s (two shots), walk 8 -> 5 s.
  Runtime 165.5 s. The turn still peaks in the window (66-76%).
- Stat card: "54 CHECKS / 0 WORDS OUT LOUD". Sam's photo labelled "posted 9:58". His group-chat reply reads
  "in. see you fri" and lands at once. The double's first line: "busy? sure."
- Not applied: the panel asked to show why Sam was silent. The seed keeps Sam's motives ambiguous; Sam stays unreadable.
- qa --animatic clean; frame checks clean on the preview; exposure film 0.174, darkest shot 0.101.

## Batch 1 notes (director 2026-12-05: "Fix all three" + handwritten captions)
- Jacket: he swings it off the hook and shrugs into it before check two (s2); worn on the bus, past the cafe, and
  later out of the house (s11, s16-s18; JACKET map in scenes.py). In the office it hangs on the chair; none at home.
- Bus: three real passengers (window, dozing, standing at the pole with a real grip), solid but darkened; none on a phone.
- Thumb: the real rig at scale 10.5, head and body off the right edge, forearm and hand press the glass (qa CONTACT).
  s1 presses send; s2/s3 rest on the glass. Batch 2/3 inserts (s7, s8 typing, s11, s15) get it when built.
- Captions: Caveat Bold (OFL, toolkit/assets/fonts) at 88 px via C.CAPTION_FONT, captions only. Engine: new
  C.CAPTION_FONT and C.LINE_VOICE_SIZE (the line look tied the voices' size to captions; the double stays Plex 60).
- Sam overlap (director: "Fix the Sam overlap"): the cafe door now stands LEFT of the window (as inside, s17); he
  reaches it before he is near Sam, who works at the far end, back turned; he walks on slowly after. qa s4 clean.

## Batch 2 (s5-s14), director 2026-12-05: "Fix the Sam overlap and proceed to batch 2"
- Thumbs in every insert (real rig, scale 11.5, the shoulder rides with the hand's height): double tap and zoom on
  Sam's photo; drafts typed key by key, held delete, the press on send; tap the banner, 'y', stop; swipe Maya's '?'
  away; tap her row, type the excuse. A plain keyboard shows while he types. The thumb reaches the right half only.
- The excuse is typed at 16 cps so 'sorry!! saw it, got busy' stands whole for 0.9 s before the cut (at 10 cps it
  finished on the cut frame and never read). Long drafts shrink to fit the input box.
- Acting: s5 pull, drop (the phone lit), push shut, sit back; s6 drumming, glances, the hand drifts, stalls, goes,
  the phone slides out, the other hand knocks the drawer shut; s9 leans back, hand behind his head, the screen dims,
  snaps forward; s10 swivels his chair to the window, his back to her message; s14 freezes, eases back; looks up.
- qa --scenes s5-s14 clean; batch exposure 0.183, darkest shot 0.102.
- Weak three fixed (director: "Fix all three"): the banner tap comes late (the message reads 1.2 s clear) with the
  arm straight and level off the words; the same level arm swipes Maya's '?' on the bus; the photo zoom is 1.22x
  and slides the three cups to the middle so all three hands stay whole. qa s5-s14 clean.

## Batch 3 (s15-s18), director 2026-12-05: "Fix all three and proceed to batch 3"
- s15: the thumb holds delete ('got busy' goes), types '1pm. see you sunday' at 20 cps, presses send; Jo's reply sent
  the same way. s16: the phone goes into the jacket pocket, its light fades through the cloth; the street, the gold window.
- s17: the same handle close as s4, at night; the hand rises with a small tremble, grips, pushes; he follows the door in.
  The wave and Sam's slow wave back in the wide.
- s18: the over-the-shoulder close (him dimmed), Sam blinks; the pocket buzzes twice per 2.4 s (glow + slit); one finger
  twitches at the glow and settles flat; he breathes in (lean, not a rise). Cut to the thesis.
- qa --scenes s1-s18 clean (contact 5,621 frames); film exposure 0.179, darkest shot 0.102 (s12).
- Weak three fixed (director: "Fix all three and proceed to sound"): the s15 cut to him moves 132.5 -> 134.4 (the lock
  and its click 134.9 -> 135.3) so the caption plays over Sam's thread, his thumb rising toward the box and stopping;
  the wave is a raised hand out in front (Sam answers the same way), and he steps in clear of the door; the phone's
  top shows lit in his pocket, screened light, shaking on the buzz.

## Sound (step 6)
- The motif A-G-F ("seen") changes by act: hangs (I), cut short (II), goes down to D when he answers people (III),
  lands on F# over D major (IV). The drafting scene gets a kick and an off-beat hat.
- The pocket notification is the day's phone_buzz (155.5, again 157.9), the glow pulses on its three pulses.
- The end: the music stops on his breath, the room tone stops at the cut to black (engine: no ambience under a black
  card), one low D bell under the thesis.
- Phone clicks/ticks in the first minute raised to 0.95 so they read over the beds. qa --audio clean: -15.0 LUFS,
  -1.6 dBTP, scenes within 0.4 dB, sync 0 ms. WARN: 15/22 early changes jump 3 dB (the rest are 40 ms clicks).

## Final render (step 7)
- First render failed 5 checks on the file, fixed at the cause: s12 the stat card hid the planned glow (now it reads
  2.4 s and the room comes back); s15 1.4 s of nothing between send and reply (her typing dots; the thumb goes on to
  Jo; the thread scrolls, so her reply, hidden behind the input bar since batch 3, now shows); the thesis card is a
  planned still; the mirror tick back with the pocket buzz; the s15 insert says what it does (push-in 4%).
- Second render: qa all checks 0 FAIL (qa/final_qa.txt), one WARN (15/22 early sound changes jump 3 dB).
- v2 (director: "Fix the Maya look, padlock pocket and cropped heads"): Maya has a dark bob and an olive top (she read
  as him in a paler shirt); the pocket phone stands upright, lit (it read as a padlock); the 2:37 counter insert frames
  from under the chins (y 548). qa on the mp4 0 FAIL, same one WARN. Before/after: qa/batch3/director_fixes.png.

## Sound pass (director: "sounds are not matching with actions")
- Cause: the cues were planned at the animatic and never re-timed to the animation (qa 7 SYNC only checks that a cue
  plays at its timeline time, not that it lands on the action). Many actions had no sound; some sounds were metaphors
  (pencil for typing, paper tearing for a delete, a tick for a door bell).
- Now foley.py writes every cue: taps and keys from the render's real touch-downs (frame log), drumming likewise,
  footsteps on the walk cycle's foot plants (k*pi/6), the rest from events + the offsets scenes.py animates with.
  New kit sounds (toolkit/tools/make_foley.py): screen/key taps, desk keys, finger taps, drawer, door latch/creak/bell,
  cloth, chair creak, phone slide. s3 and s7 checks got a visible refresh dip (nods) so their clicks have an action.
- Mix: foley lifted, the score at 0.6; every foley sound measured over score+ambience at its peak: +5 to +24 dB
  (phone keys +6.7 median; held-backspace repeats softer by design). 269 cues.
- After a picture change: render, then python foley.py, then audio.mix (the taps follow the new frame log).
- Checked on the final file's frame log: 112 thumb touch-downs, 108 sounded within 1 frame. The 4 silent ones are rests
  (thumb held 0.77 s+); the one press with no touch-down is s15's held backspace (thumb already down at the cut).
  qa on the mp4: 0 FAIL, 1 WARN (18: 11/20 changes jump 3 dB). v3 sent to the director.

## Publish pack (2026-12-05, after the director approved v3)
- Titles by the 12-point matrix (docs/packaging.md): winner "Online All Day but Never Answers One Simple Text"
  (12/12); top 5 and the title trio in publish/text.md.
- Thumbnails: 3 A/B/C packages, approved: A DON'T SEND (freeze-frame), B 14 HOURS (scale), C 10 METRES AWAY
  (cutaway), drawn with the film's characters in thumbnails.py; check_package 0 FAIL. The old SEEN./ONLINE./BUSY?
  set is retired (it repeated the title). Headline font: re-run on Windows (here a stand-in).
- The method is now the channel's: docs/packaging.md, CLAUDE.md, make-film step 8.
