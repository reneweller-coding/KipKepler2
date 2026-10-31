"""sandhopper -- episode 3 hopper (box 24 x 26): a giant desert locust of the Kharra dunes.

A sand-orange segmented body with dark bands, a big head with gold compound eyes and long antennae, short front
legs and huge jointed hind legs; in the air it spreads stiff tan forewings over flashing red hindwings.

64 x 64 frames, anchor (32, 60). idle = crouched on the ground, the hind legs cocking (the engine plays it on the
ground); attack = in the air (launch, wings open and whirring, legs trailing, wings fold to land; loops while
airborne); hurt = flinch. Model space: x forward (faces right), y up, z towards the viewer.
"""
import math

from bake import Capsule, Ellipsoid, Paint, Part, Sphere, Union, ik2, material, rot
from models._k2 import K2, TAU, chain, flash, spark, wing

E = K2("sandhopper", (64, 64), (32, 60), "giant desert locust (episode 3 hopper, faces right)", 3)

material("sandhopper_body", ["brown:1", "brown:2", "orange:3", "orange:4", "tan:5"], bands=[-0.45, -0.05, 0.35, 0.7])
material("sandhopper_band", ["outline", "brown:1", "brown:2"], bands=[0.0, 0.6])
material("sandhopper_hind", ["crimson:2", "red:4", "red:5", "orange:6"], bands=[-0.2, 0.3, 0.7], inner=False)
material("sandhopper_fore", ["brown:2", "tan:4", "tan:5", "tan:6"], bands=[-0.3, 0.2, 0.65], inner=False)
material("sandhopper_eye", ["brown:2", "orange:4", "yellow:6", "white"], style="metal", bands=[-0.2, 0.3, 0.7],
         spec=0.9, prio=2.6)

YAW = -26.0
FORE = [(3.0, 0.0), (-11.0, 0.4), (-13.0, 2.4), (-2.0, 3.4)]
HIND = [(2.0, 0.0), (-9.6, 0.0), (-11.0, 4.0), (-7.0, 7.0), (-1.0, 5.4)]


def body(pitch, eye="sandhopper_eye"):
    abd = Ellipsoid(7.4, 2.8, 2.8).m("sandhopper_body").at(-5.0, 0.0, 0)
    abd = Paint(abd, Union(*[Ellipsoid(0.5, 3.2, 3.2).at(x, 0, 0) for x in (-9.0, -7.0, -5.0, -3.0)]),
                "sandhopper_band")
    thorax = Ellipsoid(3.6, 3.4, 3.0).m("sandhopper_body").at(1.8, 0.8, 0)
    head = Union(Ellipsoid(2.8, 3.4, 2.6).m("sandhopper_body").rot(0, 0, -20).at(5.8, 0.6, 0),
                 Sphere(1.3).m(eye).at(6.8, 2.2, 1.8), Sphere(1.2).m(eye).at(6.8, 2.2, -1.8),
                 Capsule((7.2, 3.2, 1.0), (10.6, 9.0, 2.0), 0.3).m("sandhopper_band"),
                 Capsule((7.2, 3.2, -1.0), (11.4, 8.0, -2.0), 0.3).m("sandhopper_band"))
    return Union(abd, thorax, head).rot(0, 0, pitch)


def hind_leg(hip, foot, z):
    a1, a2 = ik2(hip, foot, 6.4, 7.0, bend=-1.0)
    r = math.radians(a1)
    knee = (hip[0] + 6.4 * math.sin(r), hip[1] - 6.4 * math.cos(r))
    femur = Paint(Capsule((hip[0], hip[1], z), (knee[0], knee[1], z), 1.5).m("sandhopper_body"),
                  Sphere(1.2).at((hip[0] + knee[0]) / 2, (hip[1] + knee[1]) / 2, z + 1.4), "sandhopper_band")
    tibia = Capsule((knee[0], knee[1], z), (foot[0], foot[1], z), 0.6).m("sandhopper_band")
    return Union(femur, tibia, Sphere(0.7).m("sandhopper_band").at(foot[0], foot[1], z))


def front_legs(feet):
    out = []
    for (fx, fy), z in zip(feet, (1.6, -1.6)):
        out.append(chain([(2.4, -1.4, z * 0.8, 0.6), (3.8, -3.0, z * 1.4, 0.5), (fx, fy, z * 1.5, 0.45)],
                         "sandhopper_band"))
    return Union(*out)


