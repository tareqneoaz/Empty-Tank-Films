# QA report: ONE MORE (audio)

| # | Check | Result | Time | Scene | Reason |
|---|---|---|---|---|---|
| 0 | 0 TIMELINE | PASS |  |  | timeline.json is valid |
| 6 | 6 LOUDNESS | PASS |  |  | integrated -15.01 LUFS (target -16..-14) |
| 6 | 6 LOUDNESS | PASS |  |  | true peak -1.6 dBTP (must be below -1.0) |
| 6 | 6 LOUDNESS | PASS |  |  | phone-simulated scenes within 2.5 dB (quietest: s4) |
| 7 | 7 SYNC | PASS |  |  | 11 cues + 1 villain lines; worst offset 0.00 ms (1 frame = 33.3 ms) |
| 7 | 7 SYNC | PASS |  |  | all 1 villain voices start with their text and end while it is still on screen |
| 8 | 8 SILENCE | PASS | 0:05.00 | s3 | 2.0 s of near-silence before the hit at 7.00 s; background -36.9 dB below the film's median level |
| 18 | 18 AUDIO PATTERN INTERRUPTS | PASS |  |  | a planned sonic change at least every 2.2 s |
| 18 | 18 AUDIO PATTERN INTERRUPTS | WARN |  |  | 3/7 planned changes are audible as a 3 dB+ jump |
