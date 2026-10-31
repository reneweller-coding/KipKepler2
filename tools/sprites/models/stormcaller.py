"""THE STORMCALLER -- boss of episode 1 of part 2 (sheet 160 x 160, anchor = bottom centre of its 84 x 60 box).

Nimbus' weather machine, driven mad by a Gloam chip: a brass sphere on two rotor nacelles with a ring band round
its middle, a great violet lens for an eye (it spits balls of storm from it), three lightning coils on its dome
that crackle when it is angry, tail fins and a lightning rod hanging below. It fights like the Broodmother of part 1
(World::stepBoss kind 2), so it has her animations: fly, attack (the dive), idle and spit.

Model space: x forward (it faces right), y up, z towards the viewer. Seen a little from above and yawed so the far
rotor and the dome read.
"""
import math

import numpy as np

from bake import (Box, Capsule, Cylinder, Ellipsoid, Part, RoundCone, Sheet, Sphere, Torus, Union, material, pixelize,
                  render, rot, trans)

from .bosskit import F, arena, fx_canvas, over, sparks

SIZE = (160, 160)
ANCHOR = (80, 128)
YAW = -22.0
TILT = 12.0
TAU = 2 * math.pi
CENTRE = (0.0, 36.0)

material("sc_brass", ["brown:1", "brown:3", "orange:4", "tan:5", "yellow:6", "yellow:7"], style="metal",
         bands=[-0.5, -0.1, 0.3, 0.62], spec=0.9)
material("sc_dark", ["outline", "slate:1", "slate:2", "steel:3", "steel:5"], style="metal", bands=[-0.4, 0.05, 0.5],
         spec=0.92)
material("sc_band", ["brown:0", "brown:1", "brown:2", "tan:3", "tan:5"], style="metal", bands=[-0.4, 0.05, 0.5],
         spec=0.9)
material("sc_lens", ["purple:2", "violet:4", "violet:5", "magenta:6", "white"], style="emit",
         bands=[0.25, 0.55, 0.8, 0.94], prio=3.0)
material("sc_lens_hot", ["violet:5", "magenta:6", "rose:7", "white"], style="emit", bands=[0.2, 0.5, 0.8], prio=3.0)
material("sc_coil", ["violet:2", "violet:3", "violet:5"], style="emit", bands=[0.4, 0.8], prio=2.6)
material("sc_coil_hot", ["violet:5", "magenta:6", "white"], style="emit", bands=[0.35, 0.75], prio=2.6)
material("sc_blade", ["slate:2", "steel:4", "steel:6"], bands=[-0.2, 0.5], prio=1.4)


def _base(pose):
    return (rot(TILT, 0, 0) @ rot(0, YAW, 0) @ trans(pose["x"], CENTRE[1] + pose["bob"], 0)
            @ rot(0, 0, pose["pitch"]))


def parts(pose):
    B = _base(pose)
    hot = pose["hot"]
    out = []

    def add(shape, name, shade=0, inner=True):
        out.append(Part(shape.xform(B), name=name, shade=shade, inner=inner))

    # the hull: a brass sphere, a dark band round its middle, a dome for the coils
    add(Union(Ellipsoid(25, 17, 20).m("sc_brass"),
              Torus(24.5, 2.4).m("sc_band"),
              Ellipsoid(12, 7, 10).m("sc_dark").at(-3, 15, 0)), "hull")
    add(Union(*[Sphere(1.1).m("sc_dark").at(24.5 * math.cos(a), 0.6, 24.5 * math.sin(a))
                for a in np.linspace(0, TAU, 14, endpoint=False)]), "rivets")
    # the lens: a glowing eye in a heavy ring, facing forward
    lens = "sc_lens_hot" if pose["lens"] > 0.5 else "sc_lens"
    add(Union(Sphere(7.5 + 1.5 * pose["lens"]).m(lens).at(21, 1, 4),
              Torus(8.5, 2.0).m("sc_dark").rot(0, 0, 90).at(22, 1, 4)), "lens")
    # three lightning coils on the dome
    coil = "sc_coil_hot" if hot else "sc_coil"
    for k, (x, z) in enumerate(((-9, -3), (-2, 3), (5, -2))):
        h = 12 + 2 * ((k + pose["flick"]) % 3)
        add(Union(Capsule((x, 18, z), (x, 18 + h, z), 1.3).m("sc_dark"),
                  Sphere(3.0 if not hot else 3.6).m(coil).at(x, 20 + h, z),
                  *[Torus(2.4, 0.6).m("sc_band").at(x, 21 + j * 3, z) for j in range(2)]), "coil%d" % k)
    # the rotor nacelles on short arms, with spinning blades over them
    for side, z in (("near", 22), ("far", -22)):
        sh = 0 if side == "near" else -1
        add(Union(Capsule((0, -6, 0), (-6, -10, z), 2.2).m("sc_dark"),
                  Cylinder(5.5, 4.0, 1.2).m("sc_brass").at(-6, -12, z),
                  Cylinder(1.4, 3.0).m("sc_dark").at(-6, -6, z)), "nacelle_" + side, shade=sh)
        a = pose["spin"] + (0 if side == "near" else 45)
        add(Union(Box(11, 0.5, 1.6, r=0.3).m("sc_blade").rot(0, a, 0).at(-6, -3.5, z),
                  Box(11, 0.5, 1.6, r=0.3).m("sc_blade").rot(0, a + 90, 0).at(-6, -3.5, z)), "blades_" + side,
            shade=sh, inner=False)
    # tail fins and the lightning rod
    add(Union(Box(7, 1.2, 9, r=0.6).m("sc_band").rot(0, 0, 18).at(-26, 6, 0),
              Box(6, 7, 1.2, r=0.6).m("sc_band").rot(0, 0, -12).at(-25, 12, 0),
              RoundCone((0, -16, 0), (0, -27, 0), 2.6, 1.0).m("sc_dark"),
              Sphere(2.4).m(coil).at(0, -28, 0)), "tail")
    return out


