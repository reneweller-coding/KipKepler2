"""musketeer -- episode 4 shooter (box 24 x 42): a clockwork musketeer of the Hollow Crown, possessed by the Echo.

The crews' cracked porcelain mask with violet eye slits under a broad-brimmed navy hat with a crimson plume, a long
navy coat with gold trim, cuffs and tails, a leather bandolier, and a long musket with a bayonet.

64 x 64 frames, anchor (32, 60). It marches (move), shoulders the musket and fires (attack, one-shot: the shot
leaves at frame 4, 0.45 s), the head tilts and the plume nods (idle), is jolted back (hurt).
Model space: x forward, y up, z towards the viewer (the right side, near, holds the grip).
"""
import math

from bake import Box, Capsule, Chamfer, Cylinder, Ellipsoid, Extrude, Paint, Sphere, Union
from models._k2 import K2, bar_x, flash, spark
from models._k2_crew import TAU, crew_pose, hold2, march, smoke, world_of
from models._k2_crown import BP, PY, base_pieces, draw_with, flash_violet, limbs, mask, near_arm

E = K2("musketeer", (64, 64), (32, 60), "clockwork musketeer of the Hollow Crown (episode 4 shooter, faces right)", 4)

L = limbs("k2_navy")
GUN_L = 16.0
GRIP2 = 4.8


def head(p):
    m = mask(p["eye"])
    brim = Cylinder(5.0, 0.35, rr=0.3).m("k2_navy").rot(0, 0, 6).at(0.2, 4.8, 0)
    crown = Ellipsoid(2.8, 1.8, 2.8).m("k2_navy").at(-0.2, 6.0, 0)
    band = Cylinder(2.9, 0.4).m("k2_tarnish").at(-0.2, 5.4, 0)
    nod = p["plume"]
    plume = Union(Capsule((-1.4, 6.4, 1.6), (-4.4, 8.6 + nod, 2.2), 1.0), Capsule((-4.4, 8.6 + nod, 2.2),
                                                                                (-6.6, 7.0 + nod * 1.4, 2.4), 0.8))
    return Union(m, brim, crown, band, plume.m("k2_crimson"))


def torso():
    coat = Chamfer(3.3, 4.6, 3.9, 1.4).m("k2_navy").at(0, 7.6, 0)
    trim = Union(Box(0.4, 4.4, 1.4).at(3.4, 7.4, 1.4), Box(3.4, 0.4, 4.0).at(0, 3.4, 0)).m("k2_tarnish")
    sash = Box(0.6, 6.4, 4.2).rot(0, 0, -40).at(0.4, 7.6, 0).m("k2_timber")
    buckle = Box(0.5, 0.6, 0.6).m("k2_tarnish").at(2.6, 9.6, 3.4)
    collar = Chamfer(2.4, 0.9, 3.0, 0.5).m("k2_crimson").at(-0.2, 12.0, 0)
    return Union(coat, trim, Paint(sash, Box(1, 1, 5).at(0.4, 7.6, 0), "k2_tarnish"), buckle, collar)


def tails(swing):
    s = Extrude([(-3.4, 2.4), (2.8, 2.4), (1.4, -7.4), (-1.6, -9.6), (-4.8, -8.2)], 3.6, r=0.6).m("k2_navy")
    trim = Extrude([(1.4, -6.8), (-1.6, -9.0), (-4.8, -7.6), (-4.9, -8.6), (-1.6, -10.1), (1.5, -7.6)], 3.7, r=0.3)
    return Union(s, trim.m("k2_tarnish")).rot(0, 0, -swing).at(-0.6, 0, 0)


def pelvis():
    return Chamfer(2.7, 1.8, 3.4, 0.8).m("k2_navy").at(0, -0.4, 0)


def gun(recoil=0.0):
    r = -recoil
    stock = Extrude([(-5.0, -1.0), (-0.4, 0.0), (-0.4, 1.3), (-4.2, 0.9)], 0.7, r=0.3).m("k2_timber").at(r, 0, 0)
    body = Chamfer(3.6, 0.8, 0.7, 0.3).m("k2_timber").at(2.6 + r, 0.5, 0)
    barrel = bar_x(0.45, 5.0, 14.0, y=0.9).m("k2_tarnish").at(r, 0, 0)
    bayonet = Extrude([(14.0, 0.5), (16.6, 0.9), (14.0, 1.4)], 0.25, r=0.1).m("k2_bone").at(r, 0, 0)
    lock = Box(0.7, 0.6, 0.4, r=0.15).m("k2_tarnish").at(0.6 + r, 1.4, 0)
    return Union(stock, body, barrel, bayonet, lock)


TORSO, PELVIS = torso(), pelvis()


def pose(**kw):
    p = crew_pose(BP, eye="k2_echo", plume=0.0, swing=0.0, key=0.0)
    p.update(kw)
    return p


