# garden.py - Core game logic

import random
from settings import *


class Tile:
    def __init__(self, r, c):
        self.r, self.c = r, c
        self.state = EMPTY
        self.plant = None
        self.known = False
        self.phase = None
        self.guard = 0

    def sow(self):
        if self.state == EMPTY and self.guard == 0:
            self.state = SEEDED
            self.plant = random.choice(PLANTS)
            self.known = False
            return True
        return False

    def scan(self):
        if self.state == SEEDED and not self.known:
            self.known = True
            return self.plant
        return None

    def tend(self, care):
        if self.state != SEEDED:
            return False
        need = CARE_MAP.get(care)
        if self.known:
            if need == self.plant:
                self.state = BLOOMED
                self.plant = None
                self.known = False
                return True
            return False
        else:
            if need == self.plant:
                self.state = BLOOMED
                self.plant = None
                return True
            self.known = True   # wrong guess reveals the type
            return False

    def infect(self):
        if self.state == EMPTY and self.guard == 0:
            self.state = SEEDED
            self.plant = random.choice(PLANTS)
            self.known = False
            return True
        return False

    def reinfect(self):
        if self.state == BLOOMED and self.guard == 0:
            self.state = SEEDED
            self.plant = random.choice(PLANTS)
            self.known = False
            return True
        return False

    def protect(self):
        if self.guard == 0:
            self.guard = GUARD_DUR
            return True
        return False

    def tick(self):
        if self.guard > 0:
            self.guard -= 1

    def safe(self):
        return self.guard > 0


class Garden:
    def __init__(self):
        self.grid       = [[Tile(r, c) for c in range(COLS)] for r in range(ROWS)]
        self.stress     = 0
        self.turn       = 1
        self.moves_left = MOVES
        self.lost       = False
        self.won        = False
        self._setup()

    def _setup(self):
        sr, sc = random.randint(1, ROWS - 2), random.randint(1, COLS - 2)
        seeds  = [(sr, sc)]
        self.grid[sr][sc].sow()

        for nr, nc in self._adj(sr, sc):
            if len(seeds) >= INIT_SEEDS:
                break
            self.grid[nr][nc].sow()
            seeds.append((nr, nc))

        while len(seeds) < INIT_SEEDS:
            br, bc = random.choice(seeds)
            for nr, nc in self._adj(br, bc):
                if (nr, nc) not in seeds and self.grid[nr][nc].state == EMPTY:
                    self.grid[nr][nc].sow()
                    seeds.append((nr, nc))
                    break

        # Place starting weed seeds near player cluster
        candidates = [
            (nr, nc)
            for sr, sc in seeds
            for nr, nc in self._adj(sr, sc)
            if (nr, nc) not in seeds and self.grid[nr][nc].state == EMPTY
        ]
        # deduplicate
        seen = set()
        unique = []
        for pos in candidates:
            if pos not in seen:
                seen.add(pos)
                unique.append(pos)
        random.shuffle(unique)
        for r, c in unique[:INIT_BLIGHT]:
            self.grid[r][c].sow()

    def at(self, r, c):
        return self.grid[r][c] if 0 <= r < ROWS and 0 <= c < COLS else None

    def do_scan(self, r, c):
        if self.moves_left <= 0:
            return None
        t = self.at(r, c)
        if t and t.state == SEEDED and not t.known:
            out = t.scan()
            if out:
                self.stress     = min(STRESS_MAX, self.stress + STRESS_SCAN)
                self.moves_left -= 1
                self._check()
                return out
        return None

    def do_tend(self, r, c, care):
        if self.moves_left <= 0:
            return False
        t = self.at(r, c)
        if t and t.state == SEEDED:
            ok              = t.tend(care)
            self.moves_left -= 1
            self._check()
            return ok
        return False

    def do_guard(self, r, c):
        if self.moves_left <= 0:
            return False
        t = self.at(r, c)
        if t and not t.safe():
            if t.protect():
                self.moves_left -= 1
                return True
        return False

    def do_rest(self):
        if self.moves_left <= 0:
            return False
        self.stress     = max(0, self.stress + STRESS_REST)
        self.moves_left -= 1
        return True

    def next_turn(self):
        if self.lost or self.won:
            return
        self._blight()
        for r in range(ROWS):
            for c in range(COLS):
                self.grid[r][c].tick()
        self.turn       += 1
        self.moves_left  = MOVES
        self._check()

    def _blight(self):
        lvl    = 0 if self.stress <= 30 else (1 if self.stress <= 60 else 2)
        chance = BLIGHT_CHANCE[lvl]
        reach  = BLIGHT_REACH[lvl]

        seeded = [
            (r, c) for r in range(ROWS) for c in range(COLS)
            if self.grid[r][c].state == SEEDED
        ]
        for r, c in seeded:
            if self.grid[r][c].safe() or random.random() > chance:
                continue
            open_n = [(nr, nc) for nr, nc in self._adj(r, c)
                      if not self.grid[nr][nc].safe()]
            random.shuffle(open_n)
            s = 0
            for nr, nc in open_n:
                if s >= reach:
                    break
                n = self.grid[nr][nc]
                if n.state == EMPTY:
                    n.infect();  s += 1
                elif n.state == BLOOMED and self.stress > 60:
                    if random.random() < 0.25:
                        n.reinfect(); s += 1

    def _adj(self, r, c):
        return [
            (r + dr, c + dc)
            for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]
            if 0 <= r + dr < ROWS and 0 <= c + dc < COLS
        ]

    def _check(self):
        """Check win/lose conditions."""
        if self.stress >= STRESS_MAX:
            self.lost = True
            return

        total = ROWS * COLS
        bl = sum(1 for r in range(ROWS) for c in range(COLS)
                 if self.grid[r][c].state == BLOOMED)
        se = sum(1 for r in range(ROWS) for c in range(COLS)
                 if self.grid[r][c].state == SEEDED)

        if bl / total >= WIN_GOAL:
            self.won = True
        if se == total:
            self.lost = True

    def info(self):
        bl = se = em = 0
        for r in range(ROWS):
            for c in range(COLS):
                s = self.grid[r][c].state
                if s == BLOOMED:  bl += 1
                elif s == SEEDED: se += 1
                else:             em += 1
        return {
            "bloomed": bl, "seeded": se, "empty": em,
            "total": ROWS * COLS, "stress": self.stress,
            "turn": self.turn, "moves": self.moves_left,
        }