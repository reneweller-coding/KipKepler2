"""squirter -- episode 2 lobber (box 26 x 34): a giant sea squirt of the reef that spits arcs of stinging violet slime (the engine's acid shot).

A tall vase-shaped body of blue-teal flesh with glowing cyan spots on a coral-crusted rock, kelp at its foot, two
siphons on top: the big front one (rimmed rose) aims at the hero, the small back one breathes.

64 x 64 frames, anchor (32, 60). idle = it sways and breathes (the siphons pulse); attack = it contracts (0-3),
swells and spits at frame 5 (the engine lobs at 0.4 s from `muzzle`); hurt = recoils.
Model space: x forward (faces right), y up, z towards the viewer.
"""
import math

from bake import Capsule, Ellipsoid, Lathe, Part, Sphere, Torus, Union, material, rot
from models._k2 import K2, TAU, chain, flash, spark

E = K2("squirter", (64, 64), (32, 60), "giant sea squirt (episode 2 lobber, faces right)", 2)

material("squirter_rock", ["outline", "slate:1", "slate:2", "violet:2", "slate:3"], bands=[-0.4, 0.0, 0.4, 0.75])

BASE_Y = 4.0


def body(sq=1.0, lean=0.0, mouth=1.0, back=1.0, spots="k2_biolum"):
    prof = [(0.0, 0.0), (4.6, 0.2), (6.0, 4.0), (6.6, 10.0), (6.0, 16.0), (4.8, 20.0), (3.6, 23.0), (0.0, 23.4)]
    prof = [(r * (2 - sq) ** 0.5, y * sq) for r, y in prof]
    b = Lathe(prof).m("k2_sea").at(0, BASE_Y, 0)
    sp = Union(*[Sphere(0.75).m(spots).at(5.8 * math.cos(a) * (2 - sq) ** 0.5, BASE_Y + y * sq,
                                          5.8 * math.sin(a) * (2 - sq) ** 0.5)
                 for a, y in ((0.5, 6.0), (1.3, 10.0), (0.9, 14.5), (1.9, 7.0), (0.2, 12.0), (1.6, 17.0))])
    top = BASE_Y + 23.0 * sq
    # front siphon: a tube leaning forward, its mouth widening with `mouth`
    a = math.radians(40 + lean)
    tip = (3.0 + 5.4 * math.sin(a), top + 4.4 * math.cos(a) + 1.0)
    front = Union(Capsule((1.6, top - 1.0, 0), (tip[0], tip[1], 0), 2.4 * mouth ** 0.5).m("k2_sea"),
                  Torus(1.9 * mouth, 0.7).rot(0, 0, -50 - lean).at(tip[0] + 0.6, tip[1] + 0.5, 0).m("k2_coral"))
    rear = Union(Capsule((-2.4, top - 1.0, -0.6), (-4.0, top + 3.0 * back, -0.6), 1.6).m("k2_sea"),
                 Torus(1.2, 0.5).rot(0, 0, 20).at(-4.2, top + 3.2 * back, -0.6).m("k2_coral"))
    return Union(b, sp, front, rear), tip


def base():
    rock = Union(Ellipsoid(9.4, 4.0, 6.0).at(0, 2.0, 0), Ellipsoid(4.0, 3.0, 3.6).at(6.6, 1.6, 2.4)).m("squirter_rock")
    crust = Union(*[Sphere(1.0).at(x, y, z) for x, y, z in ((-6, 3.6, 3), (4, 4.0, 4), (8, 3.0, 3.6), (-2, 4.6,
                                                                                                    4.4))])
    return Union(rock, crust.m("k2_coral"))


def kelp(sway):
    out = []
    for k, (x, z, h) in enumerate(((-7.0, 3.0, 13.0), (-5.0, -3.0, 10.0), (7.4, -2.0, 9.0))):
        pts = [(x, 3.0, z, 0.8)]
        for j in range(1, 5):
            pts.append((x + sway * j * 0.5 * (1 if k % 2 else -1) + 0.8 * math.sin(j + k), 3.0 + h * j / 4, z,
                        0.75 - 0.1 * j))
        out.append(chain(pts, "k2_kelp"))
    return Union(*out)


def parts(sq=1.0, lean=0.0, mouth=1.0, back=1.0, sway=0.0, tilt=0.0, spots="k2_biolum"):
    b, _ = body(sq, lean, mouth, back, spots)
    R = rot(10, -20, 0)
    if tilt:
        b = b.rot(0, 0, tilt)
    return [Part(base().xform(R), name="rock"), Part(b.xform(R), name="body"),
            Part(kelp(sway).xform(R), name="kelp", shade=-1)]


def mouth_world(sq=1.0, lean=0.0, mouth=1.0):
    import numpy as np
    _, tip = body(sq, lean, mouth)
    q = rot(10, -20, 0) @ np.array([tip[0] + 1.4, tip[1] + 0.8, 0.0, 1.0])
    return float(q[0]), float(q[1])


def idle(i):
    b = math.sin(TAU * i / 8)
    return E.draw(parts(sq=1.0 + 0.02 * b, lean=6 * b, mouth=1.0 + 0.12 * b, back=1.0 - 0.1 * b, sway=1.0 * b,
                        spots="k2_biolum" if i % 4 else "k2_biolum_dim"))


ATTACK = [(1.0, 0, 1.0), (0.94, -8, 0.8), (0.88, -14, 0.7), (0.92, -6, 1.1), (1.04, 14, 1.4), (1.06, 20, 1.6)]


def attack(i):
    sq, lean, mouth = ATTACK[i]
    spr = E.draw(parts(sq=sq, lean=lean, mouth=mouth, back=0.6, sway=-1.0))
    if i >= 4:
        mx, my = mouth_world(sq, lean, mouth)
        x, y = E.px(mx, my)
        for dx, dy, c in ((0, 0, "white"), (1, 0, "magenta:6"), (0, -1, "magenta:6"), (2, -1, "violet:5"),
                          (1, -2, "violet:5"), (3, -2, "purple:3"), (-1, 1, "violet:5")):
            spr.put(x + dx + (i - 4) * 2, y + dy - (i - 4), c, glow=True)
    return spr


def hurt(i):
    spr = E.draw(parts(sq=[0.86, 0.9, 0.96][i], lean=-20 + 6 * i, mouth=0.6, tilt=[-8, -5, -2][i],
                       spots="k2_biolum_dim"))
    if i == 0:
        flash(spr)
    if i < 2:
        x, y = E.px(4, 22)
        spark(spr, x + 2 - 3 * i, y - i, 2 - i, hot="cyan:6", cold="teal:4")
    return spr


E.anim("idle", 8, "loop", 8, idle, "sways and breathes, the siphons pulse, spots twinkle")
E.anim("attack", 15, "loop", 6, attack, "contracts (0-3), swells and SPITS at 4-5 (the engine lobs at 0.4 s)")
E.anim("hurt", 14, "loop", 3, hurt, "recoils")
_mx, _my = mouth_world(*ATTACK[5])
E.point("muzzle", _mx, _my, "the front siphon's mouth at the spit (attack 5)")
E.note("anchor = bottom centre of the box (the rock on the ground line)")
E.note("glow: the cyan spots, the slime")

jobs, frame, sheets = E.jobs, E.frame, E.sheets
