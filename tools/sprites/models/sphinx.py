"""THE SPHINX ENGINE -- boss of episode 3 of part 2 (sheet 128 x 128, anchor = paws centre on the ground line).

The founders' great guardian of the Kharra vault: a lion-bodied machine of sandstone and gold. A calm stone face
with turquoise eyes under a striped lapis-and-gold headcloth whose two lappets open into missile pods, a gold sun
disc on the brow (it calls the scarabs), a gold collar, a saddle of lapis plates over jump jets under its belly, four
heavy legs on gold-clawed paws and a tail with a gold tuft. It fights like the Warden of part 1 (World::stepBoss
kind 1): walks at the hero, fires a fan of missiles from the headcloth, leaps and stomps, calls scarabs.

Model space: x forward (it faces right), y up, z towards the viewer. Lengths in target pixels.
"""
import math

from bake import (Box, Capsule, Chamfer, Cone, Cylinder, Ellipsoid, Extrude, Paint, Part, Sphere, Torus, Union, ik2,
                  material, rot, trans)
from models._k2 import K2, TAU, chain, flash, puff, spark

E = K2("sphinx", (128, 128), (64, 118), "THE SPHINX ENGINE, guardian of the Kharra vault (faces right)", 3)

material("sphinx_mouth", ["outline", "brown:0", "brown:1"], bands=[0.0, 0.6])
material("sphinx_flame", ["orange:4", "yellow:6", "yellow:7", "white"], style="emit", bands=[0.25, 0.55, 0.85],
         line="orange:2", line_lit="orange:2", inner=False)

YAW = -22.0
SHO, HIP = (14.0, 31.0), (-17.0, 30.0)     # shoulder and hip pivots (x, y)
L1, L2 = 14.4, 15.0
HEAD = (25.0, 55.0)
HS = 1.3                                     # the head's scale


def leg(top, foot, z, bend):
    a1, a2 = ik2(top, foot, L1, L2, bend)
    r = math.radians(a1)
    m = (top[0] + L1 * math.sin(r), top[1] - L1 * math.cos(r))
    return Union(Capsule((top[0], top[1], z), (m[0], m[1], z), 6.0).m("k2_stone"),
                 Capsule((m[0], m[1], z), (foot[0], foot[1] + 2.6, z), 4.4).m("k2_stone"),
                 Sphere(3.6).m("k2_gold").at(m[0], m[1], z),
                 Torus(3.4, 0.9).at(foot[0], foot[1] + 5.6, z).m("k2_lapis"),
                 Ellipsoid(6.0, 3.0, 4.8).m("k2_stone").at(foot[0] + 1.6, foot[1] + 2.8, z),
                 *[Cone(0.9, 0.2, 1.4).rot(0, 0, -90).at(foot[0] + 6.4, foot[1] + 1.2, z + dz).m("k2_gold")
                   for dz in (-2.4, 0.0, 2.4)])


