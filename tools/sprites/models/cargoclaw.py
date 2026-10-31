"""cargoclaw -- episode 1 charger (box 34 x 28): a tracked cargo loader of the rig docks with a great grab claw.

A red lacquered cab with a brass grille and two amber headlamps on iron tracks, a crate lashed on its back, a
smokestack, and a jointed crane arm that holds a two-fingered claw out in front. It trundles along, then revs and
rams with the claw thrust forward and open.

64 x 64 frames, anchor (32, 60). move = trundling patrol (tracks turn, the claw bobs), attack = revving and charging
(one loop for both: claw out and open, smoke from the stack, sparks off the tracks), hurt = dazed after hitting a
wall (smoke, stars). Model space: x forward, y up, z towards the viewer; yawed towards the viewer.
"""
import math

from bake import Box, Capsule, Chamfer, Cylinder, Part, Sphere, Union, material
from models._k2 import K2, TAU, bar_z, flash, puff, spark

E = K2("cargoclaw", (64, 64), (32, 60), "tracked cargo loader with a grab claw (episode 1 charger, faces right)", 1)

material("cargoclaw_crate", ["brown:2", "brown:3", "orange:3", "tan:4", "tan:5"], bands=[-0.45, -0.05, 0.35, 0.72])
material("cargoclaw_tread", ["outline", "slate:1", "slate:2", "slate:3"], bands=[-0.3, 0.2, 0.7])

YAW = -26.0


def tracks(roll):
    out = []
    for z in (5.2, -5.2):
        belt = Box(13.0, 3.2, 1.9, r=3.0).m("cargoclaw_tread").at(-1.0, 3.6, z)
        wheels = Union(*[bar_z(1.9, z - 2.1, z + 2.1, x=x, y=3.6).m("k2_iron") for x in (-9.6, -3.2, 3.2, 9.4)])
        lugs = Union(*[Box(0.5, 0.45, 2.0).at(-12 + ((k * 3.0 + roll) % 24), 0.4, z) for k in range(8)])
        out.append(Union(belt, wheels, lugs.m("k2_iron")))
    return out


def hull(lamps=True):
    deck = Chamfer(11.4, 2.4, 6.4, 1.0).m("k2_iron").at(-0.6, 8.6, 0)
    cab = Chamfer(5.0, 5.4, 5.6, 1.6).m("k2_red").at(5.6, 14.0, 0)
    window = Box(0.4, 1.8, 4.0, r=0.3).m("k2_storm_dim").at(10.6, 16.0, 0)
    grille = Union(*[Box(0.4, 2.6, 0.45).at(10.8, 10.6, z) for z in (-3, -1.5, 0, 1.5, 3)]).m("k2_brass")
    lamp = "k2_amber" if lamps else "k2_amber_dim"
    lamps_s = Union(Sphere(1.2).m(lamp).at(10.6, 12.8, 4.0), Sphere(1.2).m(lamp).at(10.6, 12.8, -4.0))
    crate = Chamfer(5.6, 4.6, 5.2, 0.5).m("cargoclaw_crate").at(-5.6, 15.4, 0)
    slats = Union(*[Box(5.7, 0.3, 5.3).at(-5.6, y, 0) for y in (13.4, 17.4)]).m("k2_teak")
    straps = Union(Box(0.45, 4.8, 5.4).at(-7.6, 15.4, 0), Box(0.45, 4.8, 5.4).at(-3.4, 15.4, 0)).m("k2_rope")
    stack = Union(Cylinder(1.1, 3.0).m("k2_iron").at(1.2, 21.0, -3.0), Cylinder(1.5, 0.5).m("k2_brass").at(1.2, 24.0,
                                                                                                          -3.0))
    return Union(deck, cab, window, grille, lamps_s, crate, slats, straps, stack)


