"""Foley for the sound kit: small, real-world action sounds built from maths (seeded, so they rebuild the same).
Writes 48 kHz mono 16-bit wavs into assets/sfx/. Run from toolkit/:  python tools/make_foley.py

    screen_tap   a fingertip on glass            key_tap      a phone keyboard key (crisp, short)
    kbd_key      a desk keyboard key (clack)     finger_tap   a fingertip on a wooden desk (drumming)
    drawer_open  a wooden drawer sliding out     drawer_shut  sliding in, then the knock
    door_latch   a door handle's latch           door_creak   a door swinging on its hinge
    door_bell    a shop-door bell                cloth        fabric: a jacket, a pocket
    chair_creak  an office chair turning         mug_down     a ceramic mug set on a desk
    mug_lift     a mug lifted off a desk         phone_slide  a phone slid over wood
USEFUL: drip, toolbox_snap, squeak, tape_rip, valve_creak, wrench_lift, hiss, sign_bang, clamp_ratchet, squelch,
    rattle_hollow, plaster_crack, knock, pipe_groan, pipe_burst, spray, toolbox_scrape
"""
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, lfilter

SR = 48000
OUT = Path(__file__).resolve().parents[1] / "assets" / "sfx"
rng = np.random.default_rng(20261205)


def t_of(d):
    return np.arange(int(d * SR)) / SR


def band(x, lo=None, hi=None, order=2):
    if lo:
        b, a = butter(order, lo / (SR / 2), "high")
        x = lfilter(b, a, x)
    if hi:
        b, a = butter(order, hi / (SR / 2), "low")
        x = lfilter(b, a, x)
    return x


def noise(d):
    return rng.standard_normal(int(d * SR))


def decay(d, tau):
    return np.exp(-t_of(d) / tau)


def at(x, t0, total):
    out = np.zeros(int(total * SR))
    i = int(t0 * SR)
    n = min(len(x), len(out) - i)
    out[i:i + n] += x[:n]
    return out


def sine(f, d, tau, ph=0.0):
    return np.sin(2 * np.pi * f * t_of(d) + ph) * decay(d, tau)


def fade(x, ms=3):
    k = int(ms / 1000 * SR)
    x = x.copy()
    x[-k:] *= np.linspace(1, 0, k)
    x[:8] *= np.linspace(0, 1, 8)
    return x


def norm(x, peak):
    return x / (np.abs(x).max() + 1e-9) * peak


def screen_tap():
    d = 0.05
    x = band(noise(d), 1800, 9000) * decay(d, 0.0016) + 0.5 * sine(2100, d, 0.006) + 0.35 * sine(180, d, 0.008)
    return norm(fade(x), 0.55)


def key_tap():
    d = 0.035
    x = band(noise(d), 2500, 11000) * decay(d, 0.0025) + 0.45 * sine(3200, d, 0.006) + 0.3 * sine(220, d, 0.006)
    return norm(fade(x), 0.45)


def kbd_key():
    d = 0.08
    x = band(noise(d), 900, 5000) * decay(d, 0.004) + 0.6 * sine(140, d, 0.012) + 0.3 * sine(1300, d, 0.006)
    x += at(0.4 * band(noise(0.03), 1500, 6000) * decay(0.03, 0.002), 0.022, d)   # the key's return
    return norm(fade(x), 0.5)


def finger_tap():
    d = 0.09
    x = sine(210, d, 0.018) + 0.6 * sine(430, d, 0.012) + 0.5 * band(noise(d), 200, 2200) * decay(d, 0.004)
    return norm(fade(x), 0.5)


def drawer_open():
    d = 0.6
    slide = band(noise(0.42), 250, 1600) * np.sin(np.linspace(0, np.pi, int(0.42 * SR))) ** 0.7
    slide *= 1 + 0.35 * np.sin(2 * np.pi * 23 * t_of(0.42))            # wood on wood: a little chatter
    stop = sine(170, 0.15, 0.025) + 0.5 * band(noise(0.15), 150, 1800) * decay(0.15, 0.006)
    x = at(slide, 0.0, d) + at(0.8 * stop, 0.41, d)
    return norm(fade(x), 0.5)


