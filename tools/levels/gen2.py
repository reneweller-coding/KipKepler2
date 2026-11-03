"""KIP KEPLER II's level builder: every level is a chain of hand-shaped sections (a pool gap, pillars over a pool, a
ladder up or down, an updraft shaft, a mover over a pool, a crumbling bridge, a spring, spikes, conveyors, a laser
fence, a crusher hall, a teleporter vault, a lever puzzle, a key loft, secret hollows ...) laid left to right with its floor rising and falling, then filled with the
episode's enemies, crystals, treasure, health and signs. The checker (KeplerTool check) must pass every level --
all crystals and the exit reachable, no traps, no way-back gaps, every pool left with at most two hits; a level that
fails is built again with the next seed.

    python tools/levels/gen2.py              # all 40 levels (36 + 4 secret)
    python tools/levels/gen2.py e1l3 e2s     # just these
    python tools/levels/gen2.py --keep e1l3  # keep the level even if the check fails (for looking at it)

The physics behind the numbers (docs/DESIGN.md): a jump climbs 3 cells and clears a 4-cell gap; the hero is 2 cells
tall; a pool throws him about 4 cells up, so pool surfaces stay at most 3 cells below a bank.
"""
import argparse
import os
import random
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
TOOL = os.path.join(ROOT, "bin", "msvc", "KeplerTool.exe")
OUT = os.path.join(ROOT, "assets", "levels")
LEGEND_CHARS = "abcefgijlmnopqrstuwxyzAFGIJLMNOQRSTUVWYZ0123456789!=@;:/|"

# ------------------------------------------------------------------------------------------------ the episodes

# Enemy kinds by how they are placed: ground (walk/stand on a floor), air, ceiling (hang under a ceiling), and the
# big stationary spawner. "push" kinds charge or throw and keep away from pools and spikes.
EPISODES = {
    1: dict(themes=("sky", "rig"), outdoor={"sky": True, "rig": False},
            ground=["deckhand", "skygunner", "cargoclaw", "ropemonkey", "fanbot"], air=["gullbot", "stormbuoy", "ballooner"],
            ceiling=[], spawner="nestbarge", eel=None, rider=None, push={"cargoclaw"}),
    2: dict(themes=("reef", "sunken"), outdoor={"reef": True, "sunken": False},
            ground=["shellcrab", "squirter", "sharkbot", "diver"], air=["jellyfloat", "puffer"], ceiling=["urchin"],
            spawner="clamhatch", eel="tidebiter", rider=None, push={"sharkbot"}),
    3: dict(themes=("dunes", "vault"), outdoor={"dunes": True, "vault": False},
            ground=["scarab", "sandhopper", "sunturret", "tombguard", "sandshark", "jackal", "sunsniper"], air=[],
            ceiling=["vulturebot"], spawner="obelisk", eel=None, rider=None, push={"jackal"}),
    4: dict(themes=("wreck", "crown"), outdoor={"wreck": True, "crown": False},
            ground=["deckbot", "musketeer", "cannoneer", "phantom", "echoeye", "deflector"], air=["parrotbot", "jetcorsair"],
            ceiling=[], spawner="brig", eel=None, rider="riggerbot", push={"cannoneer"}),
}
# Sections each episode likes (weights).
SECTIONS = {
    1: {"flat": 3, "poolgap": 3, "pillars": 2, "climb": 2, "updraft": 3, "drop": 2, "mover": 2, "crumble": 1, "spring": 1,
        "spikes": 1, "windrun": 2, "laser": 1, "crusher": 1},
    2: {"flat": 3, "poolgap": 3, "pillars": 3, "climb": 2, "updraft": 2, "drop": 2, "mover": 2, "crumble": 2, "spring": 1,
        "spikes": 1, "crusher": 1},
    3: {"flat": 3, "poolgap": 3, "pillars": 2, "climb": 2, "drop": 2, "mover": 1, "crumble": 3, "spring": 2, "spikes": 2,
        "windrun": 2, "crusher": 3},
    4: {"flat": 3, "poolgap": 2, "pillars": 2, "climb": 2, "updraft": 1, "drop": 2, "mover": 3, "crumble": 1, "spring": 1,
        "spikes": 1, "conveyor": 3, "laser": 2, "crusher": 2},
}
WEAPONS = {"e1l3": "repeater", "e1l6": "scatter", "e2l2": "ricochet", "e2l5": "cryo", "e3l2": "lancer", "e3l6": "mortar",
           "e4l2": "arc", "e4l5": "seeker",
           # part 2's own
           "e1l5": "gale", "e2l3": "harpoon", "e3l4": "sandblaster", "e4l3": "parrot"}
NEW_WEAPONS = ("gale", "harpoon", "sandblaster", "parrot")   # (a sign beside them says what they do)
SPECIALS = ["chip", "cube", "idol", "crown"]
POWERS = ["overdrive", "shield", "boots"]
FLAVOUR = 8   # flavour signs per episode: sign.e<N>.f1 ... f8 (tools/story/texts_world.py)
LIGHT = {"rig": "orange", "sunken": "cyan", "vault": "yellow", "crown": "yellow", "sky": "warm", "reef": "cyan",
         "dunes": "warm", "wreck": "orange"}
# Kinds that do not guard a vault (fixed guns, burrowers, mirrors).
NO_GUARD = {"sunturret", "sandshark", "echoeye", "deflector"}
# Rooms a key door may stand in (its column 1 is a plain bank there).
DOOR_ROOMS = ("flat", "poolgap", "spikes", "conveyor", "crumble", "pillars", "mover")


