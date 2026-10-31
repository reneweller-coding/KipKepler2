"""riggerbot -- episode 4 platform rider (box 24 x 42): a clockwork rigger of the Hollow Crown that rides the moving
platforms and shoots, possessed by the Echo.

The crews' cracked porcelain mask with violet eye slits under a navy knit cap with a bone pompom and an eye patch, a leather vest over a crimson shirt,
a coil of rope over its shoulder, a brass hook for a far hand, a wooden peg for a near leg, and a flintlock pistol.

64 x 64 frames, anchor (32, 60). Poses: patrol (move, a peg-legged stomp), raise and fire the pistol (attack,
one-shot: the shot leaves at frame 4), idle (balancing, the key turns), hurt.
Model space: x forward, y up, z towards the viewer (the right side, near, holds the pistol and has the peg).
"""
import math

from bake import Box, Capsule, Chamfer, Ellipsoid, Extrude, Sphere, Torus, Union, rot
from models._k2 import K2, bar_x, flash, spark
from models._k2_crew import TAU, crew_pose, march, reach, smoke, world_of
from models._k2_crown import BP, PY, base_pieces, draw_with, flash_violet, limbs, mask, near_arm, peg

E = K2("riggerbot", (64, 64), (32, 60), "clockwork rigger of the Hollow Crown (episode 4 platform rider, faces right)",
       4)

L = limbs("k2_crimson")


def head(p):
    m = mask(p["eye"])
    cap = Union(Ellipsoid(3.1, 2.2, 3.0).m("k2_navy").at(-0.2, 5.0, 0),
                Capsule((-1.4, 6.4, 0), (-3.4, 7.4, 0), 0.8).m("k2_navy"),
                Sphere(1.2).m("k2_bone").at(-3.8, 7.8, 0))
    patch = Union(Box(0.4, 0.9, 1.0, r=0.2).at(3.6, 3.0, 1.1), Box(0.3, 0.3, 3.2).rot(0, 0, 30).at(1.4, 3.8, 0))
    return Union(m, cap, patch.m("k2_timber"))


def torso():
    shirt = Chamfer(3.6, 4.6, 4.2, 1.6).m("k2_crimson").at(0, 7.4, 0)
    vest = Union(Chamfer(3.7, 4.0, 4.3, 1.4).m("k2_timber").at(-0.6, 7.6, 0))
    open_ = Box(1.2, 4.0, 2.0).m("k2_crimson").at(3.4, 7.6, 0)
    belt = Chamfer(3.8, 0.7, 4.3, 0.3).m("k2_timber").at(0, 3.4, 0)
    coil = Torus(2.6, 0.75).rot(70, 0, 20).at(-1.0, 9.0, 3.6).m("k2_rope")
    return Union(shirt, vest, open_, belt, coil)


def pelvis():
    return Chamfer(2.9, 1.8, 3.6, 0.8).m("k2_navy").at(0, -0.4, 0)


def hook():
    return Union(Chamfer(1.1, 0.8, 1.1, 0.3).m("k2_tarnish").at(0, -0.6, 0),
                 Capsule((0, -1.0, 0), (0, -2.8, 0), 0.4).m("k2_tarnish"),
                 Capsule((0, -2.8, 0), (1.4, -3.8, 0), 0.4).m("k2_tarnish"),
                 Capsule((1.4, -3.8, 0), (2.0, -2.8, 0), 0.35).m("k2_tarnish"))


def pistol(recoil=0.0):
    r = -recoil
    grip = Extrude([(-1.6, -2.6), (-0.6, -2.8), (0.2, 0.0), (-1.0, 0.4)], 0.55, r=0.2).m("k2_timber")
    body = Chamfer(1.4, 0.7, 0.55, 0.3).m("k2_timber").at(0.6 + r, 0.3, 0)
    barrel = bar_x(0.5, 1.4, 6.2, y=0.5).m("k2_tarnish").at(r, 0, 0)
    lock = Box(0.5, 0.5, 0.35, r=0.15).m("k2_tarnish").at(-0.2 + r, 1.2, 0)
    return Union(grip.at(r, 0, 0), body, barrel, lock)


TORSO, PELVIS, HOOK, PEG = torso(), pelvis(), hook(), peg()


def pose(**kw):
    p = crew_pose(BP, eye="k2_echo", key=0.0, wr=0.0)
    p.update(kw)
    return p


def pistol_M(p):
    return rot(0, 0, -90 + p["wr"])      # along the forearm; wr > 0 tips the muzzle forward


