"""THE SILENCE AFTER SEEN: every sound on its action. Rewrites each scene's "cues" (and the matching
"audio_interrupts") in timeline.json. Run from seen/ after a full render (it reads qa/frame_log_full.json):

    python foley.py            then   cd ../toolkit && python -m filmkit.audio.mix ../seen

Where each time comes from:
  - taps and keys: the frame log's real touch-downs of his thumb in the phone inserts (the rig drawn huge, r > 60);
    a touch held over 0.6 s is the thumb coming to rest (silent); a 0.4-0.6 s hold on backspace repeats.
  - drumming: his far hand's touch-downs on the desk in s6, before the phone comes up.
  - footsteps: the walk cycle's foot plants (stand_pose: the hip is lowest at t = k*pi/6, scene time).
  - the rest: the scene's events (the same names scenes.py reads) plus the offsets scenes.py animates with.
No absolute times are written here: everything is an event plus an offset, or measured from the picture.
"""
import json
import math
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
TL = HERE / "timeline.json"
LOG = HERE / "qa" / "frame_log_full.json"
rnd = random.Random(7)


def load():
    return json.loads(TL.read_text())


tl = load()
SC = {s["id"]: s for s in tl["scenes"]}


def E(key, scene=None):
    """An event's film time, by the start of its name; the given scene first (like scenes.ev)."""
    for s in ([SC[scene]] if scene else []) + tl["scenes"]:
        for e in s["new_info_events"]:
            if e["what"].startswith(key):
                return e["t"]
    raise KeyError(key)


def scene_at(t):
    return next((s for s in tl["scenes"] if s["start"] - 1e-6 <= t < s["end"] - 1e-6), tl["scenes"][-1])


cues = []                  # (t, sfx, gain, interrupt label or None)


FOLEY = {"key_tap", "screen_tap", "kbd_key", "finger_tap", "drawer_open", "drawer_shut", "door_latch", "door_creak",
         "door_bell", "cloth", "chair_creak", "mug_down", "mug_lift", "phone_slide", "footstep", "breath"}
LIFT = {"key_tap": 5.0, "door_creak": 6.0, "breath": 4.5, "cloth": 4.0, "door_latch": 4.5, "drawer_shut": 3.5, "finger_tap": 3.5,
        "chair_creak": 3.5, "phone_slide": 3.5, "kbd_key": 3.0, "screen_tap": 3.0, "door_bell": 3.5}
# foley sits up: every action is heard over the score (measured against the mix without foley, see film-notes)


def cue(t, sfx, gain, label=None):
    lift = LIFT.get(sfx, 2.5) if sfx in FOLEY else 1.0
    cues.append((round(t, 3), sfx, round(gain * lift, 2), label))


# ------------------------------------------------------------------ measured from the picture
def touch_downs():
    log = json.loads(LOG.read_text())["frames"]
    prev, held = {}, {}
    downs = []                                   # (T, who, limb, x, y, r, scene)
    ups = {}
    for fr in log:
        for h in fr.get("hands", []):
            k = (fr["scene"], h["who"], h["limb"])
            p = prev.get(k)
            if p is not None and h["touching"] and not p:
                downs.append((fr["T"], h["who"], h["limb"], h["x"], h["y"], h["r"], fr["scene"]))
            if p is not None and p and not h["touching"]:
                ups.setdefault(k, []).append(fr["T"])
            prev[k] = h["touching"]
    return downs, ups


downs, ups = touch_downs()


def shot_size(t):
    s = scene_at(t)
    return [sh for sh in s["shots"] if sh["start"] <= t + 1e-6][-1]["size"]


def hold_of(d):
    T, who, limb, x, y, r, sid = d
    later = [u for u in ups.get((sid, who, limb), []) if u > T]
    return (min(later) if later else SC[sid]["end"]) - T


for d in downs:
    T, who, limb, x, y, r, sid = d
    if who == "hero" and limb == "hand_near" and r > 60 and shot_size(T) == "insert":   # his thumb, in a phone insert
        hold = hold_of(d)
        if hold > 0.6:
            continue                                                 # coming to rest on the glass: silent
        if y > 990:                                                  # the keyboard
            backspace = hold >= 0.4 and x > 1240
            cue(T, "key_tap", 0.30 + 0.06 * rnd.random())
            if backspace:                                            # held: the draft runs back, key repeat
                k = 1
                while k * 0.075 < hold - 0.05:
                    cue(T + k * 0.075, "key_tap", 0.17)
                    k += 1
        else:
            cue(T, "screen_tap", 0.55)                               # send, a banner, a row, the photo
    elif who == "hero" and limb == "hand_far" and sid == "s6" and T < E("the phone: Seen"):
        cue(T, "finger_tap", 0.28 + 0.08 * rnd.random())             # drumming on the desk

