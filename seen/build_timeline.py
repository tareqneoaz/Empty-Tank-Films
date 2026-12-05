"""Builds seen/timeline.json from the Concept Pack plan (direction A, one day, five places; director 2026-12-04).
Run once from this folder; after STOP B, edit timeline.json directly."""
import json
from pathlib import Path

SCENES = []


def S(id, start, end, act, env, location, beat, link, light, temp, bright, emotion, inten, device, opens, closes,
      events, interrupts, cues, captions, villain, music, role, shots, hud, ambience=(), props=(), accent=(),
      share=False, comment=False):
    SCENES.append(dict(
        id=id, start=start, end=end, act=act, environment=env, location=location, beat=beat, link=link,
        light_source=light, colour_temp=temp, brightness=bright, emotion=emotion, emotion_intensity=inten,
        device_state=device, open_loop=opens, closes_loop=closes,
        new_info_events=[dict(t=t, what=w) for t, w in events],
        audio_interrupts=[dict(t=t, what=w) for t, w in interrupts],
        cues=[dict(id=f"{sfx}_{str(t).replace('.', '_')}", t=t, sfx=sfx, gain=g) for t, sfx, g in cues],
        captions=[dict(t=t, dur=d, text=x) for t, d, x in captions],
        villain_lines=[dict(t=t, dur=d, text=x, voice=False) for t, d, x in villain],
        music_role=music, retention_role=role, share_moment=share, comment_moment=comment,
        accent_allowed=list(accent), ambience=list(ambience), props=list(props), layers=["the room (1.0)"],
        shots=[dict(start=t, size=sz, angle=a, move=m, note=n) for t, sz, a, m, n in shots],
        hud=dict(label="CHECKS", value=str(hud[0]), day=hud[1])))


# ---------------------------------------------------------------- ACT I: the trap (morning)
S("s1", 0.0, 9.0, 1, "bedroom", "his bedroom, morning",
  "8:01. In bed, he sends Sam a simple message: 'coffee later?'. Delivered. Seen 8:02. A small smile. He looks "
  "again; nothing. The screen locks: in the black glass, Tomorrow-Me's reflection, smirking.",
  "start", "the window, pale morning", "cool", 4, "hopeful, light", 4,
  "his message to Sam, 'Seen 8:02', no reply", "Will Sam reply?", None,
  [(0.0, "insert: his thumb sends 'coffee later?'"), (0.6, "Delivered"), (1.2, "Seen 8:02"),
   (3.0, "medium: his small smile"), (5.0, "he looks again: nothing"), (6.6, "the screen locks: the double's reflection")],
  [(0.2, "send"), (1.2, "the seen pop"), (6.6, "the lock click")],
  [(0.2, "tick", 0.7), (1.2, "click", 0.6), (6.6, "click", 0.5)],
  [(0.3, 3.4, "Sent 8:01. Seen 8:02.")],
  [(6.7, 2.3, "busy? sure.")],
  "quiet", "hook",
  [(0.0, "insert", "his phone, face on", "push-in 3%", "the send, Delivered, Seen"),
   (3.0, "medium", "eye level, side on", "push-in 3%", "him in bed, the phone at his chest"),
   (6.4, "close", "over the phone", "hold", "the locked black screen: his face and, behind it, the double")],
  (0, "HOME, 8:02"), ambience=["birdsong"], props=["phone", "bed", "window"], accent=["villain"])

S("s2", 9.0, 18.0, 1, "bedroom", "his bedroom, morning",
  "He dresses between checks (1, 2, 3). The group chat buzzes: 'Jo: who's in friday?'. He reads it, smiles, "
  "pockets the phone: later. (Clue one: his own replies wait.)",
  "therefore", "the window, pale morning", "cool", 4, "busy, light", 4,
  "Seen 8:02 at each check", "Will he answer the group chat?", None,
  [(9.0, "wide: his room, the bed, the window"), (10.5, "check one"), (12.4, "check two"), (13.8, "the group chat buzzes"),
   (15.2, "he reads Jo's question and pockets it"), (16.6, "check three")],
  [(10.5, "check"), (13.8, "the group chat buzz"), (16.6, "check")],
  [(10.5, "click", 0.4), (12.4, "click", 0.4), (13.8, "phone_buzz", 0.5), (16.6, "click", 0.4)],
  [(14.2, 3.2, "Group chat. Later.")],
  [], "quiet", "pain",
  [(9.0, "wide", "eye level", "slow pan right", "the room: bed, window, the door"),
   (13.6, "insert", "his phone, face on", "hold", "Jo: who's in friday? Read. Pocketed."),
   (15.4, "medium", "eye level", "push-in 3%", "he pockets the phone, looks at it again")],
  (3, "HOME, 8:14"), ambience=["birdsong"], props=["phone", "jacket", "bed"])

