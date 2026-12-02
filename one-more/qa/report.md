# QA report: ONE MORE (all)

| # | Check | Result | Time | Scene | Reason |
|---|---|---|---|---|---|
| 0 | 0 TIMELINE | PASS |  |  | timeline.json is valid |
| 1 | 1 CONTACT | PASS |  |  | 354 contact frames checked, 0 misses over 2 px |
| 2 | 2 CAPTION SAFETY | PASS |  |  | no caption over a face, hand, villain, HUD, letterbox or other text; villain lines on screen |
| 3 | 3 BLACK/FROZEN | PASS |  |  | no unplanned black or frozen frames |
| 4 | 4 COLOUR RULE | PASS |  |  | sunrise gold only in Act IV |
| 5 | 5 DURATION | PASS |  |  | mp4 is 10.000 s, timeline says 10.000 s |
| 6 | 6 LOUDNESS | PASS |  |  | integrated -15.01 LUFS (target -16..-14) |
| 6 | 6 LOUDNESS | PASS |  |  | true peak -1.6 dBTP (must be below -1.0) |
| 6 | 6 LOUDNESS | PASS |  |  | phone-simulated scenes within 2.5 dB (quietest: s4) |
| 7 | 7 SYNC | PASS |  |  | 11 cues + 1 villain lines; worst offset 0.00 ms (1 frame = 33.3 ms) |
| 8 | 8 SILENCE | PASS | 0:05.00 | s3 | 2.0 s of near-silence before the hit at 7.00 s; background -36.9 dB below the film's median level |
| 9 | 9 OUTPUT | INFO |  |  | 12 frames pulled from the mp4: qa/final_contact_sheet.png |
| 10 | 10 HOOK | PASS | 0:00.00 | s1 | motion within 0.3 s |
| 10 | 10 HOOK | PASS | 0:00.00 | s1 | first sound at 0.4 s (by 0.5 s) |
| 10 | 10 HOOK | PASS | 0:00.00 | s1 | first text at 0.0 s (by 1.5 s) |
| 10 | 10 HOOK | PASS |  |  | pain stated by 5 s: 'Alarm at 6:30.' |
| 10 | 10 HOOK | PASS |  |  | first frame is not black |
| 11 | 11 NOVELTY | PASS |  |  | new information every 1.7 s at most in the first 30 s |
| 12 | 12 READING SPEED | PASS |  |  | 2 captions, all under 2 words/s and on screen 2.5 s or more; villain lines 2.2 s or more; thesis readable |
| 13 | 13 MUTE TEST | INFO |  |  | read in order, sound off: Alarm at 6:30. / [villain] just one more. / Four episodes later. / [thesis] Quit before it asks. |
| 14 | 14 EMOTION CURVE | PASS |  |  | lowest point is s3 (2); the turn is s4 |
| 14 | 14 EMOTION CURVE | PASS |  |  | peak 7 in s4 spans 68-78% of runtime (target 70-85%) |
| 14 | 14 EMOTION CURVE | PASS |  |  | ending intensity 5 (warm = 4-6) |
| 15 | 15 OPEN LOOPS | PASS |  |  | every question opened is answered |
| 16 | 16 PROMISE DELIVERY | PASS |  |  | device on screen from 0.0 s (the autoplay countdown at 5, then 4); promise: A man in bed at 1:52 a.m. tries to stop autoplay before the next episode starts. |
| 17 | 17 LOOP/BRIDGE | PASS |  |  | mirror ending repeats the opening action ('tick') in the last scene |
| 18 | 18 AUDIO PATTERN INTERRUPTS | PASS |  |  | a planned sonic change at least every 2.2 s |
| 18 | 18 AUDIO PATTERN INTERRUPTS | WARN |  |  | 3/7 planned changes are audible as a 3 dB+ jump |
| 19 | 19 SHOT VARIETY | PASS |  |  | 6 shots: wide 2, medium 1, close 2, insert 1 |
| 20 | 20 SILHOUETTE | PASS |  |  | no lost limbs, no covered faces |
| 21 | 21 STORY CHAIN | PASS |  |  | every beat links with therefore/but; device planted 3x before the turn; 2 attempts fail differently |
| 22 | 22 COLOUR SCRIPT | PASS |  |  | light follows the emotion; no warmth before the turn (plot: qa/emotion_curve.png) |
| 7 | 7 SYNC | PASS |  |  | all 1 villain voices start with their text and end while it is still on screen |
| 23 | 23 TEXT CONTRAST | PASS |  |  | 4 lines of text, lowest contrast 5.14:1 (needs 4.5:1); text 60 px, villain 60 px |
| 24 | 24 CLIPPING | PASS |  |  | 666 hand positions checked against solid props: none inside one |
| 25 | 25 EXPOSURE | PASS |  |  | every shot averages 0.08+ brightness (fades and black cards exempt) |
| 25 | 25 EXPOSURE | PASS |  |  | whole film averages 0.18 brightness (needs 0.11) |
| 26 | 26 STORY GATE | FAIL |  |  | length: 10 s (needs 110 s or more) |
| 26 | 26 STORY GATE | FAIL |  |  | scenes: 5 scenes (needs 18 or more) |
| 26 | 26 STORY GATE | FAIL |  |  | environments: 1 distinct environments (needs 5 or more) |
| 26 | 26 STORY GATE | FAIL |  |  | story: no stat-card beat ('stat: ...', the cost as a number) |