# a backspace already held when s15 cuts in (no touch-down to measure): 'got busy' runs back at 60 cps
s15 = SC["s15"]["start"]
for k in range(6):
    cue(s15 + k * 0.075, "key_tap", 0.30 if k == 0 else 0.17)


# ------------------------------------------------------------------ footsteps: the foot plants
def steps(scene, a, b, gain=0.32):
    st = SC[scene]["start"]
    k = math.ceil(a * 6 / math.pi)
    while k * math.pi / 6 < b:
        cue(st + k * math.pi / 6, "footstep", gain * (0.85 + 0.3 * rnd.random()))
        k += 1


def local(key, scene):
    return E(key, scene) - SC[scene]["start"]


grab2 = local("check two", "s2") - 1.2
steps("s2", 0.0, grab2 - 0.2)
steps("s2", local("check three", "s2") + 0.3, SC["s2"]["end"] - SC["s2"]["start"])
steps("s4", 0.0, local("he slows", "s4"))
steps("s4", local("the hand stops", "s4"), SC["s4"]["end"] - SC["s4"]["start"])
steps("s16", local("wide: the street", "s16"), SC["s16"]["end"] - SC["s16"]["start"])
wi = local("he walks to the counter", "s17")
steps("s17", wi, wi + 2.0)
op = E("the door opens")
for dt in (-0.05, 0.4, 0.9):                                        # he follows the door in
    cue(op + dt, "footstep", 0.28)

# ------------------------------------------------------------------ the rest: events + the animation's offsets
# s1: the send, the bubble, Seen, the phone snapped back up, the lock
cue(E("insert: his thumb sends") + 0.2, "tick", 0.7, "send")
cue(E("insert: his thumb sends") + 0.22, "whoosh", 0.3)
cue(E("Seen 8:02"), "click", 0.95, "the seen pop")
cue(E("he looks again") - 0.12, "cloth", 0.2)
cue(E("the screen locks"), "click", 0.5, "the lock click")
# s2: checks (the phone arrives up 0.25 s after each), the jacket, the group chat, the pocket
for key, lab in (("check one", "check"), ("check two", None), ("check three", "check")):
    cue(E(key) + 0.25, "click", 0.95 if lab else 0.4, lab)
cue(E("check two") - 1.2, "cloth", 0.35)                            # his hand on the collar
cue(E("check two") - 0.5, "cloth", 0.45)                            # swung on, shrugged into
cue(E("the group chat") - 0.4, "phone_buzz", 0.5, "the group chat buzz")   # heard just before the cut to it
cue(E("he reads Jo") + 1.0, "cloth", 0.3)                           # into the pocket
cue(E("check three"), "cloth", 0.3)                                 # out of the pocket
# s3: checks are the phone's refresh dips (scenes.nods), bottom on the time
cue(E("check four"), "click", 0.4)
cue(E("check five"), "click", 0.4)
cue(E("insert: 'online'"), "tick", 0.95, "the online dot")
for k in range(4):
    cue(E("checks six") + 0.45 * k, "click", 0.95 if k == 0 else 0.35, "the check rhythm" if k == 0 else None)
cue(E("the bus brakes"), "whoosh", 0.95, "the brakes")
cue(E("the bus brakes") + 0.17, "thud", 0.5)                         # the jolt's peak
# s4: the held breath at the reach, the hand into the pocket, the phone up
cue(E("his hand lifts"), "breath", 0.95, "a held breath")
cue(E("phone out") - 0.7, "cloth", 0.35)
cue(E("phone out") + 0.15, "click", 0.95, "check")
# s5: the drawer out, the phone in, slid shut (its knock on the event), he sits back, types
st5 = SC["s5"]["start"]
cue(st5 + 0.25, "drawer_open", 0.8)
cue(E("phone into the drawer"), "finger_tap", 0.55, "the drawer")
cue(E("the drawer shuts") - 0.24, "drawer_shut", 0.95, "the drawer shut")
cue(E("the drawer shuts") + 0.3, "chair_creak", 0.3)


def typing(t0, t1, local0):
    """Desk typing: a key each time either hand reaches the bottom of its stroke (scenes.desk_hero's sines)."""
    out = []
    for w, ph in ((9.0, 0.0), (8.0, 1.0)):
        k = 0
        while True:
            lt = (math.pi / 2 + k * math.pi - ph) / w
            k += 1
            if lt + local0 < t0:
                continue
            if lt + local0 >= t1:
                break
            out.append(lt + local0)
    for t in sorted(out):
        cue(t, "kbd_key", 0.22 + 0.1 * rnd.random())