S("s3", 18.0, 30.0, 1, "bus", "the morning bus",
  "On the bus, rapid checks (4 to 9). Under Sam's name: 'online'. Online, and not typing. He stares at the word.",
  "but", "the bus windows, grey day", "cool", 4, "puzzled", 3,
  "Seen 8:02, Sam online", "Why is Sam online and not answering?", None,
  [(18.0, "wide: the bus, the street sliding past"), (19.6, "check four"), (21.0, "check five"),
   (22.4, "insert: 'online' under Sam's name"), (24.4, "close: he stares"), (26.2, "checks six to nine, faster"),
   (28.4, "the bus brakes; he looks up late")],
  [(18.0, "the bus"), (22.4, "the online dot"), (26.2, "the check rhythm"), (28.4, "the brakes")],
  [(19.6, "click", 0.4), (21.0, "click", 0.4), (22.4, "tick", 0.5), (26.2, "click", 0.35), (26.8, "click", 0.35),
   (27.4, "click", 0.35), (28.4, "whoosh", 0.4)],
  [(22.8, 3.0, "Online. Not typing.")],
  [], "tired", "stakes",
  [(18.0, "wide", "side on, the bus interior", "drift right", "him in a seat, the window, other riders"),
   (22.4, "insert", "his phone, face on", "push-in 4%", "'online' under Sam's name, Seen 8:02 above"),
   (24.4, "close", "eye level", "push-in 3%", "his face in the screen light"),
   (26.0, "medium", "side on", "hold", "thumb taps faster, the street blurs")],
  (9, "BUS, 8:40"), ambience=["street_air"], props=["phone", "bus seat", "window"])

S("s4", 30.0, 40.0, 1, "cafe", "the corner cafe, from the street",
  "He walks past the corner cafe. Through the window: Sam behind the counter, back turned, wiping it. He slows; "
  "his hand lifts toward the door handle; stops. He walks on, phone out. (Clue two; attempt one.)",
  "therefore", "the cafe's window light (neutral)", "neutral", 4, "drawn, then pulls back", 4,
  "Seen 8:02 in his hand while Sam is ten metres away", "Will he go in?", None,
  [(30.0, "wide: the street, the cafe window"), (31.2, "Sam inside, back turned"), (33.6, "he slows"),
   (35.0, "his hand lifts toward the handle"), (36.8, "the hand stops; he walks on"), (38.4, "phone out: check ten")],
  [(30.0, "street"), (35.0, "a held breath"), (38.4, "check")],
  [(30.0, "footstep", 0.4), (30.6, "footstep", 0.4), (35.0, "breath", 0.35), (37.0, "footstep", 0.4), (38.4, "click", 0.4)],
  [(31.4, 3.0, "Sam works here.")],
  [], "quiet", "stakes",
  [(30.0, "wide", "street level", "track left with him", "him walking, the cafe window, Sam inside"),
   (34.6, "close", "the door", "hold", "his hand rising toward the handle, stopping"),
   (37.0, "medium", "street level", "track left", "he walks on, phone out")],
  (10, "STREET, 8:52"), ambience=["street_air"], props=["cafe door", "window", "phone"])

# ---------------------------------------------------------------- ACT II: the false start and the relapse (work)
S("s5", 40.0, 50.0, 2, "office", "his desk at work",
  "At his desk he decides Sam is busy. He drops the phone in the drawer and shuts it. Screen on, coffee, work.",
  "therefore", "the desk lamp (neutral) and the monitor", "neutral", 5, "resolved, relieved", 5,
  "the phone shut in the drawer", "How long can he leave it?", None,
  [(40.0, "wide: the office, his desk"), (41.6, "phone into the drawer"), (43.0, "the drawer shuts"),
   (44.6, "he types at the monitor"), (47.0, "a sip of coffee"), (48.6, "he works, easy")],
  [(41.6, "the drawer"), (43.0, "the drawer shut"), (47.0, "the mug set down"), (49.4, "a colleague's laugh off screen")],
  [(41.6, "paper_rustle", 0.4), (43.0, "thud", 0.45), (44.6, "click", 0.25), (45.2, "click", 0.25), (47.0, "tick", 0.3),
   (49.4, "chatter", 0.3)],
  [(43.4, 3.0, "Phone in the drawer.")],
  [], "warm", "dip-fix",
  [(40.0, "wide", "eye level", "push-in 3%", "the office, his desk by a window"),
   (41.4, "close", "side on, low", "hold", "the phone dropped in, the drawer shut"),
   (44.4, "medium", "side on", "push-in 3%", "he works, at ease")],
  (10, "OFFICE, 9:11"), ambience=["room_tone"], props=["desk", "drawer", "monitor", "mug"])

