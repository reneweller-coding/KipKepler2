"""ballooner -- episode 1 bomber (box 22 x 22): a pirate scout balloon that cruises above the hero and drops bombs.

A red-and-cream striped envelope with a brass crown valve and a brass skirt ring, four ropes down to a little teak
gondola, a goggled bomb-aimer automaton leaning over its rail, a pusher propeller at the back. The bombs drop
through a hatch in the gondola floor.

64 x 64 frames, anchor (32, 44) = bottom centre of the box; the envelope fills the box, the gondola hangs about
11 px below it. fly = cruising (the envelope breathes, the prop turns), attack = the hatch opens and puffs as the
engine drops its bomb, hurt = the envelope crumples.
"""
import math

from bake import Box, Capsule, Cylinder, Ellipsoid, Lathe, Paint, Part, Sphere, Union, material, rot
from models._k2 import K2, TAU, bar_x, flash, puff, spark

E = K2("ballooner", (64, 64), (32, 44), "pirate scout balloon (episode 1 bomber, faces right)", 1, ground=False)

YAW, TILT = -24.0, 8.0


def envelope(breath=0.0, crumple=0.0):
    prof = [(0.0, -1.0), (3.6, 0.4), (8.4, 6.0), (10.6, 12.0), (10.2, 17.0), (7.6, 20.6), (3.6, 22.4), (0.0, 22.8)]
    prof = [(r * (1 + breath) * (1 - crumple * (0.4 if y > 8 else 0.1)), y * (1 - crumple * 0.25)) for r, y in prof]
    env = Lathe(prof).m("k2_canvas")
    gores = Union(*[Box(1.6, 14, 12).rot(0, a, 0).at(0, 12, 0) for a in (0, 45, 90, 135)])
    env = Paint(env, gores, "k2_red")
    valve = Cylinder(2.0, 0.6, rr=0.3).m("k2_brass").at(0, 22.6 * (1 - crumple * 0.25), 0)
    ring = Cylinder(3.2, 0.5, rr=0.3).m("k2_brass").at(0, -0.6, 0)
    return Union(env, valve, ring)


def gondola(hatch=0.0, prop=0.0, lean=0.0):
    ropes = Union(*[Capsule((2.6 * sx, -0.8, 2.6 * sz), (3.8 * sx, -7.4, 2.4 * sz), 0.28)
                    for sx in (-1, 1) for sz in (-1, 1)]).m("k2_rope")
    basket = Box(4.8, 2.0, 3.0, r=0.6).m("k2_teak").at(0, -9.4, 0)
    rail = Box(5.0, 0.4, 3.2, r=0.3).m("k2_brass").at(0, -7.4, 0)
    floor_ = Box(4.6, 0.4, 2.8).m("k2_teak").at(0, -11.4, 0)
    if hatch > 0:
        floor_ = Union(Box(2.0, 0.4, 2.8).m("k2_teak").at(-2.6, -11.4, 0),
                       Box(1.4, 0.35, 2.6).m("k2_brass_dk").rot(0, 0, -70 * hatch).at(1.6, -11.6 - 1.2 * hatch, 0))
    # the bomb aimer: a brass head with goggles over the rail
    aimer = Union(Sphere(1.8).m("k2_brass").at(1.6 + lean, -6.2, 0.6),
                  Sphere(0.75).m("k2_amber").at(3.0 + lean, -6.1, 1.4),
                  Capsule((1.6 + lean, -7.2, 1.0), (3.6 + lean * 1.4, -7.0, 2.2), 0.6).m("k2_red"))
    pylon = bar_x(0.5, -8.0, -4.4, y=-9.0).m("k2_iron")
    blades = Union(*[Box(0.35, 2.6, 0.7, r=0.2).rot(prop + 90 * k, 0, 0) for k in range(2)]).m("k2_iron")
    hub = Union(Sphere(0.8).m("k2_brass"), blades).at(-8.4, -9.0, 0)
    return Union(ropes, basket, rail, floor_, aimer, pylon, hub)


def parts(breath=0.0, crumple=0.0, hatch=0.0, prop=0.0, lean=0.0, sway=0.0, bob=0.0):
    B = rot(TILT, 0, sway) @ rot(0, YAW, 0)
    return [Part(envelope(breath, crumple).xform(B).at(0, bob, 0), name="envelope"),
            Part(gondola(hatch, prop, lean).xform(B).at(0, bob, 0), name="gondola")]


def fly(i):
    b = math.sin(TAU * i / 8)
    return E.draw(parts(breath=0.025 * b, prop=45 * i, sway=3 * b, bob=0.6 * b))


ATTACK = [(0.0, 0.0), (0.5, 1.0), (1.0, 2.0), (1.0, 2.0), (0.6, 1.0), (0.0, 0.0)]


def attack(i):
    hatch, lean = ATTACK[i]
    spr = E.draw(parts(hatch=hatch, lean=lean, prop=45 * i, sway=-2, bob=0.3))
    if 1 <= i <= 3:     # the engine's grenade is the bomb; the hatch only puffs
        x, y = E.px(1.4, -12.5)
        puff(spr, x + (i - 1), y + i, 1, ("grey:6", "grey:5", "grey:4"))
    return spr


def hurt(i):
    spr = E.draw(parts(crumple=[0.25, 0.4, 0.2][i], sway=[12, -10, 4][i], prop=30 * i, bob=[1, -0.5, 0][i]))
    if i == 0:
        flash(spr)
    x, y = E.px(3, 14)
    if i < 2:
        spark(spr, x - 2 * i, y + i, 2 - i)
    else:
        puff(spr, x, y - 2, 1, ("grey:6", "grey:5", "grey:4"))
    return spr


E.anim("fly", 10, "loop", 8, fly, "cruising: the envelope breathes, the propeller turns, a gentle sway")
E.anim("attack", 12, "loop", 6, attack, "the hatch opens (the engine drops the bomb), puffs, closes")
E.anim("hurt", 14, "loop", 3, hurt, "the envelope crumples, the gondola swings")
E.point("muzzle", 1, -11, "the gondola's hatch: the engine drops the bombs here")
E.note("anchor = bottom centre of the box; the envelope fills the box, the gondola hangs about 11 px below it")
E.note("glow: the aimer's goggle")

jobs, frame, sheets = E.jobs, E.frame, E.sheets
