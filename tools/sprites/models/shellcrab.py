"""shellcrab -- episode 2 walker (box 30 x 22): a hermit crab of the Pelagian reef in a great spiral shell.

A cream-and-coral spiral shell on its back, a coral-red crab body with stalked eyes, three walking legs a side and
one huge claw held up before it like a shield (its front blocks shots, engine side), a small claw beside it.

64 x 64 frames, anchor (32, 60). move = scuttling forward behind the claw (tripod gait), idle = the eye stalks look
about, the small claw picks, hurt = jolted back into the shell. Model space: x forward (faces right), y up, z towards
the viewer; yawed towards the viewer.
"""
import math

from bake import Box, Capsule, Cone, Ellipsoid, Paint, Part, Sphere, Torus, Union, material, rot
from models._k2 import K2, TAU, flash, spark

E = K2("shellcrab", (64, 64), (32, 60), "hermit crab in a spiral shell (episode 2 walker, faces right)", 2)

material("shellcrab_eye", ["outline", "slate:1", "white"], bands=[0.2, 0.8], prio=3.0)
material("shellcrab_tip", ["brown:1", "brown:2", "tan:4", "tan:5"], bands=[-0.3, 0.2, 0.7])

YAW = -28.0


def shell(roll=0.0):
    whorl = Ellipsoid(8.4, 7.6, 6.4).m("k2_shell").at(-3.6, 11.0, 0)
    whorl = Paint(whorl, Union(*[Torus(4.0 + 2.4 * k, 0.55).rot(90, 0, 0).at(-3.0 - 0.6 * k, 11.4 - 0.4 * k, 0)
                                 for k in range(3)]), "k2_coral")
    spire = Union(Cone(4.2, 0.6, 3.6).rot(0, 0, 38).at(-9.6, 16.4, 0).m("k2_shell"),
                  Torus(3.2, 0.5).rot(0, 0, 38).at(-9.0, 15.6, 0).m("k2_coral"))
    lip = Torus(4.6, 1.1).rot(0, 0, 80).at(3.6, 8.4, 0).m("k2_coral")
    return Union(whorl, spire, lip).rot(0, 0, roll)


def crab(look=0.0, pick=0.0, claw_up=0.0):
    body = Ellipsoid(3.6, 2.8, 4.0).m("k2_coral").at(5.6, 6.0, 0)
    stalks = []
    for z in (1.4, -1.4):
        tip = (8.0 + 0.8 * math.cos(math.radians(look)), 11.4, z + 0.8 * math.sin(math.radians(look)))
        stalks += [Capsule((6.6, 7.6, z), tip, 0.45).m("k2_coral"), Sphere(1.0).m("shellcrab_eye").at(*tip)]
    big = Union(Ellipsoid(3.4, 4.2, 1.9).m("k2_coral").rot(0, 0, -8 + claw_up).at(11.2, 7.8 + 0.4 * claw_up, 3.4),
                Ellipsoid(1.4, 2.8, 1.6).m("shellcrab_tip").rot(0, 0, 18).at(12.6, 12.4 + 0.4 * claw_up, 3.4),
                Capsule((7.0, 5.4, 3.0), (10.0, 5.8, 3.4), 1.2).m("k2_coral"))
    small = Union(Capsule((7.0, 5.0, -3.0), (9.6, 4.0 + pick, -3.6), 0.8),
                  Ellipsoid(1.4, 0.9, 0.8).at(10.6, 4.2 + pick, -3.6)).m("k2_coral")
    return Union(body, *stalks), big, small


def legs(i, moving, n=8, stride=4.0):
    near, far = [], []
    for si, z in enumerate((4.2, -4.2)):
        for k, xh in enumerate((4.6, 2.2, -0.2)):
            ph = 0.5 * ((k + si) % 2)
            p = (i / n + ph) % 1.0 if moving else 0.25
            if p < 0.5:
                fx, fy = xh + 2.6 + stride / 2 - stride * (p / 0.5), 0.0
            else:
                u = (p - 0.5) / 0.5
                fx, fy = xh + 2.6 - stride / 2 + stride * u, 1.8 * math.sin(math.pi * u)
            hip = (xh + 1.0, 5.0, z * 0.6)
            knee = ((hip[0] + fx) / 2 + 0.6, 7.6, z * 1.5)
            foot = (fx, fy + 0.4, z * 1.7)
            s = Union(Capsule(hip, knee, 0.8), Capsule(knee, foot, 0.6)).m("k2_coral")
            (near if z > 0 else far).append(Union(s, Sphere(0.6).m("shellcrab_tip").at(*foot)))
    return Union(*near), Union(*far)


def parts(i=0, moving=False, bob=0.0, push=0.0, tilt=0.0, roll=0.0, look=0.0, pick=0.0, claw_up=0.0):
    def place(s, dy=bob):
        s = s.at(push, dy, 0)
        if tilt:
            s = s.at(6, 0, 0).rot(0, 0, tilt).at(-6, 0, 0)
        return s.rot(0, YAW, 0)
    c, big, small = crab(look, pick, claw_up)
    ln, lf = legs(i, moving)
    return [Part(place(shell(roll)), name="shell"), Part(place(c), name="crab"),
            Part(place(big), name="claw", zbias=1.0), Part(place(small), name="small", shade=-1),
            Part(place(ln, 0.0), name="legs_n"), Part(place(lf, 0.0), name="legs_f", shade=-1)]


def move(i):
    b = 0.4 * math.cos(4 * math.pi * i / 8)
    return E.draw(parts(i, True, bob=b, roll=2 * math.sin(TAU * i / 8), claw_up=1.5 * math.sin(TAU * i / 8)))


def idle(i):
    look = [0, 30, 50, 30, 0, -30][i]
    pick = [0, -1.0, 0.4, -0.8, 0.2, 0][i]
    return E.draw(parts(0, False, bob=0.2 * math.sin(TAU * i / 6), look=look, pick=pick))


def hurt(i):
    spr = E.draw(parts(2, True, push=[-1.6, -1.0, -0.4][i], tilt=[10, 6, 2][i], claw_up=[8, 5, 2][i]))
    if i == 0:
        flash(spr)
    if i < 2:
        x, y = E.px(8, 16)
        spark(spr, x + 2 - 3 * i, y - i, 2 - i)
    return spr


E.anim("move", 14, "loop", 8, move, "scuttles forward behind its big claw (tripod gait), the shell rocks")
E.anim("idle", 8, "loop", 6, idle, "the eye stalks look about, the small claw picks")
E.anim("hurt", 14, "loop", 3, hurt, "jolted back, the claw raised")
E.note("anchor = bottom centre of the box (feet on the ground line); the big claw is its front armour")
E.note("glow: none (a reef creature)")

jobs, frame, sheets = E.jobs, E.frame, E.sheets
_ = (Box, rot)
