# FIVE MORE MINUTES: film notes

Folder made 2026-11-23 from _template/. Git is not on PATH on this machine, so nothing is committed yet. The toolkit
venv points at another PC's Python; run tools with the system Python 3.14 and
`$env:PYTHONPATH = (Resolve-Path .venv\Lib\site-packages).Path` from toolkit/.

**Direction: A, one morning** (director, 2026-11-23). STOP A options B (nine mornings) and C (the bib) were set aside.

## VILLAIN (director's notes, 2026-11-23: "something similar to the reference, not a direct copy"; "appears only when
required and vanishes after influencing him, like a ghost")
Tomorrow-Me in his snooze form, our own design after the reference's feel:
- **Body:** a solid near-black filled silhouette (not the hero's single cream line), on our rig's proportions; limbs
  a little thicker and softer, like the blanket's shadow standing up. Crimson slippers kept (channel mark).
- **Edge:** a soft crimson aura (#FF1A1A falling off over ~10 px) round the whole silhouette: it reads on the dark room.
- **Face:** heavy-lidded crimson eyes as drooping half-moons (sleepy, never fully open), one crimson brow cocked over
  the left eye, a small curled crimson half-smile. Not the reference's look: ours are sleep-lidded, with a brow and
  a lop-sided smile.
- **Ghost logic (his own):** he only exists while the alarm or a doubt calls him. He puffs out of the clock bells
  as the seed's cloud of soft circles (each circle with two tiny sleepy eye-slits), the circles gather into his
  shape, he leans to the hero's ear, says one line, and then thins back into circles that drift into the bells (or
  into the grey pool, in s14). He is never on screen without a line or a push. When the spring dies (s8) the cloud
  comes apart with no ghost: nothing calls the hero any more.
- **Appearances (7):** s1 alarm, s4 the note, s5 alarm, s6 the runner, s7 the hour, s12 the key, s14 the kneel.
  Absent from s15 on.
- To build at STOP C: a `snooze_ghost` drawing in the film's scenes.py on top of rig.TOMORROW_ME's skeleton (filled
  body + aura + face), plus the circle puff in and out. If it works, the director may want it in the style bible.

## Reference look (director 2026-11-23: "follow its animation and video clarity")
Reference: "You're Not Broken." (Day One Films, YouTube exSRuLu9sxg, 2:27, 1080p, 30 fps). We take its system, never
its characters, lines or shots. What gives it clarity:
- A near-black world; the room is faint grey outlines over very dark fills. Only a soft pool round the one practical
  light (bulb, floodlight, lamp) lifts it. The figures are the brightest thing in frame.
- Mostly wide and medium side-on shots, with figures about a third of the frame high and lots of empty dark. Closes
  are rare and gentle; inserts are for one readable object (a test paper).
- Slow, eased motion at 30 fps; holds breathe; walks are side-on.
- The villain is a black silhouette with a red glow, red slit eyes and a smile, standing behind him with a hand on
  his shoulder. Its line is small red lowercase above its head.
- Small time/place labels bottom-right ("THAT NIGHT", "ONE YEAR LATER"); one short caption line.
Applied to this film (overrides director-rules.md for this film only): gamma 0.82 instead of 0.58; the wall is
near-black, lit by a radial pool round the lamp (and the dawn or late light); quieter floor tiles; wides 1.3x,
closes about 2.8x, inserts 3.6x. Kept: our captions (top band, IBM Plex Mono), the HUD, our characters.
To do in the build: reframe the close shots that now cut heads; check qa 25 exposure on the darker shots.

## STOP C panel (fresh subagent, 4 contact sheets + qa/panel_text.md only, 2026-11-23)
- Scroller: might stop at 0:00; the 0:10 title card is the first exit; swipes at about 0:22 (two empty shoe shots);
  the villain is the most arresting image and arrives a minute late (1:02).
- Target viewer: "that's me" at 0:31-0:38 (writing 6:00 for tomorrow, smug), 1:09 ("you've earned it"), 1:52
  ("wind it. start tomorrow."). False: a wind-up clock (mine is a phone), sleeping to late morning on a Tuesday,
  seven promises in one morning; the thesis is printed, not shown; "Same hand. Face down." and "Just a shadow
  again." mean nothing.
- Director: clear with sound off only because about 60 captions narrate it; the turn is told, not shown. Weakest:
  0:10-0:30 (title stops the film; merge the room into one opening wide), 1:18-1:45 (27 s of decline, the stat card
  sits on the notes), 2:14-2:29 (the turn: a wide with a tiny face plus captions).
- Single fix: make the turn a wordless picture beat (close on his face, his view panning the note trail to the
  shoes, a held reaction), then show him outside running slow and late for 4 s.
Director's pick: "1-4, keep the ending" (the panel's run-at-the-end was declined: the seed ends on the tile).
Applied by stop_c_fixes.py (timeline backup: qa/timeline_before_stop_c.json): the medium hook with the double in it;
the title as an overlay on one 8 s wide of the room; the decline from 27 s to 18 s and a clean dark stat frame; the
turn as a picture (close on his face, his view panning the note trail to the shoes, a held reaction, one caption:
"The notes made it. He didn't."); two captions rewritten. 184 s -> 174 s, 19 scenes. qa --animatic 0 FAIL; text
checks on the 30 fps preview: caption safety PASS, contrast PASS (lowest 4.59:1). Animatic locked (no git here, so
no tag). Next: build batches.

