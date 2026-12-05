# QA report: USEFUL (audio)

| # | Check | Result | Time | Scene | Reason |
|---|---|---|---|---|---|
| 0 | 0 TIMELINE | PASS |  |  | timeline.json is valid |
| 6 | 6 LOUDNESS | PASS |  |  | integrated -15.0 LUFS (target -16..-14) |
| 6 | 6 LOUDNESS | PASS |  |  | true peak -1.6 dBTP (must be below -1.0) |
| 6 | 6 LOUDNESS | PASS |  |  | phone-simulated scenes within 0.6 dB (quietest: s6) |
| 7 | 7 SYNC | PASS |  |  | 93 cues + 0 villain lines; worst offset 0.00 ms (1 frame = 33.3 ms) |
| 8 | 8 SILENCE | PASS | 2:01.00 | s14 | 2.0 s of near-silence before the hit at 123.00 s; background -100.7 dB below the film's median level |
| 18 | 18 AUDIO PATTERN INTERRUPTS | PASS |  |  | a planned sonic change at least every 6.5 s |
| 18 | 18 AUDIO PATTERN INTERRUPTS | PASS |  |  | 18/20 planned changes are audible as a 3 dB+ jump |
