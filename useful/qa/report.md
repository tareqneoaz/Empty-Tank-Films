# QA report: USEFUL (all)

| # | Check | Result | Time | Scene | Reason |
|---|---|---|---|---|---|
| 0 | 0 TIMELINE | PASS |  |  | timeline.json is valid |
| 1 | 1 CONTACT | PASS |  |  | 5704 contact frames checked, 0 misses over 2 px |
| 2 | 2 CAPTION SAFETY | PASS |  |  | no caption over a face, hand, villain, HUD, letterbox or other text; villain lines on screen |
| 3 | 3 BLACK/FROZEN | PASS |  |  | no unplanned black or frozen frames |
| 4 | 4 COLOUR RULE | PASS |  |  | sunrise gold only in Act IV |
| 5 | 5 DURATION | PASS |  |  | mp4 is 186.000 s, timeline says 186.000 s |
| 6 | 6 LOUDNESS | PASS |  |  | integrated -15.0 LUFS (target -16..-14) |
| 6 | 6 LOUDNESS | PASS |  |  | true peak -1.6 dBTP (must be below -1.0) |
| 6 | 6 LOUDNESS | PASS |  |  | phone-simulated scenes within 0.6 dB (quietest: s6) |
| 7 | 7 SYNC | PASS |  |  | 95 cues + 0 villain lines; worst offset 0.00 ms (1 frame = 33.3 ms) |
| 8 | 8 SILENCE | PASS | 2:01.00 | s14 | 2.0 s of near-silence before the hit at 123.00 s; background -100.7 dB below the film's median level |
| 9 | 9 OUTPUT | INFO |  |  | 12 frames pulled from the mp4: qa/final_contact_sheet.png |
| 10 | 10 HOOK | PASS | 0:00.00 | s1 | motion within 0.3 s |
| 10 | 10 HOOK | PASS | 0:00.00 | s1 | first sound at 0.2 s (by 0.5 s) |
| 10 | 10 HOOK | PASS | 0:00.00 | s1 | first text at 0.4 s (by 1.5 s) |
| 10 | 10 HOOK | PASS |  |  | pain stated by 5 s: 'He fixes everything. Except this.' |
| 10 | 10 HOOK | PASS |  |  | first frame is not black |
| 11 | 11 NOVELTY | PASS |  |  | new information every 2.6 s at most in the first 30 s |
| 12 | 12 READING SPEED | PASS |  |  | 10 captions, all under 2 words/s and on screen 2.5 s or more; villain lines 2.2 s or more; thesis readable |
| 13 | 13 MUTE TEST | INFO |  |  | read in order, sound off: He fixes everything. Except this. / [villain] it'll hold. / Waterproof tape. For a mailbox. / The tape was for the crack. / Stiff valve. It needs the wrench. / [villain] it'll hold. go. / The clamp was for the joint. / [villain] it'll hold till morning. / 11:40 p.m. A stuck lock. / The wrench was for the valve. / 6:10 a.m. Fixed at home: 1. / [thesis] Being needed felt easier than fixing what nobody claps for. / What's your dripping pipe? / Tell us in the comments. |
| 14 | 14 EMOTION CURVE | PASS |  |  | lowest point is s14 (1); the turn is s15 |
| 14 | 14 EMOTION CURVE | PASS |  |  | peak 7 in s15 spans 66-75% of runtime (target 70-85%) |
| 14 | 14 EMOTION CURVE | PASS |  |  | ending intensity 5 (warm = 4-6) |
| 15 | 15 OPEN LOOPS | PASS |  |  | every question opened is answered |
| 16 | 16 PROMISE DELIVERY | PASS |  |  | device on screen from 0.0 s (the toolkit full: tape, brass clamp, wrench in their cutouts; one drip from the crack); promise: A handyman lets his own pipe drip while he gives away the exact tools it needs for strangers' thank-yous, until it bursts and the kit is empty. |
| 17 | 17 LOOP/BRIDGE | PASS |  |  | mirror ending repeats the opening action ('drip') in the last scene |
| 18 | 18 AUDIO PATTERN INTERRUPTS | PASS |  |  | a planned sonic change at least every 6.5 s |
| 18 | 18 AUDIO PATTERN INTERRUPTS | PASS |  |  | 18/20 planned changes are audible as a 3 dB+ jump |
| 19 | 19 SHOT VARIETY | PASS |  |  | 65 shots: wide 15, medium 19, close 22, insert 9 |
| 20 | 20 SILHOUETTE | PASS |  |  | no lost limbs, no covered faces |
| 21 | 21 STORY CHAIN | PASS |  |  | every beat links with therefore/but; device planted 14x before the turn; 3 attempts fail differently |
| 22 | 22 COLOUR SCRIPT | PASS |  |  | light follows the emotion; no warmth before the turn (plot: qa/emotion_curve.png) |
| 23 | 23 TEXT CONTRAST | PASS |  |  | 14 lines of text, lowest contrast 5.18:1 (needs 4.5:1); text 60 px, villain 60 px |
| 24 | 24 CLIPPING | PASS |  |  | 12318 hand positions checked against solid props: none inside one |
| 25 | 25 EXPOSURE | PASS |  |  | every shot averages 0.08+ brightness (fades and black cards exempt) |
| 25 | 25 EXPOSURE | PASS |  |  | whole film averages 0.16 brightness (needs 0.11) |
| 26 | 26 STORY GATE | PASS |  |  | length, scenes, environments, words per shot, relapse and stat card all in |
