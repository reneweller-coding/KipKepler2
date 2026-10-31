"""clamhatch -- episode 2 spawner (box 48 x 48): a giant reef clam whose glowing pearl hatches jellyfloats.

Two ribbed, scalloped shell halves of cream and coral on a crusted rock with kelp and little corals; inside, a rosy
mantle and a big pearl glowing cyan. It breathes ajar, then gapes wide and lets a jellyfloat out.

96 x 96 frames, anchor (48, 92) = bottom centre of the box. idle = breathing ajar, the pearl pulses, bubbles rise;
attack = it gapes wide, the pearl flares (a jellyfloat is beamed out beside it); hurt = snaps shut and shudders.
Model space: x right, y up, z towards the viewer; the hinge at the back (left), yawed so the opening reads.
"""
import math

from bake import Box, Ellipsoid, Intersect, Paint, Part, Sphere, Union, material, rot
from models._k2 import K2, TAU, chain, flash, spark

E = K2("clamhatch", (96, 96), (48, 92), "giant reef clam (episode 2 spawner)", 2)

material("clamhatch_rock", ["outline", "slate:1", "slate:2", "violet:2", "slate:3"], bands=[-0.4, 0.0, 0.4, 0.75])
material("clamhatch_mantle", ["crimson:2", "magenta:3", "rose:4", "rose:5"], bands=[-0.3, 0.15, 0.6])
material("clamhatch_pearl", ["teal:4", "cyan:6", "ice:7", "white"], style="emit", bands=[0.3, 0.6, 0.85], prio=3.0)
material("clamhatch_pearl_hot", ["cyan:6", "ice:7", "white"], style="emit", bands=[0.3, 0.6], prio=3.0)

HY = 13.0           # the shell's seam height
HX = -18.0          # the hinge


def half(top):
    e = Ellipsoid(20.0, 9.0, 15.0)
    cut = Box(22, 10, 17).at(0, 10 if top else -10, 0)
    s = Intersect(e, cut).m("k2_shell")
    ribs = Union(*[Box(0.6, 12, 22).rot(0, a, 0).at(0, 0, 0) for a in range(-75, 90, 22)])
    s = Paint(s, ribs, "k2_coral")
    rim = Union(*[Sphere(1.5).at(20.0 * math.cos(t), 0.6 if top else -0.6, 15.0 * math.sin(t))
                  for t in (math.radians(a) for a in range(-80, 81, 16))]).m("k2_coral")
    return Union(s, rim)


def clam(open_deg, pearl="clamhatch_pearl", shake=0.0):
    lower = half(False)
    upper = half(True).at(-HX, 0, 0).rot(0, 0, open_deg).at(HX, 0, 0)
    mantle = Ellipsoid(17.0, 2.0 + 0.04 * open_deg, 12.0).m("clamhatch_mantle").at(0.6, 0.6, 0)
    pr = 4.0 + 0.02 * open_deg
    pearl_s = Sphere(pr).m(pearl).at(3.0, 2.0 + pr * 0.5, 2.0)
    return Union(lower, upper, mantle, pearl_s).at(shake, HY, 0)


def rock(sway):
    base = Union(Ellipsoid(22.0, 6.0, 15.0).at(0, 3.6, 0), Ellipsoid(8.0, 5.0, 6.0).at(16.0, 3.0, 8.0),
                 Ellipsoid(7.0, 4.6, 5.0).at(-17.0, 3.0, 9.0)).m("clamhatch_rock")
    corals = Union(*[Sphere(r).at(x, y, z) for x, y, z, r in ((-12, 7.6, 12, 1.8), (13, 7.4, 12, 2.0),
                                                              (20, 6.0, 8, 1.6), (-20, 6.4, 6, 1.4))]).m("k2_coral")
    kelp = []
    for k, (x, z, h) in enumerate(((-22.0, 4.0, 22.0), (-19.0, -6.0, 18.0), (21.0, -4.0, 20.0))):
        pts = [(x, 4.0, z, 1.1)]
        for j in range(1, 6):
            pts.append((x + sway * j * 0.5 * (1 if k % 2 else -1) + math.sin(j + k), 4.0 + h * j / 5, z,
                        1.0 - 0.12 * j))
        kelp.append(chain(pts, "k2_kelp"))
    return Union(base, corals), Union(*kelp)


def parts(open_deg=10.0, pearl="clamhatch_pearl", sway=0.0, shake=0.0):
    R = rot(16, -30, 0)
    rk, kelp = rock(sway)
    return [Part(rk.xform(R), name="rock"), Part(clam(open_deg, pearl, shake).xform(R), name="clam"),
            Part(kelp.xform(R), name="kelp", shade=-1)]


def bubbles(spr, i, n=3, x0=0.0):
    for k in range(n):
        t = (i / 8 + k / n) % 1.0
        x, y = E.px(x0 + 3 * math.sin(TAU * t + k), HY + 10 + 30 * t)
        if t < 0.9:
            for dx, dy in ((0, -1), (1, 0), (0, 1), (-1, 0)):
                if spr.get(x + dx, y + dy) < 0:
                    spr.put(x + dx, y + dy, "ice:6")
            spr.put(x, y, "white")


def idle(i):
    b = 0.5 - 0.5 * math.cos(TAU * i / 8)
    spr = E.draw(parts(open_deg=8.0 + 8.0 * b, pearl="clamhatch_pearl" if i % 4 < 3 else "k2_biolum_dim",
                       sway=1.6 * math.sin(TAU * i / 8)))
    bubbles(spr, i, 2, 2.0)
    return spr


OPEN = [14.0, 26.0, 40.0, 48.0, 50.0, 46.0, 32.0, 18.0]


def attack(i):
    spr = E.draw(parts(open_deg=OPEN[i], pearl="clamhatch_pearl_hot" if 2 <= i <= 5 else "clamhatch_pearl",
                       sway=-1.0))
    bubbles(spr, i, 4, 4.0)
    if i == 3:
        x, y = E.px(4.0, HY + 6)
        spark(spr, x, y - 2, 2, hot="cyan:6", cold="teal:4")
    return spr


def hurt(i):
    spr = E.draw(parts(open_deg=[0.0, 2.0, 4.0][i], pearl="k2_biolum_dim", shake=[1.4, -1.0, 0.4][i]))
    if i == 0:
        flash(spr)
    x, y = E.px(6, HY + 6)
    spark(spr, x + 3 * i, y - i, 2 - (i > 0))
    return spr


E.anim("idle", 8, "loop", 8, idle, "breathing ajar, the pearl pulses, bubbles rise")
E.anim("attack", 12, "loop", 8, attack, "gapes wide, the pearl flares, a gush of bubbles")
E.anim("hurt", 14, "loop", 3, hurt, "snaps shut and shudders")
E.note("anchor = bottom centre of the box (the rock on the ground line)")
E.note("glow: the pearl")

jobs, frame, sheets = E.jobs, E.frame, E.sheets
