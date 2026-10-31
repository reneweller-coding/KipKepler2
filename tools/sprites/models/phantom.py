"""phantom -- episode 4 blinker (box 24 x 36): the ghost of a drowned Hollow Crown captain, raised by the Echo. It
fades out, appears near the hero and casts an orb.

A translucent violet figure in a long captain's coat that thins below the knees into a wisp, a pale skull face with
burning violet eye sockets under a bicorne hat, a lantern swinging from the far hand; the near hand raises to cast.

64 x 64 frames, anchor (32, 60). idle = drifting, the wisp curls, the lantern swings, flickering out of phase;
attack = the 0.5 s before the shot (the hand comes up, the orb gathers, release). The engine spawns the orb at the
box centre; `muzzle` marks the hand. Model space: x forward (faces right), y up, z towards the viewer.
"""
import math

from bake import Box, Capsule, Cylinder, Ellipsoid, Extrude, Lathe, Part, Sphere, Torus, Union, material, rot
from models._k2 import K2, TAU, chain, flash, glitch, sparkle

E = K2("phantom", (64, 64), (32, 60), "ghost of a drowned captain (episode 4 blinker, faces right)", 4)

material("phantom_skull", ["violet:4", "ice:6", "ice:7", "white"], style="emit", bands=[0.2, 0.5, 0.8], prio=2.2)
material("phantom_hat", ["purple:1", "purple:2", "violet:3", "violet:4"], style="emit", bands=[0.2, 0.5, 0.8],
         line="purple:1")
material("phantom_socket", ["outline", "purple:1"], bands=[0.5], prio=2.6)

YAW = -26.0


def ghost(drift=0.0, curl=0.0, swing=0.0, hand=(4.6, 15.0), eye="k2_echo", lamp="k2_echo"):
    coat = Lathe([(0.0, 26.4), (3.6, 26.0), (4.2, 22.0), (4.6, 16.0), (5.4, 10.6), (4.0, 8.0), (0.0, 8.0)])
    coat = coat.m("k2_ghost")
    lapels = Extrude([(3.4, 25.4), (4.6, 23.0), (4.4, 15.0), (3.6, 14.0)], 2.6, r=0.3).m("phantom_hat")
    buttons = Union(*[Sphere(0.5).at(4.6, y, 1.2) for y in (22.0, 19.6, 17.2)]).m("k2_tarnish")
    pts = [(0.0, 8.6, 0.0, 3.4)]
    for k in range(1, 6):
        pts.append((-1.2 * k + curl * math.sin(k * 0.9 + drift), 8.6 - 1.6 * k, 0.0, 3.4 - 0.55 * k))
    wisp = chain(pts, "k2_ghost")
    skull = Union(Ellipsoid(2.6, 3.0, 2.4).m("phantom_skull").at(0.6, 29.0, 0),
                  Sphere(0.8).m("phantom_socket").at(2.6, 29.6, 1.0), Sphere(0.8).m("phantom_socket").at(2.6, 29.6, -1.0),
                  Sphere(0.45).m(eye).at(3.0, 29.6, 1.1), Sphere(0.45).m(eye).at(3.0, 29.6, -1.1),
                  Box(0.3, 0.8, 1.4).m("phantom_socket").at(3.0, 27.6, 0))
    hat = Union(Ellipsoid(5.6, 1.6, 2.6).m("phantom_hat").rot(0, 0, 4).at(0.2, 32.0, 0),
                Ellipsoid(3.0, 2.0, 2.4).m("phantom_hat").at(0.0, 33.0, 0),
                Torus(0.8, 0.3).rot(90, 0, 0).at(0.2, 33.0, 2.4).m("k2_tarnish"))
    far_arm = Union(Capsule((-0.4, 24.6, -3.6), (-1.6, 18.6, -4.2), 1.2), Capsule((-1.6, 18.6, -4.2), (-0.6, 14.4, -4.2),
                                                                                1.0)).m("k2_ghost")
    sw = math.radians(swing)
    lx, ly = -0.6 + 3.4 * math.sin(sw), 14.4 - 3.4 * math.cos(sw)
    lantern = Union(Capsule((-0.6, 14.4, -4.2), (lx, ly + 1.4, -4.2), 0.25).m("k2_tarnish"),
                    Cylinder(1.3, 1.6, rr=0.3).m(lamp).at(lx, ly, -4.2),
                    Cylinder(1.6, 0.35).m("k2_tarnish").at(lx, ly + 1.8, -4.2),
                    Cylinder(1.6, 0.35).m("k2_tarnish").at(lx, ly - 1.8, -4.2))
    hx, hy = hand
    near_arm = Union(Capsule((0.4, 24.6, 3.6), ((0.4 + hx) / 2 - 0.6, (24.6 + hy) / 2 - 1.0, 4.2), 1.2),
                     Capsule(((0.4 + hx) / 2 - 0.6, (24.6 + hy) / 2 - 1.0, 4.2), (hx, hy, 4.4), 1.0),
                     Sphere(1.1).at(hx, hy, 4.4)).m("k2_ghost")
    return Union(coat, lapels, buttons, wisp, skull, hat, far_arm), lantern, near_arm


