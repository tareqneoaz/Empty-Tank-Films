# QA report: THE SILENCE AFTER SEEN (all)

| # | Check | Result | Time | Scene | Reason |
|---|---|---|---|---|---|
| 0 | 0 TIMELINE | PASS |  |  | timeline.json is valid |
| 1 | 1 CONTACT | PASS |  |  | 5580 contact frames checked, 0 misses over 2 px |
| 2 | 2 CAPTION SAFETY | PASS |  |  | no caption over a face, hand, villain, HUD, letterbox or other text; villain lines on screen |
| 3 | 3 BLACK/FROZEN | PASS |  |  | no unplanned black or frozen frames |
| 4 | 4 COLOUR RULE | PASS |  |  | sunrise gold only in Act IV |
| 5 | 5 DURATION | PASS |  |  | mp4 is 165.500 s, timeline says 165.500 s |
| 6 | 6 LOUDNESS | PASS |  |  | integrated -15.03 LUFS (target -16..-14) |
| 6 | 6 LOUDNESS | PASS |  |  | true peak -1.6 dBTP (must be below -1.0) |
| 6 | 6 LOUDNESS | PASS |  |  | phone-simulated scenes within 2.8 dB (quietest: s4) |
| 7 | 7 SYNC | PASS |  |  | 269 cues + 0 villain lines; worst offset 0.00 ms (1 frame = 33.3 ms) |
| 8 | 8 SILENCE | PASS | 1:47.50 | s13 | 2.0 s of near-silence before the hit at 109.50 s; background -101.3 dB below the film's median level |
| 9 | 9 OUTPUT | INFO |  |  | 12 frames pulled from the mp4: qa/final_contact_sheet.png |
| 10 | 10 HOOK | PASS | 0:00.00 | s1 | motion within 0.3 s |
| 10 | 10 HOOK | PASS | 0:00.00 | s1 | first sound at 0.2 s (by 0.5 s) |
| 10 | 10 HOOK | PASS | 0:00.00 | s1 | first text at 0.3 s (by 1.5 s) |
| 10 | 10 HOOK | PASS |  |  | pain stated by 5 s: 'Sent 8:01. Seen 8:02.' |
| 10 | 10 HOOK | PASS |  |  | first frame is not black |
| 11 | 11 NOVELTY | PASS |  |  | new information every 2.4 s at most in the first 30 s |
| 12 | 12 READING SPEED | PASS |  |  | 9 captions, all under 2 words/s and on screen 2.5 s or more; villain lines 2.2 s or more; thesis readable |
| 13 | 13 MUTE TEST | INFO |  |  | read in order, sound off: Sent 8:01. Seen 8:02. / [villain] busy? sure. / Group chat. Later. / Online. Not typing. / Sam works here. / Phone in the drawer. / Eleven minutes. / A new photo. Three cups. / [villain] online. just not for you. / [villain] don't look like you care. / Draft four. Casual. / Seen 10:32. Still no reply. / [thesis] Seen tells you it was opened, not what silence means. |
| 14 | 14 EMOTION CURVE | PASS |  |  | lowest point is s13 (1); the turn is s14 |
| 14 | 14 EMOTION CURVE | PASS |  |  | peak 7 in s14 spans 66-76% of runtime (target 70-85%) |
| 14 | 14 EMOTION CURVE | PASS |  |  | ending intensity 5 (warm = 4-6) |
| 15 | 15 OPEN LOOPS | PASS |  |  | every question opened is answered |
| 16 | 16 PROMISE DELIVERY | PASS |  |  | device on screen from 0.0 s (his message to Sam, 'Seen 8:02', no reply); promise: A young man reads meaning into one unanswered message for a whole day, until he sees his own unanswered message from the other side. |
| 17 | 17 LOOP/BRIDGE | PASS |  |  | mirror ending repeats the opening action ('tick') in the last scene |
| 18 | 18 AUDIO PATTERN INTERRUPTS | PASS |  |  | a planned sonic change at least every 6.2 s |
| 18 | 18 AUDIO PATTERN INTERRUPTS | WARN |  |  | 11/20 planned changes are audible as a 3 dB+ jump |
| 19 | 19 SHOT VARIETY | PASS |  |  | 49 shots: wide 8, medium 14, close 14, insert 13 |
| 20 | 20 SILHOUETTE | PASS |  |  | no lost limbs, no covered faces |
| 21 | 21 STORY CHAIN | PASS |  |  | every beat links with therefore/but; device planted 13x before the turn; 3 attempts fail differently |
| 22 | 22 COLOUR SCRIPT | PASS |  |  | light follows the emotion; no warmth before the turn (plot: qa/emotion_curve.png) |
| 23 | 23 TEXT CONTRAST | PASS |  |  | 13 lines of text, lowest contrast 5.01:1 (needs 4.5:1); text 60 px, villain 60 px |
| 24 | 24 CLIPPING | PASS |  |  | 13396 hand positions checked against solid props: none inside one |
| 25 | 25 EXPOSURE | PASS |  |  | every shot averages 0.08+ brightness (fades and black cards exempt) |
| 25 | 25 EXPOSURE | PASS |  |  | whole film averages 0.18 brightness (needs 0.11) |
| 26 | 26 STORY GATE | PASS |  |  | length, scenes, environments, words per shot, relapse and stat card all in |