S("s6", 50.0, 58.0, 2, "office", "his desk at work",
  "Eleven minutes. His eyes drift to the drawer. The relapse: the drawer slides open; the phone; Seen 8:02.",
  "but", "the desk lamp and the monitor", "neutral", 4, "itchy, then caught again", 3,
  "Seen 8:02 in the open drawer", "What is Sam doing instead?", "How long can he leave it?",
  [(50.0, "close: his eyes drift down"), (52.0, "medium: the drawer"), (53.4, "relapse: the drawer slides open after eleven minutes"),
   (55.0, "the phone: Seen 8:02"), (56.6, "check eleven")],
  [(53.4, "the drawer"), (56.6, "check")],
  [(53.4, "paper_rustle", 0.5), (56.6, "click", 0.4)],
  [(51.0, 3.0, "Eleven minutes.")],
  [], "tired", "pain",
  [(50.0, "close", "eye level", "push-in 3%", "his eyes slide to the drawer"),
   (52.0, "medium", "side on", "push-in 3%", "his hand, the drawer sliding open, the phone back in his hand")],
  (11, "OFFICE, 9:22"), ambience=["room_tone"], props=["drawer", "phone"])

S("s7", 58.0, 70.0, 2, "office", "his desk at work",
  "Sam's profile: a new photo, a table, three cups, three hands. He zooms in. Tomorrow-Me behind his chair, a hand "
  "on his shoulder: 'online. just not for you.'",
  "therefore", "the phone, close to his face", "cool", 3, "stung", 3,
  "Seen 8:02; Sam's new photo", "What is he going to do about it?", "What is Sam doing instead?",
  [(58.0, "insert: Sam's new photo, three cups"), (60.2, "he zooms in"), (62.0, "medium: the double appears behind him"),
   (63.0, "the double's hand on his shoulder"), (66.6, "checks twelve to fifteen")],
  [(58.0, "the photo"), (62.0, "the double"), (66.6, "check")],
  [(58.0, "tick", 0.45), (60.2, "whoosh", 0.3), (62.0, "riser", 0.3), (66.6, "click", 0.35), (67.2, "click", 0.35)],
  [(58.4, 3.0, "A new photo. Three cups.")],
  [(63.2, 2.8, "online. just not for you.")],
  "tired", "stakes",
  [(58.0, "insert", "his phone, face on", "push-in 6%", "the photo: three cups, three hands"),
   (62.0, "medium", "eye level", "push-in 3%", "him at the desk; the double behind the chair"),
   (66.4, "close", "eye level", "hold", "his face, the screen light")],
  (15, "OFFICE, 10:05"), ambience=["room_tone"], props=["phone", "desk chair"], accent=["villain"])

S("s8", 70.0, 86.0, 2, "office", "his desk at work",
  "Attempt two: he types the honest one, 'did I do something?', and deletes it. 'are we ok?' Deleted. 'lol whatever' "
  "Deleted. The double: 'don't look like you care.' Draft four, built to look effortless: 'btw no rush on coffee :)'. Send.",
  "therefore", "the phone, close to his face", "cool", 3, "careful, hiding it", 3,
  "the drafts under Seen 8:02", "Will the casual message work?", "What is he going to do about it?",
  [(70.0, "insert: 'did I do something?' typed"), (72.2, "deleted"), (73.4, "'are we ok?'"), (75.0, "deleted"),
   (76.0, "close: the double at his ear"), (79.4, "'lol whatever', deleted"), (81.0, "draft four: 'btw no rush on coffee :)'"),
   (84.0, "sent")],
  [(72.2, "the delete"), (75.0, "the delete"), (79.4, "the delete"), (84.0, "the send")],
  [(70.2, "pencil", 0.3), (72.2, "paper_tear", 0.35), (75.0, "paper_tear", 0.35), (79.4, "paper_tear", 0.35),
   (84.0, "whoosh", 0.5)],
  [(81.2, 3.0, "Draft four. Casual.")],
  [(76.2, 2.6, "don't look like you care.")],
  "beats", "grind",
  [(70.0, "insert", "his phone, face on", "hold", "the drafts typed and deleted"),
   (76.0, "close", "eye level", "push-in 3%", "his face; the double at his ear"),
   (79.2, "insert", "his phone, face on", "push-in 3%", "draft four, the thumb on send")],
  (16, "OFFICE, 10:31"), ambience=["room_tone"], props=["phone"], accent=["villain"])

