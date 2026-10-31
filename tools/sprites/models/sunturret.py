"""sunturret -- episode 3 turret (box 26 x 26): a founders' sun-disc emitter on a stepped sandstone plinth.

A two-tier plinth of sandstone with a lapis band and gold studs, a gold head between two curved horns that cradle a
gold sun disc set on edge facing the hero, its lens glowing amber, a crown of short gold rays round it. It gathers
light and throws orbs of it.

64 x 64 frames, anchor (32, 60) = the plinth on the ground line. Drawn standing; the engine turns it by 180 degrees
for ceilings. The lens sits at the box's centre height facing right (the engine spawns its shots there).
idle = the rays turn slowly, the lens pulses; attack = gathers (rays grow, lens brightens), FIRES at 7, cools;
hurt = jolted, dimmed. Model space: x forward (faces right), y up, z towards the viewer; yawed towards the viewer.
"""
import math

from bake import Box, Capsule, Chamfer, Cylinder, Part, Sphere, Torus, Union, material, rot
from models._k2 import K2, TAU, flash, spark

E = K2("sunturret", (64, 64), (32, 60), "founders' sun-disc emitter (episode 3 turret, faces right)", 3)

material("sunturret_hot", ["yellow:6", "yellow:7", "white"], style="emit", bands=[0.3, 0.7], prio=3.0)

YAW = -52.0
DC = (3.0, 13.0)        # disc centre
DR = 6.2


def plinth():
    low = Chamfer(11.0, 2.4, 8.0, 0.6).m("k2_stone").at(0, 2.4, 0)
    band = Box(11.1, 0.7, 8.1).m("k2_lapis").at(0, 2.8, 0)
    mid = Chamfer(8.0, 2.0, 6.0, 0.6).m("k2_stone").at(0, 6.4, 0)
    studs = Union(*[Sphere(0.6).at(x, 6.6, 6.1) for x in (-5.0, -1.6, 1.8, 5.2)]).m("k2_gold")
    return Union(low, band, mid, studs)


def head(spin=0.0, ray=1.0, lens="k2_sun", tilt=0.0):
    base = Union(Cylinder(4.6, 1.0, rr=0.4).m("k2_gold").at(0, 9.2, 0),
                 Chamfer(3.0, 1.6, 3.2, 0.5).m("k2_lapis").at(0, 10.6, 0))
    horns = Union(Capsule((-1.0, 10.6, 3.0), (2.0, 18.6, 3.6), 0.9), Capsule((2.0, 18.6, 3.6), (4.6, 20.4, 2.6), 0.6),
                  Capsule((-1.0, 10.6, -3.0), (2.0, 18.6, -3.6), 0.9), Capsule((2.0, 18.6, -3.6), (4.6, 20.4, -2.6),
                                                                              0.6)).m("k2_gold")
    disc = Union(Cylinder(DR, 0.8, rr=0.4).rot(0, 0, 90).m("k2_gold"),
                 Torus(DR - 0.4, 0.6).rot(0, 0, 90).at(0.8, 0, 0).m("k2_brass_dk"),
                 Sphere(2.8).m(lens).at(0.6, 0, 0))
    rays = Union(*[Capsule((0.0, (DR + 0.2) * math.sin(a), (DR + 0.2) * math.cos(a)),
                           (0.0, (DR + 1.0 + 1.6 * ray) * math.sin(a), (DR + 1.0 + 1.6 * ray) * math.cos(a)), 0.5)
                   for a in (math.radians(spin + 30 * k) for k in range(12))]).m("k2_gold")
    d = Union(disc, rays).rot(0, 0, tilt).at(*DC, 0)
    return Union(base, horns, d)


def parts(spin=0.0, ray=1.0, lens="k2_sun", tilt=0.0, push=0.0):
    R = rot(0, YAW, 0)
    return [Part(plinth().xform(R), name="plinth"), Part(head(spin, ray, lens, tilt).at(push, 0, 0).xform(R),
                                                         name="head")]


def lens_px():
    x = (DC[0] + 1.6) * math.cos(math.radians(YAW))
    return E.px(x, DC[1])


def idle(i):
    return E.draw(parts(spin=3.75 * i, ray=0.6 + 0.2 * math.sin(TAU * i / 8),
                        lens="k2_sun" if i % 4 < 2 else "k2_amber_dim"))


def attack(i):
    """Gathers light (0-6), FIRES at 7, cools (8-11)."""
    g = min(1.0, i / 6) if i < 7 else max(0.0, 1 - (i - 7) / 4)
    lens = "sunturret_hot" if 4 <= i <= 8 else "k2_sun"
    spr = E.draw(parts(spin=10.0 * i, ray=0.6 + 1.0 * g, lens=lens, push=-0.8 if i == 7 else 0.0))
    x, y = lens_px()
    if i == 7:
        for d in range(5):
            for dy in range(-(2 - d // 2), 3 - d // 2):
                spr.put(x + 2 + d, y + dy, "white" if d < 2 else "yellow:7", glow=True)
    elif 4 <= i <= 6:
        for k in range(2):
            a = TAU * (i / 6 + k / 2)
            spr.put(x + 2 + round(5 * math.cos(a) * (7 - i) / 3), y + round(5 * math.sin(a) * (7 - i) / 3),
                    "yellow:7", glow=True)
    return spr


def hurt(i):
    spr = E.draw(parts(spin=0.0, ray=0.4, lens="k2_amber_dim", tilt=[14, 8, 3][i], push=[-1.2, -0.6, 0][i]))
    if i == 0:
        flash(spr)
    if i < 2:
        x, y = E.px(4, 20)
        spark(spr, x + 2 - 3 * i, y - i, 2 - i)
    return spr


E.anim("idle", 6, "loop", 8, idle, "the rays turn slowly, the lens pulses")
E.anim("attack", 8, "loop", 12, attack, "gathers light (0-6), FIRES at 7, cools (8-11)")
E.anim("hurt", 12, "once", 3, hurt, "jolted, the lens dims")
_mx = (DC[0] + 3.4) * math.cos(math.radians(YAW))
E.point("muzzle", _mx, DC[1], "the lens (orbs leave here)")
E.note("anchor = bottom centre of the box = the floor line under the plinth")
E.note("glow: the lens")

jobs, frame, sheets = E.jobs, E.frame, E.sheets