def head(pods=0.0, tilt=0.0, siren="k2_sun", eye="k2_turq", jaw=0.0):
    face = Chamfer(6.0, 7.0, 6.2, 2.4).m("k2_stone").at(2.6, 0.0, 0)
    nose = Chamfer(1.4, 2.4, 1.4, 0.6).m("k2_stone").at(8.4, -0.6, 0)
    eyes = Union(Box(0.8, 0.8, 1.6, r=0.2).at(8.4, 2.4, 2.6), Box(0.8, 0.8, 1.6, r=0.2).at(8.4, 2.4, -2.6)).m(eye)
    brows = Box(0.8, 0.5, 5.0).m("k2_gold").at(8.4, 3.8, 0)
    mouth = Box(0.6, 0.3 + 0.6 * jaw, 2.4).m("sphinx_mouth").at(8.6, -4.0, 0)
    beard = Union(Capsule((7.2, -6.6, 0), (7.6, -12.4, 0), 1.4).m("k2_gold"),
                  *[Torus(1.4, 0.4).at(7.4, y, 0).m("k2_lapis") for y in (-8.2, -10.4)])
    cloth = Extrude([(-9.0, 13.0), (5.6, 13.0), (8.0, 9.6), (6.6, 6.4), (-2.0, 5.0), (-5.4, -6.0), (-11.0, -4.0)], 7.6,
                    r=1.2).m("k2_lapis")
    cloth = Paint(cloth, Union(*[Box(14, 0.9, 9).at(-1.0, y, 0) for y in (11.0, 8.0, 5.0, 2.0, -1.0, -4.0)]), "k2_gold")
    band = Box(7.6, 1.2, 7.8, r=0.4).m("k2_gold").at(1.0, 6.6, 0)
    disc = Union(Cylinder(2.6, 0.6).rot(0, 0, 90).m("k2_gold").at(8.6, 9.2, 0),
                 Cylinder(1.8, 0.7).rot(0, 0, 90).m(siren).at(8.9, 9.2, 0))
    # the lappets: hinged at the headcloth's top edge, they swing up and open their pod mouths
    lapp = []
    for z in (8.2, -8.2):
        s = 1 if z > 0 else -1
        L = Union(Chamfer(3.2, 7.0, 1.0, 0.6).m("k2_lapis").at(0, -7.0, 0),
                  Paint(Chamfer(3.25, 7.05, 1.05, 0.6).m("k2_lapis").at(0, -7.0, 0),
                        Union(*[Box(4, 0.7, 2).at(0, -2.0 - 2.4 * k, 0) for k in range(5)]), "k2_gold"),
                  Cylinder(1.8, 1.0).rot(90 * s, 0, 0).at(0, -11.0, 0.6 * s).m("k2_iron"),
                  Cylinder(1.2, 1.2).rot(90 * s, 0, 0).at(0, -11.0, 0.8 * s).m("k2_sun" if pods > 0.6 else
                                                                                  "k2_amber_dim"))
        lapp.append(L.rot(-s * 160 * pods, 0, 0).at(-1.0, 10.4, z))
    return Union(face, nose, eyes, brows, mouth, beard, cloth, band, disc, *lapp).rot(0, 0, tilt)


def body(neck=(0.0, 0.0), tail=0.0, jets=0.0, flick=0):
    chest = Ellipsoid(14.0, 14.0, 12.6).m("k2_stone").at(10.0, 34.0, 0)
    barrel = Ellipsoid(17.0, 11.0, 11.4).m("k2_stone").at(-6.0, 32.6, 0)
    haunch = Ellipsoid(11.0, 12.0, 11.6).m("k2_stone").at(-18.0, 31.0, 0)
    collar = Torus(10.6, 2.2).rot(0, 0, -50).at(15.0, 42.0, 0).m("k2_gold")
    collar2 = Torus(11.2, 1.1).rot(0, 0, -50).at(16.0, 41.0, 0).m("k2_lapis")
    saddle = Chamfer(12.0, 2.4, 11.8, 1.2).m("k2_lapis").at(-6.0, 43.4, 0)
    saddle = Paint(saddle, Union(*[Box(0.8, 3, 13).at(x, 43.4, 0) for x in (-14, -9, -4, 1)]), "k2_gold")
    nx, ny = neck
    neck_s = Capsule((14.0, 42.0, 0), (HEAD[0] - 3.0 + nx, HEAD[1] - 6.0 + ny, 0), 7.6).m("k2_stone")
    jet_s = []
    for z in (5.0, -5.0):
        jet_s.append(Cylinder(2.6, 2.0, rr=0.8).m("k2_iron").at(-8.0, 21.0, z))
        jet_s.append(Torus(2.6, 0.6).at(-8.0, 19.4, z).m("k2_gold"))
        if jets > 0:
            ln = 6.0 * jets + (2.0 if (flick + (z > 0)) % 2 else 0.0)
            jet_s.append(Cone(2.2, 0.4, ln / 2).rot(180, 0, 0).at(-8.0, 19.0 - ln / 2, z).m("sphinx_flame"))
    pts = [(-28.0, 34.0, 0.0, 2.6)]
    for k in range(1, 7):
        a = math.radians(tail)
        pts.append((-28.0 - 3.0 * k, 34.0 + 2.6 * k * math.sin(a + 0.2 * k) - 0.5 * k, 0.0, 2.2 - 0.2 * k))
    tail_s = Union(chain(pts, "k2_stone"), Ellipsoid(2.6, 3.2, 2.4).m("k2_gold").at(*pts[-1][:3]))
    return Union(chest, barrel, haunch, collar, collar2, saddle, neck_s, *jet_s, tail_s)