class Level:
    def __init__(self, ident, ep, stage, theme, rng):
        self.id, self.ep, self.stage, self.theme, self.rng = ident, ep, stage, theme, rng
        self.outdoor = EPISODES[ep]["outdoor"][theme]
        self.air_ch = " " if self.outdoor else "."
        self.W, self.H = 600, 240
        self.g = [["#"] * self.W for _ in range(self.H)]
        self.legend = {}       # char -> legend text
        self.kinds = {}        # legend text -> char
        self.top = self.H      # rows used
        self.bottom = 0
        self.right = 0
        self.floors = []       # (x, y): cells the hero can stand in (air with ground below), for placing things
        self.ceilings = []     # (x, y): air cells right under a ceiling (indoor)
        self.airspots = []     # (x, y): open air cells for fliers
        self.pools = []        # (x0, x1, surface row)
        self.hazard_x = set()  # columns next to pools/spikes (no pushers there)
        self.crystals = 0
        self.signs = []        # (x, y, key)
        self.rooms = []        # (kind, x0, x1, floor)
        self.gates = []        # (x, floor row, toggle char): lever walls, built after the sections
        self.groups = 0        # lever groups used (A, B, ...)
        self.switch_sign = self.teleport_sign = self.crusher_sign = stage > 2

    # -- cells -----------------------------------------------------------------------------------------------------
    def set(self, x, y, ch):
        if not (1 <= x < self.W - 1 and 1 <= y < self.H - 1):
            raise ValueError("outside: %d,%d" % (x, y))
        self.g[y][x] = ch
        self.top = min(self.top, y)
        self.bottom = max(self.bottom, y)
        self.right = max(self.right, x)

    def get(self, x, y):
        return self.g[y][x]

    def air(self, x0, x1, y0, y1):
        """Carves air over columns x0..x1-1, rows y0..y1-1."""
        for y in range(y0, y1):
            for x in range(x0, x1):
                self.set(x, y, self.air_ch)

    def fill(self, x0, x1, y0, y1, ch="#"):
        for y in range(y0, y1):
            for x in range(x0, x1):
                self.set(x, y, ch)

    def char(self, text):
        if text not in self.kinds:
            used = set(self.legend)
            for c in LEGEND_CHARS:
                if c not in used:
                    self.legend[c] = text
                    self.kinds[text] = c
                    break
            else:
                raise ValueError("legend full")
        return self.kinds[text]

    def pair(self):
        """Two fresh legend characters for a teleporter pair, each pad beaming to the other."""
        free = [c for c in LEGEND_CHARS if c not in self.legend]
        if len(free) < 2:
            raise ValueError("legend full")
        a, b = free[0], free[1]
        self.legend[a], self.legend[b] = "teleport %s" % b, "teleport %s" % a
        return a, b

    def group(self):
        """The next lever group's letter."""
        if self.groups >= 8:
            raise ValueError("lever groups used up")
        self.groups += 1
        return "ABCDEFGH"[self.groups - 1]

    def free(self, x, y):
        return self.g[y][x] in (" ", ".")

    def place(self, x, y, ch):
        if self.free(x, y):
            self.g[y][x] = ch
            return True
        return False

    def sky_top(self, fy):
        """Where a section's air begins above its floor: open sky outdoors, a ceiling indoors."""
        return max(2, fy - 16) if self.outdoor else fy - self.rng.randint(7, 9)


# ------------------------------------------------------------------------------------------------ the sections
# Each takes the level, its left column and floor row (the top solid row; the hero stands in the row above) and
# returns (width, floor row where it ends). It carves its air, sets its terrain and notes where things can go.

def walkable(L, x0, x1, fy):
    for x in range(x0, x1):
        L.floors.append((x, fy - 1))


def note_air(L, x0, x1, y0, y1):
    for x in range(x0, x1):
        for y in range(y0, y1):
            L.airspots.append((x, y))


def ceiling_of(L, x0, x1, top):
    if not L.outdoor:
        for x in range(x0, x1):
            L.ceilings.append((x, top))


def sec_flat(L, x, fy):
    r = L.rng
    w = r.randint(10, 16)
    top = L.sky_top(fy)
    L.air(x, x + w, top, fy)
    # a step up and down (1-2 cells) somewhere in the middle
    if w >= 12 and r.random() < 0.6:
        s0, s1 = x + r.randint(3, 5), x + w - r.randint(3, 5)
        hgt = r.randint(1, 2)
        L.fill(s0, s1, fy - hgt, fy)
        walkable(L, x, s0, fy), walkable(L, s1, x + w, fy), walkable(L, s0, s1, fy - hgt)
    else:
        walkable(L, x, x + w, fy)
    note_air(L, x + 2, x + w - 2, max(top + 1, fy - 6), fy - 3)
    ceiling_of(L, x, x + w, top)
    # treasure arcs and a crystal
    tx = x + r.randint(2, w - 4)
    for k in range(3):
        L.place(tx + k, fy - 3 - (1 if k == 1 else 0), "$")
    L.place(x + r.randint(2, w - 3), fy - 4, "*")
    return w, fy


def pool(L, x0, x1, fy, depth=2):
    """A pool between x0 and x1-1 with its surface one row below the floor (rise 1 to the banks)."""
    for xx in range(x0, x1):
        L.set(xx, fy, L.air_ch)
        for d in range(depth):
            L.set(xx, fy + 1 + d, "~")
    L.pools.append((x0, x1, fy + 1))
    for xx in range(x0 - 4, x1 + 4):
        L.hazard_x.add(xx)