def parts(by=6.0, pitch=0.0, hip_feet=((-9.0, 0.6), (-10.6, 0.6)), feet=((4.4, 0.4), (5.6, 0.4)), wings=0.0,
          whirr=0.0, push=0.0, eye="sandhopper_eye"):
    R = rot(0, YAW, 0)
    B = body(pitch, eye).at(push, by, 0)
    hip = (-1.4 + push, by - 0.6)
    legs_n = hind_leg(hip, hip_feet[0], 3.0)
    legs_f = hind_leg(hip, hip_feet[1], -3.0)
    out = [Part(B.xform(R), name="body"),
           Part(legs_n.xform(R), name="hind_n", zbias=1.0), Part(legs_f.xform(R), name="hind_f", shade=-1),
           Part(front_legs(feet).at(push, by, 0).xform(R), name="front")]
    if wings > 0:
        op = 60 * wings
        hw = wing(HIND, 0.3).m("sandhopper_hind").rot(-op - whirr, 0, 0).rot(0, 0, pitch).at(push + 1.0, by + 2.4, 1.0)
        fw = wing(FORE, 0.3).m("sandhopper_fore").rot(-op * 0.7 - whirr * 0.5, 0, 0).rot(0, 0, pitch)
        fw = fw.at(push + 1.0, by + 2.8, 1.2)
        out += [Part(hw.xform(R), name="hindwing", zbias=1.5), Part(fw.xform(R), name="forewing", zbias=2.0)]
    else:
        fw = wing(FORE, 0.3).m("sandhopper_fore").rot(-80, 0, 0).rot(0, 0, pitch - 4).at(push + 1.0, by + 2.4, 0.6)
        out.append(Part(fw.xform(R), name="forewing", zbias=1.0))
    return out


def idle(i):
    """Crouched: bobbing (0-5), the hind legs cock (6-7)."""
    b = math.sin(TAU * i / 6) if i < 6 else 0.0
    cock = [0, 0, 0, 0, 0, 0, 1.0, 1.6][i]
    by = 6.0 + 0.3 * b - 0.8 * cock
    return E.draw(parts(by=by, pitch=4 + 2 * b + 4 * cock, hip_feet=((-8.6 + cock, 0.6), (-10.2 + cock, 0.6))))


AIR = [  # by, pitch, hind feet, wings, whirr
    (9.0, 24.0, ((-12.0, 0.8), (-12.8, 1.6)), 0.4, 0.0),
    (11.0, 14.0, ((-13.0, 4.0), (-13.6, 5.0)), 1.0, 0.0),
    (11.6, 6.0, ((-12.4, 7.0), (-13.0, 8.0)), 1.0, 30.0),
    (11.6, 2.0, ((-11.6, 7.6), (-12.4, 8.4)), 1.0, -10.0),
    (11.4, 0.0, ((-11.0, 7.0), (-11.6, 8.0)), 1.0, 30.0),
    (11.0, -4.0, ((-10.4, 6.0), (-11.0, 7.0)), 0.8, -10.0),
    (10.4, -6.0, ((-9.6, 4.6), (-10.4, 5.4)), 0.5, 0.0),
    (9.6, -2.0, ((-9.0, 2.6), (-9.8, 3.4)), 0.2, 0.0),
]


def attack(i):
    by, pitch, hf, w, wh = AIR[i]
    return E.draw(parts(by=by, pitch=pitch, hip_feet=hf, feet=((5.0, by - 4.2), (6.2, by - 3.6)), wings=w, whirr=wh))


def hurt(i):
    spr = E.draw(parts(by=6.4, pitch=[18, 12, 6][i], push=[-1.6, -1.0, -0.4][i], eye="k2_amber_dim"))
    if i == 0:
        flash(spr)
    if i < 2:
        x, y = E.px(5, 14)
        spark(spr, x + 2 - 3 * i, y - i, 2 - i)
    return spr


E.anim("idle", 10, "loop", 8, idle, "crouched, bobbing; the hind legs cock at 6-7")
E.anim("attack", 16, "loop", 8, attack, "in the air: launch, the wings open and whirr (red hindwings), fold to land")
E.anim("hurt", 12, "once", 3, hurt, "flinches back")
E.note("anchor = bottom centre of the box (feet on the ground line)")
E.note("glow: none (a desert creature)")

jobs, frame, sheets = E.jobs, E.frame, E.sheets
