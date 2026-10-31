"""THE LEVIATHAN -- boss of episode 2 of part 2 (sheet 192 x 192, anchor = bottom centre of its 76 x 108 box).

The Pelagians' guardian of the drowned archive: a mechanical sea serpent of teal armour scales, its tail coiled on
the floor and its neck rearing up to a long armoured head with glowing cyan eyes, a crest of fins and a jaw that
glows when it fires its water jet. It fights like the Colossus of part 1 (World::stepBoss kind 3) and has its
animations: idle, move (slithering), attack (rear up, slam the head down at frame 7, then the low jet at frames
10-15 with the head at the floor) and charge (head low, body stretched).

Model space: x forward (it faces right), y up, z towards the viewer. The body is a chain of round cones along a
curve: a coil on the floor and a neck rising to the head (a quadratic curve per pose).
"""
import math

import numpy as np

from bake import Box, Ellipsoid, Part, RoundCone, Sheet, Sphere, Union, material, pixelize, render, rot, trans

from .bosskit import F, arena, fx_canvas, over, sparks

SIZE = (192, 192)
ANCHOR = (96, 182)
YAW = -18.0
TILT = 6.0
TAU = 2 * math.pi

material("lv_scale", ["outline", "slate:1", "teal:2", "teal:3", "teal:4", "cyan:5", "ice:6"], style="metal",
         bands=[-0.55, -0.25, 0.05, 0.35, 0.62], spec=0.9)
material("lv_belly", ["slate:2", "teal:4", "ice:5", "ice:6"], bands=[-0.3, 0.15, 0.6])
material("lv_fin", ["purple:1", "blue:2", "blue:3", "violet:4"], bands=[-0.3, 0.2, 0.6], prio=1.3)
material("lv_dark", ["outline", "slate:1", "slate:2", "steel:3"], style="metal", bands=[-0.3, 0.2], spec=0.9)
material("lv_eye", ["cyan:5", "ice:6", "white"], style="emit", bands=[0.4, 0.8], prio=3.0)
material("lv_jaw_glow", ["teal:4", "cyan:5", "ice:6", "white"], style="emit", bands=[0.3, 0.6, 0.85], prio=3.0)


def _base():
    return rot(TILT, 0, 0) @ rot(0, YAW, 0)


def spine(pose):
    """Points (x, y, z, r) from the tail tip to the base of the head."""
    ph, sway = pose["phase"], pose["sway"]
    pts = []
    # the coil on the floor, waving as it slithers
    for k in range(7):
        t = k / 6
        x = -44 + 40 * t + pose["slide"]
        y = 5.5 + 2.5 * math.sin(TAU * (t * 1.5 + ph))
        z = 7 * math.sin(TAU * (t + ph) * 0.8)
        pts.append((x, y, z, 3.0 + 4.5 * t))
    # the neck: a quadratic curve from the coil to the head
    x0, y0 = pts[-1][0], pts[-1][1]
    hx, hy = pose["head"]
    cx, cy = x0 + 6 + sway, max(hy, 20) * 0.75
    for k in range(1, 10):
        t = k / 9
        x = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * cx + t * t * hx
        y = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * cy + t * t * hy
        pts.append((x, y, 2 * math.sin(TAU * (t + ph)), 8.5 - 2.5 * t))
    return pts


def head_angle(pts):
    (x1, y1, _, _), (x2, y2, _, _) = pts[-2], pts[-1]
    return math.degrees(math.atan2(y2 - y1, x2 - x1))


def parts(pose):
    B = _base()
    pts = spine(pose)
    out = []

    def add(shape, name, shade=0, inner=True):
        out.append(Part(shape.xform(B), name=name, shade=shade, inner=inner))

    body = []
    for (a, b) in zip(pts[:-1], pts[1:]):
        body.append(RoundCone(a[:3], b[:3], a[3], b[3]).m("lv_scale"))
    add(Union(*body), "body")
    # the belly plates under the neck, the dorsal fins on its back
    belly, fins = [], []
    for k, (x, y, z, r) in enumerate(pts[6:-1]):
        belly.append(Ellipsoid(r * 0.55, r * 0.5, r * 0.8).m("lv_belly").at(x + r * 0.5, y - r * 0.35, z))
        if k % 2 == 0:
            fins.append(Box(r * 0.55, r * 0.9, 0.9, r=0.4).m("lv_fin").rot(0, 0, 20).at(x - r * 0.6, y + r * 0.8, z))
    add(Union(*belly), "belly")
    add(Union(*fins), "fins", inner=False)
    # the head: skull, jaw (opened by `jaw`), eyes, crest
    hx, hy, hz, _ = pts[-1]
    ang = head_angle(pts) * 0.6 + pose["nod"]
    H = trans(hx, hy, hz) @ rot(0, 0, ang)
    glow = "lv_jaw_glow" if pose["glow"] else "lv_scale"
    jaw = pose["jaw"]
    head = Union(Ellipsoid(15, 7.5, 8).m("lv_scale").at(8, 2, 0),
                 RoundCone((4, 3, 0), (24, 1, 0), 6.5, 3.0).m("lv_scale"),
                 Sphere(2.2).m("lv_eye").at(9, 6, 5.5), Sphere(2.2).m("lv_eye").at(9, 6, -5.5),
                 Box(9, 1.2, 0.8, r=0.4).m("lv_fin").rot(0, 0, 18).at(-2, 9, 0),
                 Box(6, 1.0, 0.8, r=0.4).m("lv_fin").rot(0, 0, 28).at(-6, 12, 0),
                 Box(5, 0.8, 4.0, r=0.4).m("lv_dark").at(20, 0.5, 0))
    jawp = Union(RoundCone((4, -2, 0), (22, -4 - 6 * jaw, 0), 5.0, 2.4).m("lv_scale"),
                 Ellipsoid(8, 2.0, 4.0).m(glow).at(14, -1 - 3 * jaw, 0))
    add(head.xform(H), "head")
    add(jawp.xform(H), "jaw")
    return out


