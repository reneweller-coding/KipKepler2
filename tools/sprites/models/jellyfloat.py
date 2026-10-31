"""jellyfloat -- episode 2 flier (box 26 x 18): a reef jellyfish that pulses through the drowned halls.

A violet bell with a glowing rose rim and a cyan heart inside, frilly oral arms under it and four long trailing
tentacles with glowing tips. It swims by pulsing: the bell squeezes and the tentacles stream back. Released by the
clamhatch.

64 x 64 frames, anchor (32, 50) = bottom centre of the box; the bell fills the box's upper part, the tentacles
trail about 12 px below and behind it. Model space: x forward (faces right), y up, z towards the viewer.
"""
import math

from bake import Ellipsoid, Lathe, Part, Sphere, Union, material, rot
from models._k2 import K2, TAU, chain, flash, spark

E = K2("jellyfloat", (64, 64), (32, 50), "reef jellyfish (episode 2 flier, faces right)", 2, ground=False)

material("jellyfloat_bell", ["purple:2", "violet:3", "violet:4", "magenta:5", "rose:6"], bands=[-0.4, 0.0, 0.4, 0.75],
         line="purple:1", line_lit="purple:2")
material("jellyfloat_arm", ["violet:3", "magenta:4", "rose:5", "rose:6"], bands=[-0.3, 0.2, 0.65], inner=False,
         line="purple:1")

CY = 11.0


def bell(squeeze, heart="k2_biolum"):
    w, h = 1.0 - 0.18 * squeeze, 1.0 + 0.16 * squeeze
    prof = [(0.0, 7.2), (4.6, 6.6), (8.0, 4.4), (9.6, 1.2), (10.0, -0.6), (8.6, -0.8), (7.0, 0.6), (0.0, 1.4)]
    b = Lathe([(r * w, y * h) for r, y in prof]).m("jellyfloat_bell")
    rim = Union(*[Sphere(0.85).at(9.4 * w * math.cos(a), -0.4, 9.4 * w * math.sin(a))
                  for a in (TAU * k / 10 for k in range(10))]).m("k2_rosy")
    core = Ellipsoid(3.0 * w, 2.6 * h, 3.0 * w).m(heart).at(0, 3.2 * h, 0)
    return Union(b, rim, core)


def tentacles(phase, stream):
    out = []
    for k, (z, x0) in enumerate(((3.4, 3.0), (-3.4, 1.0), (1.4, -2.0), (-1.4, -4.4))):
        pts = [(x0 * 0.9, -0.6, z, 0.55)]
        for j in range(1, 7):
            pts.append((x0 - stream * j * 1.4 + 0.6 * math.sin(phase + j * 0.9 + k),
                        -0.6 - j * (2.0 - stream * 0.6) + 0.4 * math.cos(phase + j), z, 0.5 - 0.04 * j))
        out.append(chain(pts, "jellyfloat_arm"))
        out.append(Sphere(0.55).m("k2_biolum").at(*pts[-1][:3]))
    arms = []
    for z in (1.6, -1.6, 0.0):
        pts = [(0.0, 0.4, z, 1.2)]
        for j in range(1, 4):
            pts.append((-stream * j * 0.8 + 0.8 * math.sin(phase + j + z), 0.4 - 1.8 * j, z * 1.2, 1.1 - 0.15 * j))
        arms.append(chain(pts, "jellyfloat_arm"))
    return Union(*out), Union(*arms)


def parts(squeeze=0.0, phase=0.0, stream=0.5, pitch=-14.0, bob=0.0, heart="k2_biolum"):
    R = rot(16, 0, 0) @ rot(0, 0, pitch)
    t, a = tentacles(phase, stream)
    return [Part(bell(squeeze, heart).xform(R).at(0, CY + bob, 0), name="bell"),
            Part(a.xform(R).at(0, CY + bob, 0), name="arms"),
            Part(t.xform(R).at(0, CY + bob, 0), name="tentacles", shade=-1)]


def fly(i):
    u = 0.5 - 0.5 * math.cos(TAU * i / 8)        # 0 relaxed .. 1 squeezed
    return E.draw(parts(squeeze=u, phase=TAU * i / 8, stream=0.35 + 0.5 * u, bob=1.4 * u - 0.7,
                        heart="k2_biolum" if i in (3, 4, 5) else "k2_biolum_dim"))


def hurt(i):
    spr = E.draw(parts(squeeze=[1.0, 0.2, 0.7, 0.4][i], phase=i, stream=0.2, pitch=[20, -30, 10, -20][i],
                       heart="k2_biolum_dim"))
    if i == 0:
        flash(spr)
    if i < 2:
        x, y = E.px(3, CY + 5)
        spark(spr, x + 2 - 3 * i, y - i, 2 - i, hot="rose:6", cold="magenta:4")
    return spr


E.anim("fly", 16, "loop", 8, fly, "pulsing: relaxed at 0, squeezed at 4, the tentacles stream back")
E.anim("hurt", 14, "loop", 4, hurt, "jolted, tumbling")
E.note("anchor = bottom centre of the box; the tentacles trail below and behind it")
E.note("glow: the rose rim, the cyan heart, the tentacle tips")

jobs, frame, sheets = E.jobs, E.frame, E.sheets