def parts(feet, dy=0.0, pitch=0.0, push=0.0, neck=(0.0, 0.0), tail=0.0, jets=0.0, flick=0, **hk):
    R = rot(0, YAW, 0)

    def place(s):
        s = s.at(push, dy, 0)
        if pitch:
            s = s.at(-HIP[0], -HIP[1], 0).rot(0, 0, pitch).at(HIP[0], HIP[1], 0)
        return s.xform(R)
    hx, hy = HEAD[0] + neck[0], HEAD[1] + neck[1]
    h = head(**hk).scale(HS).at(hx, hy, 0)
    sh = _rot_pt(SHO, pitch, dy, push)
    hp = _rot_pt(HIP, pitch, dy, push)
    legs = [leg(sh, feet[0], 6.4, -1.0), leg(hp, feet[2], 6.4, 1.0), leg(sh, feet[1], -6.4, -1.0),
            leg(hp, feet[3], -6.4, 1.0)]
    return [Part(place(body(neck, tail, jets, flick)), name="body"), Part(place(h), name="head"),
            Part(legs[0].xform(R), name="front_n"), Part(legs[1].xform(R), name="hind_n"),
            Part(legs[2].xform(R), name="front_f", shade=-1), Part(legs[3].xform(R), name="hind_f", shade=-1)]


def _rot_pt(p, pitch, dy, push):
    x, y = p[0] + push - HIP[0], p[1] + dy - HIP[1]
    a = math.radians(pitch)
    return (HIP[0] + x * math.cos(a) - y * math.sin(a), HIP[1] + x * math.sin(a) + y * math.cos(a))


def world(local_xy, pitch=0.0, dy=0.0, push=0.0, z=0.0):
    x, y = _rot_pt(local_xy, pitch, dy, push)
    c, s = math.cos(math.radians(YAW)), math.sin(math.radians(YAW))
    return x * c + z * s, y


def cycle(t, x0, stride, lift, duty=0.6):
    t %= 1.0
    if t < duty:
        return (x0 + stride / 2 - stride * t / duty, 0.0)
    u = (t - duty) / (1 - duty)
    return (x0 - stride / 2 + stride * u, lift * math.sin(math.pi * u))


STAND = [(17.0, 0.0), (14.0, 0.0), (-14.0, 0.0), (-17.0, 0.0)]


def walk(i, n=8, stride=14.0, lift=5.0):
    t = i / n
    return [cycle(t, 16.0, stride, lift), cycle(t + 0.5, 16.0, stride, lift),
            cycle(t + 0.5, -15.0, stride, lift), cycle(t, -15.0, stride, lift)]


def idle(i):
    b = math.sin(TAU * i / 8)
    return E.draw(parts(STAND, dy=0.6 * b, neck=(0.0, 0.5 * b), tail=20 + 14 * b,
                        siren="k2_sun" if i in (0, 4) else "k2_amber_dim", tilt=1.5 * b))


