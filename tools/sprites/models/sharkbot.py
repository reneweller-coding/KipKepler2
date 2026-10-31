"""sharkbot -- episode 2 charger (box 36 x 30): a robot shark on four jointed legs, the pirates' reef hound.

A grey-blue steel shark hull with a pale belly, gill slots, a dorsal fin with a red stripe, a tail fin, a wide jaw
of white teeth and a cold cyan eye, walking on four crab-like iron legs. It prowls, then charges with its jaws open.

64 x 64 frames, anchor (32, 60). move = prowling walk, attack = the charge (one loop for the wind-up and the run:
head low, jaws wide, the tail lashing), hurt = dazed after hitting a wall (stars).
Model space: x forward (faces right), y up, z towards the viewer; yawed towards the viewer.
"""
import math

from bake import Box, Capsule, Ellipsoid, Paint, Part, Sphere, Union, material, rot
from models._k2 import K2, TAU, fin, flash, spark

E = K2("sharkbot", (64, 64), (32, 60), "robot shark on legs (episode 2 charger, faces right)", 2)

material("sharkbot_hull", ["outline", "slate:2", "blue:3", "steel:4", "steel:5", "ice:6"], style="metal",
         bands=[-0.45, -0.1, 0.3, 0.62], spec=0.88)
material("sharkbot_tooth", ["slate:4", "grey:6", "white"], bands=[0.0, 0.5], prio=2.2)
material("sharkbot_mouth", ["outline", "crimson:1", "crimson:2"], bands=[0.0, 0.6])

YAW = -24.0
BY = 15.0           # hull centre height


def hull(jaw=0.0, tail=0.0, eye="k2_biolum"):
    body = Ellipsoid(13.0, 5.4, 5.2).m("sharkbot_hull")
    body = Paint(body, Ellipsoid(11.0, 3.0, 4.6).at(1.0, -3.0, 0), "k2_belly")
    gills = Union(*[Box(0.3, 2.0, 5.6).rot(0, 0, 10).at(x, -0.4, 0) for x in (4.6, 5.8, 7.0)])
    body = Paint(body, gills, "k2_iron")
    snout = Ellipsoid(4.2, 3.0, 3.6).m("sharkbot_hull").at(11.4, 1.0, 0)
    a = math.radians(-6 - 26 * jaw)
    lower = Ellipsoid(4.8, 1.4, 3.0).m("sharkbot_hull").rot(0, 0, math.degrees(a)).at(9.6, -2.6 - 1.4 * jaw, 0)
    mouth = Ellipsoid(4.0, 0.6 + 1.8 * jaw, 2.6).m("sharkbot_mouth").at(10.4, -1.6 - 0.8 * jaw, 0.6)
    teeth = Union(*[Box(0.35, 0.7, 0.3).at(8.0 + 1.1 * k, -1.4, 2.4 + 0.1 * k) for k in range(5)],
                  *[Box(0.35, 0.7, 0.3).at(8.0 + 1.1 * k, -2.4 - 2.2 * jaw, 2.2 + 0.1 * k) for k in range(4)]
                  ).m("sharkbot_tooth")
    eyes = Union(Sphere(1.0).m(eye).at(10.6, 2.4, 2.7), Sphere(0.9).m(eye).at(10.6, 2.4, -2.7))
    dorsal = fin([(-3.4, 4.0), (-1.4, 11.6), (2.6, 4.0)], 0.6).m("sharkbot_hull")
    dorsal = Paint(dorsal, Box(5, 0.7, 1).rot(0, 0, 30).at(-1.0, 8.6, 0), "k2_red")
    tailf = fin([(-12.0, 0.6), (-17.6, 8.2), (-16.4, 0.4), (-17.4, -5.6), (-12.0, -1.2)], 0.5).m("sharkbot_hull")
    tailf = tailf.at(12.0, 0, 0).rot(0, tail, 0).at(-12.0, 0, 0)
    pect = fin([(2.0, -2.4), (-2.6, -7.0), (-1.0, -2.6)], 0.4).m("sharkbot_hull").at(0, 0, 4.2)
    rivets = Union(*[Sphere(0.4).at(x, 3.8, 3.0) for x in (-6.0, -2.0, 2.0)]).m("k2_brass")
    return Union(body, snout, lower, mouth, teeth, eyes, dorsal, tailf, pect, rivets)


