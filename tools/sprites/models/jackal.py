"""jackal -- episode 3 charger (box 36 x 26): a jackal automaton of the founders, black lacquer and gold.

A lean black body with gold trim and a lapis-banded collar, a long narrow snout, tall pointed ears edged in gold,
turquoise eyes, slender legs on gold paws and a long tail with a gold tip. It trots on patrol, crouches snarling,
then bounds at the hero.

64 x 64 frames, anchor (32, 60). move = trot (diagonal pairs), attack = wind-up snarl (0-5, 0.5 s) then the bounding
gallop (6-11 repeated), hurt = dazed after hitting a wall, idle = sniffing, tail sway.
Model space: x forward, y up, z towards the viewer; legs IK'd to planted paws.
"""
import math

from bake import Box, Capsule, Cone, Ellipsoid, Paint, Part, Sphere, Torus, Union, ik2, material, rot
from models._k2 import K2, TAU, chain, flash, spark

E = K2("jackal", (64, 64), (32, 60), "founders' jackal automaton (episode 3 charger, faces right)", 3)

material("jackal_tooth", ["slate:4", "grey:6", "white"], bands=[0.0, 0.5], prio=2.4)

YAW = -24.0
SHO, HIP = (6.4, 12.6), (-7.6, 12.6)
L1, L2 = 6.2, 6.6


def leg(top, foot, z, bend, shade_mat="k2_chitin"):
    a1, a2 = ik2(top, foot, L1, L2, bend)
    r = math.radians(a1)
    m = (top[0] + L1 * math.sin(r), top[1] - L1 * math.cos(r))
    return Union(Capsule((top[0], top[1], z), (m[0], m[1], z), 1.3).m(shade_mat),
                 Capsule((m[0], m[1], z), (foot[0], foot[1] + 0.8, z), 0.85).m(shade_mat),
                 Sphere(0.9).m("k2_gold").at(m[0], m[1], z),
                 Ellipsoid(1.4, 0.8, 1.0).m("k2_gold").at(foot[0] + 0.6, foot[1] + 0.6, z))


def body(pitch=0.0, head=(0.0, 0.0), jaw=0.0, ears=0.0, tail=0.0, eye="k2_turq", crouch=0.0):
    torso = Union(Ellipsoid(5.6, 3.4, 3.4).m("k2_chitin").at(3.2, 13.6 - crouch * 0.3, 0),
                  Ellipsoid(5.2, 2.8, 3.0).m("k2_chitin").at(-4.4, 13.2, 0))
    torso = Paint(torso, Box(9, 0.5, 4).rot(0, 0, 4).at(-1.0, 15.8, 0), "k2_gold")
    collar = Union(Torus(2.6, 0.8).rot(0, 0, -60).at(8.4, 15.6, 0).m("k2_gold"),
                   Torus(2.7, 0.4).rot(0, 0, -60).at(8.8, 15.2, 0).m("k2_lapis"))
    hx, hy = 11.0 + head[0], 18.6 + head[1]
    H = rot(0, 0, head[1] * -2.0)
    skull = Union(Ellipsoid(2.6, 2.2, 2.2).m("k2_chitin"),
                  Cone(1.6, 0.6, 2.6).rot(0, 0, -96).at(3.6, -0.8, 0).m("k2_chitin"),
                  Ellipsoid(2.6, 0.6, 1.0).m("k2_chitin").rot(0, 0, -6 - 24 * jaw).at(3.0, -2.0 - 0.8 * jaw, 0),
                  Union(*[Box(0.25, 0.5, 0.25).at(2.2 + 0.9 * k, -1.8, 0.9) for k in range(3)]).m("jackal_tooth"),
                  Sphere(0.6).m(eye).at(1.6, 0.6, 1.6), Sphere(0.55).m(eye).at(1.6, 0.6, -1.6),
                  Sphere(0.5).m("k2_chitin").at(5.8, -0.9, 0))
    ear_a = 8 - 34 * ears          # ears < 0: laid back
    earss = Union(*[Union(Cone(1.3, 0.2, 3.2).m("k2_chitin"), Cone(0.8, 0.1, 2.6).m("k2_gold").at(0.3, 0, 0))
                    .rot(0, 0, ear_a).at(-0.6, 4.4, z) for z in (1.2, -1.2)])
    neck = Capsule((7.6, 15.0, 0), (hx - 1.0, hy - 1.0, 0), 1.7).m("k2_chitin")
    head_s = Union(skull, earss).xform(H).at(hx, hy, 0)
    pts = [(-9.4, 13.8, 0.0, 1.2)]
    for k in range(1, 6):
        pts.append((-9.4 - 2.2 * k, 13.8 + 1.2 * k * math.sin(math.radians(tail)) - 0.3 * k * k * 0.2,
                    0.0, 1.2 - 0.12 * k))
    tail_s = Union(chain(pts, "k2_chitin"), Sphere(0.9).m("k2_gold").at(*pts[-1][:3]))
    return Union(torso, collar, neck, head_s, tail_s).at(-3.0, 0, 0).rot(0, 0, pitch).at(3.0, 0, 0)


