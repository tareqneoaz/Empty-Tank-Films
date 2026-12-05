"""Every number from the style bible lives here. No magic numbers anywhere else.

Edit this file (or docs/style-bible.md, then ask Claude Code to sync it) to change the look.
All sizes are in 1080p units; the renderer scales them for preview and vertical output.
"""
from pathlib import Path

TOOLKIT = Path(__file__).resolve().parent.parent
FONTS = TOOLKIT / "assets" / "fonts"
SFX_DIR = TOOLKIT / "assets" / "sfx"

# ---------------------------------------------------------------- frame
W, H = 1920, 1080
FPS = 30
PREVIEW_SCALE = 0.5          # 960x540
VERTICAL = (1080, 1920)

# ---------------------------------------------------------------- world colours (hex)
BG = "#1B2230"               # night slate, never pure black
FLOOR = "#161C28"
WALL_LINE = "#3A4458"        # floor line, back wall edges
LINE = "#8A93A6"             # furniture outlines
FURNITURE = "#232B3B"        # furniture fill
FURNITURE_DARK = "#1E2533"
SKY_NIGHT = "#141A27"
MOON = "#C9CFDB"
SCREEN_GLOW = "#9FB4D9"      # cool phone / monitor light
LAMP_LIGHT = "#E6DCCB"       # warm-white, low saturation (NOT gold)
TEXT = "#EDEAE3"             # narration
SKY_DAY = "#B7C3CF"          # pale afternoon sky through a window
STREET = "#7E8896"
WOOD = "#6B5240"             # cafe table (dark enough never to read as gold)
WOOD_EDGE = "#86684F"
CUP = "#D9D3C6"
BLANKET = "#2E3A52"
PILLOW = "#C9CCD3"
NEON = "#E9F0FF"             # a blinding screen held up by the villain
CLOCK_DIGITS = SCREEN_GLOW   # bedside clock digits are screen-light, not red

# ---------------------------------------------------------------- accents (rules enforced by qa.py)
VILLAIN = "#A07CFF"          # violet = the sabotaging voice. Only on the villain, its text, its glow.
VILLAIN_EYE = "#F4EEFF"      # its tiny glowing dot eyes
FIRST_LIGHT = "#FFD98A"      # gold = first light. Never before the turn. Thesis line + payoff only.

# ---------------------------------------------------------------- character
SKIN = "#F2EBDD"             # round cream head and hands
SKIN_SHADE = "#D9D0BF"
INK = "#2A2F3A"              # face features
SWEATER = "#6E7F99"          # oversized blue-grey sweater
SWEATER_SHADE = "#5D6D86"
PANTS = "#2B3140"
SHOES = "#E8E4DA"
OUTLINE = "#11151E"
ASH = "#8F939B"              # drained: the sweater after the warmth leaves him
ASH_SHADE = "#7C8088"
ASH_SKIN = "#CFCCC6"
ASH_LINE = "#5A5F69"         # drained outline (ash-grey, lighter than OUTLINE)
GIRL_COAT = "#B07A5E"        # her warm coat (terracotta, NOT gold)
GIRL_COAT_SHADE = "#94644C"
GIRL_HAIR = "#3A2C27"
GIRL_PANTS = "#2E2B33"
CHAR_HEIGHT = 0.40           # share of frame height, standing (35-45%)
HEAD_R = 62                  # head radius at 1080p when standing in a wide shot

# ---------------------------------------------------------------- line boil & finish
BOIL_EVERY = 6               # frames per boil cycle; the wobble now glides between cycles every frame
                             # (director 2026-11-09: a stepped boil at 2 or 3 frames read as lag)
BOIL_PX = 1.6                # wobble amplitude
LINE_W = 3.0
GRAIN = 0.045                # 4.5 %
VIGNETTE = 0.26              # 26 % darker corners
EXPOSURE_GAMMA = 0.82       # lifts the mid-darks so dark scenes show detail; true black stays black
MIN_SHOT_LUMA = 0.20        # qa: a shot's average brightness (0-1) must reach this (fades/black cards exempt)
MIN_SHOT_LUMA_NOIR = 0.28   # noir films (2026-11-08): 0.20 let a 0.30-average film through; competitors sit at 0.37-0.56
MIN_FILM_LUMA_NOIR = 0.36   # noir films: the whole film's average brightness
LETTERBOX = 60               # px per bar at 1080p
FADE_UP_FRAMES = 3           # each new shot fades up from black

