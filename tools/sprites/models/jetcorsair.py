"""jetcorsair -- episode 4 gunship (box 26 x 36): a clockwork corsair of the Hollow Crown under a twin-rocket pack,
possessed by the Echo.

The crews' cracked porcelain mask with violet eye slits under a leather flying cap with brass goggles, a long
crimson scarf streaming back, a short navy jacket, a brass pack of two rockets burning violet, legs dangling, a long
pistol levelled in one hand.

64 x 64 frames, anchor (32, 54) = the box's bottom centre (the feet hang there; the flames reach below).
fly = hovering (the flames flicker, the scarf streams, legs swing), attack = a shot (recoil, muzzle flash),
hurt = knocked about. Model space: x forward, y up, z towards the viewer (the near hand holds the pistol).
"""
import math

from bake import Box, Capsule, Chamfer, Cone, Cylinder, Ellipsoid, Extrude, Sphere, Torus, Union, material, rot, trans
from models._k2 import K2, bar_x, chain, flash, spark
from models._k2_crew import TAU, crew_pose, reach, world_of
from models._k2_crown import BP, base_pieces, draw_with, flash_violet, limbs, mask, near_arm

E = K2("jetcorsair", (64, 64), (32, 54), "clockwork rocket corsair (episode 4 gunship, faces right)", 4, ground=False)

material("jetcorsair_flame", ["magenta:4", "rose:5", "rose:6", "white"], style="emit", bands=[0.25, 0.55, 0.85],
         line="magenta:2", line_lit="magenta:2", inner=False)

L = limbs("k2_navy")
LIFT = 1.4          # pelvis raised over the feet so the legs dangle


def head(p):
    m = mask(p["eye"])
    cap = Union(Ellipsoid(3.1, 2.4, 3.0).m("k2_timber").at(-0.4, 4.4, 0),
                Torus(1.1, 0.4).rot(0, 0, 90).at(1.4, 5.4, 1.4).m("k2_tarnish"),
                Torus(1.1, 0.4).rot(0, 0, 90).at(1.4, 5.4, -1.4).m("k2_tarnish"),
                Sphere(0.8).m("k2_amber").at(1.6, 5.4, 1.4), Sphere(0.8).m("k2_amber").at(1.6, 5.4, -1.4),
                Capsule((-1.6, 3.4, 2.6), (-1.4, 0.8, 2.6), 0.6).m("k2_timber"))
    return Union(m, cap)


def torso():
    jacket = Chamfer(3.3, 4.4, 3.9, 1.4).m("k2_navy").at(0, 7.6, 0)
    trim = Box(0.4, 4.2, 1.2).m("k2_tarnish").at(3.4, 7.6, 1.4)
    straps = Union(Box(0.4, 4.6, 4.2).rot(0, 0, 12).at(2.0, 8.0, 0)).m("k2_timber")
    belt = Chamfer(3.5, 0.7, 4.0, 0.3).m("k2_timber").at(0, 3.6, 0)
    return Union(jacket, trim, straps, belt)


def pack(flame=1.0, flick=0):
    tubes = []
    for z in (2.2, -2.2):
        tubes += [Cylinder(1.7, 4.4, rr=0.8).m("k2_tarnish").at(-4.6, 7.6, z),
                  Cone(1.7, 0.4, 1.8).m("k2_crimson").at(-4.6, 13.4, z),
                  Cone(1.0, 1.6, 0.8).m("k2_iron").at(-4.6, 2.6, z)]
    frame = Chamfer(1.0, 3.6, 3.4, 0.4).m("k2_timber").at(-3.2, 8.0, 0)
    flames = []
    if flame > 0:
        for z, k in ((2.2, 0), (-2.2, 1)):
            ln = 4.0 * flame + (1.2 if (flick + k) % 2 else 0.0)
            flames.append(Cone(1.2, 0.2, ln / 2).rot(180, 0, 0).at(-4.6, 1.8 - ln / 2, z).m("jetcorsair_flame"))
    return Union(*tubes, frame, *flames)


def pistol(recoil=0.0):
    r = -recoil
    grip = Extrude([(-1.6, -2.6), (-0.6, -2.8), (0.2, 0.0), (-1.0, 0.4)], 0.55, r=0.2).m("k2_timber").at(r, 0, 0)
    body = Chamfer(1.6, 0.7, 0.55, 0.3).m("k2_timber").at(0.8 + r, 0.3, 0)
    barrel = bar_x(0.5, 1.6, 8.4, y=0.5).m("k2_tarnish").at(r, 0, 0)
    return Union(grip, body, barrel)


