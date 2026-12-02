"""Builds five-more-minutes/timeline.json from a compact plan (direction A, one morning)."""
import json, sys
from pathlib import Path

OUT = Path(sys.argv[1])

# Each scene: id, start, end, act, link, role, music, emotion, intensity, brightness, temp, light, device,
# open, close, beat, hud(value[,day]), shots [(t,size,move,note)], caps [(t,text)], vill [(t,text)],
# events [(t,what)], cues [(t,sfx,gain)], props, extra
S = []
def sc(**k): S.append(k)

DAY = "TUESDAY"
sc(id="s1", start=0.0, end=11.6, act=1, link="start", role="hook", music="quiet", emotion="cosy, caught",
   intensity=4, brightness=3, temp="neutral", light="the bedside lamp (warm-white, kept low)",
   device="three crossed-out notes on the wall above the bed",
   open="Will he get up this time?", close=None,
   beat="Cold open. 6:40: the twin bells of the wind-up clock shudder; a cloud of soft circles with sleepy eyes "
        "pushes out of them and puffs into Tomorrow-Me. His flat right palm slaps the plate twice; his thumb rolls "
        "the knob ten minutes on; a crimson ripple runs over him under the blanket. Title card.",
   hud=("6:40", DAY),
   shots=[(0.0, "insert", "push-in 3%", "the bells shudder: the habit's trigger"),
          (3.5, "close", "push-in 2%", "the flat palm, twice: the habit itself"),
          (6.6, "medium", "push-in 2%", "the ripple over his body: the reward"),
          (10.0, "wide", "fade", "title card FIVE MORE MINUTES over the dark room")],
   caps=[(0.3, "Tuesday. 6:40 a.m."), (3.6, "Two slaps. Snooze."), (6.7, "Alarm moved: 6:50.")],
   vill=[(1.0, "five more minutes.")],
   events=[(0.1, "the bells shudder"), (0.6, "a cloud of soft circles pushes out of the bells"),
           (1.6, "the cloud puffs into Tomorrow-Me"), (3.8, "the first slap"), (4.2, "the second slap"),
           (6.8, "a crimson ripple over his body"), (7.4, "his thumb rolls the knob"), (8.7, "the grey pool by the door shrinks"), (10.0, "title card")],
   cues=[(0.05, "tick", 0.35), (0.15, "phone_buzz", 0.5), (3.8, "thud", 0.4), (4.2, "thud", 0.4),
         (6.8, "exhale", 0.4), (7.4, "click", 0.35), (10.0, "tick", 0.35)],
   props=["wind-up clock (twin bells, winding key)", "blanket", "bedside lamp", "notes x3"])

sc(id="s2", start=11.6, end=21.0, act=1, link="therefore", role="stakes", music="quiet", emotion="settled",
   intensity=4, brightness=3, temp="neutral", light="the bedside lamp",
   device="three old notes: 6:30, 6:20, 6:15, each crossed out; the oldest half behind the lamp shade",
   open="Will he ever lift those shoes?", close=None,
   beat="The narrow Lisbon room: cement tiles, the roller shutter, a finisher's bib pinned straight by the window, "
        "three crossed-out notes, and by the door the running shoes in a bow, a small shadow under them.",
   hud=("6:50", DAY),
   shots=[(11.6, "wide", "push-in 3%", "the whole room: bed, notes, bib, door, the shoes"),
          (14.8, "insert", "slow pan right", "the crossed-out times, earliest last"),
          (18.0, "close", "push-in 2%", "the shoes in their bow; the small shadow")],
   caps=[(11.9, "His last race, pinned up."), (15.0, "Old promises. Earlier alarms."), (18.2, "His shoes, by the door.")],
   vill=[],
   events=[(11.7, "the room: bib, shutter, tiles"), (13.2, "the bib, pinned straight"),
           (15.0, "the crossed-out notes"), (16.6, "the oldest note behind the lamp shade"),
           (18.2, "the shoes in a bow"), (19.8, "the small shadow under them")],
   cues=[(11.6, "room_tone", 0.3), (15.0, "paper_rustle", 0.3), (18.2, "tick", 0.3)],
   props=["bib", "notes x3", "running shoes", "roller shutter"])

