"""tombguard -- episode 3 walker (box 30 x 36): a sandstone guardian of the founders' vaults behind a tall shield.

A broad stone automaton with a calm carved face mask and turquoise eyes under a striped lapis-and-gold headcloth, a
gold collar, a kilt of gold plates, and a tall rectangular shield with a sun emblem held before it (its front
blocks shots, engine side); a sickle sword in the other hand.

64 x 64 frames, anchor (32, 60). move = a heavy march behind the shield, idle = the eyes glow and the sword hand
rests, attack = raises the sickle over the shield and chops (one-shot), hurt = jolted back.
Model space: x forward, y up, z towards the viewer (the right side, near, holds the sword; the far arm the shield).
"""
import math

from bake import Box, Capsule, Chamfer, Ellipsoid, Extrude, Paint, Sphere, Torus, Union, material, rot, trans
from models._k2 import K2, Biped, flash, spark
from models._k2_crew import TAU, assemble, crew_pose, march, reach

E = K2("tombguard", (64, 64), (32, 60), "sandstone vault guardian with a shield (episode 3 walker, faces right)", 3)

BP = Biped(thigh=6.6, shin=6.2, ankle_h=2.2, upper=5.0, fore=5.0, hip_w=3.2, sh_w=5.6, sh_y=10.4, neck_y=11.8,
           hip_drop=0.6, sh_x=-0.4, sole=(-2.4, 4.2))
PY = BP.PELVIS_Y
SHIELD = (6.6, 0.8)        # shield centre in spine space


def head(eye="k2_turq"):
    face = Chamfer(2.6, 3.2, 2.6, 1.0).m("k2_stone").at(0.8, 2.6, 0)
    eyes = Union(Box(0.4, 0.45, 0.8).at(3.4, 3.4, 1.2), Box(0.4, 0.45, 0.8).at(3.4, 3.4, -1.2)).m(eye)
    cloth = Extrude([(-3.6, 6.6), (2.6, 6.6), (3.4, 4.6), (2.6, 3.0), (-1.0, 2.4), (-2.0, -2.6), (-4.6, -2.0)], 3.4,
                    r=0.5).m("k2_lapis")
    cloth = Paint(cloth, Union(*[Box(6, 0.45, 4).at(0, y, 0) for y in (5.2, 3.4, 1.6, -0.2, -2.0)]), "k2_gold")
    beard = Capsule((2.8, 0.2, 0), (3.2, -1.6, 0), 0.6).m("k2_gold")
    return Union(face, eyes, cloth, beard)


def torso():
    chest = Chamfer(3.8, 4.8, 4.6, 1.4).m("k2_stone").at(0, 7.4, 0)
    collar = Torus(3.6, 1.0).at(0.2, 11.6, 0).m("k2_gold")
    bands = Union(Torus(4.0, 0.5).at(0, 3.0, 0), Box(0.5, 4.0, 4.7).at(3.7, 7.4, 0)).m("k2_lapis")
    return Union(chest, collar, bands)


def kilt():
    k = Extrude([(-4.0, 1.0), (4.4, 1.0), (4.8, -4.8), (-4.4, -4.8)], 4.4, r=0.5).m("k2_gold")
    return Paint(k, Union(*[Box(0.35, 6, 5).at(x, -2, 0) for x in (-2.4, 0.0, 2.4)]), "k2_brass_dk")


def upper():
    return Union(Capsule((0, -0.4, 0), (0, -BP.L_UPPER + 0.6, 0), 1.7).m("k2_stone"),
                 Ellipsoid(2.4, 1.8, 2.4).m("k2_gold").at(0, 0.2, 0))


def fore():
    return Union(Capsule((0, 0, 0), (0, -BP.L_FORE + 1.2, 0), 1.4).m("k2_stone"),
                 Torus(1.5, 0.45).at(0, -BP.L_FORE + 2.2, 0).m("k2_gold"),
                 Sphere(1.4).m("k2_stone").at(0, -BP.L_FORE, 0))


def thigh():
    return Capsule((0, 0, 0), (0, -BP.L_THIGH + 1.0, 0), 2.0).m("k2_stone")


def shin():
    return Union(Sphere(1.8).m("k2_stone"), Capsule((0, -0.6, 0), (0, -BP.L_SHIN + 0.6, 0), 1.7).m("k2_stone"),
                 Torus(1.8, 0.4).at(0, -BP.L_SHIN + 1.6, 0).m("k2_gold"))


def boot():
    return Extrude([(-2.4, -2.2), (4.4, -2.2), (3.8, -0.4), (1.2, 1.0), (-2.2, 1.0)], 2.0, r=0.5).m("k2_stone")


def shield():
    board = Chamfer(1.0, 9.6, 5.4, 0.6).m("k2_stone")
    rim = Union(Box(1.1, 9.8, 0.6).at(0, 0, 5.2), Box(1.1, 9.8, 0.6).at(0, 0, -5.2), Box(1.1, 0.6, 5.6).at(0, 9.4, 0),
                Box(1.1, 0.6, 5.6).at(0, -9.4, 0)).m("k2_gold")
    sun = Union(Sphere(2.4).m("k2_gold").at(0.8, 2.0, 0), *[Capsule((0.9, 2.0 + 3.0 * math.sin(a), 3.0 * math.cos(a)),
                                                                     (0.9, 2.0 + 4.4 * math.sin(a), 4.4 * math.cos(a)),
                                                                     0.4).m("k2_gold")
                                                             for a in (math.radians(30 * k) for k in range(12))])
    stripes = Union(*[Box(1.05, 0.5, 5.3).at(0.05, y, 0) for y in (-4.0, -6.0)]).m("k2_lapis")
    return Union(board, rim, sun, stripes)