def legs(feet):
    """Four legs: hips under the hull, knees up and out, feet given as (x, y) per leg."""
    near, far = [], []
    for k, (hx, z) in enumerate(((6.0, 3.8), (-4.0, 3.8), (6.0, -3.8), (-4.0, -3.8))):
        fx, fy = feet[k]
        hip = (hx, BY - 4.0, z)
        knee = ((hx + fx) / 2 + (2.0 if hx > 0 else -2.0), BY - 3.0, z * 1.6)
        foot = (fx, fy + 0.6, z * 1.7)
        s = Union(Capsule(hip, knee, 1.2).m("k2_iron"), Capsule(knee, foot, 0.95).m("k2_iron"),
                  Sphere(1.2).m("k2_brass").at(*knee), Sphere(1.0).m("k2_iron").at(*foot))
        (near if z > 0 else far).append(s)
    return Union(*near), Union(*far)


def walk(i, n=8, stride=6.0, lift=2.4):
    out = []
    for k, (hx, off) in enumerate(((6.0, 0.0), (-4.0, 0.5), (6.0, 0.5), (-4.0, 0.0))):
        p = (i / n + off) % 1.0
        if p < 0.6:
            u = p / 0.6
            out.append((hx + 1.0 + stride / 2 - stride * u, 0.0))
        else:
            u = (p - 0.6) / 0.4
            out.append((hx + 1.0 - stride / 2 + stride * u, lift * math.sin(math.pi * u)))
    return out


def parts(feet, jaw=0.0, tail=0.0, pitch=0.0, bob=0.0, push=0.0, eye="k2_biolum"):
    H = hull(jaw, tail, eye).rot(0, 0, pitch).at(push, BY + bob, 0).rot(0, YAW, 0)
    ln, lf = legs(feet)
    return [Part(H, name="hull"), Part(ln.at(push, 0, 0).rot(0, YAW, 0), name="legs_n"),
            Part(lf.at(push, 0, 0).rot(0, YAW, 0), name="legs_f", shade=-1)]


def move(i):
    ph = TAU * i / 8
    return E.draw(parts(walk(i), jaw=0.1, tail=18 * math.sin(ph), bob=0.5 * math.cos(2 * ph), pitch=1.5 * math.sin(ph)))


def attack(i):
    ph = TAU * i / 8
    return E.draw(parts(walk(i, stride=9.0, lift=3.4), jaw=0.8 + 0.2 * math.sin(2 * ph), tail=30 * math.sin(2 * ph),
                        pitch=-7.0, bob=-1.4 + 0.6 * math.cos(2 * ph)))


def hurt(i):
    k = [(-1.6, 8), (-1.0, 5), (-0.4, 2), (0.0, 0), (0.0, -1), (0.0, 0)][i]
    spr = E.draw(parts(walk(0), jaw=0.5, push=k[0], pitch=k[1], tail=10 * math.sin(i), eye="k2_biolum_dim"))
    if i == 0:
        flash(spr)
    x, y = E.px(6, 28)
    for k2 in range(2):
        a = TAU * (i / 6 + k2 / 2)
        spr.put(x + round(4 * math.cos(a)), y + round(1.5 * math.sin(a)), "yellow:7", glow=True)
    if i < 2:
        spark(spr, x + 8, y + 4, 2 - i)
    return spr


E.anim("move", 12, "loop", 8, move, "prowling walk, the tail sways")
E.anim("attack", 16, "loop", 8, attack, "the charge: head low, jaws wide, tail lashing, long strides")
E.anim("hurt", 10, "loop", 6, hurt, "dazed after hitting a wall: stars")
E.note("anchor = bottom centre of the box (feet on the ground line)")
E.note("glow: the cyan eyes")

jobs, frame, sheets = E.jobs, E.frame, E.sheets
