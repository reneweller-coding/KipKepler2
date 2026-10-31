"""sandshark -- episode 3 burrower (box 30 x 24): a sand-swimming predator of the Kharra dunes, half shark, half
skink, that waits under the sand and bursts out at the hero.

A sleek sand-coloured body of fine scales with dark saddle bands, a tall dorsal fin, a shovel snout with a wide jaw
of teeth, small glinting gold eyes, four short paddle legs and a long tapering tail.

64 x 64 frames, anchor (32, 60). It is invisible underground; the engine plays move on the ground (a belly crawl,
paddles rowing, sand kicked up) and attack while it is in the air (the leap out of the ground, jaws wide);
idle tastes the air; hurt = jolted. Model space: x forward (faces right), y up, z towards the viewer.
"""
import math

from bake import Box, Capsule, Ellipsoid, Paint, Part, Sphere, Union, material, rot
from models._k2 import K2, TAU, chain, fin, flash, spark

E = K2("sandshark", (64, 64), (32, 60), "sand shark (episode 3 burrower, faces right)", 3)

material("sandshark_band", ["brown:1", "brown:2", "brown:3", "orange:3"], bands=[-0.3, 0.15, 0.6])
material("sandshark_tooth", ["slate:4", "grey:6", "white"], bands=[0.0, 0.5], prio=2.4)
material("sandshark_maw", ["outline", "crimson:1", "crimson:2"], bands=[0.0, 0.6])

CY = 4.4


def shark(jaw=0.1, wave=0.0, phase=0.0, paddle=0.0, eye="k2_sun"):
    body = Ellipsoid(8.4, 4.0, 4.4).m("k2_sand")
    body = Paint(body, Union(*[Box(0.9, 5, 5).rot(0, 0, 12).at(x, 2.0, 0) for x in (-5.0, -1.6, 1.8)]),
                 "sandshark_band")
    head = Ellipsoid(4.6, 2.8, 3.6).m("k2_sand").at(8.8, -0.2, 0)
    snout = Ellipsoid(2.4, 1.2, 2.8).m("sandshark_band").rot(0, 0, -10).at(12.4, -0.2, 0)
    lower = Ellipsoid(4.4, 1.2, 3.0).m("k2_sand").rot(0, 0, -6 - 28 * jaw).at(9.6, -2.4 - 1.6 * jaw, 0)
    maw = Ellipsoid(4.0, 0.4 + 1.8 * jaw, 2.6).m("sandshark_maw").at(9.8, -1.6 - 0.9 * jaw, 0.6)
    teeth = Union(*[Box(0.3, 0.6, 0.3).at(7.8 + 1.1 * k, -1.2, 2.5 - 0.2 * k) for k in range(5)],
                  *[Box(0.3, 0.6, 0.3).at(7.8 + 1.1 * k, -2.0 - 2.4 * jaw, 2.4 - 0.2 * k) for k in range(4)]
                  ).m("sandshark_tooth")
    eyes = Union(Sphere(0.75).m(eye).at(10.4, 1.2, 2.6), Sphere(0.7).m(eye).at(10.4, 1.2, -2.6))
    dorsal = fin([(-3.0, 3.4), (-0.6, 10.2), (2.6, 3.6)], 0.5).m("sandshark_band")
    pts = [(-7.0, 0.0, 0.0, 3.0)]
    for k in range(1, 6):
        pts.append((-7.0 - 2.8 * k, 0.4 * k + wave * math.sin(phase + k * 0.9) * k * 0.35, 0.0, 3.0 - 0.5 * k))
    tail = chain(pts, "k2_sand")
    paddles = []
    for k, (x, z) in enumerate(((4.6, 3.6), (-4.0, 3.6), (4.6, -3.6), (-4.0, -3.6))):
        a = math.radians(paddle * (1 if k % 2 == 0 else -1) * (1 if z > 0 else -1))
        tip = (x - 2.4 * math.cos(a) + 1.0, -3.6, z * 1.4 + 1.2 * math.sin(a))
        paddles.append(Union(Capsule((x, -2.0, z), tip, 0.8), Ellipsoid(1.4, 0.4, 1.0).at(*tip)).m("sandshark_band"))
    return Union(body, head, snout, lower, maw, teeth, eyes, dorsal, tail), Union(*paddles[:2]), Union(*paddles[2:])


def parts(pitch=0.0, dy=0.0, dx=0.0, **kw):
    b, pn, pf = shark(**kw)
    R = rot(10, -22, 0)

    def put(s):
        return s.rot(0, 0, pitch).xform(R).at(dx, CY + dy, 0)
    return [Part(put(b), name="body"), Part(put(pn), name="paddles_n"), Part(put(pf), name="paddles_f", shade=-1)]


def sand(spr, i, x0, n=3, up=4):
    for k in range(n):
        t = ((i + k * 2) % 6) / 6
        x, y = E.px(x0 - 3 * k - 6 * t, 1 + up * math.sin(math.pi * t))
        for dx, dy, c in ((0, 0, "tan:6"), (1, 0, "tan:5"), (0, 1, "orange:4")):
            if spr.get(x + dx, y + dy) < 0:
                spr.put(x + dx, y + dy, c)


def move(i):
    ph = TAU * i / 8
    spr = E.draw(parts(pitch=2 * math.sin(ph), dy=0.3 * math.cos(2 * ph), wave=1.0, phase=ph, paddle=40 * math.sin(ph)))
    sand(spr, i, -6.0)
    return spr


LEAP = [(30.0, -1.0, 0.8), (22.0, 1.0, 1.0), (10.0, 2.4, 1.0), (-4.0, 2.6, 0.8), (-18.0, 1.8, 0.6), (-30.0, 0.4, 0.4)]


def attack(i):
    pitch, dy, jaw = LEAP[i]
    spr = E.draw(parts(pitch=pitch, dy=dy, jaw=jaw, wave=1.6, phase=TAU * i / 6, paddle=-50))
    if i < 2:
        for k in range(5):
            x, y = E.px(-4 + 4 * k, 1 + (k % 2))
            spr.put(x, y - 2 * i, "tan:6")
            spr.put(x + 1, y - 2 * i - 1, "orange:4")
    return spr


def idle(i):
    b = math.sin(TAU * i / 8)
    return E.draw(parts(pitch=3 * b, jaw=0.15 + 0.15 * max(0.0, b), wave=0.5, phase=TAU * i / 8,
                        eye="k2_sun" if i % 4 < 3 else "k2_amber_dim"))


def hurt(i):
    spr = E.draw(parts(pitch=[16, 8, 3][i], dx=[-1.6, -1.0, -0.4][i], jaw=0.7, wave=2.0, phase=i, eye="k2_amber_dim"))
    if i == 0:
        flash(spr)
    if i < 2:
        x, y = E.px(5, 14)
        spark(spr, x + 2 - 3 * i, y - i, 2 - i)
    return spr


E.anim("move", 12, "loop", 8, move, "belly crawl, the paddles row, sand kicked up behind")
E.anim("attack", 12, "loop", 6, attack, "the leap out of the ground: nose up, jaws wide, diving back")
E.anim("idle", 8, "loop", 8, idle, "tastes the air, the jaw works")
E.anim("hurt", 12, "once", 3, hurt, "jolted")
E.note("anchor = bottom centre of the box (the belly on the ground line); invisible underground")
E.note("glow: the gold eyes")

jobs, frame, sheets = E.jobs, E.frame, E.sheets
