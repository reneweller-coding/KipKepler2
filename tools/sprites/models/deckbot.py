"""deckbot -- episode 4 walker (box 24 x 42): a clockwork deckhand of the Hollow Crown's wreck fleet, possessed by
the Echo. The brig beams them in.

The crews' cracked porcelain mask with violet eye slits under a knotted crimson bandana with trailing ends, a
striped navy-and-bone shirt, navy trousers, timber shins, a brass wind-up key turning in its back and a cutlass.

64 x 64 frames, anchor (32, 60). move = a swaggering patrol, cutlass swinging; attack = a cutlass slash (one-shot);
idle = the head tilts, the key turns; hurt = jolted back.
Model space: x forward, y up, z towards the viewer (the right side, near, holds the cutlass).
"""
import math

from bake import Box, Capsule, Chamfer, Extrude, Paint, Sphere, Torus, Union, rot
from models._k2 import K2, flash, spark
from models._k2_crew import TAU, crew_pose, march, reach
from models._k2_crown import BP, PY, base_pieces, draw_with, limbs, mask, near_arm

E = K2("deckbot", (64, 64), (32, 60), "clockwork deckhand of the Hollow Crown (episode 4 walker, faces right)", 4)

L = limbs("k2_bone")


def head(p):
    m = mask(p["eye"])
    band = Union(Torus(2.9, 0.75).rot(0, 0, 8).at(0.2, 4.4, 0).m("k2_crimson"),
                 Union(*[Capsule((-2.6, 4.2, 0.4 * s), (-4.6 - 0.6 * k, 2.4 - 1.2 * k + p["flap"] * k, 0.8 * s), 0.55)
                         for k, s in ((0, 1), (1, -1))]).m("k2_crimson"),
                 Sphere(2.4).m("k2_crimson").at(-0.2, 5.4, 0))
    ring = Torus(0.5, 0.18).rot(90, 0, 0).at(0.4, 0.8, 2.8).m("k2_tarnish")
    return Union(m, band, ring)


def torso():
    shirt = Chamfer(3.3, 4.4, 3.9, 1.4).m("k2_bone").at(0, 7.6, 0)
    shirt = Paint(shirt, Union(*[Box(4, 0.55, 4.5).at(0, y, 0) for y in (4.6, 6.4, 8.2, 10.0)]), "k2_navy")
    belt = Chamfer(3.5, 0.7, 4.0, 0.3).m("k2_timber").at(0.1, 3.6, 0)
    buckle = Box(0.5, 0.6, 0.9).m("k2_tarnish").at(3.6, 3.6, 0.6)
    collar = Chamfer(2.4, 0.9, 3.0, 0.5).m("k2_navy").at(-0.4, 12.0, 0)
    return Union(shirt, belt, buckle, collar)


def pelvis():
    return Chamfer(2.8, 1.8, 3.5, 0.8).m("k2_navy").at(0, -0.4, 0)


def cutlass():
    grip = Capsule((0, -1.2, 0), (0, 1.0, 0), 0.5).m("k2_timber")
    guard = Torus(1.1, 0.3).rot(90, 0, 0).at(0.4, 1.0, 0).m("k2_tarnish")
    blade = Extrude([(-0.5, 1.2), (0.6, 1.2), (1.6, 6.0), (1.2, 9.6), (0.0, 10.2), (-0.4, 6.0)], 0.3, r=0.12)
    return Union(grip, guard, blade.m("k2_bone"))


TORSO, PELVIS = torso(), pelvis()


def pose(**kw):
    p = crew_pose(BP, eye="k2_echo", flap=0.0, key=0.0, blade=(0.0, 60.0))
    p.update(kw)
    return p


def pieces(p):
    out = base_pieces(p, head(p), TORSO, PELVIS, L)
    out += [(cutlass(), "wr_r", "cutlass", 0, rot(0, 0, p["blade"][1]), 0.0)]
    return out + near_arm(L)


def arms(p, hand, far=(1.6, 3.0)):
    p = reach(BP, p, "l", *far, bend=-1.0, rx=8)
    return reach(BP, p, "r", *hand, bend=-1.0, rx=-6)


def move(i):
    m = march(BP, i, 8, 9.4, 3.0, sway=6.0)
    ph = TAU * i / 8
    p = pose(**m, flap=0.6 * math.sin(2 * ph), key=45.0 * i, blade=(0, 70 + 15 * math.cos(ph)))
    return draw_with(E, arms(p, (1.2 + 1.4 * math.cos(ph), -1.6), (-0.6 - 1.4 * math.cos(ph), -1.4)), pieces(p))


def idle(i):
    b = 0.5 - 0.5 * math.cos(TAU * i / 8)
    p = pose(pelvis_y=PY - 0.3 - 0.4 * b, spine=(0, 0, -1 - b), head=(-6 * b, 0, 2 * b), key=22.5 * i,
             eye="k2_echo" if i % 4 < 3 else "k2_echo_dim", blade=(0, 80))
    return draw_with(E, arms(p, (1.6, -1.8)), pieces(p))


ATTACK = [  # hand (spine space), blade angle, lean
    ((1.6, -1.8), 80, 0), ((-0.6, 8.0), 170, -4), ((-1.0, 12.0), 200, -8), ((3.6, 11.0), 250, 0),
    ((6.6, 6.0), 290, 8), ((6.0, 2.0), 310, 10), ((4.0, 0.4), 300, 6), ((2.0, -1.0), 120, 2)]


def attack(i):
    hand, ba, lean = ATTACK[i]
    p = pose(pelvis_y=PY - 0.7, spine=(0, 8, lean), foot_r=(3.8, 0, 0), foot_l=(-3.0, 0, 0), key=30.0 * i,
             blade=(0, ba))
    spr = draw_with(E, arms(p, hand, (-1.0, 2.0)), pieces(p))
    if i in (4, 5):
        x, y = E.px(14 + i - 4, 20 - 4 * (i - 4))
        for k in range(4):
            spr.put(x - k, y - 3 + k * 2, "rose:7" if k < 2 else "magenta:5", glow=True)
    return spr


def hurt(i):
    k = [(-1.6, 18, 22), (-1.0, 11, 12), (-0.4, 4, 4)][i]
    p = pose(pelvis_x=k[0], pelvis_y=PY - 0.6, spine=(0, -8, k[1]), head=(0, 0, k[2]), foot_r=(4.0, 1.0, 16),
             foot_l=(-2.4, 0, 0), eye="k2_echo_dim", blade=(0, 100))
    spr = draw_with(E, arms(p, (0.4, -0.4)), pieces(p))
    if i == 0:
        flash(spr)
    if i < 2:
        spark(spr, 34 - i, 22 + i, 2 - i, hot="magenta:6", cold="violet:5")
    return spr


E.anim("move", 12, "loop", 8, move, "a swaggering patrol, cutlass swinging, the key turning")
E.anim("attack", 10, "once", 8, attack, "raises the cutlass (0-2), slashes at 4-5, recovers")
E.anim("idle", 8, "loop", 8, idle, "the head tilts, the key turns, the eyes flicker")
E.anim("hurt", 12, "once", 3, hurt, "jolted back")
E.note("glow: the violet eye slits and the mask's crack (the Echo)")

jobs, frame, sheets = E.jobs, E.frame, E.sheets
