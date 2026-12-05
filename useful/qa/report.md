# QA report: USEFUL (scenes)

| # | Check | Result | Time | Scene | Reason |
|---|---|---|---|---|---|
| 0 | 0 TIMELINE | PASS |  |  | timeline.json is valid |
| 1 | 1 CONTACT | PASS |  |  | 465 contact frames checked, 0 misses over 2 px |
| 2 | 2 CAPTION SAFETY | PASS |  |  | no caption over a face, hand, villain, HUD, letterbox or other text; villain lines on screen |
| 4 | 4 COLOUR RULE | PASS |  |  | sunrise gold only in Act IV |
| 7 | 7 SYNC | PASS |  |  | 93 cues + 0 villain lines; worst offset 0.00 ms (1 frame = 33.3 ms) |
| 20 | 20 SILHOUETTE | PASS |  |  | no lost limbs, no covered faces |
| 23 | 23 TEXT CONTRAST | PASS |  |  | 2 lines of text, lowest contrast 15.19:1 (needs 4.5:1); text 60 px, villain 60 px |
| 24 | 24 CLIPPING | WARN |  |  | no solids registered: call f.solid(name, box) for desks, tables, phones |