def pieces(p):
    out = base_pieces(p, head(p), TORSO, PELVIS, L, near_shin=PEG)
    out += [(HOOK, "wr_l", "hook", -1, None, 0.0)]
    out += near_arm(L)
    out += [(pistol(p["recoil"]), "wr_r", "pistol", 0, pistol_M(p), 0.4)]
    return out


def muzzle(p):
    return world_of(BP, p, "wr_r", (6.4 - p["recoil"], 0.5, 0), M=pistol_M(p))


def arms(p, hand, far=(1.0, 2.0)):
    p = reach(BP, p, "l", *far, bend=-1.0, rx=8)
    return reach(BP, p, "r", *hand, bend=-1.0, rx=-6)


def move(i):
    m = march(BP, i, 8, 8.4, 2.6, sway=5.0, bob=0.8)
    ph = TAU * i / 8
    p = pose(**m, key=45.0 * i, wr=50.0)
    return draw_with(E, arms(p, (1.6 + 1.2 * math.cos(ph), -1.0), (-0.4 - 1.2 * math.cos(ph), -0.6)), pieces(p))


def idle(i):
    b = math.sin(TAU * i / 8)
    p = pose(pelvis_y=PY - 0.4, pelvis_x=0.4 * b, spine=(0, 0, -1 + 2 * b), head=(0, 0, -2 * b), key=22.5 * i,
             eye="k2_echo" if i % 4 < 3 else "k2_echo_dim", wr=50.0)
    return draw_with(E, arms(p, (2.0, -0.8), (0.6 - 0.6 * b, 1.6)), pieces(p))


ATTACK = [(0.0, 0, 0.0, 0), (0.4, 1, 0.0, 0), (0.8, 2, 0.0, 0), (1.0, 2, 0.0, 0),
          (1.0, 5, 1.2, 2), (1.0, 4, 0.6, 1), (1.0, 2, 0.2, 3), (1.0, 2, 0.0, 0)]


def attack(i):
    """Raises the pistol at arm's length (0-3), fires at 4 (0.45 s), smoke, hold."""
    u, lean, rec, fx = ATTACK[i]
    hx, hy = 2.0 + 7.0 * u - rec * 0.6, -0.8 + 9.0 * u
    p = pose(pelvis_y=PY - 0.6, spine=(0, 8 * u, lean * 0.5), head=(0, 0, -2 * u), foot_r=(3.4, 0, 0),
             foot_l=(-3.0, 0, 0), recoil=rec, key=20.0 * i, wr=50.0 * (1 - u))
    p = arms(p, (hx, hy), (-1.0, 3.0))
    spr = draw_with(E, p, pieces(p))
    px, py = E.px(*muzzle(p))
    if fx == 2:
        flash_violet(spr, px, py, 1)
    elif fx == 1:
        smoke(spr, px + 2, py - 1, 1, ("violet:6", "violet:5", "purple:4"))
    elif fx == 3:
        smoke(spr, px + 2, py - 3, 1, ("violet:6", "violet:5", "purple:4"))
    return spr


def hurt(i):
    k = [(-1.6, 18, 22), (-1.0, 11, 12), (-0.4, 4, 4)][i]
    p = pose(pelvis_x=k[0], pelvis_y=PY - 0.6, spine=(0, -8, k[1]), head=(0, 0, k[2]), foot_r=(4.0, 1.0, 16),
             foot_l=(-2.4, 0, 0), eye="k2_echo_dim", wr=70.0)
    spr = draw_with(E, arms(p, (0.4, 0.4), (-1.6, 3.0)), pieces(p))
    if i == 0:
        flash(spr)
    if i < 2:
        spark(spr, 34 - i, 22 + i, 2 - i, hot="magenta:6", cold="violet:5")
    return spr


E.anim("move", 12, "loop", 8, move, "patrol: a peg-legged stomp, the pistol low")
E.anim("attack", 10, "once", 8, attack, "raises the pistol (0-3), FIRE at 4 (0.45 s), smoke, hold")
E.anim("idle", 8, "loop", 8, idle, "balancing on the platform, the key turns")
E.anim("hurt", 12, "once", 3, hurt, "jolted back")

_aim = arms(pose(pelvis_y=PY - 0.6, spine=(0, 8, 1.0), head=(0, 0, -2), foot_r=(3.4, 0, 0), foot_l=(-3.0, 0, 0),
                 wr=0.0), (9.0, 8.2), (-1.0, 3.0))
E.point("muzzle", *muzzle(_aim), "the pistol's mouth at arm's length (attack 3-7)")
E.note("glow: the violet eye slits and the mask's crack (the Echo), the muzzle flash")

jobs, frame, sheets = E.jobs, E.frame, E.sheets
