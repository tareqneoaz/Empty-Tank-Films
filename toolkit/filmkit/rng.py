"""Determinism: every random value is seeded from (film_id, scene_id, frame, salt).

The same frame always renders identically, so any frame can be re-rendered alone,
in any order, on any machine.
"""
import hashlib
import math

import numpy as np


def seed_of(*parts):
    h = hashlib.blake2b("|".join(str(p) for p in parts).encode(), digest_size=8).digest()
    return int.from_bytes(h, "little")


def rng(*parts):
    return np.random.default_rng(seed_of(*parts))


def hash01(*parts):
    """Deterministic float in [0, 1)."""
    return (seed_of(*parts) % 10_000_019) / 10_000_019


def noise1(x, *parts):
    """Smooth 1-D value noise in [-1, 1] (for shake, flicker, trembles)."""
    i = math.floor(x)
    f = x - i
    a = hash01(i, *parts) * 2 - 1
    b = hash01(i + 1, *parts) * 2 - 1
    u = f * f * (3 - 2 * f)
    return a + (b - a) * u