def drawer_shut():
    d = 0.6
    slide = band(noise(0.24), 300, 1800) * np.linspace(0.3, 1, int(0.24 * SR))
    knock = sine(95, 0.3, 0.05) + 0.7 * sine(190, 0.3, 0.03) + 0.8 * band(noise(0.3), 80, 2500) * decay(0.3, 0.008)
    x = at(0.6 * slide, 0.0, d) + at(knock, 0.24, d)
    return norm(fade(x), 0.75)


def door_latch():
    d = 0.25
    click = band(noise(0.02), 2000, 9000) * decay(0.02, 0.0012)
    ring = 0.4 * sine(2350, 0.2, 0.03) + 0.25 * sine(3170, 0.2, 0.02)
    x = at(click, 0.0, d) + at(0.8 * click, 0.035, d) + at(ring, 0.035, d) + at(0.5 * sine(160, 0.1, 0.01), 0.0, d)
    return norm(fade(x), 0.55)


def door_creak():
    d = 0.8
    t = t_of(d)
    f0 = 170 + 80 * t / d
    phase = np.cumsum(f0) / SR
    stick = (phase % 1.0) < 0.18                                  # stick-slip: a buzzy, uneven creak
    x = band(stick.astype(float) - 0.18, 120, 2400) * np.sin(np.pi * t / d) ** 1.5
    x *= 0.7 + 0.3 * np.sin(2 * np.pi * 5.3 * t)
    return norm(fade(x, 20), 0.3)


def door_bell():
    d = 1.4
    x = np.zeros(int(d * SR))
    for k, t0 in enumerate((0.0, 0.075, 0.16, 0.27)):             # a small bell on a spring: a few strikes
        g = 1.0 / (1 + 0.6 * k)
        for f, w, tau in ((1870, 1.0, 0.45), (2610, 0.5, 0.25), (4470, 0.3, 0.12), (5930, 0.15, 0.08)):
            x += at(g * w * sine(f * (1 + 0.004 * k), d - t0, tau, ph=k), t0, d)
    return norm(fade(x, 30), 0.45)


def cloth():
    d = 0.4
    t = t_of(d)
    grains = band(noise(d), 700, 6000) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 9 * t + 0.4)))
    x = grains * np.sin(np.pi * t / d) ** 1.2
    return norm(fade(x, 10), 0.35)


def chair_creak():
    d = 0.45
    t = t_of(d)
    phase = np.cumsum(260 + 40 * np.sin(2 * np.pi * 2 * t)) / SR
    x = band(((phase % 1.0) < 0.2).astype(float) - 0.2, 150, 2000) * np.sin(np.pi * t / d) ** 2
    x += at(0.6 * sine(110, 0.12, 0.02), 0.0, d)
    return norm(fade(x, 10), 0.3)


def mug_down():
    d = 0.3
    x = 0.8 * sine(1180, d, 0.03) + 0.5 * sine(2930, d, 0.018) + 0.3 * sine(4150, d, 0.01) + 0.9 * sine(140, d, 0.012)
    x += 0.4 * band(noise(d), 500, 6000) * decay(d, 0.002)
    return norm(fade(x), 0.5)


def mug_lift():
    d = 0.2
    x = band(noise(0.12), 900, 5000) * np.linspace(1, 0, int(0.12 * SR))
    x = at(0.5 * x, 0.0, d) + at(0.3 * sine(1180, 0.1, 0.01), 0.0, d)
    return norm(fade(x), 0.3)


def phone_slide():
    d = 0.3
    x = band(noise(d), 900, 5000) * np.sin(np.pi * t_of(d) / d)
    return norm(fade(x, 10), 0.3)


KIT = dict(screen_tap=screen_tap, key_tap=key_tap, kbd_key=kbd_key, finger_tap=finger_tap, drawer_open=drawer_open,
           drawer_shut=drawer_shut, door_latch=door_latch, door_creak=door_creak, door_bell=door_bell, cloth=cloth,
           chair_creak=chair_creak, mug_down=mug_down, mug_lift=mug_lift, phone_slide=phone_slide)