def parts(bob=0.0, tilt=0.0, **kw):
    g, lantern, arm = ghost(**kw)
    R = rot(0, YAW, 0)

    def put(s):
        return s.rot(0, 0, tilt).at(0, bob, 0).xform(R)
    return [Part(put(g), name="ghost", inner=False), Part(put(lantern), name="lantern", shade=-1),
            Part(put(arm), name="arm", zbias=1.0, inner=False)]


def idle(i):
    b = math.sin(TAU * i / 8)
    spr = E.draw(parts(bob=0.8 * b, drift=TAU * i / 8, curl=1.4, swing=16 * math.sin(TAU * i / 8 + 1.0),
                       hand=(4.6, 15.0 + 0.4 * b), lamp="k2_echo" if i % 3 else "k2_echo_dim"))
    if i in (3, 6):
        glitch(spr, range(18 + 3 * (i == 6), 24 + 3 * (i == 6)), 2 if i == 3 else -2)
    return spr


CAST = [(4.6, 15.0), (6.0, 19.0), (8.0, 23.4), (9.6, 24.4), (11.0, 22.4), (9.0, 20.0)]


def attack(i):
    hand = CAST[i]
    spr = E.draw(parts(bob=0.4, drift=i, curl=1.0, swing=-10 + 6 * i, hand=hand, tilt=-3 if i >= 3 else 2))
    x, y = E.px(hand[0] * math.cos(math.radians(YAW)) + 1, hand[1] + 1)
    if 1 <= i <= 3:
        sparkle(spr, x + 1, y - 1, i, "white", "magenta:6")
    elif i == 4:
        for d in range(4):
            spr.put(x + 2 + d, y, "rose:7" if d < 2 else "magenta:5", glow=True)
    return spr


def hurt(i):
    spr = E.draw(parts(bob=0.0, tilt=[14, 8, 3][i], drift=i, curl=2.0, swing=30, eye="k2_echo_dim",
                       lamp="k2_echo_dim"))
    if i == 0:
        flash(spr)
    glitch(spr, range(12 + 4 * i, 20 + 4 * i), [3, -2, 1][i])
    return spr


E.anim("idle", 8, "loop", 8, idle, "drifting, the wisp curls, the lantern swings, flickering out of phase")
E.anim("attack", 12, "once", 6, attack, "the hand comes up, the orb gathers (1-3), release at 4")
E.anim("hurt", 12, "once", 3, hurt, "torn out of phase")
E.point("muzzle", CAST[4][0] * math.cos(math.radians(YAW)) + 1, CAST[4][1], "the casting hand (attack 4)")
E.note("anchor = bottom centre of the box; the wisp touches the ground line")
E.note("glow: the whole ghost, the eye sockets, the lantern")

jobs, frame, sheets = E.jobs, E.frame, E.sheets
