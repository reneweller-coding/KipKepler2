"""parrotbot -- episode 4 flier (box 26 x 18): a clockwork parrot of the Hollow Crown's captains, gone feral with
the Echo in it.

A crimson enamel body with a gold-and-navy ruff, wings of crimson, gold and navy plates that flap up and down, two
long tail feathers, a hooked bone-white beak, one violet eye, a little brass key turning in its back.

64 x 64 frames, anchor (32, 50) = bottom centre of the box; the body sits about 9 px above it, the wings sweep beyond
the box on the up- and downstroke. Seen a little from above and yawed so the near wing reads.
Model space: x forward (faces right), y up, z towards the viewer; the wings span along +-z and flap about x.
"""
import math

from bake import Box, Capsule, Cone, Ellipsoid, Paint, Part, Sphere, Torus, Union, material, rot
from models._k2 import K2, TAU, fin, flash, spark, wing
from models._k2_crown import key

E = K2("parrotbot", (64, 64), (32, 50), "clockwork parrot (episode 4 flier, faces right)", 4, ground=False)

material("parrotbot_red", ["crimson:1", "crimson:2", "red:3", "red:4", "red:5"], bands=[-0.45, -0.05, 0.4, 0.75])

YAW, TILT = -22.0, 20.0
CY = 9.0
WING = [(3.0, 0.0), (-2.6, 0.0), (-5.0, 5.0), (-8.6, 9.6), (-6.4, 11.0), (-2.0, 7.4), (1.4, 3.6)]


def body(eye="k2_echo", turn=0.0):
    b = Ellipsoid(5.6, 3.6, 3.4).m("parrotbot_red")
    head = Sphere(3.0).m("parrotbot_red").at(5.0, 2.6, 0)
    ruff = Torus(2.6, 0.9).rot(0, 0, -70).at(3.2, 1.6, 0).m("k2_gold")
    beak = Union(Cone(1.5, 0.3, 1.8).rot(0, 0, -120).at(8.2, 1.6, 0), Ellipsoid(1.0, 0.8, 1.0).at(7.4, 0.6, 0))
    beak = beak.m("k2_bone")
    face = Ellipsoid(1.4, 1.6, 0.6).m("k2_bone").at(6.0, 2.8, 2.4)
    eyes = Union(Sphere(0.8).m(eye).at(6.4, 3.4, 2.6), Sphere(0.75).m(eye).at(6.4, 3.4, -2.6))
    tail = Union(fin([(-4.4, 0.6), (-14.4, -2.0), (-14.0, -3.0), (-4.4, -0.8)], 0.4).m("k2_navy"),
                 fin([(-4.4, 0.2), (-12.6, -3.4), (-12.0, -4.4), (-4.4, -1.2)], 0.4).m("k2_gold").at(0, 0, 0.6))
    feet = Union(Capsule((-0.6, -3.0, 1.0), (-2.8, -4.4, 1.0), 0.5), Capsule((-0.6, -3.0, -1.0), (-2.8, -4.4, -1.0),
                                                                            0.5)).m("k2_tarnish")
    k = key(turn).scale(0.7).rot(0, 0, 90).at(-1.0, 3.4, 0)
    return Union(b, head, ruff, beak, face, eyes, tail, feet, k)


def wings(flap):
    near = wing(WING, 0.45).m("parrotbot_red")
    near = Paint(near, Union(Box(4, 2, 2.4).at(-6.6, 0, 9.6), Box(2.0, 2, 6).at(1.6, 0, 3.0)), "k2_gold")
    near = Paint(near, Box(3, 2, 2.0).at(-7.6, 0, 10.6), "k2_navy")
    far = wing([(x, -y) for x, y in WING], 0.45).m("parrotbot_red")
    far = Paint(far, Box(4, 2, 2.4).at(-6.6, 0, -9.6), "k2_gold")
    return near.rot(-flap, 0, 0).at(0.6, 1.4, 2.4), far.rot(flap, 0, 0).at(0.6, 1.4, -2.4)


def parts(flap, bob=0.0, pitch=0.0, eye="k2_echo", turn=0.0):
    B = rot(TILT, 0, 0) @ rot(0, YAW, 0) @ rot(0, 0, pitch)
    near, far = wings(flap)

    def put(s):
        return s.xform(B).at(0, CY + bob, 0)
    return [Part(put(body(eye, turn)), name="body"), Part(put(near), name="wing_n", zbias=2.0),
            Part(put(far), name="wing_f", shade=-1)]


def fly(i):
    c = math.cos(TAU * i / 8)
    return E.draw(parts(18 + 46 * c, bob=-1.2 * c, pitch=4 * math.sin(TAU * i / 8), turn=45.0 * i,
                        eye="k2_echo" if i % 4 < 3 else "k2_echo_dim"))


def hurt(i):
    spr = E.draw(parts([60, -30, 30, 0][i], bob=[1.0, 0.0, -0.6, 0.0][i], pitch=[-24, 18, -8, 4][i],
                       eye="k2_echo_dim"))
    if i == 0:
        flash(spr)
    if i < 2:
        x, y = E.px(4, CY + 4)
        spark(spr, x + 2 * i, y - 2, 2 - i, hot="magenta:6", cold="violet:5")
    return spr


E.anim("fly", 16, "loop", 8, fly, "flapping: full upstroke at 0, downstroke at 4, the key turns")
E.anim("hurt", 14, "loop", 4, hurt, "tumbles, wings askew")
E.note("anchor = bottom centre of the box; the body sits about 9 px above it")
E.note("glow: the violet eyes (the Echo)")

jobs, frame, sheets = E.jobs, E.frame, E.sheets
