"""fanbot -- episode 1 guster (box 26 x 26): a gale machine of the storm docks that blows the hero off his feet.

A big caged brass fan head on a swivel neck, a squat riveted iron base on three stubby feet, a teak pressure tank
on its back with an amber gauge, a red pennant on the cage. It turns its fan on the hero and blows gusts.

64 x 64 frames, anchor (32, 60). idle = the blades idle round, the gauge flickers; attack = full blast (the blades a
blur, wind streaks rush out of the cage); hurt = knocked askew. The engine blows the gust from `muzzle`.
Model space: x forward (faces right), y up, z towards the viewer; yawed so the fan disc reads.
"""
import math

from bake import Box, Capsule, Chamfer, Cylinder, Extrude, Part, Sphere, Torus, Union, material, rot
from models._k2 import K2, TAU, flash, spark

E = K2("fanbot", (64, 64), (32, 60), "gale machine of the storm docks (episode 1 guster, faces right)", 1)

material("fanbot_blade", ["slate:2", "steel:4", "steel:5", "steel:6"], style="metal", bands=[-0.3, 0.3], spec=0.9)
material("fanbot_blur", ["slate:3", "steel:4", "steel:5"], bands=[-0.2, 0.5], prio=0.8, inner=False)

YAW = -40.0
FC = (4.0, 15.0)      # fan centre (x, y)
FR = 8.0


def head(spin, blur, tip):
    """The fan head, built facing +x around the origin."""
    rings = Union(Torus(FR, 0.55), Torus(FR * 0.6, 0.4)).rot(0, 0, 90).at(1.6, 0, 0)
    spokes = Union(*[Capsule((1.6, 0, 0), (1.6, FR * math.sin(math.radians(a)), FR * math.cos(math.radians(a))), 0.3)
                     for a in range(0, 360, 45)])
    back_ring = Torus(FR, 0.55).rot(0, 0, 90).at(-1.4, 0, 0)
    cage = Union(rings, spokes, back_ring).m("k2_brass")
    if blur:
        blades = Cylinder(FR - 1.0, 0.25).rot(0, 0, 90).m("fanbot_blur")
    else:
        blades = Union(*[Extrude([(0.0, 0.8), (FR - 1.2, 2.6), (FR - 1.0, -0.6), (0.0, -0.8)], 0.25, r=0.15)
                         .rot(0, 90, 0).rot(spin + 90 * k, 0, 0) for k in range(4)]).m("fanbot_blade")
    hub = Sphere(1.6).m("k2_brass_dk").at(0.4, 0, 0)
    motor = Cylinder(3.0, 2.2, rr=1.0).rot(0, 0, 90).m("k2_iron").at(-3.6, 0, 0)
    pennant = Extrude([(0, 0), (-3.6, -0.8 + tip), (0, -1.8)], 0.2, r=0.1).m("k2_red").at(-1.0, FR + 0.4, 0)
    return Union(cage, blades, hub, motor, pennant)


def body(gauge="k2_amber"):
    base = Chamfer(6.0, 3.0, 5.4, 1.4).m("k2_iron").at(-1.0, 4.4, 0)
    rivets = Union(*[Sphere(0.45).at(x, 6.4, 5.0) for x in (-5.0, -2.0, 1.0, 4.0)]).m("k2_brass")
    feet = Union(*[Box(2.0, 0.8, 1.4, r=0.4).at(x, 0.8, z) for x, z in ((4.0, 3.6), (-6.0, 3.6), (-1.0, -4.0))])
    tank = Cylinder(2.8, 3.6, rr=1.2).m("k2_teak").rot(0, 0, 90).at(-5.2, 9.6, 0)
    gauge_s = Union(Cylinder(1.3, 0.3).rot(90, 0, 0).m("k2_brass").at(-5.2, 9.6, 3.0),
                    Cylinder(0.9, 0.35).rot(90, 0, 0).m(gauge).at(-5.2, 9.6, 3.1))
    neck = Union(Capsule((1.0, 7.0, 0), (FC[0] - 3.0, FC[1] - 3.4, 0), 1.3).m("k2_iron"),
                 Sphere(1.6).m("k2_brass").at(FC[0] - 3.0, FC[1] - 3.4, 0))
    return Union(base, rivets, feet.m("k2_teak"), tank, gauge_s, neck)


def parts(spin=0.0, blur=False, tip=0.0, tilt=0.0, push=0.0, gauge="k2_amber", nod=0.0):
    R = rot(0, YAW, 0)
    h = head(spin, blur, tip).rot(0, 0, nod).at(FC[0] + push, FC[1], 0)
    b = body(gauge).at(push, 0, 0)
    if tilt:
        h = h.rot(0, 0, tilt)
        b = b.rot(0, 0, tilt)
    return [Part(b.xform(R), name="body"), Part(h.xform(R), name="head")]


def idle(i):
    return E.draw(parts(spin=15.0 * i, tip=0.4 * math.sin(TAU * i / 6), gauge="k2_amber" if i % 3 else
                        "k2_amber_dim", nod=2 * math.sin(TAU * i / 6)))


def streaks(spr, i):
    cx, cy = E.px(FC[0] * math.cos(math.radians(YAW)) + 2, FC[1])
    for k, (dy, ln) in enumerate(((-6, 7), (-2, 10), (2, 8), (6, 6), (0, 5))):
        x0 = cx + 6 + ((i * 4 + k * 5) % 14)
        for d in range(ln):
            c = "white" if d < 2 else ("ice:6" if d < ln - 2 else "ice:5")
            if spr.get(x0 + d, cy + dy) < 0:
                spr.put(x0 + d, cy + dy, c)


def attack(i):
    spr = E.draw(parts(spin=0.0, blur=True, tip=1.2 + 0.4 * math.sin(TAU * i / 3), nod=-3.0, push=-0.6))
    streaks(spr, i)
    return spr


def hurt(i):
    spr = E.draw(parts(spin=40.0 * i, tilt=[10, 14, 5][i], push=-1.0, gauge="k2_amber_dim", nod=[12, 6, 2][i]))
    if i == 0:
        flash(spr)
    x, y = E.px(4, 22)
    if i < 2:
        spark(spr, x + 2 - 3 * i, y - i, 2 - i)
    return spr


E.anim("idle", 8, "loop", 6, idle, "the blades idle round, the gauge flickers")
E.anim("attack", 12, "loop", 6, attack, "full blast: the blades a blur, wind streaks rush out of the cage")
E.anim("hurt", 14, "loop", 3, hurt, "knocked askew")
_fx = FC[0] * math.cos(math.radians(YAW)) + FR * 0.6
E.point("muzzle", _fx, FC[1], "the fan's face (gusts start here)")
E.note("anchor = bottom centre of the box (the feet on the ground line)")
E.note("glow: the amber pressure gauge")

jobs, frame, sheets = E.jobs, E.frame, E.sheets