sc(id="s3", start=21.0, end=31.0, act=1, link="but", role="pain", music="quiet", emotion="dread",
   intensity=3, brightness=3, temp="cool", light="the lamp; a slate strip of dawn through the shutter gap",
   device="a strip of dawn slides along the wall past the notes",
   open="What does the shadow by the door want?", close="Will he get up this time?",
   beat="Attempt 1. A slate strip of dawn slides across the wall past the notes. His bare foot slides out onto the "
        "cold tile toward the shoes; a grey pool spreads from the shoes' shadow and reaches his toes; the foot "
        "goes back under the blanket.",
   hud=("6:50", DAY),
   shots=[(21.0, "medium", "push-in 2%", "the dawn strip moving across the notes"),
          (24.2, "insert", "static drift", "his foot on the tile; the pool coming"),
          (27.6, "close", "push-in 3%", "his brows as the foot retreats")],
   caps=[(21.3, "Dawn crosses the wall."), (24.4, "One foot on the tile."), (27.8, "The shadow reaches his toes.")],
   vill=[],
   events=[(21.2, "the slate strip of dawn starts moving"), (23.0, "the strip passes the notes"),
           (24.4, "his foot touches the tile"), (25.8, "the grey pool spreads from the shoes"),
           (27.0, "the pool touches his toes"), (27.8, "the foot goes back under"), (28.9, "his brows drop")],
   cues=[(21.2, "whoosh", 0.3), (24.4, "footstep", 0.35), (26.0, "fear_drone", 0.3), (27.8, "breath", 0.35)],
   props=["notes x3", "running shoes", "grey pool", "blanket"])

sc(id="s4", start=31.0, end=42.0, act=1, link="therefore", role="grind", music="beats", emotion="smug",
   intensity=5, brightness=3, temp="neutral", light="the lamp",
   device="a fourth note, 6:00, pressed one hand nearer the door",
   open="Will the earlier alarm work?", close="What does the shadow by the door want?",
   beat="Instead he writes tomorrow's time on a fresh note, 6:00, and presses it on the wall one hand further "
        "toward the door, slow and smug. Tomorrow-Me drifts up from the bells, whispers, and thins back into circles. The pool shrinks back.",
   hud=("6:50", DAY),
   shots=[(31.0, "insert", "push-in 3%", "the pen writes 6:00"),
          (34.4, "medium", "push-in 2%", "he leans to press it a hand further"),
          (37.8, "close", "push-in 2%", "his smug face; Tomorrow-Me fades in behind him, whispers, fades")],
   caps=[(31.3, "Tomorrow's alarm: 6:00."), (34.6, "Each note, one hand closer."), (38.0, "He settles back.")],
   vill=[(38.6, "tomorrow you'll be early.")],
   events=[(31.2, "pen on a fresh note"), (32.6, "6:00 written"), (34.6, "he presses it on the wall"),
           (36.0, "four notes now"), (38.0, "he sinks back"), (39.6, "the pool shrinks back"), (40.8, "Tomorrow-Me dissolves into the bells")],
   cues=[(31.2, "pencil", 0.4), (34.6, "paper_slap", 0.4), (38.0, "exhale", 0.35)],
   props=["notepad", "pen", "notes x4"])

sc(id="s5", start=42.0, end=54.0, act=1, link="but", role="grind", music="beats", emotion="routine",
   intensity=4, brightness=3, temp="neutral", light="the lamp; the dawn strip",
   device="a fifth note, 5:45, another hand nearer the door",
   open="How far will the notes go?", close="Will the earlier alarm work?",
   beat="6:50: the bells again; the cloud puffs into Tomorrow-Me, whispers, and is gone with the slaps. Two faster slaps. The ripple is shorter and the pool "
        "comes back wider across the tiles. Another note: 5:45, a hand further on.",
   hud=("6:50", DAY),
   shots=[(42.0, "close", "push-in 2%", "the bells and his hand already rising"),
          (45.4, "wide", "push-in 3%", "the pool wider across the tiles"),
          (48.8, "medium", "push-in 2%", "a shorter ripple"),
          (51.4, "insert", "static drift", "the fifth note: 5:45")],
   caps=[(42.3, "6:50. Again."), (45.5, "Two quicker slaps."), (48.8, "The glow fades sooner."),
         (51.5, "Note five: 5:45.")],
   vill=[(42.8, "five more minutes.")],
   events=[(42.2, "the bells shudder"), (43.0, "the cloud"), (45.6, "two quick slaps"),
           (47.0, "the pool wider"), (48.9, "a shorter ripple"), (51.5, "note five, a hand further")],
   cues=[(42.2, "phone_buzz", 0.5), (45.6, "thud", 0.4), (45.9, "thud", 0.4), (49.0, "exhale", 0.3),
         (51.5, "paper_slap", 0.4)],
   props=["wind-up clock", "notes x5", "grey pool"])

