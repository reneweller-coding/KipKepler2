"""urchin -- episode 2 dropper (box 24 x 30): a sea urchin that clings to the ceiling by a kelp holdfast and drops
on whoever passes under it.

A dark violet ball bristling with long spines tipped in glowing rose, a pale mouth ring underneath, a kelp cord from
its crown to a root knot on the ceiling.

64 x 64 frames, anchor (32, 60) = bottom centre of the box; the box top (30 px up) touches the ceiling.
idle = hanging (the spines wave, the tips glow; also shown for 0.7 s on the ground after a drop);
attack = falling, every spine bristled out, the torn cord whipping above;
move = climbing back: a taut cord runs from the ball to the frame top;
hurt = recoil, the spines flatten.
"""
import math

from bake import Capsule, Part, Sphere, Torus, Union, material, rot
from models._k2 import K2, TAU, chain, flash, spark

E = K2("urchin", (64, 64), (32, 60), "ceiling sea urchin (episode 2 dropper, faces right)", 2)
E.context["idle"] = ("ceiling", 30)
E.context["move"] = ("ceiling", 30)

material("urchin_body", ["outline", "purple:1", "violet:2", "violet:3", "violet:4"], bands=[-0.4, 0.0, 0.4, 0.75])
material("urchin_spine", ["purple:1", "violet:2", "violet:3", "magenta:4"], bands=[-0.3, 0.2, 0.65], inner=False)

CY = 9.0
R = 6.0


def spines(length, wave, phase):
    out, tips = [], []
    golden = math.pi * (3 - math.sqrt(5))
    for k in range(26):
        y = 1 - 2 * (k + 0.5) / 26
        r = math.sqrt(1 - y * y)
        a = golden * k
        d = (r * math.cos(a), y, r * math.sin(a))
        ln = length * (1.0 + 0.25 * math.sin(phase + k * 1.7) * wave)
        p0 = (d[0] * R * 0.9, d[1] * R * 0.9, d[2] * R * 0.9)
        p1 = (d[0] * (R + ln), d[1] * (R + ln), d[2] * (R + ln))
        out.append(Capsule(p0, p1, 0.55))
        tips.append(Sphere(0.55).at(*p1))
    return Union(*out).m("urchin_spine"), Union(*tips).m("k2_rosy")


def urchin(length=4.0, wave=0.0, phase=0.0, squash=1.0):
    ball = Sphere(R).m("urchin_body")
    mouth = Torus(2.2, 0.7).at(0, -R + 0.6, 0).m("k2_shell")
    sp, tips = spines(length, wave, phase)
    return Union(ball, mouth, sp, tips)


def cord(kind, phase):
    if kind == "hang":
        pts = [(0.0, CY + R - 0.6, 0.0, 0.9)]
        for j in range(1, 5):
            pts.append((0.6 * math.sin(phase + j), CY + R - 0.6 + j * 4.0, 0.0, 0.9 - 0.05 * j))
        knot = Union(*[Sphere(1.4 - 0.2 * k).at(-1.5 + 1.5 * k, 29.6, 0) for k in range(3)]).m("k2_kelp")
        return Union(chain(pts, "k2_kelp"), knot)
    if kind == "taut":
        return Capsule((0.0, CY + R - 0.6, 0.0), (0.0, 48.0, 0.0), 0.8).m("k2_kelp")
    # torn: a short whipping end
    pts = [(0.0, CY + R - 0.6, 0.0, 0.9)]
    for j in range(1, 4):
        pts.append((1.6 * j * math.sin(phase) * 0.6, CY + R - 0.6 + 2.6 * j, 0.0, 0.85 - 0.1 * j))
    return chain(pts, "k2_kelp")


def parts(kind="hang", length=4.0, wave=0.0, phase=0.0, sway=0.0, spin=0.0, dy=0.0):
    u = urchin(length, wave, phase).xform(rot(14, spin, sway)).at(0, CY + dy, 0)
    return [Part(u, name="urchin"), Part(cord(kind, phase).at(0, dy, 0), name="cord", shade=-1)]


def idle(i):
    return E.draw(parts("hang", 4.0, 1.0, TAU * i / 8, sway=4 * math.sin(TAU * i / 8), spin=8 * i))


def attack(i):
    return E.draw(parts("torn", 5.4, 0.4, TAU * i / 6, spin=40 * i))


def move(i):
    return E.draw(parts("taut", 3.4, 0.6, TAU * i / 6, sway=2 * math.sin(TAU * i / 6), spin=-10 * i))


def hurt(i):
    spr = E.draw(parts("hang", [2.0, 2.6, 3.4][i], 0.0, i, sway=[14, -8, 4][i]))
    if i == 0:
        flash(spr)
    if i < 2:
        x, y = E.px(2, CY + 2)
        spark(spr, x + 3 - 3 * i, y - i, 2 - i, hot="rose:6", cold="magenta:4")
    return spr


E.anim("idle", 6, "loop", 8, idle, "hanging: the spines wave, the tips glow")
E.anim("attack", 12, "loop", 6, attack, "falling: every spine bristled out, the torn cord whipping")
E.anim("move", 10, "loop", 6, move, "climbing back up a taut cord (drawn to the frame top)")
E.anim("hurt", 14, "loop", 3, hurt, "recoils, the spines flatten")
E.note("anchor = bottom centre of the box; the box top (30 px up) touches the ceiling")
E.note("idle: the cord ends in a root knot just above the box top (on the ceiling)")
E.note("glow: the rose spine tips")

jobs, frame, sheets = E.jobs, E.frame, E.sheets
