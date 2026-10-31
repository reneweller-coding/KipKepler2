"""obelisk -- episode 3 spawner (box 48 x 64): a founders' obelisk that breeds sun scarabs in its foot.

A tall tapering sandstone shaft on a stepped plinth, a gold pyramidion that catches the light, bands of lapis glyphs
(abstract founders' marks), a great eye glyph halfway up and a low doorway at its foot where the scarabs crawl out.

96 x 96 frames, anchor (48, 92) = bottom centre of the box. idle = the pyramidion glints, the glyph bands glow in
turn; attack = the eye opens and blazes, the doorway flares (a scarab is beamed out beside it); hurt = flicker,
dust. Model space: x right, y up, z towards the viewer; turned a little so its right face shows.
"""
import math

from bake import Box, Chamfer, Ellipsoid, Paint, Part, Poly, Sphere, Union, material, rot
from models._k2 import K2, TAU, flash, spark

E = K2("obelisk", (96, 96), (48, 92), "founders' obelisk (episode 3 spawner)", 3)

material("obelisk_door", ["outline", "brown:0", "brown:1"], bands=[0.0, 0.6])
material("obelisk_door_hot", ["orange:4", "yellow:6", "yellow:7", "white"], style="emit", bands=[0.3, 0.6, 0.85],
         prio=2.6)

Y0, Y1, Y2 = 8.6, 53.0, 62.0
B0, B1 = 7.6, 5.0


def frustum(b0, b1, h):
    """A square frustum from half size b0 at y=0 to b1 at y=h (b1 = 0: a pyramid)."""
    planes = [(0, 1, 0, h), (0, -1, 0, 0)]
    for nx, nz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        n = (h * nx, b0 - b1, h * nz)
        planes.append((*n, h * b0))
    return Poly(planes, max(b0, h) + 1)


def obelisk(glyph=0, eye=0.0, door="obelisk_door", glint=False):
    plinth = Union(Chamfer(18.0, 2.4, 12.0, 0.8).m("k2_stone").at(0, 2.4, 0),
                   Box(18.1, 0.6, 12.1).m("k2_lapis").at(0, 3.0, 0),
                   Chamfer(13.0, 1.9, 9.6, 0.6).m("k2_stone").at(0, 6.7, 0))
    shaft = frustum(B0, B1, Y1 - Y0).m("k2_stone").at(0, Y0, 0)
    bands = []
    for k, y in enumerate((15.0, 22.0, 44.0, 49.0)):
        w = B0 + (B1 - B0) * (y - Y0) / (Y1 - Y0)
        mat = "k2_turq" if k == glyph % 4 and glyph >= 0 else "k2_lapis"
        marks = Union(*[Box(0.5, 1.6 if j % 2 else 0.9, 0.6).at(-w + 1.4 + j * (2 * w - 2.8) / 5, y, w)
                        for j in range(6)])
        bands.append(marks.m(mat))
    wc = B0 + (B1 - B0) * (34.0 - Y0) / (Y1 - Y0)
    lid = 1.0 - eye
    eye_s = Union(Ellipsoid(4.2, 2.2, 0.7).m("k2_lapis").at(0, 34.0, wc + 0.1),
                  Ellipsoid(3.2, 1.6 * (0.25 + 0.75 * eye), 0.8).m("k2_turq" if eye > 0.2 else "k2_turq_dim")
                  .at(0, 34.0, wc + 0.2),
                  Box(4.6, 0.4, 0.8).m("k2_lapis").at(0, 34.0 + 1.6 * (0.3 + 0.7 * lid) + 0.6, wc + 0.3),
                  Box(0.4, 2.2, 0.8).m("k2_lapis").rot(0, 0, 20).at(-1.4, 31.0, wc + 0.3))
    cap = frustum(B1 + 0.2, 0.0, Y2 - Y1).m("k2_gold").at(0, Y1, 0)
    door_s = Union(Box(3.4, 5.0, 0.8).m("k2_gold").at(0, Y0 + 5.0, B0 + 0.1),
                   Box(2.4, 4.4, 0.9).m(door).at(0, Y0 + 4.4, B0 + 0.2),
                   Ellipsoid(3.4, 1.6, 0.9).m("k2_gold").at(0, Y0 + 10.0, B0 + 0.1))
    out = Union(plinth, shaft, *bands, eye_s, cap, door_s)
    if glint:
        out = Union(out, Sphere(1.0).m("k2_sun").at(-1.4, Y2 - 3.0, 1.6))
    return out


def parts(**kw):
    return [Part(obelisk(**kw).xform(rot(8, -22, 0)), name="obelisk")]


def idle(i):
    return E.draw(parts(glyph=i // 2, eye=0.15, glint=i in (2, 3)))


EYE = [0.2, 0.5, 0.9, 1.0, 1.0, 1.0, 0.7, 0.3]


def attack(i):
    hot = 2 <= i <= 5
    spr = E.draw(parts(glyph=i, eye=EYE[i], door="obelisk_door_hot" if hot else "obelisk_door", glint=True))
    if i == 3:
        x, y = E.px(1.0, 34.0)
        spark(spr, x + 3, y - 2, 2, hot="cyan:6", cold="teal:4")
    return spr


def hurt(i):
    spr = E.draw(parts(glyph=-1, eye=0.0))
    if i == 0:
        flash(spr)
    for k in range(3):
        x, y = E.px(-10 + 10 * k + 2 * i, 4 + i * 2)
        spr.put(x, y, "tan:6")
        spr.put(x + 1, y - 1, "tan:5")
    x, y = E.px(4, 40)
    spark(spr, x + 2 * i, y + 3 * i, 2 - (i > 0))
    return spr


E.anim("idle", 8, "loop", 8, idle, "the pyramidion glints, the glyph bands glow in turn")
E.anim("attack", 12, "loop", 8, attack, "the eye opens and blazes, the doorway flares")
E.anim("hurt", 12, "once", 3, hurt, "flicker, dust")
E.note("anchor = bottom centre of the box (the plinth on the ground line)")
E.note("glow: the glyph bands, the eye, the doorway, the pyramidion's glint")

jobs, frame, sheets = E.jobs, E.frame, E.sheets
_ = (math, TAU)
