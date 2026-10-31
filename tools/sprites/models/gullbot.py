"""gullbot -- episode 1 flier (box 26 x 20): a mechanical seagull of the sky harbour, gone wild with the pirates.

White plated body with grey panel seams, long bent wings with black tips that flap up and down, a fanned tail, a
brass beak with a red spot, one amber eye, iron feet tucked under. Spawned by the nestbarge.

64 x 64 frames, anchor (32, 50) = bottom centre of the box; the body sits about 10 px above it, the wings sweep
beyond the box on the up- and downstroke. Seen a little from above and yawed so the near wing reads.
Model space: x forward (faces right), y up, z towards the viewer; the wings span along +-z and flap about x.
"""
import math

from bake import Box, Capsule, Cone, Ellipsoid, Paint, Part, Sphere, Union, material, rot
from models._k2 import K2, TAU, fin, flash, spark, wing

E = K2("gullbot", (64, 64), (32, 50), "mechanical seagull (episode 1 flier, faces right)", 1, ground=False)

material("gullbot_white", ["slate:4", "steel:5", "steel:6", "white"], bands=[-0.45, 0.0, 0.55], line_lit="slate:3")
material("gullbot_seam", ["slate:2", "slate:3", "steel:4"], bands=[-0.2, 0.5])
material("gullbot_tip", ["outline", "slate:1", "slate:2", "slate:3"], bands=[-0.3, 0.2, 0.7])
material("gullbot_beak", ["orange:3", "yellow:5", "yellow:6", "yellow:7"], style="metal", bands=[-0.3, 0.3],
         spec=0.9)

YAW, TILT = -22.0, 20.0
CY = 10.0
WING = [(3.0, 0.0), (-2.6, 0.0), (-4.4, 5.0), (-8.0, 10.6), (-6.0, 12.4), (-1.6, 8.2), (1.6, 4.2)]


def body(eye="k2_amber"):
    b = Ellipsoid(7.0, 3.6, 3.6).m("gullbot_white")
    b = Paint(b, Union(Box(0.35, 5, 5).at(-1.6, 0, 0), Box(0.35, 5, 5).at(2.2, 0, 0)), "gullbot_seam")
    head = Sphere(3.0).m("gullbot_white").at(6.6, 2.0, 0)
    beak = Cone(1.2, 0.3, 2.4).rot(0, 0, -100).at(10.4, 1.6, 0).m("gullbot_beak")
    spot = Sphere(0.45).m("k2_red").at(11.4, 1.0, 0.7)
    eyes = Union(Sphere(1.05).m(eye).at(8.2, 2.9, 2.0), Sphere(1.05).m(eye).at(8.2, 2.9, -2.0))
    tail = fin([(-5.8, 0.6), (-11.4, 2.4), (-12.0, -0.4), (-11.0, -2.4), (-5.8, -1.0)], 0.5).m("gullbot_white")
    tail = Paint(tail, Box(1.2, 4, 1).at(-11.6, 0, 0), "gullbot_tip")
    feet = Union(Capsule((-1.0, -3.0, 1.2), (-4.0, -4.4, 1.2), 0.55), Capsule((-1.0, -3.0, -1.2), (-4.0, -4.4, -1.2),
                                                                                0.55)).m("k2_iron")
    rivets = Union(*[Sphere(0.45).at(x, 3.3, 0) for x in (-3.4, 0.4, 4.0)]).m("k2_brass")
    return Union(b, head, beak, spot, eyes, tail, feet, rivets)


def wings(flap, bend=0.0):
    """flap > 0 raises the wings; bend folds the outer half."""
    pts = [(x, y) for x, y in WING]
    near = wing(pts, 0.45).m("gullbot_white")
    near = Paint(near, Box(4, 2, 4).rot(0, 0, 0).at(-7.0, 0, 11.6), "gullbot_tip")
    far = wing([(x, -y) for x, y in pts], 0.45).m("gullbot_white")
    far = Paint(far, Box(4, 2, 4).at(-7.0, 0, -11.6), "gullbot_tip")
    return near.rot(-flap, 0, 0).at(0.6, 1.6, 2.6), far.rot(flap, 0, 0).at(0.6, 1.6, -2.6)


def base(pitch=0.0):
    return rot(TILT, 0, 0) @ rot(0, YAW, 0) @ rot(0, 0, pitch)


def parts(flap, bob=0.0, pitch=0.0, eye="k2_amber"):
    B = base(pitch)
    near, far = wings(flap)

    def put(s):
        return s.at(0, CY + bob, 0).xform(B) if False else s.xform(B).at(0, CY + bob, 0)
    return [Part(put(body(eye)), name="body"), Part(put(near), name="wing_n", zbias=2.0),
            Part(put(far), name="wing_f", shade=-1)]


def fly(i):
    c = math.cos(TAU * i / 8)
    flap = 18 + 44 * c
    return E.draw(parts(flap, bob=-1.2 * c, pitch=4 * math.sin(TAU * i / 8)))


def hurt(i):
    spr = E.draw(parts([60, -30, 20][i], bob=[1.0, 0.0, -0.6][i], pitch=[-24, 18, -8][i], eye="k2_amber_dim"))
    if i == 0:
        flash(spr)
    if i < 2:
        x, y = E.px(4, CY + 4)
        spark(spr, x + 2 * i, y - 2, 2 - i)
    return spr


E.anim("fly", 16, "loop", 8, fly, "flapping: full upstroke at 0, downstroke at 4, the body bobs against it")
E.anim("hurt", 14, "loop", 3, hurt, "tumbles, wings askew")
E.note("anchor = bottom centre of the box; the body sits about 10 px above it")
E.note("glow: the amber eyes")

jobs, frame, sheets = E.jobs, E.frame, E.sheets