# ---------------------------------------------------------------- text
FONT = "IBMPlexMono-SemiBold.ttf"   # director (after a reference film): heavier, reads on phones
FONT_VILLAIN = "IBMPlexMono-Italic.ttf"
CAPTION_FONT = None          # narration captions; None = FONT (a film may set a handwritten one, e.g. "Caveat-Bold.ttf")
LINE_VOICE_SIZE = None       # line look: the voices' red text size; None = CAPTION_SIZE (set it when captions grow)
CAPTION_SIZE = 60            # minimum readable at 5 cm wide (viewers: was 54, too small)
CAPTION_Y = 0.16             # top safe zone, share of height (below the letterbox)
CAPTION_FADE = 0.5
CAPTION_LINE2 = 95          # a second caption line (a closing remark) sits this far below the first
HUD_SIZE = 56               # the day counter, top-left, same place every time (32 px was unreadable on phones)
VILLAIN_SIZE = 60           # viewers: small text was hard to read on phones (was 54)
VILLAIN_TEXT = "#CDB8FF"     # villain lines: a pale violet that reads on its own violet glow
VILLAIN_TEXT_NOIR = "#FF8A8A"  # noir: the Glow speaks in its own crimson, lightened to read on black (qa 23)
VILLAIN_VOICE_CLARITY = 0.5   # the villain whisper keeps half the real voice (2026-11-08: pure whisper was unclear)
VILLAIN_SIZE_NOIR = 74       # noir: whispers bigger (fresh-eyes review 2026-11-08: thin and small on a phone)
TEXT_BACKING = 0.45         # dark soft backing behind every line of text (0 = none)
MIN_TEXT_CONTRAST = 4.5     # qa: text vs what is behind it (WCAG AA; viewers could not read violet on violet)
THESIS_SIZE = 64
# ---- NOIR look (director's upgrade directive, 2026-11-06): a second look, used by films that ask for it.
# The night-slate look above stays for the films already made.
NOIR_GAMMA = 0.48            # noir films: mid-darks lifted so every shot passes qa 25 exposure (0.66 failed 20 shots); black stays black
NOIR_BG = "#000000"            # pure black canvas
NOIR_MASS_DEEP = "#0C1019"     # deep architectural masses
NOIR_MASS = "#171D2D"          # lit architectural masses, furniture
NOIR_MASS_LIT = "#2E3750"      # a rim-lit face of a mass
NOIR_RIM = "#5A6788"           # rim-light edges on furniture (never a bare wireframe: always over a filled mass)
NOIR_WHITE = "#FFFFFF"         # the hero: body and hoodie
NOIR_INK = "#050508"           # his fabric folds, outlines, under-eye circles
NOIR_SHADE = "#C9CED8"         # the far side of him (far arm, far leg)
NOIR_PANTS = "#1B1E28"
DEMON_FILL = "#050505"         # the shadow demon's body
DEMON_GLOW = "#FF1A1A"         # its neon crimson outline, eyes, grin, tendrils; screens it controls
SYSTEM_CYAN = "#00F0FF"        # the system he builds: lockbox, snapped tendrils' sparks
SUNRISE = "#FFB800"            # golden sunrise (Act IV only)

NOIR_MOONLIGHT = "#8FA3C8"     # cool moonlight shafts
HUD_TEXT = "#E8ECF2"

