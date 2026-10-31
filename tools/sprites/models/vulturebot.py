"""vulturebot -- episode 3 swooper (box 26 x 20): a bronze vulture automaton of the founders' tombs that hangs
under the vaults by its magnetic talons, dives at the hero and flaps back home.

Dark bronze plumage with gold-edged flight feathers, a bare rose neck in an ivory ruff, a small head with a hooked
gold beak and an amber eye, a short fanned tail, gold talons.

64 x 64 frames, anchor (32, 44) = the box's bottom centre; the box top (the ceiling when hanging) is row 24.
idle = hanging upside down under the ceiling (talons at the box top, wings wrapped), attack = the dive (wings swept
back, beak first), fly = flapping back home, hurt = tumbling.
Model space: x forward (faces right), y up, z towards the viewer; the wings span along +-z and flap about x.
"""
import math

import numpy as np

from bake import Capsule, Cone, Ellipsoid, Paint, Part, Sphere, Torus, Union, material, rot, trans
from models._k2 import K2, TAU, fin, flash, spark, wing

E = K2("vulturebot", (64, 64), (32, 44), "bronze vulture automaton (episode 3 swooper, faces right)", 3,
       ground=False)
E.context["idle"] = ("ceiling", 24)

material("vulturebot_plume", ["outline", "slate:1", "brown:1", "brown:2", "brown:3"], bands=[-0.4, 0.0, 0.4, 0.75])
material("vulturebot_ruff", ["tan:4", "tan:5", "tan:6", "white"], bands=[-0.3, 0.2, 0.65])
material("vulturebot_skin", ["crimson:2", "rose:4", "rose:5", "rose:6"], bands=[-0.3, 0.15, 0.6])

WING = [(3.0, 0.0), (-3.0, 0.0), (-5.6, 6.0), (-6.6, 12.4), (-4.4, 13.4), (-2.2, 12.0), (0.2, 10.4), (2.6, 5.6)]


def bird(flap=0.0, fold=0.0, leg=1.6, eye="k2_amber"):
    body = Ellipsoid(5.6, 4.0, 3.8).m("vulturebot_plume")
    ruff = Torus(2.4, 1.2).rot(0, 0, -60).at(3.6, 1.8, 0).m("vulturebot_ruff")
    neck = Capsule((3.6, 1.8, 0), (6.0, 3.8, 0), 0.9).m("vulturebot_skin")
    head = Union(Sphere(1.8).m("vulturebot_skin").at(6.6, 4.2, 0),
                 Cone(1.0, 0.25, 1.8).rot(0, 0, -110).at(8.6, 3.8, 0).m("k2_gold"),
                 Sphere(0.6).m(eye).at(7.2, 4.8, 1.3), Sphere(0.6).m(eye).at(7.2, 4.8, -1.3))
    tail = fin([(-4.6, 0.6), (-10.0, 2.0), (-10.6, -0.6), (-9.6, -2.6), (-4.6, -1.0)], 0.5).m("vulturebot_plume")
    legs = []
    for z in (1.4, -1.4):
        foot = (-0.6, -3.2 - leg, z)
        legs += [Capsule((-0.4, -2.8, z), foot, 0.6).m("k2_gold"),
                 Capsule(foot, (foot[0] + 1.2, foot[1] - 0.6, z), 0.35).m("k2_gold"),
                 Capsule(foot, (foot[0] - 1.0, foot[1] - 0.6, z), 0.35).m("k2_gold")]
    near = wing(WING, 0.5).m("vulturebot_plume")
    near = Paint(near, Union(Ellipsoid(4, 2, 3).at(-5.0, 0, 12.0), Ellipsoid(1.0, 2, 8).at(2.2, 0, 7.0)), "k2_gold")
    far = wing([(x, -y) for x, y in WING], 0.5).m("vulturebot_plume")
    far = Paint(far, Ellipsoid(4, 2, 3).at(-5.0, 0, -12.0), "k2_gold")
    sweep = -70 * fold
    near = near.rot(-flap, 0, 0).rot(0, sweep, 0).at(0.6, 1.4, 2.4)
    far = far.rot(flap, 0, 0).rot(0, -sweep, 0).at(0.6, 1.4, -2.4)
    return Union(body, ruff, neck, head, tail, *legs), near, far


def parts(M, flap=0.0, fold=0.0, leg=1.6, eye="k2_amber"):
    b, n, f = bird(flap, fold, leg, eye)
    return [Part(b.xform(M), name="body"), Part(n.xform(M), name="wing_n", zbias=2.0),
            Part(f.xform(M), name="wing_f", shade=-1)]


def M_air(y=10.0, pitch=0.0, yaw=-22.0, tilt=20.0):
    return trans(0, y, 0) @ rot(tilt, 0, 0) @ rot(0, yaw, 0) @ rot(0, 0, pitch)


def idle(i):
    """Hanging upside down: the body flipped about x, the talons on the ceiling (world y = 20), wings wrapped."""
    sw = 4 * math.sin(TAU * i / 8)
    M = trans(0, 13.6, 0) @ rot(0, -22, 0) @ rot(0, 0, sw) @ rot(180, 0, 0)
    return E.draw(parts(M, flap=-15 + 4 * math.sin(TAU * i / 8), fold=1.0, leg=2.8,
                        eye="k2_amber" if i % 4 < 3 else "k2_amber_dim"))


def attack(i):
    return E.draw(parts(M_air(10.0, -34.0 + 4 * (i % 2)), flap=18 + 6 * (i % 2), fold=0.75, leg=0.6))


def fly(i):
    c = math.cos(TAU * i / 8)
    return E.draw(parts(M_air(10.0 - 1.2 * c, 8.0 + 4 * math.sin(TAU * i / 8)), flap=14 + 46 * c, leg=1.0))


def hurt(i):
    spr = E.draw(parts(M_air(10.0, [30, -40, 12][i], tilt=30), flap=[60, -40, 20][i], fold=0.3,
                       eye="k2_amber_dim"))
    if i == 0:
        flash(spr)
    if i < 2:
        x, y = E.px(3, 14)
        spark(spr, x + 2 - 3 * i, y - i, 2 - i)
    return spr


E.anim("idle", 6, "loop", 8, idle, "hanging upside down under the ceiling, wings wrapped, swaying")
E.anim("fly", 16, "loop", 8, fly, "flapping back home: upstroke at 0, downstroke at 4")
E.anim("attack", 16, "loop", 4, attack, "the dive: wings swept back, beak first")
E.anim("hurt", 12, "once", 3, hurt, "tumbling")
E.note("anchor = the box's bottom centre; the box top (row 24) is the ceiling when it hangs")
E.note("glow: the amber eyes")

jobs, frame, sheets = E.jobs, E.frame, E.sheets
_ = np
