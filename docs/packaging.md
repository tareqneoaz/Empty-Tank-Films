# Packaging: titles and thumbnails (director-approved 2026-12-05, every film)

Step 8 of make-film. Both run as Generate, Audit, Kill: print every stage, never jump to the answer.
Rule above all: **never the twist** in a title, a thumbnail or the description.

## Titles (4 stages)
1. **Extract:** the core conflict; the belief the film breaks; the exact anchors (times, counts, places) from
   timeline.json; what the first 30 s really show (captions, HUD, device_state of the scenes before 30 s).
2. **Generate 10:** 2 each of A threat/warning, B contrarian, C extreme specificity, D unseen mechanism, E paradox.
3. **Score 12 yes/no, kill under 11:** (1) power word or concrete subject in the first 3 words; (2) premise inside 30
   characters; (3) 38-54 characters; (4) everyday words; (5) a number, concrete noun or sharp contrast; (6) opens a
   how/why without the answer; (7) one emotion: fear, greed, outrage, awe or validation; (8) one clause, no : or ;
   (a 2-3 word bracket at the end is allowed); (9) none of: the truth about, you won't believe, everything changed,
   secret, hidden, unleashed, dark side, ultimate, I tried, game-changer, shocking; (10) an active conflict verb;
   (11) leaves a physical clash for the thumbnail to show; (12) the first 30 s pay it off at once.
   Count characters with code. Score honestly: if fewer than 5 survive, say so and add repaired candidates, marked.
4. **Output:** kill log (rule numbers), top 5 (count, archetype + emotion, the open loop, the thumbnail's clash),
   a Test & Compare title trio from 3 different archetypes. Show search numbers (keyword research) next to it.

## Thumbnails (3 packages for YouTube Test & Compare)
1. **Lock the film's look** (never an image generator's guess): the stick man, his colours, the film's light.
   Define Force A (him) and Force B (what collides with him) so the conflict reads with all text deleted.
2. **Generate 5**, one per framework: freeze-frame 1 s before the collision; extreme scale; before/after split;
   evidence close-up; cutaway (a wall stripped away). Kill the 2 weakest, keep 3 from 3 different frameworks.
3. **16 rules, all must pass:** (1) the film's characters and medium; (2) conflict reads with text deleted;
   (3) the words never repeat the title; (4) 1-3 concrete words: a verdict, command, number or contradiction, never
   an abstract noun (truth, pain, silence, reality...); (5) the word block 15-25 % of the height, upper-left,
   centre-left or top band; (6) heavy black outline + shadow; (7) silhouette reads; (8) max 3 elements: him, the
   force, a simple background (+ the words); (9) one area of peak light, where the conflict is; (10) frozen before
   the outcome; (11) eyes, posture or lines point at the conflict; (12) bottom-right 15 % empty (timestamp);
   (13) bright enough at 50 % phone brightness; (14) separates on dark AND light mode; (15) face and anomaly pushed
   25 %; (16) three different frameworks.
4. **Build in the film's thumbnails.py** with filmkit/poster.py: `plate()` (deep navy #1E2537 plate),
   `grade(..., vignette=0.15, contrast=1.0)`, `macro_text()` (sizes the block to rule 5), `check_package()` (rules
   3, 4, 5, 9, 12, 13, 14 measured), `board_abc()` (full size, 160x90 on dark and light mode, silhouette, checks).
   Run it; 0 FAIL; then look at the board for rules 1, 2, 7, 10, 11, 15, 16. Example: seen/thumbnails.py.
   Image-generator prompts only when the director asks; say they will not match the character exactly.

## Channel adaptations
- Words: white, Berlin Sans FB Demi Bold (Windows; elsewhere a stand-in, say so and re-run on Windows), black
  outline. Never crimson (the habit) or gold (Act IV) for words.
- The near-black world is lifted to the film's navy for packages: near-black vanishes on YouTube's dark mode.
- Peak light = 97 %+ brightness (the characters' cream sits at 90-94 %); one area must hold 60 %+ of it.
- The old rule "the title opens with the thumbnail's word" is retired (rule 3).

## publish/text.md holds
Winning title + top 5 + the title trio; the 3 thumbnails (which file is main); description (hook line, no twist,
next film); tags from keyword research with numbers; pinned comment (a "be honest" recognition question); end screen
(only where it covers no story beat). No Shorts unless the director asks.