def parts(feet, pitch=0.0, dy=0.0, push=0.0, **kw):
    R = rot(0, YAW, 0)
    b = body(pitch, **kw).at(push, dy, 0)
    sh = (SHO[0] + push, SHO[1] + dy + 0.4 * pitch * 0.1)
    hp = (HIP[0] + push, HIP[1] + dy - 0.4 * pitch * 0.1)
    fn = leg(sh, feet[0], 2.6, -1.0)
    ff = leg(sh, feet[1], -2.6, -1.0)
    hn = leg(hp, feet[2], 2.6, 1.0)
    hf = leg(hp, feet[3], -2.6, 1.0)
    return [Part(b.xform(R), name="body"), Part(fn.xform(R), name="front_n"), Part(hn.xform(R), name="hind_n"),
            Part(ff.xform(R), name="front_f", shade=-1), Part(hf.xform(R), name="hind_f", shade=-1)]


def cycle(t, x0, stride, lift, duty=0.55):
    t %= 1.0
    if t < duty:
        return (x0 + stride / 2 - stride * t / duty, 0.0)
    u = (t - duty) / (1 - duty)
    return (x0 - stride / 2 + stride * u, lift * math.sin(math.pi * u))


def trot(i, n=8, stride=6.0, lift=2.2):
    t = i / n
    return [cycle(t, 8.0, stride, lift), cycle(t + 0.5, 8.0, stride, lift),
            cycle(t + 0.5, -6.0, stride, lift), cycle(t, -6.0, stride, lift)]


def move(i):
    ph = TAU * i / 8
    return E.draw(parts(trot(i), dy=0.4 * math.cos(2 * ph), head=(0.0, 0.3 * math.cos(2 * ph)),
                        tail=20 + 8 * math.sin(ph)))


def idle(i):
    b = math.sin(TAU * i / 8)
    sniff = [0, -1.0, -2.0, -2.4, -2.0, -1.0, 0, 0][i]
    return E.draw(parts(trot(0, stride=0.0), head=(0.6, sniff), tail=15 + 14 * b,
                        eye="k2_turq" if i % 4 < 3 else "k2_turq_dim"))


def windup(i):
    c = min(1.0, i / 3)
    feet = [(9.0 + c, 0.0), (7.6 + c, 0.0), (-6.0 - c, 0.0), (-7.4 - c, 0.0)]
    return E.draw(parts(feet, pitch=-6 * c, dy=-2.2 * c, head=(1.0 * c, -2.2 * c), jaw=0.3 + 0.5 * c, ears=-0.6 * c,
                        tail=-10 * c, crouch=c))


def gallop(i):
    t = i / 6
    f = [cycle(t, 9.0, 10.0, 3.6, 0.45), cycle(t + 0.1, 9.0, 10.0, 3.6, 0.45),
         cycle(t + 0.5, -6.0, 10.0, 3.6, 0.45), cycle(t + 0.6, -6.0, 10.0, 3.6, 0.45)]
    pitch = 6 * math.sin(TAU * t)
    return E.draw(parts(f, pitch=pitch, dy=1.0 + 0.8 * math.sin(TAU * t), head=(1.4, -1.6), jaw=0.7, ears=-1.0,
                        tail=-6))


def attack(i):
    return windup(i) if i < 6 else gallop(i - 6)


def hurt(i):
    spr = E.draw(parts(trot(0, stride=0.0), pitch=[8, 4, 2, 0, -1, 0][i], push=[-1.4, -0.8, -0.3, 0, 0, 0][i],
                       head=(0.0, -1.0 + 0.5 * math.sin(i)), jaw=0.4, eye="k2_turq_dim", tail=-20))
    if i == 0:
        flash(spr)
    x, y = E.px(10, 26)
    for k in range(2):
        a = TAU * (i / 6 + k / 2)
        spr.put(x + round(3.5 * math.cos(a)), y + round(1.4 * math.sin(a)), "yellow:7", glow=True)
    if i < 2:
        spark(spr, x + 6, y + 6, 2 - i)
    return spr


E.anim("move", 12, "loop", 8, move, "trot (diagonal pairs)")
E.anim("attack", 12, "loop", 12, attack, "wind-up snarl (0-5, 0.5 s) then the bounding gallop (6-11 repeated)",
       order=list(range(12)) + list(range(6, 12)) * 3)
E.anim("hurt", 10, "loop", 6, hurt, "dazed after hitting a wall")
E.anim("idle", 8, "loop", 8, idle, "sniffing, tail sway")
E.note("anchor = bottom centre of the box (paws on the ground line)")
E.note("glow: the turquoise eyes")

jobs, frame, sheets = E.jobs, E.frame, E.sheets