def move(i):
    ph = TAU * i / 8
    return E.draw(parts(walk(i), dy=0.9 * math.cos(2 * ph), neck=(0.6 * math.cos(ph), 0.5 * math.cos(2 * ph)),
                        tail=10 + 10 * math.sin(ph), pitch=1.0 * math.sin(ph), siren="k2_amber_dim"))


ATTACK = [  # pods, head tilt, neck dy, fx
    (0.0, 0, 0.0, None), (0.3, 2, -0.6, None), (0.7, 4, -1.0, None), (1.0, 6, -1.4, None), (1.0, 8, -1.6, "charge"),
    (1.0, 10, -1.4, "fire"), (1.0, 8, -1.0, "smoke"), (1.0, 6, -0.6, "smoke2"), (1.0, 4, -0.4, None),
    (0.9, 3, -0.2, None), (0.7, 2, 0.0, None), (0.4, 1, 0.0, None), (0.15, 0, 0.0, None), (0.0, 0, 0.0, None)]


def pod_mouths(pods=1.0, tilt=0.0, neck=(0.0, 0.0)):
    """World (x, y) of the near and far pod mouths (after the lappets swung up)."""
    out = []
    for z in (8.2, -8.2):
        s = 1 if z > 0 else -1
        a = math.radians(-s * 160 * pods)
        ly, lz = -11.0 * math.cos(a), -11.0 * math.sin(a)
        x, y, zz = -1.0, 10.4 + ly, z + lz
        t = math.radians(tilt)
        x, y = x * math.cos(t) - y * math.sin(t), x * math.sin(t) + y * math.cos(t)
        out.append(world((HEAD[0] + neck[0] + HS * x, HEAD[1] + neck[1] + HS * y), z=HS * zz))
    return out


def attack(i):
    """Missile volley: the lappets swing up into pods (1-3), charge (4), FIRE at 5 (0.5 s), smoke, close."""
    pods, tilt, ndy, fx = ATTACK[i]
    spr = E.draw(parts(STAND, neck=(0.0, ndy), tail=-10, pods=pods, tilt=tilt, siren="k2_amber_dim", jaw=0.5 * pods))
    if fx:
        for mx, my in pod_mouths(pods, tilt, (0.0, ndy)):
            x, y = E.px(mx, my)
            if fx == "charge":
                spark(spr, x, y - 2, 1)
            elif fx == "fire":
                for d in range(5):
                    spr.put(x, y - 1 - d, "white" if d < 2 else "yellow:7", glow=True)
                    spr.put(x + 1, y - 1 - d, "yellow:6" if d < 3 else "orange:5", glow=True)
                spark(spr, x, y - 7, 2)
            else:
                k = 1 if fx == "smoke" else 2
                puff(spr, x, y - 3 - 2 * k, 2 + (k == 1), ("grey:6", "grey:5", "grey:4"))
    return spr


JUMP = [  # dy, pitch, feet tuck, jets
    (-3.0, 0.0, 0.0, 0.0), (-5.0, -3.0, 0.0, 0.0), (0.0, 6.0, 0.4, 1.0), (2.0, 4.0, 0.9, 1.0), (3.0, 0.0, 1.0, 0.8),
    (3.0, -3.0, 0.8, 0.5), (2.0, -5.0, 0.4, 0.3), (1.0, -4.0, 0.1, 0.3)]


def jump(i):
    """Crouch (0-1), jets fire on take-off (2), legs tucked (3-5), falls paws first (6-7, holds 7)."""
    dy, pitch, tuck, jets = JUMP[i]
    feet = [(x * (1 - 0.35 * tuck) + 2.0 * tuck, 8.0 * tuck) for x, _ in STAND]
    return E.draw(parts(feet, dy=dy, pitch=pitch, jets=jets, flick=i, tail=-20 + 10 * tuck, neck=(0.0, -1.0),
                        siren="k2_amber_dim", tilt=-pitch * 0.5))


LAND = [(-6.0, 0), (-5.0, 1), (-4.0, 2), (-3.0, None), (-2.0, None), (-1.0, None), (0.0, None)]


