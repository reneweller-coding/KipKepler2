"""brig -- episode 4 spawner (box 44 x 44): the flagship's brig, an iron-barred timber cell on a deck where the Echo
winds up new clockwork deckhands and lets them out.

A deck platform, a timber cage with iron bars on its front and side, a barred door, a plank roof with a ship's bell
on a little gallows and a lantern hanging at the corner, an anchor chain coiled at its foot; inside, the Echo's
violet light and the dim shapes of waiting automatons.

96 x 96 frames, anchor (48, 92) = bottom centre of the box. idle = the inner light breathes, the lantern swings,
the bell sways; attack = the door swings open and the violet light floods out (a deckbot is beamed out beside it);
hurt = shudder, the light dims. Model space: x right, y up, z towards the viewer; turned so the side reads.
"""
import math

from bake import Box, Capsule, Cylinder, Ellipsoid, Part, Sphere, Torus, Union, material, rot
from models._k2 import K2, TAU, flash, spark

E = K2("brig", (96, 96), (48, 92), "the flagship's brig (episode 4 spawner)", 4)

material("brig_inside", ["purple:1", "purple:2", "violet:3", "violet:4"], style="emit", bands=[0.2, 0.5, 0.8],
         prio=0.8)
material("brig_flood", ["violet:4", "magenta:5", "magenta:6", "rose:7"], style="emit", bands=[0.2, 0.5, 0.8], prio=0.9)
material("brig_shape", ["outline", "purple:1", "purple:2"], bands=[0.0, 0.6])

W, D, H = 15.0, 10.0, 26.0      # cage half width, half depth, height above the deck
DY = 3.0


def bars(x0, x1, z, n, y0=DY, y1=DY + H):
    return Union(*[Capsule((x0 + (x1 - x0) * k / (n - 1), y0, z), (x0 + (x1 - x0) * k / (n - 1), y1, z), 0.55)
                   for k in range(n)])