# ------------------------------------------------------------------ USEFUL (2026-12-05): water, pipes and tools
def drip():
    d = 0.35
    t = t_of(d)
    f0 = 900 + 1400 * np.exp(-t / 0.02)                           # the bloop: a bubble's pitch sweeping up from a plip
    x = np.sin(2 * np.pi * np.cumsum(1800 - f0 + 900) / SR) * decay(d, 0.04)
    x = 0.7 * x + 0.5 * band(noise(d), 2500, 9000) * decay(d, 0.002)
    return norm(fade(x, 10), 0.45)


def toolbox_snap():
    d = 0.4
    latch = band(noise(0.03), 1500, 8000) * decay(0.03, 0.002) + 0.5 * sine(2900, 0.03, 0.01)
    lid = sine(180, 0.3, 0.04) + 0.6 * sine(510, 0.3, 0.03) + 0.4 * sine(1330, 0.3, 0.02)  # a tin lid closing
    x = at(lid, 0.0, d) + at(latch, 0.06, d) + at(0.8 * latch, 0.11, d)
    return norm(fade(x), 0.6)


def squeak():
    d = 0.55
    t = t_of(d)
    f0 = 1100 + 500 * np.sin(np.pi * t / d)                        # a dry hinge: a stick-slip whine up and down
    phase = np.cumsum(f0) / SR
    x = band(((phase % 1.0) < 0.25).astype(float) - 0.25, 600, 5000) * np.sin(np.pi * t / d) ** 1.2
    return norm(fade(x, 15), 0.35)


def tape_rip():
    d = 0.45
    t = t_of(d)
    x = band(noise(d), 800, 7000) * (0.6 + 0.4 * (np.sin(2 * np.pi * 60 * t) > 0))  # the adhesive letting go
    x *= np.sin(np.pi * np.minimum(1, t / d)) ** 0.6
    return norm(fade(x, 20), 0.4)


def valve_creak():
    d = 0.9
    t = t_of(d)
    phase = np.cumsum(70 + 25 * t / d) / SR                         # a rusted wheel: low, grinding stick-slip
    x = band(((phase % 1.0) < 0.12).astype(float) - 0.12, 60, 1500) * np.sin(np.pi * t / d) ** 0.8
    x += 0.3 * band(noise(d), 300, 2500) * np.sin(np.pi * t / d)
    return norm(fade(x, 20), 0.4)


def wrench_lift():
    d = 0.5
    ring = sine(1630, d, 0.12) + 0.6 * sine(2470, d, 0.08) + 0.3 * sine(3910, d, 0.05)   # steel on steel
    scrape = band(noise(0.1), 1500, 7000) * decay(0.1, 0.02)
    x = at(0.5 * scrape, 0.0, d) + at(0.5 * ring, 0.05, d)
    return norm(fade(x, 20), 0.4)


def hiss():
    d = 1.2
    t = t_of(d)
    x = band(noise(d), 3000, 12000) * np.minimum(1, t / 0.15) * np.minimum(1, (d - t) / 0.4)
    return norm(fade(x, 20), 0.3)


def sign_bang():
    d = 0.7
    hit = sine(95, d, 0.15) + 0.7 * sine(240, d, 0.1) + 0.5 * sine(615, d, 0.07) + 0.3 * sine(1490, d, 0.05)
    x = hit + 0.8 * band(noise(d), 100, 5000) * decay(d, 0.01)      # a metal sign against a brick wall
    return norm(fade(x, 20), 0.75)


def clamp_ratchet():
    d = 0.5
    x = np.zeros(int(d * SR))
    for k in range(6):                                              # six teeth of a ratchet
        click = band(noise(0.015), 2000, 9000) * decay(0.015, 0.0015) + 0.4 * sine(3300, 0.015, 0.004)
        x += at((1 - 0.08 * k) * click, 0.06 * k, d)
    x += 0.3 * sine(820, d, 0.06)
    return norm(fade(x, 10), 0.5)