sc(id="s6", start=54.0, end=66.0, act=1, link="but", role="pain", music="quiet", emotion="exposed",
   intensity=3, brightness=3, temp="cool", light="the lamp; the dawn strip; the street through the shutter gap",
   device="a sixth note, 5:30, at the edge of his reach",
   open="Will the runner outside move him?", close="How far will the notes go?",
   beat="Attempt 2. 7:00: slap, slap, neat as a ritual. Through the shutter gap a hooded runner passes. He sits up, "
        "eyes on the shoes. Tomorrow-Me seeps out of the bells at his shoulder (the street would see how slow he's "
        "got) and thins away as he picks up the pen. He writes a note instead, 5:30, "
        "and stretches to press it.",
   hud=("7:00", DAY),
   shots=[(54.0, "insert", "push-in 2%", "slap, slap: neat"),
          (57.2, "wide", "slow pan", "the shutter gap: the runner crosses (parallax layers)"),
          (60.4, "medium", "push-in 2%", "he sits up; Tomorrow-Me seeps in at his shoulder"),
          (63.4, "close", "push-in 3%", "his hand writes instead")],
   caps=[(54.3, "7:00. Slap, slap."), (57.4, "A runner passes outside."), (60.5, "He sits up."),
         (63.4, "He writes a note instead.")],
   vill=[(61.0, "they'll see how slow.")],
   events=[(54.2, "slap, slap"), (57.4, "a hooded runner in the shutter gap"), (59.0, "the runner gone"), (62.8, "Tomorrow-Me thins away as he picks up the pen"),
           (60.5, "he sits up, eyes on the shoes"), (63.5, "pen instead of shoes"), (65.0, "note six, 5:30")],
   cues=[(54.2, "thud", 0.4), (54.5, "thud", 0.4), (57.4, "footstep", 0.4), (58.0, "footstep", 0.35),
         (61.0, "fear_drone", 0.3), (63.5, "pencil", 0.4), (65.0, "paper_slap", 0.4)],
   props=["wind-up clock", "notes x6", "roller shutter", "notepad", "pen"])

sc(id="s7", start=66.0, end=78.0, act=2, link="therefore", role="dip-fix", music="warm", emotion="false victory",
   intensity=6, brightness=4, temp="neutral", light="the lamp",
   device="the seventh note, 4:30, written big, at the far edge of his reach",
   open="Will the big promise hold?", close="Will the runner outside move him?",
   beat="The false Day 1. He rolls the knob a full hour, 8:00, and writes the grandest promise yet: 4:30, big. He "
        "stretches half out of bed to press it near the doorframe. The biggest ripple he has ever felt; he sinks.",
   hud=("8:00", DAY),
   shots=[(66.0, "insert", "push-in 3%", "the knob rolls a full hour"),
          (69.2, "close", "push-in 2%", "4:30, big letters"),
          (72.4, "wide", "push-in 3%", "his long stretch; the row of seven notes"),
          (75.4, "close", "push-in 2%", "the biggest ripple; he sinks, smiling")],
   caps=[(66.3, "A full hour more."), (69.4, "Tomorrow: 4:30."), (72.5, "The furthest note yet."),
         (75.5, "He sinks deep.")],
   vill=[(70.0, "you've earned it.")],
   events=[(66.2, "the knob rolls: 8:00"), (69.4, "4:30 written big"), (72.6, "the long stretch"),
           (74.0, "seven notes in a row"), (75.6, "the biggest ripple")],
   cues=[(66.2, "click", 0.4), (69.4, "pencil", 0.4), (72.6, "paper_slap", 0.45), (75.6, "shimmer", 0.35)],
   props=["wind-up clock", "notepad", "pen", "notes x7"])