def land(i):
    """The stomp: the impact crouch (0), the dust ring (0-2), rises (3-6)."""
    dy, ring = LAND[i]
    feet = [(x * 1.06, 0.0) for x, _ in STAND]
    spr = E.draw(parts(feet, dy=dy, neck=(0.0, -2.0 - dy * 0.3), tail=-30 + 6 * i, siren="k2_amber_dim"))
    if ring is not None:
        for k in range(10):
            x, y = E.px(-40 + 8.8 * k + (ring * 3 if k > 4 else -ring * 3), 1.0 + (ring % 2))
            puff(spr, x, y - ring, 2 + (k % 2), ("tan:6", "tan:5", "orange:4"))
    return spr


SUMMON = [  # rear (front paws up), siren on
    (0.0, False), (0.25, False), (0.6, False), (0.85, True), (1.0, True), (1.0, False), (1.0, True), (1.0, True),
    (1.0, False), (0.85, True), (0.4, False), (0.0, False)]


def summon(i):
    """Calls the scarabs: rears up on its hind legs (0-4), the brow disc flashes (0.3-0.9 s), comes down."""
    r, on = SUMMON[i]
    pitch = 24.0 * r
    f = [(17.0 + 4.0 * r, 14.0 * r), (14.0 + 4.0 * r, 12.0 * r), (-14.0, 0.0), (-17.0, 0.0)]
    spr = E.draw(parts(f, pitch=pitch, neck=(1.0 * r, 2.0 * r), tail=-30 * r, siren="k2_sun" if on else "k2_amber_dim",
                       tilt=-10 * r, jaw=0.8 * r))
    if on:
        sx, sy = world((HEAD[0] + 1.0 * r + HS * 8.9, HEAD[1] + 2.0 * r + HS * 9.2), pitch)
        x, y = E.px(sx, sy)
        for k in range(8):
            a = TAU * k / 8 + i * 0.3
            for d in (5, 6, 7):
                spr.put(x + round(d * math.cos(a)), y + round(d * math.sin(a)), "yellow:7" if d < 7 else "orange:5",
                        glow=True)
    return spr


def hurt_flash(spr):
    return flash(spr)


E.anim("idle", 6, "loop", 8, idle, "breathing, the tail swishes, the brow disc blinks")
E.anim("move", 10, "loop", 8, move, "a heavy walk, diagonal pairs, contacts at 0 and 4")
E.anim("attack", 10, "once", 14, attack,
       "missile volley: the lappets swing up into pods (1-3), charge (4), FIRE at 5 (0.5 s), smoke, close (1.4 s)")
E.anim("jump", 12, "once", 8, jump, "crouch, jets on take-off, legs tucked, falls paws first (holds frame 7)")
E.anim("land", 10, "once", 7, land, "stomp impact, dust ring, rises (0.7 s)")
E.anim("summon", 10, "once", 12, summon, "calls scarabs: rears up, the brow disc flashing 0.3-0.9 s (1.2 s)")

_m = pod_mouths(1.0, 10, (0.0, -1.4))
E.point("muzzle", *_m[0], "near pod mouth at the firing frame (attack 5); missiles leave upwards")
E.point("muzzle2", *_m[1], "far pod mouth (attack 5)")
E.point("siren", *world((HEAD[0] + HS * 8.9, HEAD[1] + HS * 9.2)), "the sun disc on the brow (summon: scarabs are called)")
E.point("jets", *world((-8.0, 17.0)), "the jump jets under the belly")
E.note("anchor = paws centre on the ground line (box 60 x 78)")
E.note("attack/jump/land/summon are one-shots timed to WorldBoss states: play them from frame 0 on change")
E.note("glow: turquoise eyes, the brow disc, the pods' mouths, jet flames")

jobs, frame, sheets = E.jobs, E.frame, E.sheets
_ = (trans, hurt_flash)