def brig(door=0.0, inside="brig_inside", swing=0.0, bell=0.0):
    deck = Box(W + 4.0, DY / 2, D + 3.0, r=0.5).m("k2_timber").at(0, DY / 2, 0)
    planks = Union(*[Box(0.3, DY / 2 + 0.05, D + 3.1).at(x, DY / 2, 0) for x in range(-18, 20, 4)]).m("k2_bone")
    posts = Union(*[Box(1.2, H / 2, 1.2, r=0.3).at(x, DY + H / 2, z) for x in (-W, W) for z in (-D, D)]).m("k2_timber")
    beams = Union(Box(W + 1.2, 1.0, 1.2, r=0.3).at(0, DY + H, D), Box(1.2, 1.0, D + 1.2, r=0.3).at(W, DY + H, 0),
                  Box(W + 1.2, 1.0, 1.2, r=0.3).at(0, DY + 1.0, D)).m("k2_timber")
    roof = Box(W + 2.4, 1.0, D + 2.4, r=0.4).m("k2_timber").at(0, DY + H + 1.6, 0)
    inner = Box(W - 1.0, H / 2 - 0.5, D - 1.0).m(inside).at(0, DY + H / 2, 0)
    shapes_ = Union(*[Union(Ellipsoid(1.8, 2.2, 1.6).at(x, DY + 18.0, -2.0), Capsule((x, DY + 2.0, -2.0),
                                                                                    (x, DY + 15.0, -2.0), 2.0))
                      for x in (-8.0, -1.0, 6.0)]).m("brig_shape")
    side = bars(-D + 2.0, D - 2.0, 0.0, 5).rot(0, 90, 0).at(W, 0, 0).m("k2_iron")
    front_left = bars(-W + 2.0, -3.0, D, 4).m("k2_iron")
    door_s = Union(bars(-1.0, 11.0, 0.0, 4, DY + 1.6, DY + H - 1.6),
                   Box(6.6, 0.7, 0.6).at(5.0, DY + 2.0, 0), Box(6.6, 0.7, 0.6).at(5.0, DY + H - 2.0, 0)).m("k2_iron")
    lock = Box(1.2, 1.6, 0.8, r=0.3).m("k2_tarnish").at(10.6, DY + H / 2, 0.6)
    door_s = Union(door_s, lock).at(1.0, 0, 0).rot(0, -100 * door, 0).at(-1.0 - 1.0, 0, D)
    # the bell on a gallows on the roof, the lantern at the front corner, the anchor chain
    gal = Union(Capsule((-W + 4.0, DY + H + 2.6, 0), (-W + 4.0, DY + H + 9.0, 0), 0.55),
                Capsule((-W + 4.0, DY + H + 9.0, 0), (-W + 9.0, DY + H + 9.0, 0), 0.5)).m("k2_timber")
    b = math.radians(bell)
    bx, by = -W + 7.6 + 2.4 * math.sin(b), DY + H + 8.6 - 2.4 * math.cos(b)
    bell_s = Union(Capsule((-W + 7.6, DY + H + 8.6, 0), (bx, by + 0.6, 0), 0.3).m("k2_iron"),
                   Cylinder(1.6, 1.4, rr=0.6).m("k2_tarnish").rot(0, 0, bell).at(bx, by - 0.8, 0))
    s = math.radians(swing)
    lx, ly = W + 2.2 + 2.6 * math.sin(s), DY + H - 1.6 - 2.6 * math.cos(s)
    lamp = Union(Capsule((W + 1.2, DY + H - 1.0, D), (W + 2.2, DY + H - 1.0, D), 0.4).m("k2_iron"),
                 Capsule((W + 2.2, DY + H - 1.0, D), (lx, ly + 1.2, D), 0.25).m("k2_iron"),
                 Cylinder(1.1, 1.4, rr=0.3).m("k2_echo").at(lx, ly, D),
                 Cylinder(1.4, 0.3).m("k2_tarnish").at(lx, ly + 1.6, D))
    chain = Union(*[Torus(1.0, 0.35).rot(90 * (k % 2), 0, 0).at(-W - 1.0 + 1.6 * k, DY + 0.8, D + 1.4)
                    for k in range(8)]).m("k2_iron")
    return Union(deck, planks, posts, beams, roof, inner, shapes_, side, front_left, door_s, gal, bell_s, lamp, chain)


def parts(sh=0.0, **kw):
    return [Part(brig(**kw).xform(rot(10, -28, sh)), name="brig")]


def idle(i):
    b = math.sin(TAU * i / 8)
    return E.draw(parts(swing=14 * b, bell=6 * math.sin(TAU * i / 8 + 1.2),
                        inside="brig_inside" if i % 4 < 3 else "brig_flood"))


DOOR = [0.0, 0.3, 0.7, 1.0, 1.0, 0.9, 0.5, 0.15]


def attack(i):
    spr = E.draw(parts(door=DOOR[i], swing=20 * math.sin(i), bell=18 * math.sin(i * 1.3),
                       inside="brig_flood" if 1 <= i <= 6 else "brig_inside"))
    if i == 3:
        x, y = E.px(8, 18)
        spark(spr, x, y, 2, hot="magenta:6", cold="violet:5")
    return spr


def hurt(i):
    spr = E.draw(parts(sh=[3.0, -2.0, 1.0][i], swing=30, bell=20, inside="brig_inside"))
    if i == 0:
        flash(spr)
    x, y = E.px(4, 30)
    spark(spr, x + 3 * i, y + 2 * i, 2 - (i > 0), hot="magenta:6", cold="violet:5")
    return spr


E.anim("idle", 8, "loop", 8, idle, "the inner light breathes, the lantern swings, the bell sways")
E.anim("attack", 12, "loop", 8, attack, "the barred door swings open, violet light floods out")
E.anim("hurt", 14, "loop", 3, hurt, "shudders, the light dims")
E.note("anchor = bottom centre of the box (the deck on the ground line)")
E.note("glow: the Echo's light inside, the lantern")

jobs, frame, sheets = E.jobs, E.frame, E.sheets
