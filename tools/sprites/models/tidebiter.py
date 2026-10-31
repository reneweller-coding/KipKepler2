"""tidebiter -- episode 2 lurker (box 30 x 22): an anglerfish of the drowned city that waits under a pool's surface
and leaps at whoever passes above.

A round dark sea-green body with a pale belly and glowing spots, a huge underbite jaw of needle teeth, small
glowing eyes, a lure on a stalk from its brow with a cyan bulb, ragged fins and a fan tail. The engine shows it
only while it is out of the water.

64 x 64 frames, anchor (32, 60) = bottom centre of the box. attack = the leap: rising nose up (0-1), the arc over
the top (2-3), diving back nose down (4-5); move = the same body wriggling (the engine's fallback); hurt = a jolt.
Model space: x forward (faces right), y up, z towards the viewer.
"""
import math

from bake import Box, Capsule, Ellipsoid, Paint, Part, Sphere, Union, material, rot
from models._k2 import K2, TAU, fin, flash, spark

E = K2("tidebiter", (64, 64), (32, 60), "anglerfish of the drowned city (episode 2 lurker, faces right)", 2)

material("tidebiter_skin", ["outline", "teal:1", "green:2", "teal:3", "green:4"], bands=[-0.4, 0.0, 0.4, 0.75])
material("tidebiter_tooth", ["slate:4", "grey:6", "white"], bands=[0.0, 0.5], prio=2.4)
material("tidebiter_maw", ["outline", "crimson:1", "magenta:2"], bands=[0.0, 0.6])

CY = 11.0


def fish(jaw=0.6, tail=0.0, lure=0.0, glow="k2_biolum"):
    body = Ellipsoid(8.6, 6.6, 6.0).m("tidebiter_skin")
    body = Paint(body, Ellipsoid(7.0, 3.6, 5.4).at(1.0, -4.0, 0), "k2_belly")
    spots = Union(*[Sphere(0.6).at(x, y, 5.4) for x, y in ((-4.0, 2.6), (-1.0, 3.6), (2.0, 2.0), (-2.6, -0.4))])
    body = Paint(body, spots, "k2_biolum_dim")
    a = -10 - 30 * jaw
    lower = Ellipsoid(6.4, 2.4, 5.0).m("tidebiter_skin").rot(0, 0, a).at(6.4, -4.0 - 1.2 * jaw, 0)
    maw = Ellipsoid(5.0, 1.2 + 2.4 * jaw, 4.0).m("tidebiter_maw").at(7.4, -2.4 - 1.2 * jaw, 0.6)
    top_t = Union(*[Box(0.35, 0.9, 0.3).rot(0, 0, -8).at(5.2 + 1.3 * k, -1.6, 3.4 - 0.4 * k) for k in range(5)])
    low_t = Union(*[Box(0.35, 1.1, 0.3).rot(0, 0, 10).at(5.4 + 1.4 * k, -3.6 - 2.6 * jaw + 0.3 * k, 3.6 - 0.4 * k)
                    for k in range(5)])
    eyes = Union(Sphere(1.0).m("k2_rosy").at(5.2, 3.0, 4.0), Sphere(0.9).m("k2_rosy").at(5.2, 3.0, -4.0))
    la = math.radians(lure)
    tip = (9.0 + 3.0 * math.cos(la), 11.0 + 2.0 * math.sin(la), 0.0)
    stalk = Union(Capsule((2.0, 6.0, 0.0), (6.0, 10.4, 0.0), 0.45), Capsule((6.0, 10.4, 0.0), tip, 0.4)).m("tidebiter_skin")
    bulb = Sphere(1.4).m(glow).at(*tip)
    dorsal = fin([(-5.0, 5.0), (-3.0, 8.4), (-1.6, 6.8), (0.0, 8.0), (1.0, 5.6)], 0.4).m("tidebiter_skin")
    pect = fin([(0, 0), (-3.4, 2.6), (-4.0, -0.4), (-2.0, -2.4)], 0.35).m("k2_kelp").at(-0.6, -1.4, 5.4)
    tailf = fin([(-7.6, 0.0), (-13.6, 5.6), (-12.2, 0.0), (-13.6, -5.6)], 0.4).m("tidebiter_skin")
    tailf = tailf.at(7.6, 0, 0).rot(0, tail, 0).at(-7.6, 0, 0)
    return Union(body, lower, maw, top_t.m("tidebiter_tooth"), low_t.m("tidebiter_tooth"), eyes, stalk, bulb, dorsal,
                 pect, tailf)


def parts(pitch=0.0, jaw=0.6, tail=0.0, lure=0.0, dy=0.0, dx=0.0, glow="k2_biolum"):
    s = fish(jaw, tail, lure, glow).rot(0, 0, pitch).xform(rot(8, -24, 0)).at(dx, CY + dy, 0)
    return [Part(s, name="fish")]


LEAP = [(48.0, 0.9, -1.0, 0.0), (32.0, 1.0, 0.0, 1.0), (8.0, 0.8, 0.6, 1.4), (-14.0, 0.7, 0.4, 1.0),
        (-36.0, 0.6, -0.2, 0.0), (-52.0, 0.4, -1.0, -1.0)]


def attack(i):
    pitch, jaw, dy, dx = LEAP[i]
    return E.draw(parts(pitch=pitch, jaw=jaw, tail=30 * math.sin(TAU * i / 3), lure=-30 + 20 * i, dy=dy, dx=dx))


def move(i):
    return E.draw(parts(pitch=6 * math.sin(TAU * i / 4), jaw=0.5, tail=34 * math.sin(TAU * i / 4),
                        lure=20 * math.sin(TAU * i / 4)))


def hurt(i):
    spr = E.draw(parts(pitch=[20, -10, 5][i], jaw=0.9, tail=40, dx=[-1.4, -0.8, 0][i], glow="k2_biolum_dim"))
    if i == 0:
        flash(spr)
    if i < 2:
        x, y = E.px(4, CY + 6)
        spark(spr, x + 2 - 3 * i, y - i, 2 - i)
    return spr


E.anim("attack", 12, "loop", 6, attack, "the leap: nose up (0-1), the arc (2-3), diving back (4-5)")
E.anim("move", 10, "loop", 4, move, "wriggling (fallback)")
E.anim("hurt", 14, "loop", 3, hurt, "jolted")
E.note("anchor = bottom centre of the box; the engine shows it only out of the water")
E.note("glow: the lure's bulb, the eyes, the flank spots")

jobs, frame, sheets = E.jobs, E.frame, E.sheets