sc(id="s8", start=78.0, end=88.0, act=2, link="but", role="rock-bottom", music="tired", emotion="unaware",
   intensity=3, brightness=2, temp="cool", light="the lamp, dimming; the dawn strip",
   device="the clock's spring runs down mid-shudder",
   open="Who will wake him now?", close="Will the big promise hold?",
   beat="The relapse. 8:00: the bells start, then the spring runs down mid-shudder. The cloud sags and comes "
        "apart; no ghost rises. Nothing is left to call him. He sleeps.",
   hud=("8:00", DAY),
   shots=[(78.0, "insert", "push-in 2%", "a weak shudder, slowing"),
          (81.4, "close", "push-in 2%", "the cloud sags apart: no ghost this time"),
          (84.6, "medium", "push-in 2%", "him asleep, the dead clock beside him")],
   caps=[(78.3, "8:00. The bells start."), (81.4, "The spring runs out."), (84.6, "Nothing calls him.")],
   vill=[],
   events=[(78.2, "the bells shudder weakly"), (79.6, "relapse: the spring runs down; the alarm dies"),
           (81.5, "the cloud sags"), (83.0, "the last circles fade"), (84.7, "he sleeps")],
   cues=[(78.2, "phone_buzz", 0.35), (79.6, "tick", 0.3), (81.5, "exhale", 0.3), (84.7, "breath", 0.3)],
   props=["wind-up clock", "notes x7"])

sc(id="s9", start=88.0, end=95.0, act=2, link="therefore", role="grind", music="tired", emotion="lost hours",
   intensity=2, brightness=2, temp="cool", light="the strip of dawn, leaving; daylight in the shutter gap",
   device="the light strip leaves the wall; the notes go dark",
   open="How long will he sleep?", close=None,
   beat="Time passes. The light strip slides off the wall. In the shutter gap, runners' legs pass, then fewer, then "
        "van wheels. He sleeps through all of it.",
   hud=("DEAD", DAY),
   shots=[(88.0, "wide", "time-lapse push 3%", "the strip slides off the wall"),
          (91.4, "insert", "static drift", "the shutter gap: legs, then van wheels"),
          ],
   caps=[(88.3, "The light leaves the wall."), (91.5, "Runners. Then vans.")],
   vill=[],
   events=[(88.2, "the strip slides off"), (90.0, "the notes go dark"), (91.5, "runners' legs"),
           (93.0, "van wheels")],
   cues=[(88.2, "whoosh", 0.3), (91.5, "footstep", 0.3), (93.0, "street_air", 0.35)],
   props=["notes x7", "roller shutter"])

sc(id="s10", start=99.0, end=109.0, act=2, link="therefore", role="stakes", music="tired", emotion="ash",
   intensity=2, brightness=2, temp="cool", light="a hard white strip of late-morning light through the shutter",
   device="the dead clock; the grey pool up the doorframe",
   open="What is left of the morning?", close=["Who will wake him now?", "How long will he sleep?"],
   beat="He wakes ash-grey in white late-morning light. A double slap on the dead clock: no ripple. The grey pool "
        "has climbed the doorframe.",
   hud=("DEAD", "TUESDAY, LATE"),
   shots=[(99.0, "close", "push-in 2%", "his eyes open"),
          (102.2, "insert", "static drift", "slap, slap on the dead clock: nothing"),
          (105.6, "wide", "push-in 3%", "the pool up the doorframe")],
   caps=[(99.3, "Late morning."), (102.3, "Slap, slap. Nothing."), (105.7, "The shadow climbs the door.")],
   vill=[],
   events=[(99.2, "his eyes open"), (100.6, "white late light"), (102.4, "slap, slap"), (103.5, "no ripple"),
           (105.7, "the pool up the doorframe")],
   cues=[(99.2, "breath", 0.35), (102.4, "thud", 0.4), (102.8, "thud", 0.4), (105.7, "fear_drone", 0.35)],
   props=["wind-up clock (dead)", "notes x7", "grey pool", "running shoes"])

