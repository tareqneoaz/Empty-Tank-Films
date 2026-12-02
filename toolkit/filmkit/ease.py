"""Easing, tweens, arcs and springs. Nothing moves at constant speed unless asked."""
import math


def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def linear(u):
    return u


def ease_in_out(u):
    u = clamp(u)
    return u * u * (3 - 2 * u) if u < 1 else 1.0


def ease_in(u):
    u = clamp(u)
    return u * u * u


def ease_out(u):
    u = clamp(u)
    return 1 - (1 - u) ** 3


def ease_out_back(u, s=1.70158):
    """Overshoot: goes past and settles back. Save for things that pop."""
    u = clamp(u) - 1
    return u * u * ((s + 1) * u + s) + 1


def spring_ease(u, freq=3.0, damp=5.0):
    u = clamp(u)
    return 1 - math.exp(-damp * u) * math.cos(freq * 2 * math.pi * u)


EASES = {"linear": linear, "ease_in_out": ease_in_out, "ease_in": ease_in,
         "ease_out": ease_out, "ease_out_back": ease_out_back, "spring": spring_ease}


def progress(t, t0, t1):
    if t1 <= t0:
        return 1.0 if t >= t1 else 0.0
    return clamp((t - t0) / (t1 - t0))


def tween(a, b, t, t0, t1, ease="ease_in_out"):
    """Value from a to b between times t0..t1 (numbers or tuples)."""
    f = EASES[ease] if isinstance(ease, str) else ease
    u = f(progress(t, t0, t1))
    if isinstance(a, (tuple, list)):
        return tuple(x + (y - x) * u for x, y in zip(a, b))
    return a + (b - a) * u


def keys(t, frames, ease="ease_in_out"):
    """Piecewise tween through [(time, value), ...]; holds before first / after last."""
    if t <= frames[0][0]:
        return frames[0][1]
    for (t0, v0), (t1, v1) in zip(frames, frames[1:]):
        if t <= t1:
            return tween(v0, v1, t, t0, t1, ease)
    return frames[-1][1]


def arc(p0, p1, u, lift=0.25):
    """Point along an arc from p0 to p1 (motion on arcs, not straight lines)."""
    x = p0[0] + (p1[0] - p0[0]) * u
    y = p0[1] + (p1[1] - p0[1]) * u
    d = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    return (x, y - math.sin(math.pi * u) * d * lift)


def spring_follow(target_fn, t, stiffness=60.0, damping=9.0, window=1.2, dt=1 / 120):
    """Secondary motion that is still deterministic per frame.

    Integrates a damped spring chasing target_fn(time) over the last `window` seconds,
    so any frame can be rendered alone (parallel-safe). Returns the lagging value.
    """
    t0 = t - window
    x = target_fn(t0)
    v = 0.0
    s = t0
    while s < t:
        a = stiffness * (target_fn(s) - x) - damping * v
        v += a * dt
        x += v * dt
        s += dt
    return x