S("s9", 86.0, 94.0, 2, "office", "his desk at work",
  "Delivered. Seen 10:32. Nothing. He sits back. The screen dims.",
  "but", "the phone, then the monitor", "cool", 3, "deflated", 2,
  "two messages, both Seen, no reply", "What does he do now?", "Will the casual message work?",
  [(86.0, "insert: Delivered"), (86.9, "Seen 10:32"), (88.6, "medium: he sits back"), (91.0, "the screen dims"),
   (92.6, "check seventeen")],
  [(86.9, "the seen pop"), (92.6, "check")],
  [(86.9, "click", 0.55), (92.6, "click", 0.35)],
  [], [], "quiet", "pain",
  [(86.0, "insert", "his phone, face on", "hold", "Delivered, then Seen 10:32"),
   (88.4, "medium", "side on", "pull-out 3%", "he sits back from the desk")],
  (17, "OFFICE, 10:32"), ambience=["room_tone"], props=["phone", "desk"])

S("s10", 94.0, 106.0, 2, "office", "his desk at work, afternoon",
  "Loop three. His sister: 'maya: sunday lunch at mum's? 1 or 2?'. He opens it, reads it, types 'y', stops, and puts "
  "the phone face down: later. His eyes go back to the window. Her message sits Seen.",
  "therefore", "the window, flat afternoon", "cool", 3, "elsewhere", 3,
  "Maya's question, read; Sam's thread still Seen 8:02", "Will he answer Maya?", "What does he do now?",
  [(94.0, "insert: Maya's message arrives"), (95.6, "he opens it"), (97.4, "he types 'y' and stops"),
   (99.0, "phone face down"), (101.0, "medium: his eyes on the window"), (104.0, "he turns it back over: Sam's thread")],
  [(94.0, "the message buzz"), (99.0, "phone down"), (104.0, "check")],
  [(94.0, "phone_buzz", 0.5), (99.0, "thud", 0.3), (104.0, "click", 0.35)],
  [],
  [], "tired", "stakes",
  [(94.0, "insert", "his phone, face on", "hold", "maya: sunday lunch at mum's? 1 or 2?"),
   (99.0, "medium", "side on", "push-in 3%", "the phone face down, his eyes elsewhere"),
   (103.6, "close", "eye level", "hold", "his face as he turns it over")],
  (24, "OFFICE, 15:10"), ambience=["room_tone"], props=["phone", "desk"])

S("s11", 106.0, 109.5, 2, "bus", "the bus home, dusk",
  "The bus home, short. A banner slides down: maya: ? He swipes it away. In the dark glass, the double's "
  "reflection beside his.",
  "therefore", "the bus strip lights, dusk outside", "cool", 2, "worn", 2,
  "Maya's '?' swiped away; Seen at every stop", "Will he ever stop checking?", None,
  [(106.0, "insert: his thumb on the phone"), (107.0, "banner: maya: ? swiped away"),
   (108.2, "the double in the window glass")],
  [(106.0, "the bus"), (107.0, "the banner buzz")],
  [(106.0, "whoosh", 0.3), (107.0, "phone_buzz", 0.4), (107.6, "click", 0.3)],
  [], [], "tired", "grind",
  [(106.0, "insert", "his phone, face on", "hold", "maya: ? slides down; his thumb swipes it away"),
   (108.0, "close", "the window glass", "push-in 3%", "his reflection and the double's")],
  (31, "BUS, 18:40"), ambience=["street_air"], props=["phone", "bus window"], accent=["villain"])