sc(id="s11", start=109.0, end=115.0, act=2, link="therefore", role="stakes", music="silent", emotion="counted",
   intensity=2, brightness=2, temp="cool", light="the room dimmed under the stat card",
   device="seven notes, one run never started",
   open="Will he write an eighth?", close="What is left of the morning?",
   beat="The stat card over the dimmed room: two white lines, 7 PROMISES / 0 KILOMETRES.",
   hud=("DEAD", "TUESDAY, LATE"),
   shots=[(109.0, "medium", "slow push 2%", "the notes row, dimmed, under the card"),
          (112.0, "close", "push-in 2%", "his face; the card fades")],
   caps=[],
   vill=[],
   events=[(109.2, "stat: 7 PROMISES"), (110.6, "stat: = 0 KILOMETRES"), (112.1, "his face"),
           (113.6, "the room returns")],
   cues=[(109.2, "thud", 0.35), (111.0, "heartbeat", 0.3)],
   props=["notes x7"])

sc(id="s12", start=117.0, end=127.0, act=3, link="but", role="fight", music="quiet", emotion="itchy",
   intensity=2, brightness=2, temp="cool", light="the white strip",
   device="the winding key; a fresh note, 4:00",
   open="Can the habit still save the morning?", close="Will he write an eighth?",
   beat="Twice he reaches for the winding key and puts it back. Tomorrow-Me seeps up from the dead bells, "
        "whispers wind it, start tomorrow, and fades. Instead he writes the next note: 4:00.",
   hud=("DEAD", "TUESDAY, LATE"),
   shots=[(117.0, "insert", "push-in 2%", "his hand at the key"),
          (120.4, "close", "push-in 2%", "he puts it back; Tomorrow-Me fades off him"),
          (123.8, "insert", "push-in 3%", "4:00 on a fresh note")],
   caps=[(117.3, "He reaches for the key."), (120.5, "Twice. Puts it back."), (123.9, "Note eight: 4:00.")],
   vill=[(118.2, "wind it. start tomorrow.")],
   events=[(117.2, "the key, first reach"), (119.0, "the key, second reach"), (120.6, "the key put back"),
           (124.0, "note eight: 4:00")],
   cues=[(117.2, "click", 0.35), (119.0, "click", 0.35), (124.0, "pencil", 0.4)],
   props=["winding key", "wind-up clock", "notepad", "pen"])

sc(id="s13", start=127.0, end=137.0, act=3, link="therefore", role="fight", music="quiet", emotion="following",
   intensity=2, brightness=2, temp="cool", light="the white strip",
   device="the notes row runs out at the doorframe",
   open="Where does note eight go?", close=None,
   beat="He leans to press note eight a hand further: out of reach. To keep his own rule he has to get out of bed. "
        "He crosses the tiles, following the notes to the door.",
   hud=("DEAD", "TUESDAY, LATE"),
   shots=[(127.0, "medium", "push-in 2%", "the stretch falls short"),
          (130.4, "wide", "slow track", "he stands and crosses the room (parallax)"),
          (133.8, "medium", "push-in 2%", "along the notes toward the door")],
   caps=[(127.3, "Too far to reach."), (130.5, "He gets out of bed."), (133.9, "He follows the notes.")],
   vill=[],
   events=[(127.2, "the stretch falls short"), (130.6, "feet on the tile"), (132.0, "he stands"),
           (133.9, "along the row"), (135.5, "the doorframe")],
   cues=[(127.2, "breath", 0.3), (130.6, "footstep", 0.4), (132.0, "footstep", 0.35), (134.0, "footstep", 0.35)],
   props=["note eight", "notes x7"])