# ---- LINE look (director 2026-11-13, the default for new films): the modern stick man in a line-art night,
# after a reference short's whole system (concepts/style_test/reference-system.md). Crimson, cyan, gold as above.
LINE_BG = "#0B0B0D"            # near-black world
LINE_INK = "#7E828C"           # rooms and furniture: thin light-grey lines
LINE_FILL = "#15161B"          # ... over dark fills
LINE_FILL_COOL = "#1E2537"     # cloth (duvet, seats), a window's night
LINE_WARM = "#F3D9A8"          # the one warm practical light per scene (a bulb, a streetlight, a spotlight)
LINE_TEXT = "#F2EFE8"          # HUD, day label, stat card, quote card
STICK_CREAM = "#ECE5D3"        # the stick man: head and lines
STICK_SHADE = "#B9AE95"        # the far side of his head, the far limbs
STICK_CONTOUR = "#0A0A0C"      # his bold head line, face, the dark edge round every line
STICK_RAW = "#D59A8C"          # raw knuckles: pink-ash (never crimson: crimson is the habit)
LINE_PAPER = "#E9E4D8"         # letters, cards, labels
LINE_HAND_INK = "#46546A"      # looped handwriting (never readable words)
LINE_BOAT = "#7C93A8"          # the blue-grey paper boat (ONE MINUTE): never violet, never crimson
LINE_SKY_DUSK = "#2A3448"      # window skies, no gold before Act IV: dusk, night, pale dawn, day
LINE_SKY_NIGHT = "#10131C"
LINE_SKY_DAWN = "#4A5160"
LINE_SKY_DAY = "#7D8796"
LINE_GAMMA = 0.82              # the default mid-dark lift (the approved test used it); the reference averages 0.12
LINE_VOICE = "#FF3B3B"         # voices' red text: the habit's crimson a touch lighter, 4.5:1+ on the near-black (qa 23)
LINE_PROP_DARK = "#1C2230"     # props in the line rooms: jar bodies, a fridge's dark glass
LINE_PROP = "#2A2F3E"          # ... jar lids, a bowl
LINE_PROP_PANEL = "#232836"    # ... an inset door panel
LINE_CLOTH = "#3A4256"         # a dish cloth: cool blue-grey, never the habit's crimson
LINE_GRIME = "#4A443A"         # dirt, scuffs, grout
LINE_SMUDGE = "#6E6A60"        # a smudge on glass
LINE_DUST = "#8A877E"          # dust on a top edge
LINE_LIGHT_GREY = "#DCD8CC"    # a soft highlight
LINE_NOODLE = "#C9B48E"        # food, hot (pale wheat, not gold)
LINE_NOODLE_COLD = "#8F8A7E"   # ... gone cold
LINE_STEAM = "#A7A196"         # broth, steam
LINE_COAT = "#B07A5E"          # Maren's warm coat (LAST DAY seed): muted rose-brown, never gold, never crimson
LINE_HAIR = "#2B2622"          # dark hair
LINE_TAPE = "#F4F2EC"          # label tape: white; its print is STICK_CONTOUR
LINE_CARD = "#EDE6D6"          # card stock, cream
LINE_BOX = "#625B53"           # cardboard, in the dark (a moving box): grey enough never to read as gold when lifted
LINE_OFFICE_SKY = "#1C2433"    # office windows at 4-5 pm, winter (cool, never gold)
# ANY IS FINE (2026-11-19): red is the only saturated red; food, scarves and menus read amber, grey or terracotta
AIF_JOSS = "#8C8F6A"           # Joss: muted olive lines
AIF_PIM = "#6F9C98"            # Pim: muted teal lines (small, a braid, a tote)
AIF_GREYBLUE = "#7F8DA3"       # the waiter and the extras: grey-blue
AIF_COAT_HIS = "#8E9198"       # his own grey coat
AIF_COAT_OLIVE = "#5E6448"     # Joss's coat
AIF_COAT_SLATE = "#4B5468"     # the extras' coats
AIF_COAT_TERRA = "#9C6A55"     # Mara's cardigan and coat (terracotta, never red)
AIF_COAT_TEAL = "#4F7471"      # Pim's puffer
AIF_MENU = "#2E3036"           # the charcoal menu
AIF_CLOTH = "#E8E4DA"          # the white tablecloth (dimmed by the room)
AIF_BROTH = "#B9844A"          # broth and chili oil: dark amber
AIF_DUMPLING = "#E6D8BC"       # dumplings
AIF_STRING = "#F1E3C2"         # string lights: warm-white bulbs
MIN_SHOT_LUMA_LINE = 0.08      # qa 25 for line films: the reference's darkest tenth
MIN_FILM_LUMA_LINE = 0.11      # ... and its median, less a little

MAX_WORDS_PER_SEC = 2.0     # director (One Inch): 3 words/s and 1.5 s were too fast to read
MIN_CAPTION_SEC = 2.5
MIN_VILLAIN_SEC = 2.2       # whispered villain lines

# ---------------------------------------------------------------- motion
PUSH_IN = 0.08               # slow push-in over a held shot
SHAKE_PX = 18

