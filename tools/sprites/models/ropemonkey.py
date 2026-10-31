"""ropemonkey -- episode 1 hopper (box 26 x 24): a long-armed sky monkey of the rigging, tamed (badly) by pirates.

Russet fur with a pale face and belly, long arms and short legs, a curling tail, brass aviator goggles pushed up on
its brow and a red scarf whose end streams behind it.

64 x 64 frames, anchor (32, 60). idle = crouched on its knuckles, bobbing, winding up for the next jump (the engine
plays it on the ground); attack = the leap (loops while airborne: launch stretch, arms swing over, reaching forward
to land); hurt = flinch. Model space: x forward (faces right), y up, z towards the viewer.
"""
import math

from bake import Capsule, Ellipsoid, Part, Sphere, Torus, Union, ik2, material, rot
from models._k2 import K2, TAU, chain, flash, spark

E = K2("ropemonkey", (64, 64), (32, 60), "long-armed sky monkey (episode 1 hopper, faces right)", 1)

material("ropemonkey_fur", ["brown:1", "brown:2", "orange:3", "orange:4", "tan:5"], bands=[-0.5, -0.1, 0.3, 0.7])
material("ropemonkey_pale", ["brown:3", "tan:4", "tan:5", "tan:6"], bands=[-0.3, 0.2, 0.65])
material("ropemonkey_hand", ["outline", "brown:1", "brown:2", "brown:3"], bands=[-0.3, 0.2, 0.7])
material("ropemonkey_eye", ["outline", "white"], bands=[0.6], prio=3.0)

YAW = -24.0
UA, FA, TH, SH = 5.4, 5.6, 4.2, 4.0      # upper arm, forearm, thigh, shin


def limb(a, t, l1, l2, bend, z, r1, r2, mat, end, end_r):
    a1, a2 = ik2(a, t, l1, l2, bend)
    r = math.radians(a1)
    m = (a[0] + l1 * math.sin(r), a[1] - l1 * math.cos(r))
    r2_ = math.radians(a1 + a2)
    e = (m[0] + l2 * math.sin(r2_), m[1] - l2 * math.cos(r2_))
    return Union(Capsule((a[0], a[1], z), (m[0], m[1], z), r1).m(mat), Capsule((m[0], m[1], z), (e[0], e[1], z), r2)
                 .m(mat), Sphere(end_r).m(end).at(e[0], e[1], z))


def monkey(p):
    bx, by, pitch = p["body"]
    c, s = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))

    def bp(x, y):                    # a point on the body (pitched about its centre)
        return (bx + x * c - y * s, by + x * s + y * c)
    torso = Union(Ellipsoid(5.2, 4.0, 3.6).m("ropemonkey_fur"),
                  Ellipsoid(3.4, 2.8, 2.4).m("ropemonkey_pale").at(1.4, -1.4, 1.8)).rot(0, 0, pitch).at(bx, by, 0)
    shx, shy = bp(3.2, 2.0)
    hpx, hpy = bp(-3.8, -1.4)
    hx, hy = p["head"]
    hx, hy = shx + hx, shy + hy
    head = Union(Sphere(3.4).m("ropemonkey_fur"),
                 Ellipsoid(2.2, 2.0, 2.4).m("ropemonkey_pale").at(1.8, -0.8, 0.6),
                 Sphere(0.75).m("ropemonkey_eye").at(2.6, 0.6, 1.9), Sphere(0.75).m("ropemonkey_eye").at(2.6, 0.6, -1.0),
                 Sphere(0.9).m("ropemonkey_fur").at(-0.4, 1.0, 3.2),            # ear
                 Torus(1.0, 0.35).rot(90, 0, 0).at(1.0, 2.8, 1.5).m("k2_brass"),
                 Torus(1.0, 0.35).rot(90, 0, 0).at(1.0, 2.8, -1.3).m("k2_brass"),
                 Sphere(0.75).m("k2_amber").at(1.0, 2.8, 1.6), Sphere(0.75).m("k2_amber").at(1.0, 2.8, -1.2)
                 ).rot(0, 0, p["nod"]).at(hx, hy, 0)
    scarf_knot = Torus(2.0, 0.8).at(shx - 0.4, shy + 0.8, 0).m("k2_red")
    sw = p["scarf"]
    tail_pts = [(shx - 1.6, shy + 0.6, -1.0, 0.85)]
    for k in range(1, 5):
        tail_pts.append((shx - 1.6 - 2.2 * k, shy + 0.6 + sw[0] * k + sw[1] * math.sin(k * 1.4 + sw[2]), -1.4, 0.7))
    scarf = chain(tail_pts, "k2_red")
    tc = p["tail"]
    tpts = []
    for k in range(9):
        a = math.radians(tc[0] + tc[1] * k)
        x0 = tpts[-1][0] if tpts else hpx - 1.0
        y0 = tpts[-1][1] if tpts else hpy
        tpts.append((x0 - 1.6 * math.cos(a), y0 + 1.6 * math.sin(a), -0.6, 1.0 - 0.06 * k))
    tail = chain(tpts, "ropemonkey_fur")
    arms, legs = [], []
    for side, z in (("n", 2.6), ("f", -2.6)):
        arms.append(limb((shx, shy), p["hand_" + side], UA, FA, -1.0, z, 1.25, 1.05, "ropemonkey_fur",
                         "ropemonkey_hand", 1.2))
        legs.append(limb((hpx, hpy), p["foot_" + side], TH, SH, 1.0, z * 0.8, 1.45, 1.15, "ropemonkey_fur",
                         "ropemonkey_hand", 1.25))
    return dict(body=Union(torso, head, scarf_knot), scarf=scarf, tail=tail, arm_n=arms[0], arm_f=arms[1],
                leg_n=legs[0], leg_f=legs[1])