def world_point(pose, local):
    q = _base(pose) @ np.array([*local, 1.0])
    return float(q[0]), float(q[1])


def lens_front(pose):
    return world_point(pose, (29.0, 1.0, 4.0))


BASE = dict(x=0.0, bob=0.0, pitch=0.0, spin=0.0, hot=False, flick=0, lens=0.0)


def P(**kw):
    p = dict(BASE)
    p.update(kw)
    return p


def fly(i):
    b = math.sin(TAU * i / 8)
    return P(bob=2.0 * b, pitch=3.0 * b, spin=i * 22.5, hot=i in (2, 6), flick=i)


def idle(i):
    b = math.sin(TAU * i / 8)
    return P(bob=1.2 * b, pitch=1.5 * b, spin=i * 11.0, hot=i == 4, flick=i // 2)


def attack(i):
    """The dive: pitched down, everything crackling."""
    b = [0, 1, 0, -1, 0, 1][i]
    return P(x=-1.0, bob=-2.0 + b, pitch=-22.0, spin=i * 30.0, hot=True, flick=i, lens=0.6)


def spit(i):
    """Charges the lens, spits a ball of storm at frame 3, recovers."""
    seq = [(4, 0.2, None), (10, 0.6, "gather"), (12, 0.9, "gather2"), (-8, 1.0, "spit"), (-6, 0.6, "spark"),
           (-2, 0.3, "spark2"), (0, 0.0, None)]
    pitch, lens, fx = seq[i]
    return P(pitch=pitch, lens=lens, spin=i * 25.0, hot=i in (2, 3, 4), flick=i), fx


def anims():
    return [
        ("fly", 14, "loop", [(fly(i), None) for i in range(8)], "bobbing on its rotors, coils flickering"),
        ("attack", 16, "loop", [(attack(i), "dash%d" % (i % 3)) for i in range(6)],
         "the dive: pitched down, coils and lens blazing"),
        ("idle", 9, "loop", [(idle(i), None) for i in range(8)], "slow bob, rotors idling"),
        ("spit", 12, "once", [spit(i) for i in range(7)], "charges the lens, spits at frame 3, recovers"),
    ]


def _effects(fx, pose):
    c = fx_canvas(SIZE, ANCHOR)
    if fx is None:
        return c
    mx, my = lens_front(pose)
    if fx.startswith("gather"):
        r = 3.0 if fx == "gather" else 4.5
        F(c, c.circle(mx, my, r), "violet:5", prio=2.5)
        F(c, c.circle(mx, my, r * 0.5), "white", prio=2.5)
    elif fx == "spit":
        F(c, c.circle(mx + 6, my, 6.0), "purple:3", prio=2.5)
        F(c, c.circle(mx + 6, my, 4.4), "magenta:6", prio=2.5)
        F(c, c.circle(mx + 6.5, my + 0.5, 2.0), "white", prio=2.5)
        sparks(c, [(mx + 14, my + 3, 1.0), (mx + 12, my - 5, 0.9), (mx + 2, my + 6, 0.8)], cols=("violet:6", "white"))
    elif fx.startswith("spark"):
        k = 0 if fx == "spark" else 1
        sparks(c, [(mx + 4 + 3 * k, my + 4, 0.8), (mx + 2, my - 4 - 2 * k, 0.7)], cols=("violet:6", "white"))
    elif fx.startswith("dash"):
        d = int(fx[-1])
        for k, (y, x0, ln) in enumerate(((56, -42, 16), (40, -50, 22), (26, -44, 14), (66, -32, 12))):
            o = ((d + k) % 3) * 4
            F(c, c.capsule(x0 - o, y, x0 - o - ln, y + 2, 0.55, 0.3), "ice:6", glow=False, prio=2.5)
    return c


def frame(job):
    name, i = job
    pose, fx = {a[0]: a[3] for a in anims()}[name][i]
    R = render(parts(pose), SIZE, ANCHOR)
    over(R, _effects(fx, pose))
    return pixelize(R)


def jobs():
    return [(a[0], i) for a in anims() for i in range(len(a[3]))]


def sheets(frames):
    sh = Sheet("stormcaller", SIZE, ANCHOR, cols=16,
               title="THE STORMCALLER, Nimbus' weather machine gone mad (faces right)")
    A = {a[0]: a[3] for a in anims()}
    mx, my = lens_front(A["spit"][3][0])
    sh.point("muzzle", mx, -my, "lens front at the spitting frame (spit 3): the storm ball leaves here")
    ax, ay = lens_front(A["fly"][0][0])
    sh.point("mouth", ax, -ay, "lens front in the fly pose")
    tx, ty = world_point(BASE, (0.0, -28.0, 0.0))
    sh.point("sting", tx, -ty, "the tip of the lightning rod")
    sh.note("anchor = bottom centre of the 84 x 60 box: the machine hovers above it, the rod hangs below")
    sh.note("glow: lens, coil tips, the rod's tip")
    for name, fps, mode, specs, note in anims():
        sh.anim(name, fps, mode, [frames[(name, i)] for i in range(len(specs))], note=note)
    idx = {a[0]: a[3] for a in sh.anims}
    arena(sh, [idx["fly"][0], idx["fly"][2], idx["idle"][4], idx["attack"][0], idx["attack"][1], idx["spit"][2],
               idx["spit"][3]], air=28)
    return [sh]