# ---------------------------------------------------------------- sound
SR = 48000
LUFS_TARGET = -15.0          # integrated, inside -16..-14
TRUE_PEAK = -1.0
SCENE_SPREAD_DB = 5.0        # phone-simulated scene loudness spread
PHONE_HPF = 300.0
TEMPOS = {"lessons": 70, "grind": 80, "clicks": 96, "scroll": 120}

# Theme: 4 chords + a melody you could hum (MIDI notes). Roles reshape it per scene.
THEME_CHORDS = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]   # Am F C G
THEME_MELODY = [(64, 1), (67, 1), (69, 2), (67, 1), (64, 1), (62, 2),
                (60, 1), (62, 1), (64, 2), (62, 2)]                         # (note, beats)


def rgb(hexstr, a=1.0):
    """'#RRGGBB' -> (r, g, b, a) floats 0..1."""
    h = hexstr.lstrip("#")
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)


def mix(a, b, u):
    """Blend two style colours: u=0 -> a, u=1 -> b. Returns '#RRGGBB'."""
    u = min(1.0, max(0.0, u))
    ca, cb = rgb(a), rgb(b)
    return "#" + "".join(f"{round((ca[i] + (cb[i] - ca[i]) * u) * 255):02X}" for i in range(3))

# THE EYE (the-eye/): a harbour in the LINE look. Nothing in the gold band (hue 32-56, sat > 0.30) before Act IV.
ETE_SEA = "#152230"            # the sea's dark fill
ETE_SEA_LINE = "#4C6378"       # its wave lines
ETE_HULL = "#22303F"           # the luzzu's slate-blue hull fill
ETE_GUNWALE = "#6B5A4E"        # the rust-brown gunwale band (hue 26)
ETE_DISC = "#ECE9E0"           # the chalk-white bow disc
ETE_OCHRE = "#857B66"          # the paint before Act IV: a dull ochre (sat 0.23, never gold)
ETE_PUPIL = "#121417"          # the painted pupil
ETE_STONE = "#8C8676"          # limestone lines (honey-grey, sat 0.16)
ETE_NANNU = "#8A8670"          # Nannu: olive-grey lines, his flat cap
ETE_NIECE = "#C99A86"          # the niece: dusty peach (hue 18)
ETE_ZIO = "#8A6458"            # Zio: brick-brown
ETE_BAKER = "#D9D4C8"          # the baker: flour-white
ETE_SCARF = "#B98068"          # her apricot headscarf (hue 17)
ETE_CHALK = "#E8E6E0"          # chalk lines and the tide-stone
ETE_TARP = "#3C5068"           # the blue tarp
ETE_ROPE = "#9A9384"           # manila rope, the net's grey-green is LINE_INK
ETE_AWNING = "#3A4256"         # the awning's dusty blue (LINE_CLOTH's value)

# FIVE MORE MINUTES (five-more-minutes/): one Lisbon bedroom in the LINE look. Seed colours moved into the palette
# (STOP A): violet cloud and sea-green ripple -> crimson; pink notes -> pale paper; terracotta shoes -> grey-brown.
FMM_TILE = "#2B2D34"           # the cement-tile floor's pattern lines (dark, behind everything)
FMM_TILE_FILL = "#131418"      # ... the tile ground
FMM_NOTE = "#D8D1C2"           # the sticky notes: pale paper (never pink)
FMM_NOTE_INK = "#8E0E14"       # the alarm times on them: a dark crimson ink, 5:1 on the paper (phone-readable)
FMM_SHOE = "#6E5F58"           # the running shoes: grey-brown (sat 0.21: never "gold" once lifted)
FMM_SHOE_SOLE = "#C9C3B6"      # ... their soles and the off-white laces
FMM_POOL = "#040405"           # the grey pool of dread: a shadow darker than the floor
FMM_POOL_EDGE = "#4A4D55"      # ... its thin grey edge
FMM_DAWN = "#5A6272"           # the slate strip of dawn on the wall
FMM_LATE = "#C7CCD4"           # the white late-morning strip (cool, never gold)
FMM_GHOST = "#060506"          # the snooze ghost's solid body (Tomorrow-Me, the director's reference, our design)
FMM_BRASS = "#8E8A80"          # the wind-up clock's body (steel-grey: no brass, never gold)
FMM_TEE = "#3F7FB3"            # his plain blue tee (director's pick A, 2026-11-23; hue 207: never the system's cyan)