def sec_poolgap(L, x, fy):
    r = L.rng
    gap = r.choice([2, 3, 3]) if L.stage < 3 else r.choice([2, 3, 3, 4])
    a, b = r.randint(3, 5), r.randint(3, 5)
    w = a + gap + b
    top = L.sky_top(fy)
    L.air(x, x + w, top, fy)
    pool(L, x + a, x + a + gap, fy)
    walkable(L, x, x + a, fy), walkable(L, x + a + gap, x + w, fy)
    note_air(L, x + 1, x + w - 1, max(top + 1, fy - 6), fy - 3)
    ceiling_of(L, x, x + w, top)
    L.place(x + a + gap // 2, fy - 3, "*")
    for k in (-1, 1):
        L.place(x + a + gap // 2 + k, fy - 3, "$")
    return w, fy


def sec_pillars(L, x, fy):
    """Pillars standing in a long pool; their tops 0-2 cells above the floor, the gaps 2-3 wide."""
    r = L.rng
    a = 3
    xs = x + a
    pillars = []
    n = r.randint(2, 4)
    for k in range(n):
        gap = r.choice([2, 2, 3]) if L.stage < 4 else r.choice([2, 3, 3])
        pw = r.choice([2, 2, 3])
        pillars.append((xs + gap, pw, r.choice([0, 1, 1, 2])))
        xs += gap + pw
    gap = r.choice([2, 3])
    w = xs - x + gap + 3
    top = L.sky_top(fy)
    L.air(x, x + w, top, fy)
    pool(L, x + a, x + w - 3, fy, depth=3)
    walkable(L, x, x + a, fy), walkable(L, x + w - 3, x + w, fy)
    for px, pw, h in pillars:
        L.fill(px, px + pw, fy - h, fy + 4)
        walkable(L, px, px + pw, fy - h)
        L.place(px + pw // 2, fy - h - 2, "*" if r.random() < 0.5 else "$")
    note_air(L, x + 2, x + w - 2, max(top + 1, fy - 7), fy - 4)
    ceiling_of(L, x, x + w, top)
    return w, fy


def ladder(L, x0, x1, y_low, y_high, top_side="right"):
    """One-way platforms (3 wide) every 3 rows from y_low (a floor row) up towards y_high (the ledge row), alternating
    sides so that the topmost one lies on `top_side`, next to the way on."""
    ys = []
    y = y_low - 3
    while y > y_high:
        ys.append(y)
        y -= 3
    xs = []
    for i, y in enumerate(ys):
        right = ((len(ys) - 1 - i) % 2 == 0) == (top_side == "right")
        px = x1 - 4 if right else x0 + 1
        for k in range(3):
            L.set(px + k, y, "-")
        walkable(L, px, px + 3, y)
        xs.append((px, y))
    return xs


def sec_climb(L, x, fy, up=True):
    """A shaft up (or down) by 6-12 rows with a ladder of platforms; the far side continues at the new floor."""
    r = L.rng
    hgt = r.randint(6, 12 if L.stage > 2 else 9)
    hgt -= hgt % 3
    sw = r.randint(7, 9)
    lo = fy if up else fy + hgt
    hi = fy - hgt if up else fy
    top = L.sky_top(hi) if L.outdoor else hi - r.randint(6, 8)
    L.air(x, x + sw, top, lo)
    # the floors: the low side fills below lo, the ledge below hi on the far (up) or near (down) side
    if up:
        walkable(L, x, x + 3, lo)
        plats = ladder(L, x, x + sw, lo, hi)
        last = plats[-1][1] if plats else lo
        if last - hi > 3:
            raise ValueError("ladder top too low")
    else:
        L.fill(x, x + 3, hi, lo)   # a ledge at the top left to come in on
        walkable(L, x, x + 3, hi)
        walkable(L, x + 3, x + sw, lo)
        plats = ladder(L, x + 2, x + sw, lo, hi, top_side="left")
    note_air(L, x + 2, x + sw - 2, top + 2, lo - 3)
    ceiling_of(L, x, x + sw, top)
    for px, py in plats[::2]:
        L.place(px + 1, py - 2, "*" if r.random() < 0.6 else "$")
    # a secret hollow at the shaft's foot, behind a fake wall: in the rock under the far ledge (up) or in the ledge he
    # came in on (down)
    if r.random() < 0.55:
        if up:
            hollow(L, x + sw + 1, x + sw + 3, x + sw, lo)
        else:
            hollow(L, x, x + 2, x + 2, lo)
    out = hi if up else lo
    return sw, out


def hollow(L, x0, x1, xw, fy, extra=None):
    """A secret hollow on floor row fy: cells x0..x1-1, two rows high, behind a fake wall in column xw. Its upper row
    is the secret zone, the lower one holds treasure and `extra` at the far end."""
    cells = [(xx, yy) for xx in range(min(x0, xw), max(x1, xw + 1)) for yy in (fy - 2, fy - 1)]
    if any(L.g[yy][xx] != "#" for xx, yy in cells) or any(L.g[fy - 3][xx] != "#" for xx in range(x0, x1)):
        return False
    extra = extra or secret_extra(L)
    for yy in (fy - 2, fy - 1):
        L.set(xw, yy, "X")
    far = x1 - 1 if x0 > xw else x0
    for xx in range(x0, x1):
        L.set(xx, fy - 2, "?")
        L.set(xx, fy - 1, extra if xx == far else "$")
    return True


def secret_extra(L):
    """What a secret holds besides its treasure: big health, a power-up or a special treasure."""
    k = L.rng.random()
    if k < 0.35:
        return "H"
    if k < 0.65:
        return L.char("power %s" % L.rng.choice(POWERS))
    return L.char("treasure %s" % L.rng.choice(SPECIALS))


def sec_drop(L, x, fy):
    return sec_climb(L, x, fy, up=False)


def sec_updraft(L, x, fy):
    """Up by 8-12 rows in an updraft: a column (3 wide) right in front of a rock ledge carries the hero up until he
    drifts over the ledge; going back he steps off the ledge into the column and drifts left out of it to fall."""
    r = L.rng
    hgt = r.randint(8, 12)
    sw = 7
    hi = fy - hgt
    top = L.sky_top(hi) if L.outdoor else hi - r.randint(6, 8)
    L.air(x, x + sw, top, fy)
    wind = L.char("wind 0 %d" % r.choice([240, 260, 280]))
    for yy in range(hi - 3, fy):
        for xx in range(x + 1, x + 4):
            L.set(xx, yy, wind)
    L.fill(x + 4, x + sw, hi, fy)
    walkable(L, x, x + 1, fy), walkable(L, x + 4, x + sw, hi)
    L.place(x + 5, hi - 3, "*")
    note_air(L, x + 4, x + sw, top + 2, hi - 3)
    ceiling_of(L, x, x + sw, top)
    L.signs.append((x, fy - 1, "updraft"))
    return sw, hi


def sec_mover(L, x, fy):
    r = L.rng
    span = r.randint(8, 11)
    a, b = 3, 3
    w = a + span + b
    top = L.sky_top(fy)
    L.air(x, x + w, top, fy)
    pool(L, x + a, x + a + span, fy)
    walkable(L, x, x + a, fy), walkable(L, x + a + span, x + w, fy)
    mw = 3
    m = L.char("mover %d 0 %d" % (span - mw, r.choice([55, 65, 75])))
    for k in range(mw):
        L.set(x + a + k, fy, m)
    L.place(x + a + span // 2, fy - 4, "*")
    # treasure at head height along the ride
    for xx in range(x + a + 1, x + a + span - 1, 3):
        L.place(xx, fy - 2, "$")
    ep = EPISODES[L.ep]
    if ep["rider"] and r.random() < 0.6:
        L.set(x + a + 1, fy - 1, L.char("enemy %s" % ep["rider"]))
    note_air(L, x + 2, x + w - 2, max(top + 1, fy - 7), fy - 4)
    ceiling_of(L, x, x + w, top)
    return w, fy


def sec_crumble(L, x, fy):
    r = L.rng
    span = r.randint(5, 7)
    a, b = 3, 3
    w = a + span + b
    top = L.sky_top(fy)
    L.air(x, x + w, top, fy)
    pool(L, x + a, x + a + span, fy)
    for k in range(span):
        L.set(x + a + k, fy, "_")
    walkable(L, x, x + w, fy)
    L.place(x + a + span // 2, fy - 3, "*")
    for xx in range(x + a, x + a + span, 2):
        L.place(xx, fy - 2, "$")
    note_air(L, x + 2, x + w - 2, max(top + 1, fy - 6), fy - 3)
    ceiling_of(L, x, x + w, top)
    return w, fy


def sec_spring(L, x, fy):
    """A spring up to a ledge 8-9 rows higher; dropping back down lands beside the spring."""
    r = L.rng
    hgt = r.choice([8, 9])
    w = 8
    hi = fy - hgt
    top = L.sky_top(hi) if L.outdoor else hi - r.randint(6, 8)
    L.air(x, x + w, top, fy)
    L.set(x + 2, fy - 1, L.char("spring"))
    walkable(L, x + 3, x + w, fy)
    L.fill(x + w - 3, x + w, hi, fy - 3)
    walkable(L, x + w - 3, x + w, hi)
    L.place(x + 2, hi - 3, "*")
    note_air(L, x + 3, x + w - 3, top + 2, fy - 4)
    ceiling_of(L, x, x + w, top)
    if L.stage <= 2:
        L.signs.append((x + 5, fy - 1, "spring"))
    return w, hi


def sec_spikes(L, x, fy):
    r = L.rng
    sp = r.choice([2, 3])
    a, b = r.randint(3, 5), r.randint(3, 5)
    w = a + sp + b
    top = L.sky_top(fy)
    L.air(x, x + w, top, fy)
    for k in range(sp):
        L.set(x + a + k, fy - 1, "^")
    for xx in range(x + a - 4, x + a + sp + 4):
        L.hazard_x.add(xx)
    walkable(L, x, x + a, fy), walkable(L, x + a + sp, x + w, fy)
    L.place(x + a + sp // 2, fy - 4, "$")
    L.place(x + a - 1, fy - 3, "$"), L.place(x + a + sp, fy - 3, "$")
    note_air(L, x + 2, x + w - 2, max(top + 1, fy - 6), fy - 3)
    ceiling_of(L, x, x + w, top)
    return w, fy


def sec_windrun(L, x, fy):
    """A run with a steady wind (a headwind one way, a tailwind the other); gaps stay 2 so both ways work."""
    r = L.rng
    w = r.randint(12, 16)
    top = L.sky_top(fy)
    L.air(x, x + w, top, fy)
    drift = r.choice([-55, -50, 50, 55])
    wind = L.char("wind %d" % drift)
    for yy in range(max(top, fy - 6), fy):
        for xx in range(x + 1, x + w - 1):
            L.set(xx, yy, wind)
    g0 = x + w // 2 - 1
    pool(L, g0, g0 + 2, fy)
    walkable(L, x, g0, fy), walkable(L, g0 + 2, x + w, fy)
    L.place(g0, fy - 3, "*")
    note_air(L, x + 2, x + w - 2, max(top + 1, fy - 6), fy - 3)
    ceiling_of(L, x, x + w, top)
    L.signs.append((x + 1, fy - 1, "wind"))
    return w, fy


def sec_conveyor(L, x, fy):
    r = L.rng
    w = r.randint(12, 16)
    top = L.sky_top(fy)
    L.air(x, x + w, top, fy)
    c = L.char("conveyor %d" % r.choice([-1, 1]))
    for xx in range(x + 2, x + w - 2):
        L.set(xx, fy, c)
    walkable(L, x, x + w, fy)
    L.place(x + w // 2, fy - 3, "*")
    for xx in range(x + 3, x + w - 3, 3):
        L.place(xx, fy - 1, "$")
    note_air(L, x + 2, x + w - 2, max(top + 1, fy - 6), fy - 3)
    ceiling_of(L, x, x + w, top)
    return w, fy


def sec_laser(L, x, fy):
    """Laser fences from the ceiling (indoors; outdoors a gantry is built for them)."""
    r = L.rng
    w = r.randint(12, 15)
    top = fy - 6 if L.outdoor else L.sky_top(fy)
    if L.outdoor:
        L.air(x, x + w, 2, fy)
        L.fill(x + 2, x + w - 2, top - 1, top)   # the gantry
        top_air = top
    else:
        L.air(x, x + w, top, fy)
        top_air = top
    for k, xx in enumerate((x + 4, x + w - 5)):
        on, off = r.choice([(1.4, 1.6), (1.2, 1.8), (1.6, 1.4)])
        L.set(xx, top_air, L.char("laser v %.1f %.1f %.1f" % (on, off, k * 0.8)))
    walkable(L, x, x + w, fy)
    L.place(x + w // 2, fy - 3, "*")
    for xx in (x + 2, x + 6, x + w - 3):
        L.place(xx, fy - 1, "$")
    if L.stage <= 3 and L.ep in (1, 4):
        L.signs.append((x + 1, fy - 1, "laser"))
    return w, fy


def sec_vault(L, x, fy):
    """A stretch with a teleporter pad on a ledge over the way (walking under it never beams); the pad beams Kip into
    a sealed vault deep in the rock below and back: rows of treasure, a special one, a power-up, now and then a
    guard."""
    r = L.rng
    w = r.randint(12, 14)
    top = L.sky_top(fy) if L.outdoor else fy - 9
    L.air(x, x + w, top, fy)
    walkable(L, x, x + w, fy)
    px = x + r.randint(4, w - 7)
    for k in range(3):
        L.set(px + k, fy - 3, "-")
    walkable(L, px, px + 3, fy - 3)
    vf = fy + r.randint(9, 12)
    vx0, vx1 = x + 1, x + w - 1
    for yy in range(vf - 4, vf):
        for xx in range(vx0, vx1):
            if L.g[yy][xx] != "#":
                raise ValueError("vault hits a cave")
            L.set(xx, yy, ".")
    a, b = L.pair()
    L.set(px + 1, fy - 4, a)
    L.set(vx0 + 1, vf - 1, b)
    for xx in range(vx0 + 3, vx1):
        L.set(xx, vf - 1, "$")
        if (xx - vx0) % 2 == 1:
            L.set(xx, vf - 3, "$")
    L.set(vx1 - 1, vf - 3, L.char("treasure %s" % r.choice(SPECIALS[:3] if L.stage < 5 else SPECIALS[1:])))
    L.set(vx0 + 2, vf - 3, L.char("power %s" % r.choice(POWERS)))
    L.set((vx0 + vx1) // 2, vf - 4, L.char("light %s 6" % LIGHT.get(L.theme, "yellow")))
    ep = EPISODES[L.ep]
    guards = [k for k in ep["ground"] if k not in ep["push"] and k not in NO_GUARD]
    if L.stage >= 3 and guards and r.random() < 0.6:
        L.set(vx1 - 3, vf - 1, L.char("enemy %s" % r.choice(guards)))
    note_air(L, x + 2, x + w - 2, max(top + 1, fy - 8), fy - 5)
    ceiling_of(L, x, x + w, top)
    if not L.teleport_sign:
        L.signs.append((x + 1, fy - 1, "teleport"))
        L.teleport_sign = True
    return w, fy


def sec_gate(L, x, fy):
    """A lever puzzle. Either a wall across the way that a lever on a high shelf opens (platforms up to it), or a pit
    too wide to jump whose bridge appears when the lever on the far side is shot."""
    r = L.rng
    g = L.group()
    if r.random() < 0.5:
        w = 16   # (the wall far enough from the shelf that a jump off it does not land in the gate)
        top = L.sky_top(fy) if L.outdoor else fy - 11
        L.air(x, x + w, top, fy)
        hi = fy - 7
        ladder(L, x, x + 6, fy, hi)
        L.fill(x + 5, x + 9, hi, hi + 1)
        L.set(x + 7, hi - 1, L.char("switch %s" % g))
        L.place(x + 6, hi - 1, "$"), L.place(x + 8, hi - 1, "$")
        walkable(L, x, x + w, fy), walkable(L, x + 5, x + 9, hi)
        L.gates.append((x + w - 2, fy, L.char("toggle %s solid" % g)))
        L.place(x + 11, fy - 3, "*")
        note_air(L, x + 10, x + w - 3, max(top + 1, fy - 8), fy - 3)
    else:
        gap = r.choice([6, 7])
        a, b = 4, 5
        w = a + gap + b
        top = L.sky_top(fy)
        L.air(x, x + w, top, fy)
        pool(L, x + a, x + a + gap, fy)
        t = L.char("toggle %s empty" % g)
        for xx in range(x + a, x + a + gap):
            L.set(xx, fy, t)
        for xx in range(x + a + 1, x + a + gap, 2):
            L.place(xx, fy - 2, "$")
        L.set(x + a + gap + 2, fy - 1, L.char("switch %s" % g))
        walkable(L, x, x + a, fy), walkable(L, x + a + gap, x + w, fy)
        L.place(x + w - 2, fy - 3, "*")
        note_air(L, x + 1, x + w - 1, max(top + 1, fy - 7), fy - 4)
    ceiling_of(L, x, x + w, top)
    if not L.switch_sign:
        L.signs.append((x + 1, fy - 1, "switch"))
        L.switch_sign = True
    return w, fy


def sec_crusher(L, x, fy):
    """A low hall with crushers slamming down from its ceiling (outdoors under a gantry): count the beat, then dash.
    The treasure right under a crusher is bait."""
    r = L.rng
    n = r.choice([2, 3]) if L.stage > 2 else 2
    w = 4 * n + 5
    if L.outdoor:
        L.air(x, x + w, L.sky_top(fy), fy)
        L.fill(x + 1, x + w - 1, fy - 6, fy - 5)
    else:
        L.air(x, x + w, fy - 5, fy)
    period = r.choice([2.6, 2.8, 3.0, 3.2])
    for k in range(n):
        cx = x + 3 + 4 * k
        L.set(cx, fy - 5, L.char("crusher 4 %.1f %.1f" % (period, k * period / n)))
        L.place(cx, fy - 1, "$")
        L.place(cx + 2, fy - 2, "$")
    walkable(L, x, x + w, fy)
    L.place(x + w - 2, fy - 2, "*")
    if not L.crusher_sign:
        L.signs.append((x + 1, fy - 1, "crusher"))
        L.crusher_sign = True
    return w, fy


SECTION_FN = {"flat": sec_flat, "poolgap": sec_poolgap, "pillars": sec_pillars, "climb": sec_climb, "drop": sec_drop,
              "updraft": sec_updraft, "mover": sec_mover, "crumble": sec_crumble, "spring": sec_spring,
              "spikes": sec_spikes, "windrun": sec_windrun, "conveyor": sec_conveyor, "laser": sec_laser,
              "vault": sec_vault, "gate": sec_gate, "crusher": sec_crusher}


# ------------------------------------------------------------------------------------------------ the extras

def door_wall(L, x, fy, ch):
    """A wall across the way at column x with a door (3 cells of `ch`: d, D or a lever group's toggle) on the floor.
    Outdoors it reaches the top of the map and is terrain B, which the sky clearing in write() leaves standing."""
    top = L.top if L.outdoor else fy - 12
    for y in range(top, fy - 3):
        if L.outdoor:
            L.set(x, y, "%")
        elif L.g[y][x] not in ("#", "%"):
            L.set(x, y, "#")
    for y in range(fy - 3, fy):
        L.set(x, y, ch)


def key_loft(L, x0, x1, fy, colour):
    """A loft above a flat stretch: a ladder up to a ledge with the key on it."""
    if x1 - x0 < 8:
        return False
    hi = fy - 9
    if not L.outdoor:
        L.air(x0, x1, hi - 4, fy)
    ladder(L, x0, x0 + 6, fy, hi)
    L.fill(x0 + 5, x1 - 1, hi, hi + 1)
    L.set(x1 - 3, hi - 1, "k" if colour == "blue" else "K")
    L.place(x0 + 7, hi - 1, "$")
    return True


def crystal_loft(L, x0, x1, fy):
    """A gallery over a flat stretch: a ladder up to a ledge 9 rows higher with crystals and treasure on it."""
    if x1 - x0 < 9 or any(L.g[fy - 1][xx] not in " .$*" for xx in range(x0, x1)):
        return False
    hi = fy - 9
    if not L.outdoor:
        L.air(x0, x1, hi - 4, fy)
    ladder(L, x0, x0 + 6, fy, hi)
    L.fill(x0 + 5, x1, hi, hi + 1)
    for k, xx in enumerate(range(x0 + 6, x1 - 1, 2)):
        L.set(xx, hi - 1, "*" if k % 2 == 0 else "$")
    walkable(L, x0 + 5, x1, hi)
    return True


def secret_room(L, x, fy, extra=None):
    """A hollow block on the floor (6 wide, 3 high) that looks solid: fake walls (X) on both sides, inside two rows
    of treasure and the secret; the way goes over its roof or straight through it."""
    if any(L.g[y][xx] not in " .$*" for xx in range(x - 1, x + 7) for y in range(fy - 4, fy)):
        return False
    if any(L.g[fy][xx] not in "#%" for xx in range(x - 1, x + 7)):
        return False
    L.fill(x, x + 6, fy - 3, fy - 2)
    for y in (fy - 2, fy - 1):
        L.set(x, y, "X"), L.set(x + 5, y, "X")
        for xx in range(x + 1, x + 5):
            L.set(xx, y, "?" if y == fy - 2 else ".")
    for xx in range(x + 1, x + 4):
        L.set(xx, fy - 1, "$")
    L.set(x + 4, fy - 1, extra if extra else secret_extra(L))
    return True


def lights(L, every=10):
    colours = {"rig": "orange", "sunken": "cyan", "vault": "yellow", "crown": "yellow"}
    c = L.char("light %s 6" % colours.get(L.theme, "yellow"))
    for (x, y) in L.ceilings[::every]:
        if L.free(x, y + 1):
            L.set(x, y + 1, c)


def populate(L, last_room_x):
    r = L.rng
    ep = EPISODES[L.ep]
    s = L.stage
    signs = {(x, y) for (x, y, _) in L.signs}   # (their cells stay free)
    floors = [(x, y) for (x, y) in L.floors if L.free(x, y) and L.g[y + 1][x] in "#%_" and 6 < x < last_room_x
              and (x, y) not in signs]
    r.shuffle(floors)
    n_ground = 9 + 2 * s
    n_air = (4 + s) if ep["air"] else 0
    placed = set()
    def ok(x, y):
        return all(abs(x - px) > 3 or abs(y - py) > 2 for (px, py) in placed)
    kinds = ep["ground"]
    for (x, y) in floors:
        if n_ground <= 0:
            break
        if not ok(x, y):
            continue
        k = r.choice(kinds)
        if k in ep["push"] and x in L.hazard_x:
            continue
        if k in ("cannoneer",) and not (L.free(x + 1, y) and L.free(x, y - 1) and L.free(x, y - 2)):
            continue
        amb = " ambush" if r.random() < 0.12 + 0.02 * s else ""
        L.set(x, y, L.char("enemy %s%s" % (k, amb)))
        placed.add((x, y))
        n_ground -= 1
    air = [(x, y) for (x, y) in L.airspots if L.free(x, y) and 6 < x < last_room_x]
    r.shuffle(air)
    for (x, y) in air:
        if n_air <= 0:
            break
        if not ok(x, y):
            continue
        L.set(x, y, L.char("enemy %s" % r.choice(ep["air"])))
        placed.add((x, y))
        n_air -= 1
    if ep["ceiling"]:
        ceil = [(x, y) for (x, y) in L.ceilings if L.free(x, y + 1) and L.free(x, y + 2) and 6 < x < last_room_x]
        r.shuffle(ceil)
        for (x, y) in ceil[:2 + s // 2]:
            if ok(x, y + 1):
                L.set(x, y + 1, L.char("enemy %s" % r.choice(ep["ceiling"])))
                placed.add((x, y + 1))
    if ep["eel"]:
        for (x0, x1, sy) in L.pools:
            if x1 - x0 >= 3 and r.random() < 0.5 and L.free((x0 + x1) // 2, sy - 1):
                L.set((x0 + x1) // 2, sy - 1, L.char("enemy %s" % ep["eel"]))
    # a spawner in a long flat stretch (stage 4 on)
    if s >= 4:
        for (x, y) in floors:
            if all(L.free(x + dx, y - dy) for dx in range(0, 2) for dy in range(0, 3)) and L.g[y + 1][x + 1] in "#%" \
                    and ok(x, y) and x not in L.hazard_x:
                L.set(x, y, L.char("enemy %s" % ep["spawner"]))
                placed.add((x, y))
                break
    # health and ammo along the way
    for i, (x, y) in enumerate(sorted(floors)):
        if L.free(x, y) and i % 32 == 16:
            L.set(x, y, "+" if i % 64 == 16 else "H" if i % 192 == 48 else "&")


def build(ident, ep, stage, theme, seed, secret=False, force=None):
    rng = random.Random(seed)
    L = Level(ident, ep, stage, theme, rng)
    x, fy = 2, 150
    # the start: a flat landing
    L.air(x, x + 8, L.sky_top(fy), fy)
    walkable(L, x + 4, x + 8, fy)
    L.set(x + 2, fy - 1, "P")
    x += 8
    weights = SECTIONS[ep]
    names = list(weights)
    n_rooms = 14 + stage + (2 if secret else 0)
    plan = list(force) if force else []
    for i in range(0 if force else n_rooms):
        k = rng.choices(names, [weights[n] for n in names])[0]
        if plan and plan[-1] == k and k not in ("flat", "poolgap"):
            k = "flat"
        plan.append(k)
    # the puzzles: a teleporter vault in every level, lever puzzles from stage 2, more of both later on
    if not force:
        puzzles = ["vault"] + ["gate"] * (stage >= 2 or secret) + ["vault"] * (stage >= 5 or secret) + \
            ["gate"] * (stage >= 6 or secret)
        for k in puzzles:
            plan.insert(rng.randint(2, len(plan) - 2), k)
    # keep the floor within a band: climbs and drops balance
    level_y = fy
    rooms = []
    cp_every = max(3, n_rooms // 3)
    flat_spans = []
    for i, k in enumerate(plan):
        if not force and k in ("climb", "updraft", "spring") and level_y < 150 - 30:
            k = "drop"
        if not force and k == "drop" and level_y > 150 + 30:
            k = "climb"
        if x > 340:
            break   # (maps are at most 400 wide)
        w, nfy = SECTION_FN[k](L, x, level_y)
        rooms.append((k, x, x + w, level_y, nfy))
        if k in ("flat", "conveyor", "laser", "windrun"):
            flat_spans.append((x, x + w, level_y))
        if i > 0 and i % cp_every == 0:
            L.place(x + 1, level_y - 1, "C")
        x += w
        level_y = nfy
    # the exit
    top = L.sky_top(level_y)
    L.air(x, x + 10, top, level_y)
    walkable(L, x, x + 4, level_y)
    L.set(x + 6, level_y - 1, "E")
    exit_x = x + 6
    last_room_x = x
    ceiling_of(L, x, x + 10, top)
    # the lever walls
    for (gx, gfy, ch) in L.gates:
        door_wall(L, gx, gfy, ch)
    # keys and doors: a blue key from stage 2, a gold one too from 5; each on a loft before its door, the door in a
    # plain room further on (the gold door before the blue one)
    used = 0
    for colour, ch, at in (("blue", "d", -1), ("gold", "D", -2)):
        if stage < (2 if colour == "blue" else 5) or len(flat_spans) < used + 2:
            continue
        k0 = flat_spans[used]
        doors = [rm for rm in rooms if rm[0] in DOOR_ROOMS and rm[1] > k0[1] + 4]
        if len(doors) < -at:
            continue
        door_room = doors[at]
        if key_loft(L, k0[0] + 1, k0[1] - 1, k0[2], colour):
            door_wall(L, door_room[1] + 1, door_room[3], ch)
            used += 1
    # secrets: hollow blocks on two flat stretches where they fit (the warp to the secret level in the first)
    extra = L.char("warp e%ds" % ep) if ident in ("e1l4", "e2l3", "e3l5", "e4l4") else None
    found = 0
    for (fx0, fx1, ffy) in flat_spans[::-1]:
        if found < 2 and any(secret_room(L, xx, ffy, extra if found == 0 else None) for xx in range(fx0 + 1, fx1 - 7)):
            found += 1
    # crystal galleries: a ladder up to a ledge over most flat stretches (not the ones with key lofts)
    for (fx0, fx1, ffy) in flat_spans[used:]:
        if rng.random() < 0.75 and fx1 - fx0 >= 10:
            crystal_loft(L, fx0 + 1, fx1 - 1, ffy)
    if ident in WEAPONS:
        sp = [(xx, yy) for (xx, yy) in L.floors if L.free(xx, yy) and 10 < xx < 60]
        if sp:
            xx, yy = sp[len(sp) // 2]
            L.set(xx, yy, L.char("weapon %s" % WEAPONS[ident]))
            if WEAPONS[ident] in NEW_WEAPONS:
                for sx in (xx - 2, xx + 2, xx - 3, xx + 3, xx - 4, xx + 4, xx - 1, xx + 1, xx - 5, xx + 5, xx - 6, xx + 6):
                    if L.free(sx, yy) and L.g[yy + 1][sx] in "#%-":
                        L.signs.append((sx, yy, "weapon"))
                        break
    if ident == "e1l1":
        for k, key in enumerate(("run", "jump", "shoot", "crystal")):
            L.signs.append((4 + 2 * k, 149, key))
        L.signs.append((exit_x - 3, level_y - 1, "exit"))
    populate(L, last_room_x)
    # a sign with a word from the locals
    spots = [(xx, yy) for (xx, yy) in L.floors if L.free(xx, yy) and 20 < xx < last_room_x - 10]
    if spots and ident != "e1l1":
        sx, sy = rng.choice(spots)
        L.signs.append((sx, sy, "f%d" % rng.randint(1, FLAVOUR)))
    # every level has 15+ crystals: top up on floors
    count = sum(row.count("*") for row in L.g)
    spots = [(xx, yy) for (xx, yy) in L.floors if L.free(xx, yy) and L.free(xx, yy - 1)]
    rng.shuffle(spots)
    while count < 15 + stage and spots:
        xx, yy = spots.pop()
        L.set(xx, yy - 1, "*")
        count += 1
    if not L.outdoor or L.theme in ("sunken", "vault", "crown", "rig"):
        lights(L)
    return L


def write(L, header, lore=None):
    # crop to the used rows / columns (plus the border)
    y0, y1 = max(0, L.top - 1), min(L.H, L.bottom + 4)
    x1 = min(L.W, L.right + 3)
    rows = [L.g[y][:x1] for y in range(y0, y1)]
    if L.outdoor:
        # open sky: no rock above the highest air of a column
        for x in range(x1):
            for row in rows:
                if row[x] != "#":
                    break
                row[x] = " "
    # close the map: top row and both sides solid
    for x in range(x1):
        if rows[0][x] not in "#%":
            rows[0][x] = "#"
    for row in rows:
        for x in (0, x1 - 1):
            if row[x] not in "#%":
                row[x] = "#"
    signs = {}
    for (sx, sy, key) in L.signs:
        yy = sy - y0
        if 0 < yy < len(rows) and rows[yy][sx] in " .":
            common = ("updraft", "wind", "spring", "laser", "switch", "teleport", "crusher")
            k = "sign.%s.%s" % (L.id, key) if key not in common else "sign.common.%s" % key
            if key[0] == "f" and key[1:].isdigit():
                k = "sign.e%d.%s" % (L.ep, key)
            if k in signs.values() and key in common:
                continue
            c = L.char("sign %s" % k)
            rows[yy][sx] = c
            signs[c] = k
    if lore:
        # the logbook page: on the first free floor cell after a third of the way
        for (fx, fy) in sorted(L.floors):
            yy = fy - y0
            if fx > x1 // 3 and 0 < yy < len(rows) and rows[yy][fx] in " ." and rows[yy + 1][fx] in "#%":
                rows[yy][fx] = L.char("lore %s" % lore)
                break
    lines = ["# %s -- built by tools/levels/gen2.py (seed %d)" % (L.id, header.pop("seed"))]
    for k, v in header.items():
        lines.append("%-9s %s" % (k, v))
    for c, text in L.legend.items():
        lines.append("legend %s  %s" % (c, text))
    lines.append("map")
    lines += ["".join(r).rstrip() for r in rows]
    lines.append("end")
    with open(os.path.join(OUT, L.id + ".txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")


def check(ident):
    r = subprocess.run([TOOL, "check", os.path.join(OUT, ident + ".txt")], capture_output=True, text=True)
    out = r.stdout + r.stderr
    last = [l for l in out.splitlines() if l.startswith(("OK", "FAIL"))]
    ok = bool(last) and last[-1].startswith("OK") and "trap places 0," in last[-1] and "no-way-back places 0," in last[-1] \
        and "deep pool cells 0" in last[-1]
    return ok, out


# ------------------------------------------------------------------------------------------------ the levels

NAMES = {
    "e1l1": ("Arrival Pier", "Ankunftssteg"), "e1l2": ("Ballast Row", "Ballastgasse"),
    "e1l3": ("The Wind Market", "Der Windmarkt"), "e1l4": ("Gull Roost Docks", "Möwendocks"),
    "e1l5": ("Fuel Rig Seven", "Tankbohrinsel Sieben"), "e1l6": ("Updraft Chimneys", "Aufwindschlote"),
    "e1l7": ("Stormfront Gantries", "Sturmfront-Gerüste"), "e1l8": ("The Weather Tower", "Der Wetterturm"),
    "e1l9": ("The Stormcaller", "Der Sturmrufer"),
    "e2l1": ("Pirate Lagoon", "Piratenlagune"), "e2l2": ("Coral Terraces", "Korallenterrassen"),
    "e2l3": ("The Kelp Maze", "Das Tanglabyrinth"), "e2l4": ("Tide Pools", "Gezeitentümpel"),
    "e2l5": ("Drowned Plaza", "Versunkener Platz"), "e2l6": ("Bubble Lifts", "Blasenaufzüge"),
    "e2l7": ("The Sunken Archive", "Das versunkene Archiv"), "e2l8": ("Abyss Gate", "Abgrundtor"),
    "e2l9": ("The Leviathan", "Der Leviathan"),
    "e3l1": ("Caravan Rest", "Karawanenrast"), "e3l2": ("Glass Dunes", "Glasdünen"),
    "e3l3": ("The Buried Gate", "Das verschüttete Tor"), "e3l4": ("Sandstorm Ridge", "Sandsturmgrat"),
    "e3l5": ("Hall of Lenses", "Halle der Linsen"), "e3l6": ("Molten Treasury", "Die glühende Schatzkammer"),
    "e3l7": ("Quicksand Flats", "Treibsandebene"), "e3l8": ("The Founders' Forge", "Die Schmiede der Gründer"),
    "e3l9": ("The Sphinx Engine", "Die Sphinxmaschine"),
    "e4l1": ("Boarding Chains", "Enterketten"), "e4l2": ("Scrap Galleons", "Schrottgaleonen"),
    "e4l3": ("Cannon Decks", "Kanonendecks"), "e4l4": ("The Rigging", "Die Takelage"),
    "e4l5": ("Brig and Bilge", "Brigg und Bilge"), "e4l6": ("Velvet Halls", "Samthallen"),
    "e4l7": ("The Starlight Vaults", "Die Sternlichtgewölbe"), "e4l8": ("Throne of Echoes", "Thron der Echos"),
    "e4l9": ("The Echo", "Das Echo"),
    "e1s": ("Sky Smugglers' Den", "Schmugglernest im Himmel"), "e2s": ("Pearl Grotto", "Perlengrotte"),
    "e3s": ("The Sealed Vault", "Das versiegelte Gewölbe"), "e4s": ("Vesper's Hoard", "Vespers Hort"),
}
# stage -> theme index (0 or 1) and darkness per episode
THEME_OF = {1: [0, 0, 0, 0, 1, 0, 1, 1], 2: [0, 0, 0, 0, 1, 0, 1, 1], 3: [0, 0, 1, 0, 1, 1, 0, 1],
            4: [0, 0, 0, 0, 1, 1, 1, 1]}
DARK = {"sky": 0.0, "rig": 0.35, "reef": 0.15, "sunken": 0.45, "dunes": 0.0, "vault": 0.45, "wreck": 0.2, "crown": 0.35}


def level_spec(ident):
    ep = int(ident[1])
    if ident.endswith("s"):
        stage, theme = 6, EPISODES[ep]["themes"][1]
        secret = True
    else:
        stage = int(ident[3])
        theme = EPISODES[ep]["themes"][THEME_OF[ep][stage - 1]]
        secret = False
    return ep, stage, theme, secret


def make(ident, keep=False, tries=12):
    ep, stage, theme, secret = level_spec(ident)
    base = sum(ord(c) * 131 ** i for i, c in enumerate(ident)) % 100000
    for t in range(tries):
        seed = base + 7919 * t
        try:
            L = build(ident, ep, stage, theme, seed, secret)
        except ValueError as e:
            print("  %s seed %d: %s" % (ident, seed, e))
            continue
        en, de = NAMES[ident]
        bgv = "a" if (stage + (1 if secret else 0)) % 2 else "b"
        header = {"seed": seed, "name": en, "name.de": de, "theme": theme, "tint": str((stage - 1) % 3 if not secret else 3),
                  "bg": "%s_%s" % (theme, bgv), "music": "e%d_%s" % (ep, theme), "dark": "%.2f" % DARK[theme],
                  "par": str(int(L.right * 1.5) // 10 * 10)}
        lore = "%s_page" % ident
        write(L, header, lore)
        ok, out = check(ident)
        summary = [l for l in out.splitlines() if l.startswith(("OK", "FAIL"))]
        print("%s try %d: %s" % (ident, t, summary[-1] if summary else out.strip()[:200]))
        if ok:
            return True
        if keep:
            print(out)
            return False
    print("%s: NO LEVEL PASSED" % ident)
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("levels", nargs="*")
    ap.add_argument("--keep", action="store_true")
    a = ap.parse_args()
    ids = a.levels or ["e%dl%d" % (e, s) for e in range(1, 5) for s in range(1, 9)] + ["e%ds" % e for e in range(1, 5)]
    bad = [i for i in ids if not make(i, a.keep)]
    print("done, failed:", bad or "none")


if __name__ == "__main__":
    main()