sc(id="s14", start=137.0, end=146.0, act=3, link="but", role="fight", music="tired", emotion="frozen",
   intensity=1, brightness=1, temp="cool", light="the white strip, falling short of the door corner",
   device="his hand three centimetres from the shoe",
   open="Will his hand close the gap?", close="Can the habit still save the morning?",
   beat="Attempt 3. At the door he kneels. His free hand drifts toward the shoes and stops three centimetres short. "
        "Tomorrow-Me rises out of the grey pool, whispers you're slower now, and sinks back into it. The grey pool "
        "rises round his knees.",
   hud=("DEAD", "TUESDAY, LATE"),
   shots=[(137.0, "close", "push-in 2%", "he kneels by the door"),
          (140.2, "insert", "static drift", "the hand, three centimetres short"),
          (143.4, "close", "push-in 3%", "his brows, the pool at his knees")],
   caps=[(137.3, "He kneels by the shoes."), (140.4, "His hand stops."), (143.5, "Three centimetres short.")],
   vill=[(141.0, "you're slower now.")],
   events=[(137.2, "he kneels"), (138.8, "the pool at his knees"), (140.4, "his hand drifts"),
           (141.8, "it stops short"), (143.5, "the pool rises")],
   cues=[(137.2, "thud", 0.3), (140.4, "fear_drone", 0.35), (143.5, "heartbeat", 0.3)],
   props=["running shoes", "note eight", "grey pool"])

sc(id="s15", start=146.0, end=155.0, act=3, link="but", role="turn", music="quiet", emotion="seeing",
   intensity=5, brightness=3, temp="neutral", light="the white strip reaches the notes row",
   device="the notes row ends one hand above the shoes",
   open=None, close="Where does note eight go?",
   beat="The turn. The white light reaches the notes row: they walked, note by note, across the wall to the door "
        "and end one hand above the shoes. The next spot for note eight is the shoe itself. His promises arrived; "
        "he did not.",
   hud=("DEAD", "TUESDAY, LATE"),
   shots=[(146.0, "wide", "pan along the row", "the light runs along the notes to the door"),
          (149.2, "insert", "push-in 3%", "the last note one hand above the shoes; note eight in his hand"),
          (152.4, "close", "push-in 2%", "his brows lift")],
   caps=[(146.3, "Light finds the notes."), (149.3, "The notes reached the shoes."), (152.4, "He didn't.")],
   vill=[],
   events=[(146.2, "the light reaches the row"), (147.8, "the row runs to the door"),
           (149.4, "the last note above the shoes"), (150.8, "note eight has nowhere to go"),
           (152.5, "his brows lift")],
   cues=[(146.2, "whoosh", 0.3), (149.4, "paper_rustle", 0.35), (152.5, "breath", 0.35)],
   props=["notes x7", "note eight", "running shoes"])

sc(id="s16", start=155.0, end=165.0, act=3, link="therefore", role="payoff", music="open", emotion="released",
   intensity=9, brightness=4, temp="neutral", light="the white strip on his hands",
   device="one shoe in his hand",
   open=None, close=["Will his hand close the gap?", "Will he ever lift those shoes?"],
   beat="His fingers close on one shoe. The whole grey pool collapses into the small ordinary shadow it always was. "
        "No ghost comes.",
   hud=("DEAD", "TUESDAY, LATE"),
   shots=[(155.0, "insert", "push-in 3%", "fingers close on the shoe"),
          (158.2, "wide", "push-in 3%", "the pool collapses to a small shadow"),
          (161.6, "close", "push-in 2%", "his face with the shoe")],
   caps=[(155.3, "His fingers close."), (158.3, "He lifts one shoe."), (161.6, "Just a shadow again.")],
   vill=[],
   events=[(155.2, "fingers close on the shoe"), (156.8, "the shoe lifts"), (158.4, "the pool collapses"),
           (160.0, "the room is ordinary"), (161.7, "his face")],
   cues=[(155.2, "click", 0.35), (158.4, "riser", 0.35), (161.7, "exhale", 0.4)],
   props=["running shoe", "grey pool (collapsing)"])

