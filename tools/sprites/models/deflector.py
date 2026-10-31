"""deflector -- episode 4 mirror walker (box 24 x 40): a clockwork guard of the Hollow Crown carrying a tall gilded
looking-glass before it. Plain shots from the front glance back off the glass (the engine throws them back);
charged shots, the lancer, the mortar and the arc go through.

The crews' cracked porcelain mask with violet eye slits under a crested brass morion, a tarnished breastplate over a
crimson doublet, navy breeches, and an oval mirror in a heavy gilded frame held in both hands, its glass dark violet
with a moving sheen.

64 x 64 frames, anchor (32, 60). move = a careful walk behind the glass; attack = the glass thrust forward with a
glint running across it (shown when a shot glances off); idle = the sheen drifts; hurt = jolted back.
Model space: x forward, y up, z towards the viewer; the glass is turned a little towards the viewer.
"""
import math

from bake import Box, Capsule, Chamfer, Ellipsoid, Extrude, Paint, Sphere, Union, material, rot, trans
from models._k2 import K2, flash, spark
from models._k2_crew import TAU, crew_pose, march, reach
from models._k2_crown import BP, PY, base_pieces, draw_with, limbs, mask, near_arm

E = K2("deflector", (64, 64), (32, 60), "clockwork guard with a looking-glass (episode 4 mirror walker, faces right)",
       4)

material("deflector_glass", ["purple:1", "violet:2", "blue:3", "violet:4", "ice:6", "white"], style="glass",
         bands=[-0.3, 0.1, 0.45, 0.75], spec=0.92)
material("deflector_sheen", ["ice:6", "ice:7", "white"], style="flat", prio=2.4, glow=True)

L = limbs("k2_crimson")
GLASS = (6.2, 1.4)      # glass centre in spine space


def head(p):
    m = mask(p["eye"])
    helm = Union(Ellipsoid(3.2, 2.0, 3.0).m("k2_tarnish").at(-0.2, 4.8, 0),
                 Ellipsoid(4.6, 0.5, 3.6).m("k2_tarnish").rot(0, 0, -12).at(0.0, 3.6, 0),
                 Extrude([(-2.6, 5.4), (2.2, 5.4), (1.0, 8.0), (-2.0, 8.2)], 0.4, r=0.2).m("k2_tarnish"))
    return Union(m, helm)


def torso():
    doublet = Chamfer(3.3, 4.6, 3.9, 1.4).m("k2_crimson").at(0, 7.6, 0)
    plate = Ellipsoid(3.4, 4.0, 3.6).m("k2_tarnish").at(0.8, 8.2, 0)
    ridge = Box(0.4, 3.6, 0.5).m("k2_tarnish").at(4.0, 8.2, 0)
    belt = Chamfer(3.5, 0.7, 4.0, 0.3).m("k2_timber").at(0, 3.6, 0)
    return Union(doublet, plate, ridge, belt)


def pelvis():
    return Chamfer(2.8, 1.8, 3.5, 0.8).m("k2_navy").at(0, -0.4, 0)


def glass(sheen=None):
    g = Ellipsoid(0.7, 9.4, 5.8).m("deflector_glass")
    if sheen is not None:
        g = Paint(g, Box(1.2, 1.4, 9).rot(55, 0, 0).at(0.5, sheen, 0), "deflector_sheen")
    pts = [(0.0, 9.6 * math.sin(t), 6.0 * math.cos(t)) for t in (TAU * k / 18 for k in range(19))]
    frame = Union(*[Capsule(a, b, 0.9) for a, b in zip(pts, pts[1:])]).m("k2_gold")
    crest = Union(Sphere(1.4).at(0.2, 10.4, 0), Sphere(0.9).at(0.2, -10.2, 0)).m("k2_gold")
    gem = Sphere(0.7).m("k2_echo").at(0.8, 10.4, 0)
    return Union(g, frame, crest, gem)


TORSO, PELVIS = torso(), pelvis()


def pose(**kw):
    p = crew_pose(BP, eye="k2_echo", key=0.0, push=0.0, sheen=None)
    p.update(kw)
    return p


def glass_M(p):
    return trans(GLASS[0] + p["push"], GLASS[1], 0.6) @ rot(0, -40, 0)


def pieces(p):
    out = base_pieces(p, head(p), TORSO, PELVIS, L)
    out += near_arm(L)
    out += [(glass(p["sheen"]), "spine", "glass", 0, glass_M(p), 1.5)]
    return out


def arms(p):
    gx, gy = GLASS[0] + p["push"] - 1.6, GLASS[1]
    p = reach(BP, p, "l", gx, gy + 3.0, bend=-1.0, rx=10)
    return reach(BP, p, "r", gx, gy - 2.6, bend=-1.0, rx=-8)


def move(i):
    m = march(BP, i, 8, 8.4, 2.6, sway=3.0)
    p = pose(**m, key=45.0 * i, sheen=-6.0 + 12.0 * ((i % 8) / 8))
    return draw_with(E, arms(p), pieces(p))


def idle(i):
    b = 0.5 - 0.5 * math.cos(TAU * i / 6)
    p = pose(pelvis_y=PY - 0.4 - 0.4 * b, spine=(0, 0, -1 - b), key=30.0 * i, sheen=-7.0 + 14.0 * i / 6,
             eye="k2_echo" if i % 3 else "k2_echo_dim")
    return draw_with(E, arms(p), pieces(p))


ATTACK = [(0.0, -8.0, 0), (1.6, -4.0, 4), (2.4, 0.0, 6), (2.4, 4.0, 6), (1.6, 8.0, 4), (0.6, None, 2)]


def attack(i):
    push, sheen, lean = ATTACK[i]
    p = pose(pelvis_y=PY - 0.6, spine=(0, 6, lean), foot_r=(3.8, 0, 0), foot_l=(-3.0, 0, 0), push=push,
             sheen=sheen, key=30.0 * i)
    spr = draw_with(E, arms(p), pieces(p))
    if i in (2, 3):
        x, y = E.px(9 + push, 22 - 4 * (i - 2))
        spark(spr, x, y, 2 - (i - 2), hot="ice:7", cold="violet:5")
    return spr


def hurt(i):
    k = [(-1.6, 16, 18), (-1.2, 12, 12), (-0.6, 6, 6), (-0.2, 2, 2)][i]
    p = pose(pelvis_x=k[0], pelvis_y=PY - 0.6, spine=(0, -6, k[1]), head=(0, 0, k[2]), foot_r=(4.0, 1.0, 16),
             foot_l=(-2.4, 0, 0), eye="k2_echo_dim", push=-0.6)
    spr = draw_with(E, arms(p), pieces(p))
    if i == 0:
        flash(spr)
    if i < 2:
        spark(spr, 34 - i, 20 + i, 2 - i, hot="magenta:6", cold="violet:5")
    return spr


E.anim("move", 12, "loop", 8, move, "a careful walk behind the glass, the sheen drifts")
E.anim("attack", 14, "once", 6, attack, "the glass thrust forward, a glint runs across it (a shot glances off)")
E.anim("idle", 8, "loop", 6, idle, "the sheen drifts, the key turns")
E.anim("hurt", 14, "loop", 4, hurt, "jolted back")
E.note("anchor = bottom centre of the box (feet on the ground line); the glass is its front")
E.note("glow: the violet eye slits, the frame's gem, the sheen")

jobs, frame, sheets = E.jobs, E.frame, E.sheets