def sword():
    grip = Capsule((0, -1.4, 0), (0, 1.4, 0), 0.6).m("k2_lapis")
    guard = Box(1.2, 0.4, 0.8, r=0.2).m("k2_gold").at(0, 1.6, 0)
    blade = Extrude([(-0.6, 1.8), (0.8, 1.8), (1.2, 6.0), (3.6, 9.4), (4.6, 8.8), (2.4, 5.6), (0.6, 5.2)], 0.35,
                    r=0.15).m("k2_brass")
    return Union(grip, guard, blade)


SH = {}


def shapes():
    if not SH:
        SH.update(torso=torso(), kilt=kilt(), upper=upper(), fore=fore(), thigh=thigh(), shin=shin(), boot=boot(),
                  shield=shield(), sword=sword())
    return SH


def pose(**kw):
    p = crew_pose(BP, eye="k2_turq", sword=(0.0, 0.0, 0.0), shield_dx=0.0)
    p.update(kw)
    return p


def arm_pose(p, hand):
    """The shield arm on the shield's grip, the sword hand at `hand` (spine space)."""
    p = reach(BP, p, "l", SHIELD[0] - 1.6 + p["shield_dx"], SHIELD[1] + 1.0, bend=-1.0, rx=10)
    return reach(BP, p, "r", hand[0], hand[1], bend=-1.0, rx=-8)


def pieces(p):
    S = shapes()
    sx, sy, sa = p["sword"]
    out = [(head(p["eye"]), "head", "head", 0, None, 0.0), (S["torso"], "spine", "torso", 0, None, 0.0),
           (S["kilt"], "pelvis", "kilt", 0, None, 0.0)]
    for side, sh in (("l", -1), ("r", 0)):
        out += [(S["thigh"], f"hip_{side}", f"thigh_{side}", sh, None, 0.0),
                (S["shin"], f"kn_{side}", f"shin_{side}", sh, None, 0.0),
                (S["boot"], f"an_{side}", f"boot_{side}", sh, None, 0.0)]
    out += [(S["upper"], "sh_l", "upper_l", -1, None, 0.0), (S["fore"], "el_l", "fore_l", -1, None, 0.0),
            (S["upper"], "sh_r", "upper_r", 0, None, 0.0), (S["fore"], "el_r", "fore_r", 0, None, 0.0),
            (S["sword"], "wr_r", "sword", 0, rot(0, 0, sa), 0.0),
            (S["shield"], "spine", "shield", 0, trans(SHIELD[0] + p["shield_dx"], SHIELD[1], 0.6) @ rot(0, -38, 0),
             1.0)]
    return out


def draw(p, **kw):
    ps, W = assemble(BP, p, pieces(p))
    return E.draw(ps, **kw)


def move(i):
    m = march(BP, i, 8, 7.6, 2.2, sway=3.0, bob=0.6)
    p = pose(**m, sword=(0, 0, 70 + 6 * math.sin(TAU * i / 8)))
    return draw(arm_pose(p, (1.0 - 0.6 * math.cos(TAU * i / 8), -2.0)))


def idle(i):
    b = 0.5 - 0.5 * math.cos(TAU * i / 8)
    p = pose(pelvis_y=PY - 0.4 - 0.4 * b, spine=(0, 0, -b), head=(0, 6 * math.sin(TAU * i / 8), 0),
             eye="k2_turq" if i % 4 < 3 else "k2_turq_dim", sword=(0, 0, 70))
    return draw(arm_pose(p, (0.6, -2.0 - 0.3 * b)))


ATTACK = [  # sword hand (spine space), sword angle, shield push, lean
    ((0.6, -2.0), 70, 0.0, 0), ((-1.4, 9.0), 150, -0.6, -4), ((-2.0, 13.4), 190, -1.0, -8),
    ((5.0, 9.0), 260, 0.4, 6), ((6.4, 3.0), 290, 0.8, 10), ((3.0, 0.0), 120, 0.2, 4)]


def attack(i):
    hand, sa, sdx, lean = ATTACK[i]
    p = pose(pelvis_y=PY - 0.7, spine=(0, 6, lean), foot_r=(3.6, 0, 0), foot_l=(-3.0, 0, 0), sword=(0, 0, sa),
             shield_dx=sdx)
    spr = draw(arm_pose(p, hand))
    if i == 4:
        x, y = E.px(13, 14)
        spark(spr, x, y, 2)
    return spr


def hurt(i):
    k = [(-1.6, 14, 14), (-1.0, 9, 9), (-0.4, 4, 4)][i]
    p = pose(pelvis_x=k[0], pelvis_y=PY - 0.6, spine=(0, -6, k[1]), head=(0, 0, k[2]), foot_r=(4.0, 1.0, 14),
             foot_l=(-2.4, 0, 0), eye="k2_turq_dim", sword=(0, 0, 90), shield_dx=-0.8)
    spr = draw(arm_pose(p, (0.0, -1.0)))
    if i == 0:
        flash(spr)
    if i < 2:
        spark(spr, 36 - i, 24 + i, 2 - i)
    return spr


E.anim("move", 10, "loop", 8, move, "a heavy march behind the shield")
E.anim("idle", 8, "loop", 8, idle, "the eyes glow, the head turns")
E.anim("attack", 12, "once", 6, attack, "raises the sickle over the shield (0-2), chops at 3-4, recovers")
E.anim("hurt", 12, "once", 3, hurt, "jolted back")
E.note("anchor = bottom centre of the box (feet on the ground line); the shield is its front armour")
E.note("glow: the turquoise eyes")

jobs, frame, sheets = E.jobs, E.frame, E.sheets