sc(id="s17", start=165.0, end=174.0, act=3, link="therefore", role="payoff", music="open", emotion="quiet resolve",
   intensity=7, brightness=4, temp="neutral", light="the white strip",
   device="the clock face-down; the last note peeled",
   open="What will he do with the shoe?", close=None,
   beat="The mirror of the opening: the same flat right hand turns the clock face-down, slowly; the bells "
        "go quiet against the table and no ghost comes. He peels the last note off the wall (cyan as he peels: no new promise).",
   hud=("OFF", "TUESDAY, LATE"),
   shots=[(165.0, "insert", "push-in 2%", "the same hand lays the clock face-down"),
          (168.2, "medium", "push-in 2%", "he peels the last note"),
          (171.4, "close", "push-in 2%", "the note crumples in his hand")],
   caps=[(165.3, "Same hand. Face down."), (168.3, "He peels the last note."), (171.5, "No new time.")],
   vill=[],
   events=[(165.2, "the clock turned face-down"), (166.8, "the bells muffled against the table"), (168.4, "the last note peeled"),
           (171.5, "the note crumpled")],
   cues=[(165.2, "thud", 0.25), (168.4, "paper_tear", 0.4), (171.5, "crumple", 0.4)],
   props=["wind-up clock", "last note", "running shoe"])

sc(id="s18", start=174.0, end=184.0, act=4, link="therefore", role="payoff", music="full", emotion="warm",
   intensity=8, brightness=5, temp="warm", light="gold morning light along the laces",
   device="the shoe in his lap, the other still by the door",
   open=None, close="What will he do with the shoe?",
   beat="He sits on the tile with the shoe in his lap and loosens the bow as gold light slides along the laces. "
        "The other shoe still by the door. The thesis.",
   hud=("OFF", "TUESDAY, LATE"),
   shots=[(174.0, "medium", "push-in 2%", "sitting on the tile, shoe in lap"),
          (177.2, "insert", "push-in 3%", "gold light slides along the laces as the bow loosens"),
          (180.0, "wide", "slow pull-out", "the room: him on the floor, the other shoe by the door")],
   caps=[(174.3, "He sits with the shoe."), (177.3, "He loosens the bow.")],
   vill=[],
   events=[(174.2, "on the tile, the shoe in his lap"), (177.3, "the bow loosens"),
           (178.4, "gold light on the laces"), (180.1, "the other shoe by the door"), (180.4, "the thesis")],
   cues=[(174.2, "breath", 0.3), (177.3, "paper_rustle", 0.25), (178.4, "shimmer", 0.35)],
   props=["running shoes", "laces"])

sc(id="s19", start=184.0, end=190.0, act=4, link="therefore", role="mirror", music="open", emotion="open",
   intensity=5, brightness=3, temp="neutral", light="the lamp swinging above",
   device="the lamp",
   open=None, close=None,
   beat="End card: the question, 'Tell us in the comments.', the SUBSCRIBE button lands and settles.",
   hud=None,
   shots=[(184.0, "wide", "slow push-in 2%", "end card")],
   caps=[(184.3, "What's your shoe"), (184.3, "by the door?"), (185.6, "Tell us in the comments.")],
   vill=[],
   events=[(184.2, "end card: the question"), (185.6, "tell us in the comments"), (186.6, "the subscribe button"),
           (188.2, "the tick")],
   cues=[(184.2, "tick", 0.4), (186.6, "click", 0.45), (188.2, "tick", 0.35)],
   props=[])

END_CAP_STYLE = {"What's your shoe": dict(y=380, size=72, dur=5.6), "by the door?": dict(y=480, size=72, dur=5.6),
                 "Tell us in the comments.": dict(y=620, dur=4.3)}

def shift_of(sid):
    n = int(sid[1:])
    return 0.0 if n <= 9 else (4.0 if n <= 11 else 6.0)

def shifted(k):
    o = shift_of(k["id"])
    if not o:
        return k
    k = dict(k)
    k["start"] -= o; k["end"] -= o
    for f in ("shots", "caps", "vill", "events", "cues"):
        k[f] = [(round(x[0] - o, 2),) + tuple(x[1:]) for x in k[f]]
    return k