## Build batch 1 (s1-s4, 0:00-0:39), 2026-11-23
Done: the villain's hands never hang into furniture (one cupped under his chin, one on his chest); the slaps are one
continuous eased motion (rise, two strikes, settle); the hand eases plate -> key -> back; his foot slides over the
side of the bed to the tile and the pool reaches it; write_and_press(): the pad in his far hand, the note in his
near hand (drawn in front of his head, so the press is always seen), the hand arcs out around his face, he shuffles
toward the spot instead of leaning; expressions blend over 0.6 s (a sudden slump moved his whole body); notes 4-6
moved right of his sitting head. Tools: snaps.py (a sudden change of hand speed between frames = a snap).
Checks: qa --scenes s1-s4 0 FAIL; snaps: only the two deliberate slap strikes (0:03.7-0:04.3).
Rubric (1-5; all 14 criteria 4+ unless named): s1 5 (hook: the double by 0:02, slaps read), s2 4 (the room push:
clear but quiet), s3 4 (the foot insert: the leg is a thin line, the foot reads small), s4 5 (the press: smug face,
the 6:00 note in front of him). Weakest three: 0:07 the ripple (reads as rings round his face, not relief),
0:23 the foot insert, 0:15 the shoes (clear, but an empty frame).

## Build batch 2 (s5-s14, 0:39-2:08), 2026-11-23
Done: snooze_press() makes each snooze one motion (slap, sit up, write, shuffle, press with the near hand, settle);
s6 sits up looking at the shoes with the double's hand on his shoulder, then writes; s7 is one motion (knob, write
4:30, kneel up at the foot of the bed, carry it to the end of the row, slide back, sink); s12 eases from the key to
writing 4:00; s13 kneels, falls short (within_reach), eases off the bed into standing and walks. One shared resting
place for the far hand in bed (rest_far) removed the 76-166 px jumps between phases; blend_pose eases body changes.
Checks: qa --scenes s1-s14 0 FAIL; snaps: the slap strikes plus three quick reaches (0:51, 1:28, 1:40).
Rubric: s5 4, s6 4, s7 4, s8 4, s9 4, s10 4, s11 5 (the stat card), s12 4, s13 4, s14 4.
Weakest three: 0:55 the runner (the hero sits at the frame's bottom-left corner; the gap is empty most of the shot),
1:51 "Too far to reach." (his body reads as a blue slab; the 4:00 note sits on top of 4:30), 1:59 the kneel (the
caption sits low over his body and the held note; 4:30 runs under the day label).
Fixed (director: "fix them first"): the runner shot frames him and the shutter gap (580,470,1.9), the runner is a dark
silhouette crossing in 3 s; too far to reach: kneel lean 0.45 at x 790, a wider frame showing the gap to 4:30 and the
door; the kneel's first shot wider (880,620,2.4): the caption sits clear bottom-left, 4:30 clear of the day label.
qa --scenes s1-s14 0 FAIL.

## Build batch 3 (s15-s19, 2:08-2:54), 2026-11-24
Done: the kneel moved to x 960 and bends down to the shoe as he reaches (lean follows the reach); the grip point is
the shoe's collar, aimed at all the way (the 350 px jump is gone); lifting the shoe, note eight falls from his other
hand to the tile; the turn straightens him to look up; the peel: he stands closer and leans into it; the double's hand
on his shoulder clamped to reach. Checks: qa --scenes s1-s19 0 FAIL; batch 3 has no snaps.
Rubric: s15 5 (the turn), s16 4, s17 4, s18 4, s19 4.
Weakest three: 2:20 the grip insert (the 4:00 note in his other hand covers the grip, the bent leg reads as a slab),
2:24 the lift (the shoe sits over 4:30, so the row's end is hidden at the payoff), 2:41 the loosened bow (the 6:00
note runs under the counter; the shoe and hands are a small lump at the frame's bottom).
Fixed (director: "fix them first"): his note hand moves back to his hip as he bends, and the grip insert is framed
on the hand and the shoe (frame_heads.py OBJECT_SHOTS keeps object inserts off faces); he lifts the shoe low, so
4:30 stays visible above it; the bow insert holds the shoe in his lap, centred. qa --scenes s1-s19 0 FAIL.

## Sound (2026-11-24)
sound.py: a sleepy D-major score (Dmaj7 Bm7 Gmaj7 A7, 66 bpm); the motif F#-E-C# ("five more min-") hangs on
the leading note every snooze and lands home on D exactly on the gold thesis (164.4 s), then the end card stays
resolved. extra(): the wind-up clock's twin-bell rattle (E7/G7 strikes, ~22 a second) at every ring, running down
and slowing when the spring dies (s8). sound_fixes.py (timeline backup qa/timeline_before_sound.json): the villain
line "go on. you've earned it." (the short line could not fill 2.6 s); the planned silence moved from the stat card
to a new 2 s held beat s15b (137-139, the same close, one heartbeat, no room tone), right before the biggest hit:
his fingers closing on the shoe (139.2 s, a soft thud under the click). The stat card has low piano.
Checks: qa --audio 0 FAIL (-15.4 LUFS, -1.3 dBTP, scenes within 3.5 dB on a phone, sync 0 ms, voices fit, silence
52 dB down); qa --scenes s1-s19 0 FAIL; qa --animatic 0 FAIL.

## Final (2026-11-24)
build/five-more-minutes.mp4 (1080p, 38.8 MB) + _phone.mp4 (720p, 12 MB). qa on the final file: 0 FAIL (all checks;
12 WARN = 50 captions, expected). Second final render: the first failed qa 25 on the stat frame (0.07); the extra
dim under the card is now 50%. Villain glow layers bounded to his figure (profiled).
Fresh review (frames from the mp4 + style frames only): clarity 7, pull 6, originality 6, finish 5. Verified by me:
(1) the end card reads in the wrong order ("Tell us in the comments." above the question): place_captions.py moved it,
a bug: it must skip end-card text; (2) the gold thesis is thin and dull on the grey wall at 2:44; (3) at 2:02-2:17 the
3 cm gap is there but hidden by the 4:00 note and the double's red cloud. Also noted (not verified as broken): the
runner in the window reads as a black shape, note ink darker than the style frames, the snooze loop 0:40-1:20 repeats.
Fixed (director: "fix all three"; review_fixes.py, backup qa/timeline_before_review.json): the end card order (the
placer skips the end card); the thesis 84 px, 164.0-167.95; the 3 cm gap: the hand stops at a set point above and
before the shoe, the double appears only after the insert, and the note hand stays low and drops the note at the
lift (an 83 px swing removed). The first attempt at the gap did not read in the file (80% of the way left only a few
pixels); checked frames from the file each time. Final v1.0 candidate 2026-11-24 10:45: qa on the file 0 FAIL;
frames at 2:05, 2:45, 2:51 checked from the mp4.

## Finish, framing and text (director 2026-11-23, latest word wins)
- Clarity and smoothness follow the reference video: no grain ("grain": 0), no line boil ("boil": false), gamma
  0.82 (a near-black room, bright figures), a soft pool of light round the lamp.
- Framing follows the pasted standing rules: wides 1.5x, mediums 2.2x, closes 3.2x, inserts 5x. frame_heads.py
  measures every shot's faces and lifts the camera (qa/headroom.json) so heads sit below the caption band.
- Life: the lamp breathes, dust drifts in its light, someone passes the shutter gap every 7 s, the camera drifts.
- Every text readable on a phone: captions 60 px; the counter 44/76 px and the day label 56 px on dark backings; the
  villain's lines in the bold upright face (not the thin italic); the note times 38 px in dark crimson ink on pale
  paper (5:1); a near-opaque backing behind all text (C.TEXT_BACKING 0.92, set in scenes.py). place_captions.py puts
  each caption clear of faces, hands, the villain, his lines and the counter; end_on_cuts.py ends captions on cuts;
  his lines pick their own clear spot (villain_line_spot) and his visit is timed from his line (line_visit).

## Hero's clothes (director 2026-11-23)
After a reference picture (two stick cyclists): "keep head and face as previous, just change the cloth". The hero
keeps the channel head, face, cream limbs and round hands, and wears a plain blue short-sleeve tee (pick A of three;
config FMM_TEE, scenes.py TeeHero). Samples: concepts/toon/tee_lineup.png, tee_in_film.png. Rejected: the
picture's whole look (white head, round eyes, black limbs: toon_lineup.png), because black limbs vanish in our dark room.

## Villain, final design (director 2026-11-23, replaces the "VILLAIN" section above where they differ)
Tomorrow-Me is the hero's exact double: same rig, height, head, thin limbs, round hands and tee shape, all in the
ghost's black (FMM_GHOST), with a soft crimson glow plus a hot edge, crimson slippers, and face 1: heavy sleepy lens
eyes and a wide crescent smirk, both glowing (scenes.py Double). Rejected along the way: the thin first ghost, the
bulk and wisp bodies (concepts/villain_fmm/ghost_lineup.png) and faces 2 and 3 (face_closeups.png). The ghost logic
stays: he puffs out of the bells as soft circles, whispers once, thins away.
Staging: he stands on the floor by the nightstand and stoops over the bed to his ear (GHOST_HIP); at the runner and
the kneel he stands behind the hero with a hand on his shoulder. His lines sit in a band just under the captions.
Still to clear in the build (caption safety): 0:44, 1:02, 1:53, 2:18-2:19 (qa/villain_check.png).

## Seed changes (rule 10)
- The violet cloud becomes crimson (the habit's colour). The sea-green ripple becomes crimson. The pink notes are pale
  paper with crimson times. The terracotta shoes are a desaturated grey-brown (lifted browns read as gold); gold only
  on the laces at the end.
- **Turn order changed:** in the seed he grips the shoe and only then the light shows him the notes. Here his own
  ritual walks him there: to press note eight a hand further he has to get out of bed and follow the row to the door,
  kneel, freeze (attempt 3), and only then the light shows that the row ends above the shoes. Seeing it causes the
  grip. Reason: the turn is caused by him and planted on every snooze (method S3), and the grip has a cause on screen.
- Added: note eight (4:00) and the stat card 7 PROMISES / 0 KILOMETRES. The thesis is new: "Slow and late still
  counts."
- Kept exactly: the double flat-palm slap, the knob roll, the dawn strip on the wall, the bib, the hooded runner in
  the shutter gap, 4:30, the spring running down, runners then vans, the dead-clock slap, the two reaches for the
  key, three centimetres short, the pool collapsing, clock face-down, peeling the last note, sitting with the shoe,
  loosening the bow, the other shoe still by the door.

## Packaging (10 pairs, then the 3 most different)
1. FIVE MORE MINUTES | An Animated Short Film / thumb: him hugging the shuddering clock, ghost over his shoulder: "5 MORE MIN."
2. You Don't Lack Discipline. You're Avoiding Being Slow. / thumb: him holding a shoe, the pool at his knees: "TOO SLOW."
3. SNOOZE VS SHOES | An Animated Short Film / split: clock vs shoes: "SNOOZE."
4. I Set My Alarm Earlier Every Day / him holding a note "4:30": "4:30."
5. The Notes Got There First / notes row to the door: "FIRST."
6. Tomorrow I'll Get Up Earlier | An Animated Short Film / the clock at his chest: "TOMORROW."
7. You Don't Lack Willpower. You're Scared of Being Slow. / face, red behind: "SLOW."
8. My Alarm Died. My Excuse Didn't. / dead clock: "DEAD."
9. The Runner Who Stopped Running / the bib: "RAN."
10. SNOOZE | An Animated Short Film / his exhausted eyes over the clock: "SNOOZE."

**Top 3:**
- **A: SNOOZE. | An Animated Short Film.** Thumbnail: exhausted eyes, the clock held at his chest lighting his face
  from below, the crimson ghost glowing behind his head: "SNOOZE." (the universal vice, the broadest click)
- **B: You Don't Lack Discipline. You're Scared of Being Slow.** Thumbnail: him clutching one shoe, eyes wide:
  "TOO SLOW." (the truth the film earns)
- **C: SNOOZE VS SHOES | An Animated Short Film.** Thumbnail: split screen, the clock against the shoes:
  "SNOOZE VS SHOES." (trap vs system format)
- Pick: A for the main and B as the A/B test. The film title card stays FIVE MORE MINUTES (the villain's line).

## Hook lab (5 openings, then 1)
1. A black quote card: "Five more minutes." (style bible). Loses the motion-by-0.3 s check, and the first frame is black.
2. **The bells shudder at 0.1 s, the ghost puffs out and whispers by 1.0 s, two slaps by 4 s.** The literal habit in
   second one, and the ghost arrives with it. **Chosen.**
3. A slow pan along the crossed-out notes. Clear device, but no motion or pain, so it's a riddle hook.
4. The shoes by the door in silence. Beautiful, but nothing happens for 3 s.
5. The hooded runner passes the shutter gap. The wrong person first.

## Turn lab (3, scored on caused by him / planted twice / clear sound-off / surprise, out of 5)
1. Seed order (grip, then the light shows the notes): 2 / 4 / 3 / 3. The grip has no cause on screen.
2. The light shows the notes, then he grips: 3 / 5 / 5 / 3. The light is luck.
3. **His ritual walks him there (note eight forces him out of bed to the door, the light then shows the row ends
   above the shoes), then he grips: 5 / 5 / 5 / 4. Chosen.**

## Three attempts (each fails differently)
1. 0:24: his bare foot on the tile; the grey pool reaches his toes; the foot goes back.
2. 1:00: the runner passes, he sits up; the ghost says "they'll see how slow."; he writes a note instead.
3. 2:20: kneeling at the door, his hand stops three centimetres short as the pool rises.

## 6-frame test (the story in six stills)
1. The palm on the shuddering clock, the crimson ghost puffing out (0:04)
2. The room: the notes row, the bib, the shoes by the door (0:12)
3. 4:30 written big, his long stretch to the far end of the row (1:12)
4. The dead clock, the pool up the doorframe, white late light (1:45)
5. Kneeling, his hand three centimetres short; the last note one hand above the shoes (2:20 / 2:29)
6. On the tile, the shoe in his lap, gold along the laces, the other shoe by the door (2:57)

## Colour script
Lamp-dim neutral (s1-s2), cooler as the dawn strip slides (s3-s6), the false warmth of the hour stays neutral (s7),
dimming to cool grey as the spring dies and he sleeps (s8-s11), darkest at the kneel (s14, brightness 1), white
light on the notes at the turn (s15), brighter as the pool collapses (s16-s17), gold only on the laces (s18).
Plot: qa/emotion_curve.png.

## Pre-mortem (fresh subagent, timeline.json + packaging only) and what I changed
Its three failure reasons: (1) packaging mismatch: the title card says FIVE MORE MINUTES, the thumbnail says
SNOOZE., and the clock-at-chest pose is not in the film; (2) a repeated snooze loop (0:31-1:18), then 58 s flat at
intensity 2 (1:28-2:20); (3) the walking row of notes may not read in thin grey line across cuts, and the rule
"each note, one hand further" was never stated.
Applied: the rule as a caption ("Each note, one hand closer.", 0:34); "Tomorrow's alarm: 6:00."; "Alarm moved:
6:50." (it no longer fights "five more minutes"); "The shadow reaches his toes." (the foot's cause); "The glow fades
sooner."; s9 cut from 11 s to 7 s and the stat card from 8 s to 6 s (190 s to 184 s); "slow" planted twice (s6
"they'll see how slow." and s14 "you're slower now."); the end-card question is now "What's your shoe by the door?"
(the old one rewarded the lie).
Open for STOP B: packaging (title card vs thumbnail words); whether each snooze needs a held wide of the row.

## Timeline
184.0 s, 19 scenes, 57 shots, 55 captions (one per action), 7 villain lines. Plan source: timeline.json (generated
from a plan script; edit timeline.json directly from now on). `qa --animatic`: 0 FAIL (2026-11-23).
