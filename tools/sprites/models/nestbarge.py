"""nestbarge -- episode 1 spawner (box 44 x 44): the pirates' gull roost, a dovecote on a plank deck that launches
gullbots.

A round plank drum with brass bands on a deck carried by four barrels, a big round launch hatch and two small ones
glowing amber inside, perches under them, a red shingled cone roof with a brass beacon and a gull weather vane, a
windsock on a pole and a stovepipe that puffs.

96 x 96 frames, anchor (48, 92) = bottom centre of the box. idle = the beacon turns, the windsock flutters, smoke
puffs; attack = the launch hatch swings open, the light flares, feathers fly (a gullbot is beamed out beside it);
hurt = shudders, the light dims. Model space: x right, y up, z towards the viewer.
"""
import math

from bake import Box, Capsule, Cone, Cylinder, Extrude, Paint, Part, Sphere, Torus, Union, material, rot
from models._k2 import K2, TAU, chain, flash, puff, spark

E = K2("nestbarge", (96, 96), (48, 92), "the pirates' gull roost (episode 1 spawner)", 1)

material("nestbarge_wood", ["brown:1", "brown:2", "brown:3", "orange:3", "tan:4"], bands=[-0.45, -0.05, 0.35, 0.72])
material("nestbarge_dark", ["outline", "brown:0", "brown:1", "brown:2"], bands=[-0.3, 0.2, 0.7])
material("nestbarge_shingle", ["crimson:1", "crimson:2", "red:3", "red:4"], bands=[-0.3, 0.15, 0.6])
material("nestbarge_inside", ["brown:2", "orange:4", "yellow:6", "yellow:7"], style="emit", bands=[0.3, 0.6, 0.85],
         prio=2.6)
material("nestbarge_hot", ["orange:5", "yellow:7", "white"], style="emit", bands=[0.3, 0.7], prio=3.0)
material("nestbarge_sock", ["red:3", "red:4", "tan:6", "white"], bands=[-0.2, 0.3, 0.7], inner=False)

R_DRUM = 13.0


def hatch(theta, y, r, light, door=0.0):
    """A round hatch on the drum at angle theta (from +x towards the viewer), its door swung open by `door`."""
    t = math.radians(theta)
    nx, nz = math.cos(t), math.sin(t)
    face = 90.0 - theta
    rim = Torus(r, 0.65).rot(90, 0, 0).m("k2_brass")
    glow = Cylinder(r - 0.4, 0.3).rot(90, 0, 0).m(light)
    s = Union(rim, glow)
    if door < 1.0:
        lid = Cylinder(r - 0.3, 0.35).rot(90, 0, 0).m("nestbarge_wood").at(0, 0, 0.5)
        lid = lid.at(r, 0, 0).rot(0, -100 * door, 0).at(-r, 0, 0)
        s = Union(s, lid) if door > 0 else Union(rim, lid)
    perch = Capsule((-r * 0.8, -r - 1.0, 0.8), (r * 0.8, -r - 1.0, 2.6), 0.5).m("nestbarge_dark")
    return Union(s, perch).rot(0, face, 0).at(R_DRUM * nx, y, R_DRUM * nz)


