"""deckhand -- episode 1 walker (box 26 x 20): a keg-bodied deck robot of the sky pirates, scrubbing as it goes.

A wooden keg lying on its side with brass hoops, one amber porthole eye in the front lid, a little brass funnel
that puffs steam, a red pennant on a stick at the back, two stubby iron legs with flat feet and a mop on a long
handle that it pushes over the deck in front of it.

64 x 64 frames, anchor (32, 60) = bottom centre of the box. move = waddle and scrub, idle = the eye looks about,
steam puffs, hurt = jolted back. Model space: x forward (faces right), y up, z towards the viewer; yawed towards
the viewer so the eye on the lid reads.
"""
import math

from bake import Box, Capsule, Cylinder, Extrude, Lathe, Part, Sphere, Torus, Union, material, rot
from models._k2 import K2, TAU, flash, puff, spark

E = K2("deckhand", (64, 64), (32, 60), "keg deck robot of the sky pirates (episode 1 walker, faces right)", 1)

material("deckhand_wood", ["brown:1", "brown:2", "brown:3", "orange:3", "tan:4"], bands=[-0.45, -0.05, 0.35, 0.72])
material("deckhand_mop", ["tan:3", "tan:5", "tan:6", "white"], bands=[-0.3, 0.2, 0.7], inner=False)

YAW = -32.0
CY = 11.2           # keg centre height


def keg(look=0.0, eye="k2_amber"):
    prof = [(0.0, -8.6), (5.2, -8.6), (6.0, -5.0), (6.4, 0.0), (6.0, 5.0), (5.2, 8.6), (0.0, 8.6)]
    body = Lathe(prof).m("deckhand_wood")
    hoops = Union(*[Torus(r, 0.55).at(0, y, 0) for r, y in ((5.6, -6.8), (6.3, -2.4), (6.3, 2.4), (5.6, 6.8))])
    shell = Union(body, hoops.m("k2_brass")).rot(0, 0, -90)       # the keg's axis along x, lid at +x
    a = math.radians(look)
    ez, ey = 2.2 * math.sin(a), 1.0 * math.cos(a)
    eye_s = Union(Torus(2.3, 0.6).rot(0, 0, 90).at(8.8, ey, ez).m("k2_brass"),
                  Sphere(1.9).m(eye).at(8.5, ey, ez))
    funnel = Union(Cylinder(1.1, 1.6).m("k2_brass").at(-2.4, 7.0, 0),
                   Cylinder(1.5, 0.4).m("k2_brass_dk").at(-2.4, 8.6, 0))
    return Union(shell, eye_s, funnel).at(0, CY, 0)


def pennant(flap):
    stick = Capsule((-6.4, CY + 4.0, -1.0), (-8.0, CY + 12.0, -1.0), 0.4).m("k2_teak")
    flag = Extrude([(0.0, 0.0), (-5.0, -1.0 + flap), (0.0, -2.6)], 0.25, r=0.1).m("k2_red")
    return Union(stick, flag.at(-8.0, CY + 12.0, -1.0))


def leg(foot, z):
    hip = (0.0, CY - 4.6, z)
    fx, fy = foot
    knee = ((hip[0] + fx) / 2 + 0.8, (hip[1] + fy) / 2 + 0.6, z)
    return Union(Capsule(hip, knee, 1.25).m("k2_iron"), Capsule(knee, (fx, fy + 1.0, z), 1.05).m("k2_iron"),
                 Sphere(1.1).m("k2_brass").at(*knee),
                 Box(2.6, 0.7, 1.5, r=0.4).m("k2_teak").at(fx + 0.8, fy + 0.6, z))


def mop(sweep, lift=0.0):
    """The mop: the handle from the keg's front to the mop head on the deck ahead; sweep moves the head."""
    hx, hy = 12.0 + sweep, 1.0 + lift
    handle = Capsule((5.0, CY + 3.6, 4.6), (hx, hy + 1.6, 4.6), 0.55).m("deckhand_wood")
    strands = Union(*[Capsule((hx - 0.6, hy + 1.6, 4.6 + dz), (hx + 1.4 + 0.4 * k, hy, 4.6 + dz * 1.4), 0.55)
                      for k, dz in enumerate((-1.2, -0.4, 0.4, 1.2))]).m("deckhand_mop")
    clamp = Box(0.7, 0.6, 1.6, r=0.2).m("k2_brass").at(hx - 0.6, hy + 1.9, 4.6)
    return Union(handle, strands, clamp)


def parts(feet=((1.6, 0.0), (-1.6, 0.0)), bob=0.0, tilt=0.0, push=0.0, look=0.0, flap=0.0, sweep=0.0, lift=0.0,
          eye="k2_amber"):
    def place(s, dy=bob):
        s = s.at(push, dy, 0)
        if tilt:
            s = s.at(6, 0, 0).rot(0, 0, tilt).at(-6, 0, 0)
        return s.rot(0, YAW, 0)
    return [Part(place(keg(look, eye)), name="keg"),
            Part(place(pennant(flap)), name="pennant", shade=-1),
            Part(place(mop(sweep, lift)), name="mop"),
            Part(place(leg(feet[0], 3.2), 0.0), name="leg_n"),
            Part(place(leg(feet[1], -3.2), 0.0), name="leg_f", shade=-1)]


def move(i):
    ph = TAU * i / 8
    f = []
    for k in (0, 4):
        u = math.sin(ph + math.pi * (k / 4))
        f.append((2.0 * u, max(0.0, 1.6 * math.cos(ph + math.pi * (k / 4)))))
    return E.draw(parts(feet=f, bob=0.5 * abs(math.cos(ph)), tilt=2.5 * math.sin(ph), flap=0.9 * math.sin(2 * ph),
                        sweep=1.8 * math.sin(ph), lift=0.2 * max(0.0, math.cos(ph))))


def idle(i):
    look = [0, 30, 50, 30, 0, -25][i]
    spr = E.draw(parts(bob=0.2 * math.sin(TAU * i / 6), look=look, flap=0.5 * math.sin(TAU * i / 6)))
    x, y = E.px(-2.4 * math.cos(math.radians(YAW)), CY + 9.5)
    if i in (1, 2, 3):
        puff(spr, x - (i - 1), y - 2 * (i - 1), 1 + (i == 2), ("grey:7", "grey:6", "grey:5"))
    return spr


def hurt(i):
    tilt = [12.0, 16.0, 8.0, 3.0][i]
    spr = E.draw(parts(tilt=tilt, push=-1.4 if i < 2 else -0.5, look=-20, sweep=-2.0, lift=1.4,
                       eye="k2_amber" if i % 2 else "k2_amber_dim"))
    if i == 0:
        flash(spr)
    x, y = E.px(4, 18)
    if i < 2:
        spark(spr, x + 2 - 3 * i, y - i, 2 - i)
    else:
        puff(spr, x - 2, y - 3 - i, 1, ("grey:6", "grey:5", "grey:4"))
    return spr


E.anim("move", 18, "loop", 8, move, "waddles, the mop scrubs the deck ahead, the pennant flutters")
E.anim("idle", 8, "loop", 6, idle, "the eye looks about, the funnel puffs steam")
E.anim("hurt", 14, "loop", 4, hurt, "jolted back, sparks")
E.note("anchor = bottom centre of the box (feet on the ground line)")
E.note("glow: the amber porthole eye")

jobs, frame, sheets = E.jobs, E.frame, E.sheets
_ = rot