def mouth(pose):
    pts = spine(pose)
    hx, hy, hz, _ = pts[-1]
    ang = math.radians(head_angle(pts) * 0.6 + pose["nod"])
    lx, ly = 24.0, -1.0 - 2 * pose["jaw"]
    x = hx + lx * math.cos(ang) - ly * math.sin(ang)
    y = hy + lx * math.sin(ang) + ly * math.cos(ang)
    q = _base() @ np.array([x, y, hz, 1.0])
    return float(q[0]), float(q[1])


def head_point(pose):
    pts = spine(pose)
    q = _base() @ np.array([*pts[-1][:3], 1.0])
    return float(q[0]), float(q[1])


BASE = dict(head=(22.0, 92.0), phase=0.0, sway=0.0, slide=0.0, jaw=0.1, glow=False, nod=0.0)


def P(**kw):
    p = dict(BASE)
    p.update(kw)
    return p


def idle(i):
    b = math.sin(TAU * i / 8)
    return P(head=(22 + 2 * b, 92 + 3 * b), phase=i / 16, sway=3 * b, jaw=0.1 + 0.1 * (i in (3, 4)), nod=4 * b)


def move(i):
    b = math.sin(TAU * i / 10)
    return P(head=(26 + 3 * b, 86 + 2 * b), phase=i / 10, sway=5 * b, slide=2 * b, jaw=0.15, nod=-4 + 3 * b)


def attack(i):
    """20 frames at 10 fps: rear up (0-6), slam the head down (7), recoil (8-9), the low jet (10-15), recover."""
    keys = {0: ((18, 96), 0.2, -10), 3: ((10, 104), 0.5, -20), 6: ((8, 106), 0.7, -24), 7: ((34, 12), 0.9, 30),
            8: ((32, 16), 0.6, 20), 9: ((30, 22), 0.4, 10), 10: ((30, 22), 0.8, 4), 15: ((32, 22), 1.0, 4),
            16: ((28, 40), 0.5, -2), 19: ((22, 88), 0.1, -8)}
    ks = sorted(keys)
    for a, b in zip(ks, ks[1:]):
        if a <= i <= b:
            t = (i - a) / (b - a) if b > a else 0
            (hx0, hy0), j0, n0 = keys[a]
            (hx1, hy1), j1, n1 = keys[b]
            head = (hx0 + (hx1 - hx0) * t, hy0 + (hy1 - hy0) * t)
            return P(head=head, jaw=j0 + (j1 - j0) * t, nod=n0 + (n1 - n0) * t, phase=i / 20,
                     glow=10 <= i <= 15, sway=-4 if i < 7 else 2), ("jet%d" % (i % 2) if 10 <= i <= 15 else
                                                                   "slam" if i == 7 else None)
    return P(), None


def charge(i):
    b = math.sin(TAU * i / 6)
    return P(head=(40 + 2 * b, 40 + 3 * b), phase=i / 6, sway=8 * b, slide=6, jaw=0.5, nod=-6, glow=False)


def anims():
    return [
        ("idle", 6, "loop", [(idle(i), None) for i in range(8)], "reared up, swaying, eyes glowing"),
        ("move", 8, "loop", [(move(i), None) for i in range(10)], "slithering on its coil"),
        ("attack", 10, "once", [attack(i) for i in range(20)],
         "rears up, slams the head down at frame 7, the low water jet at frames 10-15, recovers"),
        ("charge", 10, "loop", [(charge(i), None) for i in range(6)], "head low and forward, body stretched"),
    ]


def _effects(fx, pose):
    c = fx_canvas(SIZE, ANCHOR)
    if fx is None:
        return c
    mx, my = mouth(pose)
    if fx == "slam":
        sparks(c, [(mx + 4, 4, 1.2), (mx - 8, 6, 1.0), (mx + 14, 8, 0.9), (mx + 2, 12, 0.8)], cols=("ice:6", "white"))
    elif fx.startswith("jet"):
        k = int(fx[-1])
        F(c, c.circle(mx + 3, my, 3.5 + k), "cyan:5", prio=2.5)
        F(c, c.circle(mx + 3, my, 1.8), "white", prio=2.5)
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
    sh = Sheet("leviathan", SIZE, ANCHOR, cols=16, title="THE LEVIATHAN, guardian of the drowned archive (faces right)")
    A = {a[0]: a[3] for a in anims()}
    mx, my = mouth(A["attack"][12][0])
    sh.point("muzzle", mx, -my, "the mouth during the jet (attack 10-15); WorldBoss starts the jet at +30 -20")
    hx, hy = head_point(A["idle"][0][0])
    sh.point("core", hx, -hy, "the head (weak-spot light, idle pose)")
    sx, sy = mouth(A["attack"][7][0])
    sh.point("slam", sx, -sy, "where the head hits the floor (attack 7)")
    sh.note("anchor = bottom centre of the 76 x 108 box: the coil lies on the floor, the neck rears up to the head")
    sh.note("glow: eyes, the jaw during the jet")
    for name, fps, mode, specs, note in anims():
        sh.anim(name, fps, mode, [frames[(name, i)] for i in range(len(specs))], note=note)
    idx = {a[0]: a[3] for a in sh.anims}
    arena(sh, [idx["idle"][0], idx["move"][3], idx["attack"][4], idx["attack"][7], idx["attack"][12],
               idx["charge"][2]])
    return [sh]