def pieces(p):
    out = base_pieces(p, head(p), TORSO, PELVIS, L, extra_back=[(tails(p["swing"]), "pelvis", "tails", 0, None,
                                                                 -0.5)])
    if p["tool"] is not None:
        out.append((gun(p["recoil"]), "tool", "gun", 0, None, 0.0))
    return out + near_arm(L)


def muzzle(p):
    return world_of(BP, p, "tool", (14.2 - p["recoil"], 0.9, 0))


LOW = (2.4, 4.6, -40)
AIM = (1.6, 8.6, 0)


def move(i):
    m = march(BP, i, 8, 9.4, 3.0)
    p = pose(**m, swing=6 + 6 * math.sin(TAU * i / 4), plume=0.6 * math.sin(TAU * i / 4), key=45.0 * i)
    return draw_with(E, hold2(BP, p, *LOW[:2], LOW[2] + 3 * math.cos(TAU * i / 8), GRIP2), pieces(p))


def idle(i):
    b = 0.5 - 0.5 * math.cos(TAU * i / 8)
    p = pose(pelvis_y=PY - 0.4 - 0.4 * b, spine=(0, 0, -1 - b), head=(-4 * b, 0, 1 + b), plume=0.8 * b,
             key=22.5 * i, eye="k2_echo" if i % 4 < 3 else "k2_echo_dim", swing=2 * b)
    return draw_with(E, hold2(BP, p, LOW[0], LOW[1] - 0.3 * b, LOW[2], GRIP2), pieces(p))


ATTACK = [(0.0, 0, 0.0, 0), (0.4, 2, 0.0, 0), (0.8, 3, 0.0, 0), (1.0, 3, 0.0, 0),
          (1.0, 7, 1.8, 2), (1.0, 5, 1.0, 1), (1.0, 3, 0.3, 3), (1.0, 3, 0.0, 0)]


def attack(i):
    """Shoulder the musket (0-3), fire at 4 (the engine shoots at 0.45 s), smoke, hold."""
    u, lean, rec, fx = ATTACK[i]
    g = [LOW[k] + (AIM[k] - LOW[k]) * u for k in range(3)]
    p = pose(pelvis_y=PY - 0.7, pelvis_x=-0.3 * lean / 3, spine=(0, 10 * u, lean * 0.6), head=(0, 0, -2 * u),
             foot_r=(3.4, 0, 0), foot_l=(-3.0, 0, 0), recoil=rec, swing=lean, plume=-0.4 * lean / 3, key=20.0 * i)
    p = hold2(BP, p, g[0] - rec * 0.5, g[1], g[2], GRIP2)
    spr = draw_with(E, p, pieces(p))
    px, py = E.px(*muzzle(p))
    if fx == 2:
        flash_violet(spr, px, py, 2)
    elif fx == 1:
        smoke(spr, px + 2, py - 1, 2, ("violet:6", "violet:5", "purple:4"))
    elif fx == 3:
        smoke(spr, px + 3, py - 3, 1, ("violet:6", "violet:5", "purple:4"))
    return spr


def hurt(i):
    k = [(-1.6, 18, 22), (-1.0, 11, 12), (-0.4, 4, 4)][i]
    p = pose(pelvis_x=k[0], pelvis_y=PY - 0.6, spine=(0, -8, k[1]), head=(0, 0, k[2]), foot_r=(4.0, 1.0, 16),
             foot_l=(-2.4, 0, 0), swing=k[1] * 0.6, plume=1.4, eye="k2_echo_dim")
    spr = draw_with(E, hold2(BP, p, LOW[0], LOW[1] + 1.0, LOW[2] + 20, GRIP2), pieces(p))
    if i == 0:
        flash(spr)
    if i < 2:
        spark(spr, 34 - i, 22 + i, 2 - i, hot="magenta:6", cold="violet:5")
    return spr


E.anim("move", 12, "loop", 8, move, "marching, musket at low ready, coat tails and plume swinging")
E.anim("attack", 10, "once", 8, attack, "shoulder (0-3), FIRE at 4 (0.45 s), smoke, hold")
E.anim("idle", 8, "loop", 8, idle, "the head tilts, the plume nods, the key turns")
E.anim("hurt", 12, "once", 3, hurt, "jolted back")

_aim = hold2(BP, pose(pelvis_y=PY - 0.7, spine=(0, 10, 1.8), head=(0, 0, -2), foot_r=(3.4, 0, 0),
                      foot_l=(-3.0, 0, 0)), *AIM, GRIP2)
E.point("muzzle", *muzzle(_aim), "the musket's mouth, shouldered (attack 3-7)")
E.note("glow: the violet eye slits and the mask's crack (the Echo), the muzzle flash")

jobs, frame, sheets = E.jobs, E.frame, E.sheets
_ = Sphere