sip = E("a sip of coffee")
typing(SC["s5"]["shots"][2]["start"], sip, st5)
typing(sip + 1.6, SC["s5"]["end"], st5)
cue(sip, "kbd_key", 0.0, "the mug")                                 # the typing stops: the planned change
cue(E("he works, easy") + 0.56, "chatter", 0.95, "a colleague's laugh off screen")
# s6: typing stops, drumming (measured above), the drawer opens, the phone out lit, the drawer knocked shut
typing(SC["s6"]["start"], SC["s6"]["start"] + 0.3, SC["s6"]["start"])
cue(E("relapse"), "drawer_open", 0.85, "the drawer")
cue(E("relapse") + 0.7, "phone_slide", 0.4)
cue(E("relapse") + 0.6, "click", 0.5)                                 # it lights in his hand
cue(E("check eleven") + 0.4 - 0.24, "drawer_shut", 0.8, "check")
# s7: the photo, the double tap (measured), the zoom, the double, checks twelve to fifteen (refresh dips)
cue(E("insert: Sam's new photo"), "tick", 0.45, "the photo")
cue(E("he zooms in") + 0.3, "whoosh", 0.3)
cue(E("the double's hand") - 1.25, "riser", 0.3, "the double")          # it peaks as the hand lands
for k in range(4):
    cue(E("checks twelve") + 0.6 * k, "click", 0.95 if k == 0 else 0.35, "check" if k == 0 else None)
# s8: keys, backspace and the press on send are measured; the send itself
cue(E("sent"), "whoosh", 0.5, "the send")
# s9: Seen, he sits back (the chair), the screen dims, snaps forward: check seventeen
cue(E("Seen 10:32"), "click", 0.55, "the seen pop")
cue(E("medium: he sits back"), "chair_creak", 0.3)
cue(E("check seventeen"), "click", 0.35, "check")
cue(E("check seventeen"), "chair_creak", 0.22)
# s10: the banner, the tap (measured), 'y' (measured), face down, the swivel away and back, the phone up
cue(E("insert: Maya's message"), "phone_buzz", 0.5, "the message buzz")
cue(E("phone face down"), "thud", 0.3, "phone down")
cue(E("phone face down") + 1.6, "chair_creak", 0.35)
cue(E("he turns it back over"), "chair_creak", 0.3)
cue(E("he turns it back over") + 0.05, "phone_slide", 0.3, "check")
cue(E("he turns it back over") + 0.45, "click", 0.35)
# s11: the bus, the banner slides in (the buzz), the tap (measured), the flick away
cue(E("insert: his thumb on the phone"), "whoosh", 0.3, "the bus")
cue(E("banner") - 0.6, "phone_buzz", 0.4, "the banner buzz")
cue(E("banner") + 0.42, "whoosh", 0.22)
# s12: the card, the phone glowing again
cue(E("stat:"), "heartbeat", 0.35, "the stat card")
cue(E("the phone glows again"), "phone_buzz", 0.3)
# s14: the hit (the phone over), the tap on her row and the typing (measured), the split
cue(E("the phone turned back over"), "thud", 0.9, "the turn-over")
cue(E("split:"), "shimmer", 0.6, "the split")
# s15: sends and replies (the presses are measured), the lock
cue(E("'1pm. see you sunday' sent"), "whoosh", 0.45, "the send")
cue(E("Maya's reply"), "tick", 0.5, "the reply")
cue(E("he answers Jo"), "whoosh", 0.35)
cue(E("he locks the phone"), "click", 0.5, "the lock")
# s16: the phone into the jacket pocket (it goes in 0.8 s into the scene)
cue(SC["s16"]["start"] + 0.75, "cloth", 0.45, "footsteps")
# s17: the latch as his hand closes on it, the door swings, its bell
cue(E("close: his hand on the same handle") + 1.0, "door_latch", 0.7)
cue(op - 0.5, "door_creak", 0.6, "the door bell")
cue(op - 0.4, "door_bell", 0.55)
# s18: the notification (the opening's tick, then the buzz: the glow pulses on it), again; the breath in
cue(E("his pocket glows"), "tick", 0.6, "the notification")
cue(E("his pocket glows"), "phone_buzz", 0.6)
cue(E("his pocket glows") + 2.4, "phone_buzz", 0.4)
cue(E("he breathes in") - 0.9, "breath", 0.35)

# ------------------------------------------------------------------ write
by_scene = {}
for t, sfx, g, lab in sorted(cues):
    if g <= 0 and not lab:
        continue
    by_scene.setdefault(scene_at(t)["id"], []).append((t, sfx, g, lab))
raw = TL.read_text()
tl2 = json.loads(raw)
n = 0
for s in tl2["scenes"]:
    rows = by_scene.get(s["id"], [])
    s["cues"] = [{"id": f"{sfx}_{str(t).replace('.', '_')}", "t": t, "sfx": sfx, "gain": g} for t, sfx, g, lab in rows if g > 0]
    s["audio_interrupts"] = [{"t": t, "what": lab} for t, sfx, g, lab in rows if lab]
    n += len(s["cues"])
TL.write_text(json.dumps(tl2, indent=1, ensure_ascii=False))
print(f"{n} cues written; {sum(1 for c in cues if c[1] in ('key_tap', 'screen_tap'))} taps and keys measured from the picture")