def roost(beacon=0.0, light="nestbarge_inside", door=0.0, sock=0.0, vane=0.0):
    barrels = Union(*[Cylinder(3.0, 3.4, rr=1.0).m("nestbarge_wood").at(x, 3.4, z)
                      for x in (-12.0, 12.0) for z in (-6.0, 6.0)])
    bands = Union(*[Torus(3.1, 0.4).at(x, y, z) for x in (-12.0, 12.0) for z in (-6.0, 6.0) for y in (1.4, 5.4)])
    deck = Box(18.6, 1.1, 10.4, r=0.4).m("nestbarge_dark").at(0, 7.6, 0)
    planks = Union(*[Box(0.25, 1.2, 10.5).at(x, 7.6, 0) for x in range(-16, 18, 4)]).m("nestbarge_wood")
    drum = Cylinder(R_DRUM, 9.6, rr=0.8).m("nestbarge_wood").at(0, 18.0, 0)
    drum = Paint(drum, Union(*[Box(0.3, 11, 15).rot(0, a, 0).at(0, 18, 0) for a in range(0, 180, 20)]),
                 "nestbarge_dark")
    rings = Union(Torus(R_DRUM + 0.2, 0.6).at(0, 10.0, 0), Torus(R_DRUM + 0.2, 0.6).at(0, 26.4, 0)).m("k2_brass")
    roof = Cone(16.4, 1.2, 6.0).m("nestbarge_shingle").at(0, 33.0, 0)
    roof = Paint(roof, Union(*[Torus(15.4 - 4.2 * k, 0.5).at(0, 28.6 + 2.6 * k, 0) for k in range(3)]), "k2_red")
    eaves = Torus(16.0, 0.7).m("k2_brass_dk").at(0, 27.3, 0)
    a = math.radians(beacon)
    lamp = Union(Cylinder(1.6, 1.4).m("k2_brass").at(0, 39.6, 0),
                 Sphere(1.4).m("k2_amber").at(1.2 * math.cos(a), 39.8, 1.2 * math.sin(a)),
                 Capsule((0, 41.0, 0), (0, 45.0, 0), 0.35).m("k2_iron"))
    vane_s = Extrude([(0, 0), (2.4, 1.0), (4.6, 0.2), (2.8, -0.4), (1.8, -1.2), (0.6, -0.6), (-2.2, 0.6)], 0.3,
                     r=0.1).m("k2_iron").rot(0, vane, 0).at(-1.0, 44.4, 0)
    pole = Capsule((15.6, 8.6, -4.0), (17.0, 30.0, -4.0), 0.45).m("nestbarge_dark")
    sw = math.radians(sock)
    sock_pts = [(17.0, 29.4, -4.0, 1.4)]
    for k in range(1, 4):
        sock_pts.append((17.0 + 2.2 * k, 29.4 - (0.4 + 0.7 * math.sin(sw + k)) * k * 0.6, -4.0, 1.4 - 0.25 * k))
    sock_s = chain(sock_pts, "nestbarge_sock")
    pipe = Union(Cylinder(0.9, 3.4).m("k2_iron").at(-8.0, 31.0, 4.0), Cylinder(1.3, 0.5).m("k2_iron").at(-8.0, 34.4,
                                                                                                     4.0))
    hatches = Union(hatch(62.0, 17.4, 5.0, light, door), hatch(20.0, 23.0, 2.6, light), hatch(112.0, 22.6, 2.6, light))
    return Union(barrels, bands.m("k2_brass"), deck, planks, drum, rings, roof, eaves, lamp, vane_s, pole, sock_s,
                 pipe, hatches)


def parts(sx=0.0, **kw):
    return [Part(roost(**kw).xform(rot(10, 0, sx)), name="roost")]


def idle(i):
    spr = E.draw(parts(beacon=45.0 * i, sock=TAU * i / 8 * 57.3, vane=8 * math.sin(TAU * i / 8),
                       light="nestbarge_inside"))
    x, y = E.px(-8.0, 36.5)
    if i % 4 in (1, 2):
        puff(spr, x - (i % 4), y - 2 * (i % 4), 1 + (i % 4 == 2), ("grey:6", "grey:5", "grey:4"))
    return spr


DOOR = [0.0, 0.4, 0.9, 1.0, 1.0, 1.0, 0.6, 0.2]


def attack(i):
    hot = 2 <= i <= 5
    spr = E.draw(parts(beacon=90.0 * i, sock=40.0 * i, door=DOOR[i], light="nestbarge_hot" if hot else
                       "nestbarge_inside"))
    t = math.radians(62.0)
    hx, hy = E.px(R_DRUM * math.cos(t) * 0.95, 17.4)
    if 2 <= i <= 6:
        for k in range(3):
            fx = hx + 4 + (i - 2) * 3 + k * 2
            fy = hy - 3 + k * 3 - (i - 2)
            spr.put(fx, fy, "white")
            spr.put(fx + 1, fy, "grey:6")
    if i == 3:
        spark(spr, hx + 2, hy - 1, 2)
    return spr


def hurt(i):
    spr = E.draw(parts(sx=[3.0, -2.0, 1.0][i], beacon=0.0, light="k2_amber_dim"))
    if i == 0:
        flash(spr)
    x, y = E.px(4, 30)
    spark(spr, x + 3 * i, y + 2 * i, 2 - (i > 0))
    return spr


E.anim("idle", 8, "loop", 8, idle, "the beacon turns, the windsock flutters, the stovepipe puffs")
E.anim("attack", 12, "loop", 8, attack, "the launch hatch swings open, the light flares, feathers fly")
E.anim("hurt", 14, "loop", 3, hurt, "shudders, the light dims")
E.note("anchor = bottom centre of the box (the barrels on the ground line)")
E.note("glow: the hatches' amber light, the beacon")

jobs, frame, sheets = E.jobs, E.frame, E.sheets