def squelch():
    d = 0.4
    t = t_of(d)
    x = band(noise(d), 150, 1800) * np.sin(np.pi * t / d) ** 2
    x *= 1 + 0.8 * np.sin(2 * np.pi * (18 + 30 * t) * t)            # wet suction: a wobble in the noise
    x += 0.4 * np.sin(2 * np.pi * np.cumsum(300 + 500 * t / d) / SR) * decay(d, 0.08)
    return norm(fade(x, 15), 0.4)


def rattle_hollow():
    d = 0.6
    x = np.zeros(int(d * SR))
    for k, t0 in enumerate((0.0, 0.09, 0.17, 0.3, 0.38)):          # one tool knocking round an empty tin box
        hit = sine(420 + 60 * k, 0.2, 0.05) + 0.6 * sine(1150 + 90 * k, 0.2, 0.03) + 0.4 * band(noise(0.2), 400, 4000) * decay(0.2, 0.006)
        x += at((1 - 0.12 * k) * hit, t0, d)
    return norm(fade(x, 15), 0.55)


def plaster_crack():
    d = 0.8
    x = np.zeros(int(d * SR))
    for k in range(9):                                              # small dry crackles spreading
        t0 = 0.08 * k + 0.03 * rng.random()
        x += at((0.5 + 0.5 * rng.random()) * band(noise(0.03), 1200, 8000) * decay(0.03, 0.003), t0, d)
    return norm(fade(x, 15), 0.4)


def knock():
    d = 0.3
    x = sine(120, d, 0.04) + 0.8 * sine(260, d, 0.025) + 0.6 * band(noise(d), 100, 3000) * decay(d, 0.006)
    return norm(fade(x), 0.7)


def pipe_groan():
    d = 1.4
    t = t_of(d)
    f0 = 55 + 12 * np.sin(2 * np.pi * 0.7 * t)                      # the pipe under pressure: a low metal moan
    x = np.sin(2 * np.pi * np.cumsum(f0) / SR) + 0.5 * np.sin(2 * np.pi * np.cumsum(f0 * 2.7) / SR)
    x *= np.sin(np.pi * t / d) ** 1.5
    x += 0.15 * band(noise(d), 200, 1200) * np.sin(np.pi * t / d)
    return norm(fade(x, 30), 0.55)


def pipe_burst():
    d = 1.6
    t = t_of(d)
    bang = sine(60, d, 0.25) + 0.8 * sine(140, d, 0.15) + 0.5 * sine(480, d, 0.08)
    gush = band(noise(d), 400, 9000) * np.minimum(1, t / 0.05) * np.exp(-t / 1.2)
    x = bang + 1.2 * gush + 0.8 * band(noise(d), 80, 3000) * decay(d, 0.03)
    return norm(fade(x, 40), 0.9)


def spray():
    d = 3.0
    t = t_of(d)
    x = band(noise(d), 600, 10000) * (0.8 + 0.2 * np.sin(2 * np.pi * 3.1 * t))   # a steady jet, a loop-friendly bed
    x *= np.minimum(1, t / 0.2) * np.minimum(1, (d - t) / 0.3)
    return norm(fade(x, 30), 0.35)


def toolbox_scrape():
    d = 0.6
    t = t_of(d)
    x = band(noise(d), 500, 4500) * np.sin(np.pi * t / d) ** 0.8 * (1 + 0.4 * np.sin(2 * np.pi * 31 * t))
    x += 0.3 * sine(640, d, 0.2)                                    # a tin box over wet boards
    return norm(fade(x, 15), 0.4)


KIT.update(drip=drip, toolbox_snap=toolbox_snap, squeak=squeak, tape_rip=tape_rip, valve_creak=valve_creak,
           wrench_lift=wrench_lift, hiss=hiss, sign_bang=sign_bang, clamp_ratchet=clamp_ratchet, squelch=squelch,
           rattle_hollow=rattle_hollow, plaster_crack=plaster_crack, knock=knock, pipe_groan=pipe_groan,
           pipe_burst=pipe_burst, spray=spray, toolbox_scrape=toolbox_scrape)

if __name__ == "__main__":
    for name, fn in KIT.items():
        sf.write(str(OUT / f"{name}.wav"), fn().astype(np.float32), SR, subtype="PCM_16")
        print("wrote", name)
