"""stormbuoy -- episode 1 floater (box 20 x 20): a sky buoy charged by the storm, drifting at the hero.

A red-and-white striped float (the lower half), a brass lantern cage on top with a crackling storm core inside, a
lightning rod with a ball tip, a tiny stabiliser rotor underneath. Arcs jump between the cage bars. It explodes on
touch (the engine draws the explosion), so only fly and hurt.

64 x 64 frames, anchor (32, 44) = bottom centre of the box; the float's centre sits 8 px above it, the rod sticks
out above the box. Model space: x forward, y up, z towards the viewer.
"""
import math

from bake import Box, Capsule, Cylinder, Ellipsoid, Intersect, Paint, Part, Sphere, Union, material, rot
from models._k2 import K2, TAU, flash, spark
from models._e12_common import bolt

E = K2("stormbuoy", (64, 64), (32, 44), "storm-charged sky buoy (episode 1 floater, faces right)", 1, ground=False)

material("stormbuoy_white", ["slate:4", "steel:5", "steel:6", "white"], bands=[-0.45, 0.0, 0.55])

CY = 8.0


def buoy(spin, core="k2_storm"):
    float_ = Intersect(Ellipsoid(7.4, 7.0, 7.4), Box(8, 4.2, 8).at(0, -3.0, 0)).m("k2_red")
    stripes = Union(*[Box(1.4, 9, 9).rot(0, a, 0) for a in (spin, spin + 90)])
    float_ = Paint(float_, stripes, "stormbuoy_white")
    deck = Cylinder(6.4, 0.6, rr=0.3).m("k2_brass_dk").at(0, 1.2, 0)
    bars = Union(*[Capsule((3.6 * math.cos(math.radians(a)), 1.6, 3.6 * math.sin(math.radians(a))),
                           (2.4 * math.cos(math.radians(a)), 8.2, 2.4 * math.sin(math.radians(a))), 0.45)
                   for a in (spin + 15 + 72 * k for k in range(5))]).m("k2_brass")
    cap = Union(Cylinder(3.0, 0.6, rr=0.3).m("k2_brass").at(0, 8.6, 0),
                Capsule((0, 9.0, 0), (0, 13.6, 0), 0.45).m("k2_iron"),
                Sphere(1.0).m(core).at(0, 14.2, 0))
    glow = Sphere(2.4).m(core).at(0, 4.8, 0)
    rotor = Union(Capsule((0, -3.8, 0), (0, -6.2, 0), 0.6).m("k2_iron"),
                  Box(3.2, 0.3, 0.8, r=0.2).m("k2_iron").rot(0, spin * 3, 0).at(0, -6.4, 0))
    return Union(float_, deck, bars, cap, glow, rotor)


def parts(spin=0.0, bob=0.0, tilt=0.0, core="k2_storm"):
    s = buoy(spin, core).xform(rot(14, 0, tilt)).at(0, CY + bob, 0)
    return [Part(s, name="buoy")]


def fly(i):
    b = math.sin(TAU * i / 8)
    spr = E.draw(parts(spin=11.25 * i, bob=1.0 * b, tilt=6 * math.cos(TAU * i / 8),
                       core="k2_storm" if i % 3 else "k2_storm_dim"))
    cx, cy = E.px(0, CY + 4.8 + b)
    # arcs from the core to the cage bars (and once to the rod)
    for k in range(2):
        a = math.radians(73 * i + 160 * k)
        bolt(spr, cx, cy, cx + round(5 * math.cos(a)), cy - 2 + round(3 * math.sin(a)), seed=i * 7 + k, segs=2,
             jitter=1.2, colour="cyan:6")
    if i in (2, 6):
        bolt(spr, cx, cy - 5, cx + (3 if i == 2 else -3), cy - 10, seed=99 + i, segs=2, jitter=1.0, colour="white")
    return spr


def hurt(i):
    spr = E.draw(parts(spin=20.0 * i, tilt=[22, -14, 6][i], bob=[-1, 0.5, 0][i], core="k2_storm_dim"))
    if i == 0:
        flash(spr)
    x, y = E.px(0, CY + 5)
    spark(spr, x + 3 - 2 * i, y - 2, 2 - (i > 0), hot="cyan:6", cold="blue:4")
    return spr


E.anim("fly", 12, "loop", 8, fly, "bobbing, the cage turns, arcs crackle round the core")
E.anim("hurt", 12, "once", 3, hurt, "knocked askew, the core dims")
E.note("anchor = bottom centre of the box; the float sits 8 px above it, the rod sticks out above")
E.note("glow: the storm core, the rod's ball, the arcs")

jobs, frame, sheets = E.jobs, E.frame, E.sheets