S("s12", 113.0, 119.0, 2, "kitchen", "his kitchen, night",
  "Dinner going cold. The phone face up beside the plate: Seen 8:02. The stat card.",
  "therefore", "the cooker hood light (neutral)", "cool", 2, "flat", 2,
  "Seen 8:02 next to a cold plate", "What is all this checking costing him?", "Will he ever stop checking?",
  [(113.0, "wide: the kitchen, one plate"), (114.6, "stat: 54 CHECKS / 0 WORDS OUT LOUD"), (117.4, "the phone glows again")],
  [(113.0, "the kitchen hum"), (114.6, "the stat card")],
  [(114.6, "heartbeat", 0.35)],
  [], [], "quiet", "pain",
  [(113.0, "wide", "eye level", "push-in 4%", "him at the table, the plate, the phone")],
  (54, "KITCHEN, 21:47"), ambience=["room_tone"], props=["phone", "plate", "table"], accent=["villain"])

S("s13", 119.0, 121.0, 2, "kitchen", "his kitchen, night",
  "Attempt three: he turns the phone face down. Silence. Two seconds.",
  "therefore", "the cooker hood light", "cool", 1, "empty", 1,
  "the phone face down", "What will he do in the silence?", "What is all this checking costing him?",
  [(119.0, "close: the phone turned face down")],
  [(119.0, "silence")],
  [], [], [], "silent", "rock-bottom",
  [(119.0, "close", "the table", "push-in 3%", "his hand on the face-down phone")],
  (54, "KITCHEN, 21:48"), props=["phone", "table"])

# ---------------------------------------------------------------- ACT III: the mirror
S("s14", 121.0, 136.0, 3, "kitchen", "his kitchen, night",
  "He turns it back over. Top of the list: maya, unanswered. He opens it and types 'sorry!! saw it, got busy'. The "
  "cursor blinks after 'got busy'. He stops. The screen splits: his phone (Sam, Seen 10:32, no reply) and Maya's "
  "phone in her own hand, in her kitchen, his name big in the header (Seen 15:10, no reply). The same layout twice; "
  "both Seen stamps appear on the same frame.",
  "but", "the two phones", "cool", 3, "caught by his own words", 7,
  "his own Seen under Maya's message", None, ["Why is Sam online and not answering?", "What will he do in the silence?"],
  [(121.0, "the phone turned back over: maya at the top"), (122.6, "he opens Maya's thread"),
   (124.0, "he types 'sorry!! saw it, got busy'"), (126.6, "the cursor blinks after 'got busy'"),
   (128.6, "split: him and Maya, each in a kitchen, each checking a phone"), (130.6, "push in: both Seen stamps on the same frame"), (133.0, "close: he looks from one to the other")],
  [(121.0, "the turn-over"), (128.6, "the split")],
  [(121.0, "thud", 0.9), (124.0, "pencil", 0.3), (128.6, "shimmer", 0.6)],
  [], [], "open", "turn",
  [(121.0, "insert", "his phone, face on", "hold", "maya at the top of the list; the typed excuse"),
   (126.4, "close", "eye level", "push-in 4%", "his eyes on 'got busy'"),
   (128.6, "medium", "split screen", "hold", "left: him in his kitchen, phone up; right: Maya in hers, facing him across the line, checking her phone"),
   (130.6, "insert", "split screen", "push-in 30%", "both phones face on, the same layout: Seen 10:32 | Seen 15:10, landing together"),
   (133.0, "close", "eye level", "push-in 3%", "his face, between the two")],
  (54, "KITCHEN, 21:49"), ambience=["room_tone"], props=["phone", "Maya's phone"], accent=["system"],
  share=True, comment=True)

S("s15", 136.0, 146.0, 3, "kitchen", "his kitchen, night",
  "He deletes 'got busy' and sends Maya a plain yes: '1pm. see you sunday'. "
  "She answers in a second. He answers Jo too. Then Sam's thread: Seen 10:32. Still no reply. He does not type.",
  "therefore", "the phone, the cooker light", "neutral", 4, "quieter", 5,
  "Sam's thread, still Seen, read differently", "Will he talk to Sam?", ["Will he answer Maya?", "Will he answer the group chat?"],
  [(136.0, "insert: 'got busy' deleted"), (137.6, "'1pm. see you sunday' sent"), (139.0, "Maya's reply: 'yay. see u x'"),
   (140.4, "he answers Jo"), (142.2, "Sam's thread: Seen 10:32"), (144.4, "he locks the phone: no reflection")],
  [(137.6, "the send"), (139.0, "the reply"), (144.4, "the lock")],
  [(137.6, "whoosh", 0.45), (139.0, "tick", 0.5), (140.4, "whoosh", 0.35), (144.4, "click", 0.5)],
  [(142.4, 3.0, "Seen 10:32. Still no reply.")],
  [], "warm", "dip-fix",
  [(136.0, "insert", "his phone, face on", "hold", "the delete, the plain yes, her thumbs-up"),
   (142.0, "medium", "eye level", "push-in 3%", "him with the phone; it locks; the black glass shows only him")],
  (54, "KITCHEN, 21:52"), ambience=["room_tone"], props=["phone"], accent=["system"])