def parts(p, flinch=0.0):
    M = monkey(p)
    R = rot(0, YAW, 0)

    def put(s):
        return s.xform(R)
    return [Part(put(M["body"]), name="body"), Part(put(M["scarf"]), name="scarf", shade=-1),
            Part(put(M["tail"]), name="tail", shade=-1),
            Part(put(M["arm_f"]), name="arm_f", shade=-1), Part(put(M["leg_f"]), name="leg_f", shade=-1),
            Part(put(M["leg_n"]), name="leg_n"), Part(put(M["arm_n"]), name="arm_n", zbias=1.0)]


def pose(**kw):
    p = dict(body=(-1.0, 8.6, 24.0), head=(1.8, 4.2), nod=0.0, hand_n=(6.4, 0.6), hand_f=(8.4, 0.6),
             foot_n=(-1.6, 0.8), foot_f=(-3.6, 0.8), tail=(-40.0, 26.0), scarf=(0.1, 0.6, 0.0))
    p.update(kw)
    return p


def idle(i):
    """Crouched on its knuckles: bobs (0-5), sinks low winding up (6-7)."""
    b = math.sin(TAU * i / 6) if i < 6 else 0.0
    low = [0, 0, 0, 0, 0, 0, 1.4, 2.2][i]
    p = pose(body=(-1.0 - 0.3 * low, 8.6 + 0.5 * b - low, 24.0 - 3 * low), head=(1.8, 4.2 + 0.3 * b - 0.4 * low),
             nod=4 * b - 4 * low, tail=(-40.0 + 10 * b, 26.0 + 4 * b), scarf=(0.1, 0.6, i * 0.9),
             hand_n=(6.4 - 0.4 * low, 0.6), hand_f=(8.4 - 0.4 * low, 0.6))
    return E.draw(parts(p))


AIR = [  # body (x, y, pitch), head, nod, hands, feet
    ((0.0, 11.0, 30.0), (2.0, 3.6), -6, (9.0, 20.0), (7.6, 21.0), (-7.0, 2.0), (-8.6, 3.4)),
    ((0.6, 12.0, 14.0), (2.6, 3.0), -10, (12.0, 16.0), (10.8, 17.6), (-9.0, 5.0), (-10.0, 6.4)),
    ((0.8, 12.4, 0.0), (3.0, 2.4), -12, (13.4, 12.0), (12.6, 14.0), (-10.0, 8.0), (-10.6, 9.6)),
    ((0.6, 12.0, -6.0), (3.0, 2.0), -8, (12.6, 8.0), (13.0, 10.0), (-8.0, 7.0), (-8.6, 8.6)),
    ((0.2, 11.4, 4.0), (2.6, 2.8), -2, (11.0, 4.6), (12.4, 5.6), (-4.0, 3.4), (-5.2, 4.6)),
    ((0.0, 11.0, 16.0), (2.2, 3.4), 2, (10.0, 3.0), (11.6, 4.0), (-1.0, 2.4), (-2.6, 3.0)),
]


def attack(i):
    (bx, by, pt), hd, nod, hn, hf, fn, ff = AIR[i]
    p = pose(body=(bx, by, pt), head=hd, nod=nod, hand_n=hn, hand_f=hf, foot_n=fn, foot_f=ff,
             tail=(-10.0 + 6 * i, 12.0 + 3 * i), scarf=(0.45, 0.8, i * 1.2))
    return E.draw(parts(p))


def hurt(i):
    k = [(-2.4, 12, 18), (-1.6, 8, 12), (-0.8, 4, 6)][i]
    p = pose(body=(-1.0 + k[0], 9.0, 24.0 + k[1]), head=(1.0, 4.4), nod=k[2], hand_n=(3.0, 8.0),
             hand_f=(5.0, 7.0), tail=(-60.0, 30.0), scarf=(0.3, 0.6, i))
    spr = E.draw(parts(p))
    if i == 0:
        flash(spr)
    if i < 2:
        x, y = E.px(4, 20)
        spark(spr, x + 2 - 2 * i, y - i, 2 - i)
    return spr


E.anim("idle", 8, "loop", 8, idle, "crouched on its knuckles, bobbing; sinks low at 6-7 winding up")
E.anim("attack", 10, "loop", 6, attack, "the leap: launch stretch, arms swing over, reaching forward to land")
E.anim("hurt", 14, "loop", 3, hurt, "flinches back")
E.note("anchor = bottom centre of the box (hands and feet on the ground line)")
E.note("glow: the amber goggle lenses")

jobs, frame, sheets = E.jobs, E.frame, E.sheets
