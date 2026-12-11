"""CLEAN SHEET: writes timeline.json from the plan (direction A, faithful, picked at STOP A 2026-12-11).
The director's 190 s storyboard, shot times kept exactly, plus the channel's 6 s CTA end card (196 s).
Its 8 scenes are split at the storyboard's own shot boundaries into 20 (the line gate needs 18+).
Defaults taken at STOP A (no answer given; overridable at STOP B): no curl; the counter top-left (LINES KEPT) and the
day bottom-right, no stat card (gate line waived); the end card; 9 captions, time and place only; Tomorrow-Me's glow dims as
his "expression weakens"; his line "start fresh tomorrow."

    python build_timeline.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def sh(start, size, angle, move, note):
    return dict(start=start, size=size, angle=angle, move=move, note=note)


def cue(t, sfx, gain=0.8):
    return dict(id=f"{sfx}_{str(t).replace('.', '_')}", t=t, sfx=sfx, gain=gain)


def hud(day, value="0", steps=()):
    return dict(label="LINES KEPT", value=value, day=day, steps=[dict(t=t, **v) for t, v in steps])


def S(id, start, end, act, env, loc, beat, link, light, temp, bright, emo, inten, device, open_loop, closes,
      events, interrupts, cues, captions=(), villain=(), music="quiet", role="stakes", props=(), shots=(),
      ambience=("room_tone",), share=False, comment=False, accent=(), counter=None, seed_shots=""):
    return dict(id=id, start=start, end=end, act=act, environment=env, location=loc, beat=beat, link=link,
                light_source=light, colour_temp=temp, brightness=bright, emotion=emo, emotion_intensity=inten,
                device_state=device, open_loop=open_loop, closes_loop=closes,
                new_info_events=[dict(t=t, what=w) for t, w in events],
                audio_interrupts=[dict(t=t, what=w) for t, w in interrupts],
                cues=list(cues), captions=[dict(t=c[0], dur=c[1], text=c[2], **(c[3] if len(c) > 3 else {}))
                                          for c in captions],
                villain_lines=[dict(t=t, dur=d, text=x, voice=False) for t, d, x in villain],
                music_role=music, retention_role=role, share_moment=share, comment_moment=comment,
                accent_allowed=list(accent), ambience=list(ambience), props=list(props),
                layers=["the room (1.0)"], shots=list(shots), hud=counter, seed_shots=seed_shots)


LINE = "start fresh tomorrow."
Q_SQUARE = "Will he fill the empty square?"
Q_GLASS = "What does the reflection want?"
Q_FIRST = "Will he ever make the first line?"
Q_OTHERS = "Who else is answering the flyer?"
Q_HER = "Will he start the way she does?"
Q_SKETCH = "Where did his sketch go?"
Q_ENOUGH = "When will he have enough references?"
Q_KEEP = "Will he keep a line?"
Q_NOTEBOOK = "Will the notebook ever turn into a drawing?"
Q_DEADLINE = "Will Day 3 pass without him?"
Q_ROOM = "Is there still room for him?"
Q_LEFT = "What is left for him?"
Q_OLD = "Will he use the old sketch?"
Q_ERASE = "Will he erase it?"
Q_FINISH = "Will he finish?"
Q_WHERE = "Where will the page go?"

scenes = [
    # ================================================================ ACT I: the trap (seed scene 1, his bedroom)
    S("s1", 0.0, 11.0, 1, "bedroom", "his bedroom desk, night, under the one lamp",
      "His rough scrap sketch of a bird on a wire. A hand slides the zine flyer in beside it: a grid of sample "
      "drawings and one empty contribution square, DAY 3 circled. He looks from sketch to flyer, smiles, takes a "
      "clean sheet and raises the pencil.",
      "start", "the desk lamp (the one warm practical)", "cool", 4, "hopeful", 4,
      "the scrap sketch beside the flyer's empty square", Q_SQUARE, None,
      [(0.0, "his rough sketch: a bird on a wire"), (0.2, "a hand slides the zine flyer in beside it"),
       (1.6, "the empty contribution square"), (3.4, "the sample drawings round it"),
       (4.6, "DAY 3, circled"), (6.0, "he looks from sketch to flyer"), (7.6, "he smiles"),
       (8.6, "a clean sheet"), (9.8, "the pencil goes up")],
      [(0.2, "the flyer slides in"), (6.4, "the chair creaks"), (8.6, "the clean sheet")],
      [cue(0.2, "paper_rustle", 0.8), cue(1.0, "pencil", 0.3), cue(6.4, "chair_creak", 0.6),
       cue(8.6, "paper_rustle", 0.6)],
      captions=[(0.4, 3.0, "One empty square. Due Day 3.")],
      music="quiet", role="hook", props=["scrap sketch", "zine flyer", "clean sheet", "pencil", "desk", "lamp"],
      counter=hud("DAY 1"), seed_shots="1.1-1.2",
      shots=[sh(0.0, "insert", "the sketch on the desk, top down", "push-in 3%",
                "the flyer slides in beside it: the empty square must read before anything else"),
             sh(6.0, "close", "him at the desk", "push-in 3%", "sketch, flyer, the smile, the clean sheet, pencil up")]),
    S("s2", 11.0, 16.0, 1, "bedroom", "his bedroom desk, the dark window behind it",
      "Over his shoulder, the dark window: Tomorrow-Me's crimson reflection, waist-up, gestures at the real notebook "
      "on the shelf.",
      "but", "the desk lamp; the window black", "cool", 4, "tempted", 4,
      "the pencil raised over the clean sheet", Q_GLASS, None,
      [(11.0, "over his shoulder: the dark window"), (12.4, "Tomorrow-Me's reflection, waist-up"),
       (14.0, "he gestures at the notebook on the shelf")],
      [(12.4, "the low hum")],
      [cue(12.4, "hum", 0.35)],
      villain=[(12.8, 2.6, LINE)],
      music="quiet", role="pain", props=["window", "notebook", "shelf"],
      accent=["villain"], counter=hud("DAY 1"), seed_shots="1.3",
      shots=[sh(11.0, "medium", "over his shoulder to the dark window", "drift",
                "Tomorrow-Me appears in the glass and points at the notebook: recognisable by 16 s")]),
    S("s3", 16.0, 30.0, 1, "bedroom", "his bedroom desk",
      "Three deliberate inserts: the crooked notebook straightened, the paper squared, the pencil sharpened. He puts "
      "the pencil down and opens the notebook. The blank sheet stays in the foreground; in the glass, Tomorrow-Me "
      "smiles.",
      "therefore", "the desk lamp", "cool", 4, "comfortable, busy", 4,
      "the blank sheet untouched beside the scrap sketch", Q_FIRST, Q_GLASS,
      [(16.0, "the crooked notebook straightened"), (18.6, "the paper squared to the desk edge"),
       (21.2, "the pencil sharpened"), (22.6, "shavings fall on the blank sheet"), (24.0, "he puts the pencil down"),
       (25.6, "he opens the notebook"), (27.4, "the blank sheet, untouched, in front"),
       (28.6, "Tomorrow-Me smiles in the glass")],
      [(16.0, "the notebook tap"), (21.2, "the sharpener"), (24.0, "the pencil down")],
      [cue(16.0, "notebook_tap", 0.7), cue(18.6, "paper_rustle", 0.4), cue(21.2, "sharpener", 0.8),
       cue(22.6, "paper_rustle", 0.25), cue(24.0, "pencil_down", 0.6), cue(25.6, "page_turn", 0.6)],
      music="quiet", role="pain", props=["notebook", "blank sheet", "pencil", "sharpener", "window"],
      accent=["villain"], counter=hud("DAY 1"), seed_shots="1.4-1.5",
      shots=[sh(16.0, "insert", "the desk, top down", "three cuts",
                "notebook straightened, paper squared, pencil sharpened: deliberate, not frantic"),
             sh(24.0, "medium", "him at the desk, the window behind", "push-in 3%",
                "pencil down, notebook open; the blank sheet in front; the smile in the glass")]),
    # ================================================================ ACT II: the studio and the Day 4 relapse
    S("s4", 30.0, 39.0, 2, "studio entrance", "the shared studio's entrance: the noticeboard, day",
      "Day 2. He comes into the shared studio; the noticeboard fills the frame. The flyer: the empty square among the "
      "sample drawings.",
      "therefore", "grey daylight from the studio windows", "neutral", 5, "curious", 4,
      "the scrap sketch, folded into his sketchbook", Q_OTHERS, None,
      [(30.0, "the studio door opens"), (31.4, "the noticeboard"), (34.0, "the flyer, close"),
       (35.6, "the empty square among the samples"), (37.4, "other names pencilled in the other squares")],
      [(30.0, "the door"), (34.0, "the flyer rattles")],
      [cue(30.0, "door_creak", 0.6), cue(30.8, "footstep", 0.5), cue(34.0, "paper_rustle", 0.5)],
      captions=[(32.4, 2.6, "Day 2. The shared studio.")],
      music="beats", role="stakes", props=["noticeboard", "zine flyer", "sketchbook"],
      counter=hud("DAY 2"), seed_shots="2.1-2.2",
      shots=[sh(30.0, "wide", "the entrance and its noticeboard", "pan", "he enters; the board is big in frame"),
             sh(34.0, "insert", "the flyer on the board", "push-in 3%", "the empty square among the samples")]),
    S("s5", 39.0, 48.0, 2, "studio entrance", "a table by the studio entrance",
      "At a table the Imperfect Starter draws a rough line, corrects it and keeps going. Over his shoulder, his "
      "meticulous sketchbook against her rough page. He closes it and heads for the reference nook.",
      "but", "grey daylight", "neutral", 5, "uneasy", 4,
      "his tidy sketchbook against her rough page", Q_HER, Q_OTHERS,
      [(39.0, "the Imperfect Starter draws a rough line"), (40.8, "she corrects it"), (42.2, "and keeps going"),
       (44.0, "his tidy sketchbook, her rough page beyond"), (45.6, "he closes it"),
       (46.6, "he turns to the reference nook")],
      [(39.0, "her pencil"), (45.6, "the sketchbook shuts")],
      [cue(39.0, "pencil", 0.8), cue(40.8, "eraser", 0.4), cue(42.2, "pencil", 0.7), cue(45.6, "book_close", 0.7),
       cue(46.6, "footstep", 0.5)],
      music="beats", role="stakes", props=["the Starter's page", "sketchbook"],
      counter=hud("DAY 2"), seed_shots="2.3-2.4",
      shots=[sh(39.0, "medium", "the Imperfect Starter at her table", "drift", "a rough line, corrected, kept"),
             sh(44.0, "close", "over his shoulder: his sketchbook, her page beyond", "push-in 3%",
                "work against preparation, without his thoughts; he closes it and turns away")]),
    S("s6", 48.0, 58.0, 2, "reference nook", "the studio's reference nook: shelves of art books, a glass cabinet",
      "He opens an art book on a polished illustration of a bird, the same kind he wants to make. Close: the polished "
      "bird, then his rough one. He slides his sketch under the notebook.",
      "therefore", "a dim shelf lamp", "cool", 3, "small", 3,
      "his rough bird beside the polished one, then slid under the notebook", Q_SKETCH, None,
      [(48.0, "he opens an art book"), (50.0, "a polished illustration: a bird"),
       (53.0, "close: the polished bird"), (55.4, "his rough bird beside it"),
       (57.0, "he slides his sketch under the notebook")],
      [(48.0, "pages turning"), (53.0, "a pencil tap")],
      [cue(48.0, "page_turn", 0.7), cue(53.0, "finger_tap", 0.5), cue(57.0, "paper_rustle", 0.4)],
      music="beats", role="grind", props=["art book", "scrap sketch", "notebook"],
      counter=hud("DAY 2"), seed_shots="3.1-3.2",
      shots=[sh(48.0, "medium", "him at the shelves", "push-in 3%", "the art book; the polished bird"),
             sh(53.0, "close", "the polished bird, then his rough one", "hold", "hold until the difference registers")]),
    S("s7", 58.0, 69.0, 2, "reference nook", "the reference nook, the glass cabinet",
      "Reference cards accumulate into neat rows; the notebook fills with diagrams, all of them birds. In the cabinet "
      "glass Tomorrow-Me nods. He picks another card.",
      "therefore", "a dim shelf lamp", "cool", 3, "absorbed", 3,
      "the sketch hidden under the notebook", Q_ENOUGH, None,
      [(58.0, "reference cards slide out"), (60.0, "the cards in rows"), (62.0, "the notebook fills with diagrams"),
       (64.0, "the cabinet glass: Tomorrow-Me"), (65.6, "he nods"), (67.2, "one more card")],
      [(58.0, "card slides"), (64.0, "the hum")],
      [cue(58.0, "card_slide", 0.6), cue(60.0, "card_slide", 0.5), cue(62.0, "pencil", 0.5), cue(64.0, "hum", 0.3),
       cue(67.2, "card_slide", 0.6)],
      music="beats", role="grind", props=["reference cards", "notebook", "cabinet"],
      accent=["villain"], counter=hud("DAY 2"), seed_shots="3.3-3.4",
      shots=[sh(58.0, "insert", "the table, top down", "push-in 3%",
                "cards slide into rows; the notebook fills: all of them birds, the kind he wants to draw"),
             sh(64.0, "medium", "the cabinet glass", "drift", "Tomorrow-Me nods; he picks another card")]),
    S("s8", 69.0, 84.0, 2, "worktable", "the studio's main worktable",
      "The Imperfect Starter's drawing is pinned up behind; the Zine Assembler stacks pages. He sits, lays a clean "
      "sheet down and draws one line, erases it, looks at the cards and rearranges them.",
      "therefore", "the worktable's hanging lamp", "neutral", 4, "stalled", 3,
      "a clean sheet, one line, erased", Q_KEEP, Q_ENOUGH,
      [(69.0, "the worktable: the Starter's drawing pinned up"), (71.6, "the Zine Assembler stacks pages"),
       (74.0, "he sits, a clean sheet down"), (75.6, "one line"), (79.0, "he erases it"),
       (80.6, "he looks at the cards"), (82.0, "and rearranges them")],
      [(74.0, "the chair"), (75.6, "the pencil"), (79.0, "the eraser")],
      [cue(69.0, "pencil", 0.4), cue(71.6, "paper_slap", 0.4), cue(74.0, "chair_creak", 0.6), cue(75.6, "pencil", 0.8),
       cue(79.0, "eraser", 0.8), cue(82.0, "card_slide", 0.5)],
      music="beats", role="dip-fix", props=["worktable", "clean sheet", "pencil", "eraser", "reference cards"],
      counter=hud("DAY 2", steps=[(75.6, dict(value="1")), (79.0, dict(value="0"))]), seed_shots="4.1-4.3",
      shots=[sh(69.0, "wide", "the worktable, both of them working", "pan",
                "the Starter's drawing recognisable behind; the Assembler preparing pages"),
             sh(74.0, "close", "him sitting, the sheet down", "push-in 3%", "one line"),
             sh(79.0, "insert", "the sheet", "push-in 3%", "the line erased; the cards rearranged")]),
    S("s9", 84.0, 93.0, 2, "worktable", "the worktable, the empty chair beside him",
      "Tomorrow-Me appears in the empty chair beside him, crimson slippers, and sets a notebook on the table. He opens "
      "the notebook instead of drawing. Tomorrow-Me settles back.",
      "but", "the worktable's hanging lamp", "neutral", 4, "settled", 3,
      "the sketch under the notebooks in his bag", Q_NOTEBOOK, None,
      [(84.0, "Tomorrow-Me in the empty chair, crimson slippers"), (86.0, "he sets a notebook on the table"),
       (89.0, "he opens the notebook"), (91.0, "Tomorrow-Me settles back")],
      [(84.0, "the chair creaks"), (86.0, "the notebook lands")],
      [cue(84.0, "chair_creak", 0.5), cue(84.6, "slipper", 0.4), cue(86.0, "notebook_tap", 0.8),
       cue(89.0, "page_turn", 0.6)],
      villain=[(86.6, 2.6, LINE)],
      music="beats", role="dip-fix", props=["notebook", "empty chair", "worktable"],
      accent=["villain"], counter=hud("DAY 2"), seed_shots="4.4-4.5",
      shots=[sh(84.0, "medium", "the empty chair beside him", "drift",
                "Tomorrow-Me sits down like a friend: slippers, the notebook placed; not a monster reveal"),
             sh(89.0, "close", "him", "push-in 3%", "he opens the notebook; Tomorrow-Me settles back")]),
    S("s10", 93.0, 97.0, 2, "worktable", "the noticeboard calendar",
      "The calendar on the noticeboard: days pass, DAY 3 circled, crossed off, the page turns.",
      "therefore", "grey daylight", "cool", 3, "drifting", 3,
      "the sketch buried in his bag", Q_DEADLINE, None,
      [(93.0, "the calendar: days pass"), (94.4, "DAY 3 circled, crossed off"), (96.0, "the page turns")],
      [(93.0, "page turns"), (96.0, "a firm paper flick")],
      [cue(93.0, "page_turn", 0.6), cue(94.0, "page_turn", 0.6), cue(94.4, "pencil", 0.7), cue(96.0, "paper_slap", 0.8)],
      captions=[(93.4, 2.6, "Day 3. The deadline.")],
      music="tired", role="pain", props=["calendar", "noticeboard"],
      counter=hud("DAY 3"), seed_shots="5.1",
      shots=[sh(93.0, "insert", "the noticeboard calendar", "push-in 3%",
                "three page turns; DAY 3 circled and crossed off: the deadline must be seen to expire")]),
    S("s11", 97.0, 106.0, 2, "worktable", "the binding press at the end of the worktable",
      "The Zine Assembler binds the first edition; the Imperfect Starter's bird is in an open copy; it closes; a "
      "stack forms.",
      "therefore", "grey daylight", "cool", 3, "shut out", 2,
      "the sketch buried in his bag", Q_ROOM, Q_DEADLINE,
      [(97.0, "the Assembler at the binding press"), (99.4, "the Starter's bird inside an open copy"),
       (102.4, "the copy closes"), (104.0, "the stack forms: EDITION #1")],
      [(97.0, "the binding press"), (102.4, "a booklet closes")],
      [cue(97.0, "binding_press", 0.8), cue(102.4, "book_close", 0.8), cue(104.0, "paper_slap", 0.5)],
      captions=[(103.0, 3.0, "Day 4. Edition #1 is out.")],
      music="tired", role="pain", props=["binding press", "edition #1"],
      counter=hud("DAY 4"), seed_shots="5.2",
      shots=[sh(97.0, "close", "the Assembler's hands at the binding press", "push-in 3%",
                "edition #1 bound; the Starter's bird visible in an open copy; the stack")]),
    S("s12", 106.0, 113.0, 2, "worktable", "the worktable, edition #1 stacked",
      "Day 4: he arrives with a bag full of preparation, sees the finished copies and the contribution space, now "
      "closed. He stops.",
      "but", "grey daylight", "cool", 3, "too late", 2,
      "the sketch buried in his bag", Q_LEFT, [Q_ROOM, Q_SQUARE],
      [(106.0, "relapse: he arrives on Day 4 with a bag full of preparation"),
       (108.6, "the contribution space: CLOSED"), (110.6, "he stops")],
      [(106.0, "footsteps"), (110.6, "his footsteps stop")],
      [cue(106.0, "footstep", 0.6), cue(107.0, "footstep", 0.6), cue(108.0, "footstep", 0.5)],
      music="tired", role="pain", props=["edition #1", "his bag", "noticeboard"],
      counter=hud("DAY 4"), seed_shots="5.3",
      shots=[sh(106.0, "wide", "the worktable, edition #1 stacked", "push-in 6%",
                "he arrives; the closed square; he stops; the room goes quieter")]),
    S("s13", 113.0, 124.0, 2, "worktable", "the worktable, his bag",
      "Overhead: he opens his bag. Notebooks and reference cards come out, more and more; at the bottom, the original "
      "scrap sketch. Hold. His face. The Zine Assembler sets a blank sheet beside his seat. He sits.",
      "therefore", "grey daylight, fading", "cool", 2, "empty", 1,
      "the scrap sketch found at the bottom of the bag", Q_OLD, [Q_SKETCH, Q_NOTEBOOK, Q_LEFT],
      [(113.0, "overhead: he opens his bag"), (114.4, "notebooks come out"), (115.8, "reference cards, more"),
       (117.6, "at the bottom: the scrap sketch"), (119.0, "he lifts it"), (120.0, "his face"),
       (121.6, "the Assembler sets a blank sheet by his seat"), (123.0, "he sits")],
      [(113.0, "the zip"), (117.6, "the paper rustle stops: silence"), (121.6, "a sheet set down")],
      [cue(113.0, "zipper", 0.8), cue(114.4, "notebook_tap", 0.5), cue(115.8, "card_slide", 0.5),
       cue(117.6, "paper_rustle", 0.5), cue(121.6, "paper_rustle", 0.4), cue(123.0, "chair_creak", 0.5)],
      music="silent", role="rock-bottom", props=["his bag", "notebooks", "reference cards", "scrap sketch",
                                                 "blank sheet"],
      counter=hud("DAY 4"), share=True, seed_shots="5.4-5.5",
      shots=[sh(113.0, "insert", "his bag, top down", "slow push-in 3%",
                "do not rush: the audience finds the sketch with him (7 s)"),
             sh(120.0, "close", "his face, then the seat beside him", "push-in 3%",
                "the Assembler's blank sheet; he sits")]),
    # ================================================================ ACT III: the resistance (seed scenes 6-7)
    S("s14", 124.0, 140.0, 3, "worktable", "the worktable, late afternoon",
      "Overhead: the old sketch beside the blank sheet. He begins: one rough line. His hand goes to the eraser; "
      "Tomorrow-Me slides a fresh sheet over the flawed mark, then sets a notebook beside it. He studies the tempting "
      "clean beginning.",
      "but", "the worktable lamp", "neutral", 4, "unsteady", 5,
      "the sketch beside the blank sheet: the model for the line", Q_ERASE, Q_OLD,
      [(124.0, "the sketch beside the blank sheet"), (126.4, "he begins"), (128.0, "one rough line"),
       (130.0, "his hand reaches for the eraser"), (131.4, "Tomorrow-Me slides a fresh sheet over the mark"),
       (135.0, "the notebook placed beside it"), (137.0, "he studies the clean beginning")],
      [(126.4, "pencil on paper, close and dry"), (131.4, "the paper slide; the pencil stops"),
       (135.0, "the notebook taps the table")],
      [cue(126.4, "pencil", 0.9), cue(128.0, "pencil", 0.8), cue(131.4, "paper_rustle", 0.7),
       cue(135.0, "notebook_tap", 0.7)],
      villain=[(132.0, 2.6, "start fresh.")],
      music="quiet", role="turn", props=["scrap sketch", "blank sheet", "pencil", "eraser", "fresh sheet",
                                         "notebook"],
      accent=["villain"], counter=hud("DAY 4", steps=[(128.0, dict(value="1"))]), seed_shots="6.1-6.3",
      shots=[sh(124.0, "insert", "the table, top down: sketch and blank sheet", "push-in 2%", "one rough line"),
             sh(130.0, "close", "his hand", "push-in 3%", "the eraser; the fresh sheet slides over the mark"),
             sh(135.0, "close", "him and Tomorrow-Me at the table", "drift", "the notebook; the clean beginning")]),
    S("s15", 140.0, 151.0, 3, "worktable", "the worktable",
      "He pulls the fresh sheet away, picks up the eraser and holds it over the flawed line. A pause. He puts it down. "
      "Tomorrow-Me pushes it closer again. He draws past the flawed mark.",
      "but", "the worktable lamp", "neutral", 5, "the choice", 8,
      "the sketch, the flawed line, the eraser put down", Q_FINISH, [Q_ERASE, Q_FIRST, Q_KEEP],
      [(140.0, "he pulls the fresh sheet away"), (141.6, "picks up the eraser"), (143.0, "holds it over the line"),
       (146.0, "he puts it down"), (147.4, "Tomorrow-Me pushes it closer"), (149.0, "he draws past the mark")],
      [(141.6, "the eraser lifted; near silence"), (146.0, "the eraser set down"), (147.4, "the eraser slides"),
       (149.0, "the pencil resumes")],
      [cue(140.0, "paper_rustle", 0.6), cue(141.6, "pencil_down", 0.3), cue(146.0, "pencil_down", 0.6),
       cue(147.4, "eraser_slide", 0.6), cue(149.0, "pencil", 1.0)],
      music="silent", role="fight", props=["flawed line", "eraser", "fresh sheet", "pencil"],
      accent=["villain"], counter=hud("DAY 4", "1", steps=[(149.0, dict(value="2"))]), seed_shots="6.4-6.5",
      shots=[sh(140.0, "insert", "the line, the eraser over it", "push-in 2%",
                "the decisive action: picked up, held, considered; no fast cuts"),
             sh(146.0, "close", "his hand and Tomorrow-Me's", "push-in 3%", "down; pushed back; he draws past it")]),
    S("s16", 151.0, 159.0, 3, "worktable", "the worktable, evening",
      "The light moves across the paper: time passes. The final details. The simple illustration is complete; "
      "Tomorrow-Me's glow dims and his smirk flattens.",
      "therefore", "the lamp, evening", "neutral", 6, "quiet, done", 6,
      "the finished page beside the sketch", None, Q_FINISH,
      [(151.0, "the light moves across the paper"), (153.0, "the last details"), (155.0, "the page complete"),
       (156.6, "Tomorrow-Me's glow dims"), (158.0, "the pencil lifts")],
      [(151.0, "a musical transition"), (158.0, "the pencil lifted")],
      [cue(153.0, "pencil", 0.8), cue(155.0, "pencil", 0.6), cue(158.0, "pencil_down", 0.5)],
      captions=[(151.4, 2.6, "Three hours later.")],
      music="open", role="payoff", props=["finished illustration", "scrap sketch", "pencil"],
      counter=hud("DAY 4", "2", steps=[(153.0, dict(value="14")), (155.0, dict(value="37"))]), seed_shots="6.6-6.7",
      shots=[sh(151.0, "insert", "the paper", "hold", "the light shifts across it"),
             sh(153.0, "close", "him and the finished page", "push-in 3%",
                "the last strokes; Tomorrow-Me's glow dims")]),
    S("s17", 159.0, 167.0, 3, "display", "the studio's community display area",
      "Edition #1 stacked on the shelf; the #2 folder beside it. He comes in with the finished page and looks at "
      "edition one, then his page.",
      "therefore", "the display's shelf light", "neutral", 5, "weighing it", 5,
      "the finished page in his hands", Q_WHERE, None,
      [(159.0, "edition #1 on the shelf; the #2 folder"), (163.0, "he comes in with the page"),
       (164.6, "edition one, then his page")],
      [(163.0, "footsteps")],
      [cue(163.0, "footstep", 0.5), cue(164.6, "paper_rustle", 0.4)],
      captions=[(159.4, 2.6, "Edition #2. Open.")],
      music="open", role="payoff", props=["edition #1", "#2 folder", "finished illustration"],
      counter=hud("DAY 4", "37"), seed_shots="7.1-7.2",
      shots=[sh(159.0, "wide", "the display area", "drift", "#1 stack and #2 folder: two different, readable looks"),
             sh(163.0, "medium", "him coming in with the page", "push-in 3%", "#1, then his page")]),
    S("s18", 167.0, 175.0, 3, "display", "the display area, the cabinet glass",
      "He puts the page in the #2 folder; the Zine Assembler makes room. Tomorrow-Me recedes into the display "
      "cabinet's glass. He steps back.",
      "therefore", "the display's shelf light", "neutral", 5, "accepting", 5,
      "the finished page into the #2 folder", None, [Q_WHERE, Q_HER],
      [(167.0, "the page goes into #2"), (169.0, "the Assembler makes room"),
       (171.0, "the cabinet glass: Tomorrow-Me recedes"), (173.4, "he steps back")],
      [(167.0, "paper into the folder"), (171.0, "the hum fades")],
      [cue(167.0, "paper_slap", 0.6), cue(171.0, "hum", 0.2), cue(173.4, "footstep", 0.4)],
      music="open", role="payoff", props=["#2 folder", "finished illustration", "display cabinet"],
      counter=hud("DAY 4", "37"), seed_shots="7.3-7.4",
      shots=[sh(167.0, "close", "the #2 folder", "push-in 3%", "the page goes in, once; the Assembler makes room"),
             sh(171.0, "medium", "the display cabinet glass", "drift", "Tomorrow-Me recedes; he steps back")]),
    # ================================================================ ACT IV: the sunrise (seed scene 8)
    S("s19", 175.0, 190.0, 4, "bedroom", "his bedroom desk, sunrise",
      "His imperfect desk; the old sketch pinned up. No preparation. He takes a fresh sheet; the pencil hovers; "
      "Tomorrow-Me faint in the window. The first rough mark, and he keeps going: no erasing, no rearranging. The "
      "camera pulls back as warm sunrise comes in. Cut to black.",
      "therefore", "sunrise through the window (gold)", "warm", 7, "beginning", 5,
      "the sketch pinned at the desk; a fresh sheet", None, None,
      [(175.0, "his imperfect desk, the sketch pinned up"), (177.4, "no preparation"),
       (179.0, "a fresh sheet"), (180.6, "the pencil hovers"), (181.6, "Tomorrow-Me, faint in the window"),
       (183.0, "the first rough mark"), (184.6, "he keeps going"), (187.0, "the pull-back: sunrise")],
      [(179.0, "a fresh sheet"), (183.0, "a clear pencil stroke"), (189.4, "the last stroke into silence")],
      [cue(179.0, "paper_rustle", 0.6), cue(180.6, "pencil", 0.3), cue(183.0, "pencil", 0.9),
       cue(185.0, "pencil", 0.7), cue(189.4, "pencil", 0.4)],
      captions=[(175.4, 2.6, "Day 5. 6:12 a.m.")],
      music="warm", role="payoff", props=["desk", "scrap sketch", "fresh sheet", "pencil", "window"],
      ambience=["birdsong", "room_tone"], counter=hud("DAY 5", "0", steps=[(183.0, dict(value="1"))]),
      seed_shots="8.1-8.4",
      shots=[sh(175.0, "wide", "the bedroom desk at sunrise", "push-in 3%", "the imperfect desk; no montage"),
             sh(179.0, "close", "his hand, a fresh sheet", "push-in 3%", "the pencil hovers; the faint reflection"),
             sh(183.0, "insert", "the pencil on the paper", "push-in 3%", "the first rough mark; he keeps going"),
             sh(187.0, "medium", "the room", "pull-out 4%", "warm sunrise; not a celebration; cut to black")]),
    S("s20", 190.0, 196.0, 4, "endcard", "end card: the desk, a fresh sheet",
      "End card (the CTA): the desk top down at sunrise, a fresh sheet slides in beside the old sketch; the question; "
      "'Tell us in the comments.'; the SUBSCRIBE button lands and settles.",
      "therefore", "sunrise (gold)", "warm", 6, "open", 5,
      "the old sketch and a fresh sheet", None, None,
      [(190.0, "end card: a fresh sheet slides in"), (190.6, "the question"), (191.9, "tell us in the comments"),
       (192.9, "the subscribe button")],
      [(190.5, "the sheet slides in"), (192.9, "the button")],
      [cue(190.5, "paper_rustle", 0.7), cue(192.9, "click", 0.45)],
      captions=[(190.6, 5.2, "What are you still getting ready to start?", dict(y=420, size=84)),
                (191.9, 3.9, "Tell us in the comments.", dict(y=580))],
      music="warm", role="mirror", props=["scrap sketch", "fresh sheet"], ambience=["birdsong", "room_tone"],
      comment=True, seed_shots="end card",
      shots=[sh(190.0, "wide", "the desk, top down", "slow push-in 3%", "end card")]),
]
scenes[3]["title_overlay"] = dict(t=30.0, dur=2.0)          # the title rides the studio's establishing shot

tl = dict(
    title="CLEAN SHEET", film_id="clean-sheet", look="line", fps=30, gamma=0.82, grain=0.0, boil=False,
    silent_film=True,
    gate_waivers=["stat"],          # the director's storyboard has no stat card; LINES KEPT carries the cost (STOP B)
    promise="An illustrator spends the days before a zine deadline getting ready to draw instead of drawing, while a "
            "smug double of himself keeps offering a clean start tomorrow.",
    logline="An illustrator with one empty square to fill in a community zine prepares instead of drawing, until the "
            "first edition is printed without him; with his buried first sketch in front of him, he has to choose "
            "between a fresh clean sheet and the flawed line he already made.",
    want="a perfect page in the zine", need="an imperfect page that exists",
    lie="if I'm ready enough, the first line will come out right",
    thesis_line=dict(text="Getting ready felt safer than starting badly.", t=184.0, dur=5.0, y=930),
    hook_type="the goal in second one: the zine flyer slides in beside his rough sketch, one empty square, due Day 3",
    loop_or_bridge=dict(type="mirror", note="Opening: a pencil raised over a clean sheet, then put down. End: a pencil "
                                            "on a fresh sheet, and the first rough mark stays."),
    total_seconds=196.0, biggest_hit=140.0,
    attempts=[
        dict(t=24.0, what="the pencil up over the clean sheet, at home",
             fails_how="never touches the paper: he puts the pencil down and opens the notebook to plan"),
        dict(t=75.6, what="one line on a clean sheet at the worktable",
             fails_how="drawn, then erased at once; he rearranges the reference cards instead"),
        dict(t=106.0, what="he arrives on Day 4 with a bag full of preparation",
             fails_how="too late: edition #1 is bound and the square is closed")],
    cast=dict(hero="TeeHero in the channel's blue tee (no curl: the LINE hero)",
              villain="Tomorrow-Me (the Double): reflections in s2, s3, s7, s18, s19; in the room in s9, s14, s15, s16",
              starter="the Imperfect Starter: a TeeHero in an olive tee, always drawing",
              assembler="the Zine Assembler: a TeeHero in a rose-brown apron, pages, press and folders"),
    villain="Tomorrow-Me: 'start fresh tomorrow.' (s2, s9), 'start fresh.' (s14); glow dims in s16",
    scenes=scenes,
)
(HERE / "timeline.json").write_text(json.dumps(tl, indent=1), encoding="utf-8")
print("wrote timeline.json:", len(scenes), "scenes,", tl["total_seconds"], "s")