def arm(reach, open_, lift):
    """The crane arm from the cab roof: shoulder, elbow, the claw wrist out in front."""
    sh = (6.6, 19.6, 0.0)
    el = (11.0 + reach * 0.4, 21.0 + lift, 0.0)
    wr = (14.6 + reach, 13.6 + lift * 0.6, 0.0)
    a = Union(Capsule(sh, el, 1.5).m("k2_brass"), Capsule(el, wr, 1.25).m("k2_brass"),
              Sphere(1.8).m("k2_iron").at(*sh), Sphere(1.5).m("k2_iron").at(*el),
              Capsule((sh[0] - 1.0, sh[1] - 0.6, 0.0), (el[0] - 1.6, el[1] - 2.2, 0.0), 0.6).m("k2_iron"))
    wx, wy, _ = wr
    fingers = []
    for s in (1, -1):
        ang = math.radians(s * (14 + 26 * open_))
        tip = (wx + 4.4 * math.cos(ang), wy + 4.4 * math.sin(ang) - 0.6, 0.0)
        hook = (tip[0] + 1.4 * math.cos(ang - s * 1.4), tip[1] + 1.4 * math.sin(ang - s * 1.4), 0.0)
        fingers += [Capsule((wx, wy, 0.0), tip, 1.0), Capsule(tip, hook, 0.8)]
    claw = Union(*fingers).m("k2_iron")
    palm = Chamfer(1.6, 1.8, 2.0, 0.5).m("k2_red").at(wx - 0.6, wy, 0)
    return Union(a, claw, palm)


def parts(roll=0.0, reach=0.0, open_=0.0, lift=0.0, bob=0.0, tilt=0.0, push=0.0, lamps=True):
    def place(s, dy=bob):
        s = s.at(push, dy, 0)
        if tilt:
            s = s.at(10, 0, 0).rot(0, 0, tilt).at(-10, 0, 0)
        return s.rot(0, YAW, 0)
    near, far = tracks(roll)
    return [Part(place(hull(lamps)), name="hull"), Part(place(arm(reach, open_, lift)), name="arm"),
            Part(place(near, 0.0), name="track_n"), Part(place(far, 0.0), name="track_f", shade=-1)]


def move(i):
    ph = TAU * i / 8
    return E.draw(parts(roll=1.5 * i, lift=0.8 * math.sin(ph), open_=0.15, bob=0.3 * abs(math.sin(2 * ph))))


def attack(i):
    ph = TAU * i / 8
    spr = E.draw(parts(roll=3.0 * i, reach=3.4 + 0.6 * math.sin(2 * ph), open_=0.9, lift=-2.6, tilt=-3.0,
                       bob=0.4 * abs(math.sin(2 * ph))))
    sx, sy = E.px(1.2 * math.cos(math.radians(YAW)), 25.4)
    puff(spr, sx - 1 - (i % 3), sy - 2 - (i % 3), 2 - (i % 2), ("grey:4", "grey:3", "slate:2"))
    bx, by = E.px(-12, 1)
    spark(spr, bx - (i % 2) * 2, by - 1, 1)
    return spr


def hurt(i):
    k = [(-1.8, 6.0), (-1.2, 4.0), (-0.6, 2.0), (-0.3, 0.6), (0.0, 0.0), (0.0, 0.0)][i]
    spr = E.draw(parts(roll=0.0, push=k[0], tilt=k[1], lift=2.0 - i * 0.3, open_=0.4, lamps=i % 2 == 1))
    if i == 0:
        flash(spr)
    x, y = E.px(6, 26)
    for k2 in range(2):
        a = TAU * (i / 6 + k2 / 2)
        spr.put(x + round(4 * math.cos(a)), y + round(1.5 * math.sin(a)), "yellow:7", glow=True)
    puff(spr, x - 6 - i % 2, y - 1, 1 + (i < 2), ("grey:5", "grey:4", "grey:3"))
    return spr


E.anim("move", 12, "loop", 8, move, "trundling patrol: the tracks turn, the claw bobs")
E.anim("attack", 16, "loop", 8, attack, "revving and charging: claw thrust out and open, the stack smokes, sparks")
E.anim("hurt", 10, "loop", 6, hurt, "dazed after hitting a wall: lamps flicker, stars, smoke")
E.note("anchor = bottom centre of the box (the tracks on the ground line)")
E.note("glow: the amber headlamps, the cab window")

jobs, frame, sheets = E.jobs, E.frame, E.sheets