# ---------------------------------------------------------------- ACT IV: the walk
S("s16", 146.0, 154.0, 4, "street", "his street to the corner cafe, night",
  "Jacket on. The phone goes in his pocket. He walks. Ahead, the cafe window, gold, still lit.",
  "therefore", "the cafe window ahead (gold)", "warm", 5, "steady", 5,
  "the phone in his pocket", "Is the cafe still open?", None,
  [(146.0, "medium: phone into the pocket"), (148.0, "wide: the street, the gold window ahead"), (151.0, "he walks on")],
  [(146.0, "the street"), (148.0, "footsteps")],
  [(148.0, "footstep", 0.4), (148.6, "footstep", 0.4), (149.2, "footstep", 0.4), (149.8, "footstep", 0.4)],
  [],
  [], "open", "payoff",
  [(146.0, "medium", "eye level", "hold", "the phone into the jacket pocket"),
   (148.0, "wide", "street level", "track left with him", "the street, the gold window ahead")],
  (54, "STREET, 21:56"), ambience=["street_air"], props=["jacket", "cafe window"], accent=["first_light"])

S("s17", 154.0, 166.0, 4, "cafe", "the corner cafe at closing",
  "The same door. His hand rises to the same handle, and this time pushes. Inside, Sam, wiping the counter, looks up. "
  "He lifts a hand. A beat. Sam lifts one back, slowly. He walks to the counter.",
  "therefore", "the cafe's gold lamps", "warm", 6, "exposed, trying", 6,
  "the door he walked past this morning", None, ["Will he go in?", "Is the cafe still open?", "Will he talk to Sam?"],
  [(154.0, "close: his hand on the same handle"), (155.6, "the door opens"), (157.6, "wide: Sam, wiping the counter, looks up"),
   (160.0, "he lifts a hand"), (162.0, "Sam lifts one back, slowly"), (164.0, "he walks to the counter")],
  [(155.6, "the door bell"), (160.0, "room"), (164.0, "footsteps")],
  [(155.6, "tick", 0.8), (157.6, "footstep", 0.3), (164.0, "footstep", 0.3), (164.6, "footstep", 0.3)],
  [], [], "full", "payoff",
  [(154.0, "close", "the door", "hold", "his hand on the handle, pushing"),
   (157.4, "wide", "inside, eye level", "push-in 3%", "Sam behind the counter, him in the doorway"),
   (161.6, "medium", "two-shot", "push-in 3%", "his hand lifted; Sam's, slowly, in answer")],
  (54, "CAFE, 22:01"), ambience=["room_tone"], props=["cafe door", "chairs", "counter"], accent=["first_light"])

S("s18", 166.0, 178.0, 4, "cafe", "the corner cafe at closing",
  "At the counter, across from Sam. Neither speaks yet. His pocket glows: a notification. His hands stay flat on "
  "the counter. He looks at Sam; Sam's face gives nothing away. He breathes in to speak. Cut to black. The thesis.",
  "therefore", "the cafe's gold lamps", "warm", 6, "present", 5,
  "his phone lights up in his pocket; he leaves it", None, ["Will Sam reply?"],
  [(166.0, "medium: across the counter, neither speaking"), (168.0, "his pocket glows"),
   (169.0, "insert: his hands stay flat on the counter"), (170.8, "close: Sam's face, unreadable"),
   (172.2, "he breathes in to speak: cut to black"), (172.5, "the thesis on black")],
  [(168.0, "the notification"), (172.2, "the cut to black")],
  [(168.0, "tick", 0.6), (172.0, "breath", 0.35)],
  [], [], "full", "mirror",
  [(166.0, "medium", "two-shot, side on", "push-in 3%", "the counter between them"),
   (168.8, "insert", "the counter", "hold", "his hands flat; the glow at his pocket"),
   (170.6, "close", "over his shoulder", "push-in 2%", "Sam's face, unreadable"),
   (172.2, "wide", "black card", "hold", "black; the thesis")],
  (54, "CAFE, 22:05"), ambience=["room_tone"], props=["counter", "phone"], accent=["first_light"])