def scarf(stream):
    pts = [(-0.6, 11.6, 0.0, 0.9)]
    for k in range(1, 6):
        pts.append((-0.6 - 2.0 * k, 11.6 + 0.4 * k + stream[1] * math.sin(stream[0] + k * 1.1), -0.8, 0.85 - 0.06 * k))
    return chain(pts, "k2_crimson")


TORSO = torso()
PELVIS = Chamfer(2.8, 1.8, 3.5, 0.8).m("k2_navy").at(0, -0.4, 0)


def pose(**kw):
    p = crew_pose(BP, eye="k2_echo", key=0.0, flame=1.0, flick=0, stream=(0.0, 0.6))
    p.update(kw)
    return p


def pistol_M():
    return rot(0, 0, -90)


def pieces(p):
    out = base_pieces(p, head(p), TORSO, PELVIS, L, extra_back=[
        (pack(p["flame"], p["flick"]), "spine", "pack", 0, None, -0.5),
        (scarf(p["stream"]), "spine", "scarf", -1, None, -1.0)])
    out += near_arm(L)
    out += [(pistol(p["recoil"]), "wr_r", "pistol", 0, pistol_M(), 0.4)]
    return out


def muzzle(p):
    return world_of(BP, p, "wr_r", (8.6 - p["recoil"], 0.5, 0), M=pistol_M())


def hover(i, n=8, **kw):
    ph = TAU * i / n
    b = math.sin(ph)
    p = pose(pelvis_y=BP.PELVIS_Y + LIFT + 0.6 * b, spine=(0, 0, -8), head=(0, 0, 4),
             foot_r=(1.6 + 1.0 * math.sin(ph + 0.6), 0.8 + 0.6 * b, -36), foot_l=(-1.4 + 1.0 * math.sin(ph), 1.2 + 0.6 * b,
                                                                             -40),
             key=45.0 * i, flick=i, stream=(ph, 0.8))
    p.update(kw)
    return p


def aim(p, u=1.0, recoil=0.0):
    p = reach(BP, p, "l", -0.8, 4.0, bend=-1.0, rx=8)
    return reach(BP, p, "r", 2.0 + 6.6 * u - recoil * 0.6, 1.0 + 7.0 * u, bend=-1.0, rx=-6)


def fly(i):
    p = aim(hover(i))
    return draw_with(E, p, pieces(p))


def attack(i):
    rec = [0.0, 1.4, 0.6, 0.0][i]
    p = aim(hover(i, 4, recoil=rec, spine=(0, 0, -8 + 4 * (rec > 0))), recoil=rec)
    spr = draw_with(E, p, pieces(p))
    px, py = E.px(*muzzle(p))
    if i == 1:
        flash_violet(spr, px, py, 2)
    return spr


def hurt(i):
    p = hover(0, flame=0.4, eye="k2_echo_dim", spine=(0, -10, [18, 10, 4][i]), head=(0, 0, [20, 10, 4][i]))
    p = aim(p, 0.3)
    spr = draw_with(E, p, pieces(p))
    if i == 0:
        flash(spr)
    if i < 2:
        spark(spr, 34 - i, 22 + i, 2 - i, hot="magenta:6", cold="violet:5")
    return spr


E.anim("fly", 12, "loop", 8, fly, "hovering: the flames flicker, the scarf streams, legs swing")
E.anim("attack", 14, "once", 4, attack, "a shot: recoil and flash at 1")
E.anim("hurt", 12, "once", 3, hurt, "knocked about, the flames sputter")
_p = aim(hover(0))
E.point("muzzle", *muzzle(_p), "the pistol's mouth (fly and attack)")
_tx, _ty = world_of(BP, _p, "spine", (-4.6, 1.8, 0))
E.point("thruster", _tx, _ty, "the rocket nozzles")
E.note("anchor = the box's bottom centre (the feet hang there; the flames reach below)")
E.note("glow: the violet eye slits, the goggles, the rocket flames")

jobs, frame, sheets = E.jobs, E.frame, E.sheets
_ = trans
