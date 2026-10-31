"""puffer -- episode 2 floater (box 18 x 18): a pufferfish blown up to bursting that drifts at the hero.

A round cream-yellow body with brown spots and short spines, big round eyes, a small pursed mouth, fluttering
pectoral fins and a little tail fin. It swells and shrinks as it drifts; it bursts on touch (the engine draws the
burst), so only fly and hurt.

64 x 64 frames, anchor (32, 44) = bottom centre of the box; the body's centre sits 9 px above it.
Model space: x forward (faces right), y up, z towards the viewer.
"""
import math

from bake import Capsule, Ellipsoid, Paint, Part, Sphere, Union, material, rot
from models._k2 import K2, TAU, fin, flash, spark

E = K2("puffer", (64, 64), (32, 44), "pufferfish (episode 2 floater, faces right)", 2, ground=False)

material("puffer_skin", ["brown:2", "orange:4", "yellow:5", "yellow:6", "tan:7"], bands=[-0.45, -0.05, 0.35, 0.72])
material("puffer_belly", ["tan:4", "tan:5", "tan:6", "white"], bands=[-0.3, 0.2, 0.65])
material("puffer_spot", ["brown:1", "brown:2", "brown:3"], bands=[0.0, 0.6])
material("puffer_eye", ["outline", "slate:1", "white"], bands=[0.3, 0.85], prio=3.0)
material("puffer_iris", ["teal:3", "cyan:5", "cyan:6"], style="emit", bands=[0.4, 0.8], prio=3.2)

CY = 9.0


def puffer(size, fin_a, tail_a):
    r = 6.2 * size
    body = Sphere(r).m("puffer_skin")
    body = Paint(body, Ellipsoid(r * 0.8, r * 0.55, r * 0.9).at(0.6, -r * 0.55, 0), "puffer_belly")
    spots = Union(*[Sphere(0.85 * size).at(r * math.cos(a) * math.cos(b), r * math.sin(b), r * math.sin(a) *
                                           math.cos(b))
                    for a, b in ((0.3, 0.5), (0.9, 0.3), (1.4, 0.7), (-0.2, 0.9), (0.6, 0.95), (2.0, 0.4),
                                 (1.1, 1.1))])
    body = Paint(body, spots, "puffer_spot")
    sp = Union(*[Capsule((r * 0.9 * math.cos(a) * math.cos(b), r * 0.9 * math.sin(b), r * 0.9 * math.sin(a) *
                          math.cos(b)),
                         ((r + 1.6) * math.cos(a) * math.cos(b), (r + 1.6) * math.sin(b),
                          (r + 1.6) * math.sin(a) * math.cos(b)), 0.3)
                 for a in (0.0, 0.8, 1.6, 2.4, -0.8, 3.1) for b in (-0.9, -0.3, 0.3, 0.9)]).m("puffer_spot")
    eyes = Union(Sphere(1.7 * size ** 0.5).m("puffer_eye").at(r * 0.62, r * 0.38, r * 0.58),
                 Sphere(0.8).m("puffer_iris").at(r * 0.7 + 0.9, r * 0.4, r * 0.62 + 0.6),
                 Sphere(1.6 * size ** 0.5).m("puffer_eye").at(r * 0.62, r * 0.38, -r * 0.58))
    mouth = Union(Sphere(1.1).m("k2_coral").at(r + 0.2, -0.6, 0), Sphere(0.6).m("puffer_spot").at(r + 0.9, -0.6, 0))
    pect = fin([(0, 0), (-2.6, 2.4), (-3.4, -0.6), (-1.4, -2.0)], 0.3).m("k2_coral").rot(fin_a, 0, 0)
    pect = pect.at(0.6, -0.4, r * 0.85)
    tail = fin([(0, 0), (-3.6, 2.6), (-3.0, 0.0), (-3.6, -2.6)], 0.35).m("k2_coral").rot(0, tail_a, 0)
    tail = tail.at(-r + 0.4, 0.2, 0)
    dorsal = fin([(0, 0), (-1.0, 2.2), (-2.6, 1.6), (-1.6, 0)], 0.3).m("k2_coral").at(-r * 0.4, r * 0.85, 0)
    return Union(body, sp, eyes, mouth, pect, tail, dorsal)


def parts(size=1.0, fin_a=0.0, tail_a=0.0, tilt=0.0, bob=0.0):
    s = puffer(size, fin_a, tail_a).xform(rot(10, -22, tilt)).at(0, CY + bob, 0)
    return [Part(s, name="puffer")]


def fly(i):
    b = math.sin(TAU * i / 8)
    return E.draw(parts(size=1.0 + 0.08 * b, fin_a=40 * math.sin(TAU * i / 4), tail_a=25 * math.sin(TAU * i / 4),
                        bob=0.8 * b, tilt=4 * math.cos(TAU * i / 8)))


def hurt(i):
    spr = E.draw(parts(size=[1.14, 0.9, 1.0][i], tilt=[20, -14, 6][i], fin_a=60))
    if i == 0:
        flash(spr)
    if i < 2:
        x, y = E.px(2, CY + 3)
        spark(spr, x + 3 - 3 * i, y - i, 2 - i)
    return spr


E.anim("fly", 14, "loop", 8, fly, "drifting: swells and shrinks, the fins flutter")
E.anim("hurt", 14, "loop", 3, hurt, "jolted, puffs up")
E.note("anchor = bottom centre of the box; the body's centre sits 9 px above it")
E.note("glow: the cyan eye")

jobs, frame, sheets = E.jobs, E.frame, E.sheets