TL = {
    "title": "THE SILENCE AFTER SEEN",
    "film_id": "seen",
    "look": "line",
    "fps": 30,
    "gamma": 0.82,
    "grain": 0.0,
    "boil": False,
    "silent_film": True,
    "promise": "A young man reads meaning into one unanswered message for a whole day, until he sees his own unanswered message from the other side.",
    "logline": "He texts Sam at 8:01 and it is seen at 8:02. All day he reads Sam's silence as a verdict on his worth, while leaving his own sister on Seen, until his own excuse, typed to her, shows him the double standard and he walks to Sam's cafe to talk.",
    "want": "a reply, without looking like he is waiting",
    "need": "to say it out loud, face to face",
    "lie": "their silence is a message about me; my silence is just a busy day",
    "thesis_line": {"text": "Seen tells you it was opened, not what silence means.", "t": 172.5, "dur": 5.5, "y": 520},
    "hook_type": "the device in second one: Sent 8:01, Seen 8:02, then nothing",
    "loop_or_bridge": {"type": "mirror", "note": "Opening: his phone lights with a sent message and he watches it. End: his phone lights with a new notification in his pocket and his hands stay on the counter."},
    "total_seconds": 178.0,
    "biggest_hit": 121.0,
    "attempts": [
        {"t": 35.0, "what": "his hand lifts toward the cafe door with Sam inside",
         "fails_how": "the hand stops short; he walks on and checks the phone instead"},
        {"t": 70.0, "what": "he types the honest message: 'did I do something?'",
         "fails_how": "he deletes it and sends a casual line built to hide that he is waiting"},
        {"t": 119.0, "what": "he turns the phone face down to stop checking",
         "fails_how": "it lasts two seconds; he turns it back over (and finds Maya at the top)"},
    ],
    "cast": {"hero": "TeeHero (five-more-minutes)", "villain": "Tomorrow-Me as the black double (five-more-minutes), silent: reflections and red text only",
             "sam": "a new stick figure, their own colour (to design at the style frames)", "maya": "seen only as messages and her phone in the split"},
    "scenes": SCENES,
}

def warp(t):
    """Times above are the Concept Pack plan; this maps them to the cut.
    STOP B (2026-12-05): the bus home cut 7 -> 3.5 s; the split held 2 s longer (6.4 s).
    STOP C (2026-12-05): the morning bus 12 -> 9 s, the drawer 10 -> 7 s, the relapse 8 -> 6 s, the walk 8 -> 5 s."""
    for a, b, c, d in SEGMENTS:
        if a <= t < b:
            return c + (t - a) * (d - c) / (b - a)
    return 165.5 if t >= 178.0 else t


SEGMENTS = [(0, 18, 0, 18), (18, 30, 18, 27), (30, 40, 27, 37), (40, 50, 37, 44), (50, 58, 44, 50),
            (58, 109.5, 50, 101.5), (109.5, 113, 101.5, 101.5), (113, 133, 101.5, 121.5), (133, 146, 123.5, 136.5),
            (146, 154, 136.5, 141.5), (154, 178, 141.5, 165.5)]


for sc in SCENES:
    sc["start"], sc["end"] = warp(sc["start"]), warp(sc["end"])
    for k in ("new_info_events", "audio_interrupts", "captions", "villain_lines"):
        for e in sc[k]:
            e["t"] = round(warp(e["t"]), 2)
    for c in sc["cues"]:
        c["t"] = round(warp(c["t"]), 2)
        c["id"] = f"{c['sfx']}_{str(c['t']).replace('.', '_')}"
    for sh in sc["shots"]:
        sh["start"] = round(warp(sh["start"]), 2)
for a in TL["attempts"]:
    a["t"] = warp(a["t"])
TL["thesis_line"]["t"] = warp(TL["thesis_line"]["t"])
TL["biggest_hit"] = warp(TL["biggest_hit"])
TL["total_seconds"] = warp(TL["total_seconds"])

Path(__file__).with_name("timeline.json").write_text(json.dumps(TL, indent=1), encoding="utf-8")
print(f"{len(SCENES)} scenes, {TL['total_seconds']} s, {sum(len(s['captions']) for s in SCENES)} captions")
