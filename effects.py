# effects.py - Quantum wave mechanics

import random
from settings import *


def flip_phase():
    return random.choice(["+", "-"])


def wave_check(garden, r, c, phase):
    for nr, nc in garden._adj(r, c):
        n = garden.at(nr, nc)
        if n and n.phase is not None:
            return "boost" if n.phase == phase else "cancel"
    return "flat"


def ripple_bloom(garden, r, c):
    nbrs = garden._adj(r, c)
    random.shuffle(nbrs)
    for nr, nc in nbrs:
        n = garden.at(nr, nc)
        if n and n.state == SEEDED and random.random() < 0.5:
            n.state = BLOOMED
            n.plant = None
            n.known = False
            return (nr, nc)
    return None


def clear_waves(garden):
    for r in range(ROWS):
        for c in range(COLS):
            garden.grid[r][c].phase = None
