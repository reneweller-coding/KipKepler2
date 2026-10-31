"""scarab -- episode 3 walker (box 30 x 20): a sun scarab of Kharra, a beetle with a lapis-and-gold shell that
carries a glowing sun disc between its horns. The obelisks breed them.

A domed wing case of deep lapis blue edged and seamed in gold, a gold head shield with two forward horns cradling a
small blazing sun disc, six black-gold legs in a tripod gait, short clubbed antennae.

64 x 64 frames, anchor (32, 60). move = tripod scuttle, idle = the sun disc pulses, the antennae feel about,
attack = rears up and snaps the horns down (one-shot), hurt = jolted. Model space: x forward (faces right), y up,
z towards the viewer; yawed towards the viewer.
"""
import math

from bake import Box, Capsule, Ellipsoid, Intersect, Paint, Part, Sphere, Union, material, rot
from models._k2 import K2, TAU, flash, spark

E = K2("scarab", (64, 64), (32, 60), "sun scarab (episode 3 walker, faces right)", 3)

material("scarab_case", ["outline", "blue:1", "blue:2", "blue:3", "violet:4", "blue:5"], style="metal",
         bands=[-0.4, -0.05, 0.35, 0.65], spec=0.9)

YAW = -28.0
BY = 6.6


def shell(sun="k2_sun", horns=0.0):
    case = Intersect(Ellipsoid(10.0, 7.4, 7.8), Box(11, 8, 9).at(0, 4.0, 0)).m("scarab_case").at(-2.4, BY - 1.0, 0)
    seam = Union(Box(10.4, 7.6, 0.45).at(-2.4, BY + 2.0, 0), Box(10.2, 0.5, 8.2).at(-2.4, BY - 0.6, 0))
    case = Paint(case, seam, "k2_gold")
    under = Ellipsoid(9.0, 2.4, 6.4).m("k2_chitin").at(-2.0, BY - 1.2, 0)
    thorax = Ellipsoid(3.6, 3.4, 5.0).m("k2_gold").at(6.2, BY + 0.6, 0)
    H = rot(0, 0, horns)
    head = Union(Ellipsoid(3.2, 2.4, 3.8).m("k2_gold"),
                 Capsule((1.2, 1.0, 1.6), (4.4, 4.6, 1.4), 0.8).m("k2_gold"),
                 Capsule((1.2, 1.0, -1.6), (4.4, 4.6, -1.4), 0.8).m("k2_gold"),
                 Sphere(2.2).m(sun).at(4.2, 5.6, 0),
                 Sphere(0.7).m("k2_turq").at(1.8, 0.8, 2.6)).xform(H).at(9.2, BY + 0.4, 0)
    ant = Union(Capsule((9.6, BY + 1.6, 2.4), (11.6, BY + 3.6, 3.4), 0.3),
                Sphere(0.6).at(11.8, BY + 3.8, 3.4)).m("k2_chitin")
    return Union(case, under, thorax, head, ant)


def legs(i, moving, n=8, stride=4.4):
    near, far = [], []
    for si, z in enumerate((4.6, -4.6)):
        for k, xh in enumerate((6.0, 2.0, -3.0)):
            ph = 0.5 * ((k + si) % 2)
            p = (i / n + ph) % 1.0 if moving else 0.25
            if p < 0.5:
                fx, fy = xh + 2.0 + stride / 2 - stride * (p / 0.5), 0.0
            else:
                u = (p - 0.5) / 0.5
                fx, fy = xh + 2.0 - stride / 2 + stride * u, 2.0 * math.sin(math.pi * u)
            hip = (xh, BY - 1.2, z * 0.7)
            knee = ((hip[0] + fx) / 2 + 0.4, BY + 1.0, z * 1.5)
            foot = (fx, fy + 0.4, z * 1.7)
            s = Union(Capsule(hip, knee, 0.75).m("k2_chitin"), Capsule(knee, foot, 0.6).m("k2_chitin"),
                      Sphere(0.65).m("k2_gold").at(*knee))
            (near if z > 0 else far).append(s)
    return Union(*near), Union(*far)


def parts(i=0, moving=False, bob=0.0, rear=0.0, horns=0.0, push=0.0, sun="k2_sun"):
    def place(s, dy=bob):
        s = s.at(push, dy, 0)
        if rear:
            s = s.at(8, 0, 0).rot(0, 0, rear).at(-8, 0, 0)
        return s.rot(0, YAW, 0)
    ln, lf = legs(i, moving)
    return [Part(place(shell(sun, horns)), name="shell"), Part(place(ln, 0.0), name="legs_n"),
            Part(place(lf, 0.0), name="legs_f", shade=-1)]


def move(i):
    return E.draw(parts(i, True, bob=0.4 * math.cos(4 * math.pi * i / 8)))


def idle(i):
    return E.draw(parts(0, False, bob=0.2 * math.sin(TAU * i / 8), horns=3 * math.sin(TAU * i / 8),
                        sun="k2_sun" if i % 4 < 3 else "k2_amber_dim"))


ATTACK = [(0, 0), (6, -8), (12, -16), (14, -18), (2, 14), (0, 8), (0, 0)]


def attack(i):
    rear, horns = ATTACK[i]
    spr = E.draw(parts(2, False, rear=rear, horns=horns))
    if i == 4:
        x, y = E.px(13, 4)
        spark(spr, x, y, 2)
    return spr


def hurt(i):
    spr = E.draw(parts(2, True, push=[-1.6, -1.0, -0.4][i], rear=[8, 5, 2][i], sun="k2_amber_dim"))
    if i == 0:
        flash(spr)
    if i < 2:
        x, y = E.px(6, 14)
        spark(spr, x + 2 - 3 * i, y - i, 2 - i)
    return spr


E.anim("move", 14, "loop", 8, move, "tripod scuttle")
E.anim("idle", 8, "loop", 8, idle, "the sun disc pulses, the horns sway")
E.anim("attack", 14, "once", 7, attack, "rears up (0-3), snaps the horns down at 4, settles")
E.anim("hurt", 12, "once", 3, hurt, "jolted back")
E.note("anchor = bottom centre of the box (feet on the ground line)")
E.note("glow: the sun disc between the horns, the turquoise eyes")

jobs, frame, sheets = E.jobs, E.frame, E.sheets
