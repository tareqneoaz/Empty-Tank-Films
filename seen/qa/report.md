# QA report: THE SILENCE AFTER SEEN (audio)

| # | Check | Result | Time | Scene | Reason |
|---|---|---|---|---|---|
| 0 | 0 TIMELINE | PASS |  |  | timeline.json is valid |
| 6 | 6 LOUDNESS | PASS |  |  | integrated -15.0 LUFS (target -16..-14) |
| 6 | 6 LOUDNESS | PASS |  |  | true peak -1.6 dBTP (must be below -1.0) |
| 6 | 6 LOUDNESS | PASS |  |  | phone-simulated scenes within 0.4 dB (quietest: s5) |
| 7 | 7 SYNC | PASS |  |  | 64 cues + 0 villain lines; worst offset 0.00 ms (1 frame = 33.3 ms) |
| 8 | 8 SILENCE | PASS | 1:47.50 | s13 | 2.0 s of near-silence before the hit at 109.50 s; background -101.3 dB below the film's median level |
| 18 | 18 AUDIO PATTERN INTERRUPTS | PASS |  |  | a planned sonic change at least every 5.4 s |
| 18 | 18 AUDIO PATTERN INTERRUPTS | WARN |  |  | 15/22 planned changes are audible as a 3 dB+ jump |