S = [shifted(k) for k in S]
scenes = []
for k in S:
    end = k["end"]
    caps = []
    ts = [t for t, _ in k["caps"]]
    for i, (t, text) in enumerate(k["caps"]):
        nxt = [x for x in ts if x > t]
        limit = (min(nxt) - 0.1) if nxt else end
        c = {"t": t, "dur": round(limit - t, 2), "text": text}
        c.update(END_CAP_STYLE.get(text, {}))
        caps.append(c)
    vill = [{"t": t, "dur": round(min(2.6, end - t - 0.1), 2), "text": x} for t, x in k["vill"]]
    cues = [{"id": f"{sfx}_{str(t).replace('.', '_')}", "t": t, "sfx": sfx, "gain": g} for t, sfx, g in k["cues"]]
    ai = [{"t": t, "what": f"a sonic change: {sfx}"} for t, sfx, _ in k["cues"]]
    sh = [{"start": t, "size": size, "angle": "eye level", "move": move, "note": note, "transition_in": "cut"}
          for t, size, move, note in k["shots"]]
    s = {
        "id": k["id"], "start": k["start"], "end": end, "act": k["act"],
        "environment": "endcard" if k["id"] == "s19" else "bedroom",
        "location": "endcard" if k["id"] == "s19" else "bedroom",
        "beat": k["beat"], "link": k["link"], "light_source": k["light"], "colour_temp": k["temp"],
        "brightness": k["brightness"], "emotion": k["emotion"], "emotion_intensity": k["intensity"],
        "device_state": k["device"], "open_loop": k["open"], "closes_loop": k["close"],
        "new_info_events": [{"t": t, "what": w} for t, w in k["events"]],
        "audio_interrupts": ai, "cues": cues, "captions": caps, "villain_lines": vill,
        "music_role": k["music"], "retention_role": k["role"],
        "share_moment": k["id"] == "s15", "comment_moment": k["id"] == "s19",
        "accent_allowed": (["villain"] if k["act"] < 3 or k["id"] in ("s12", "s14", "s16")
                           else ["villain", "system"] if k["act"] == 3 else ["villain", "first_light"]),
        "ambience": ["room_tone"] + (["street_air"] if k["id"] in ("s6", "s9") else []),
        "props": k["props"], "layers": ["the room (1.0)"] + (["the street beyond the shutter (0.6)"] if k["id"] in ("s6", "s9") else []),
        "shots": sh,
    }
    if k["hud"]:
        s["hud"] = {"label": "ALARM", "value": k["hud"][0], "day": k["hud"][1]}
    scenes.append(s)

tl = {
    "title": "FIVE MORE MINUTES",
    "film_id": "five-more-minutes",
    "look": "line",
    "fps": 30,
    "gamma": 0.58,
    "gate_waivers": ["environments"],
    "promise": "A lapsed runner snoozes his way through one Tuesday morning, writing an earlier alarm on every new "
               "note, until the notes reach his running shoes before he does.",
    "logline": "On one Lisbon morning a runner who has stopped running snoozes his wind-up clock again and again, "
               "pressing each new earlier-alarm note a hand nearer the door, until the alarm dies, the morning is "
               "gone, and the row of notes has walked all the way to the shoes he never lifted.",
    "want": "five more minutes, and to stay the runner on the bib without being seen slow",
    "need": "the one small honest act now: lift the shoe, start slow",
    "lie": "an earlier alarm tomorrow will make me a runner again",
    "thesis_line": {"text": "Slow and late still counts.", "t": 174.4, "dur": 3.4, "y": 990},
    "hook_type": "the literal habit in the first second: the alarm, the double slap",
    "loop_or_bridge": {"type": "mirror",
                       "note": "Shot 2: the flat right palm slaps the clock twice. s17: the same hand lays the "
                               "clock face-down, slowly, once."},
    "total_seconds": 184.0,
    "biggest_hit": 152.4,
    "attempts": [
        {"t": 24.4, "what": "his bare foot slides out onto the tile toward the shoes",
         "fails_how": "the grey pool reaches his toes and the foot goes back under the blanket"},
        {"t": 60.5, "what": "a runner passes the shutter gap; he sits up, eyes on the shoes",
         "fails_how": "Tomorrow-Me says the street will see how slow he is; he writes a note instead"},
        {"t": 134.4, "what": "kneeling at the door, his hand drifts to the shoe",
         "fails_how": "the hand freezes three centimetres short as the pool rises round his knees and the ghost says he is slower now"},
    ],
    "villain": {
        "name": "Tomorrow-Me (snooze form)",
        "design": "see film-notes.md: VILLAIN"},
    "scenes": scenes,
}
OUT.write_text(json.dumps(tl, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print("wrote", OUT, len(scenes), "scenes")
