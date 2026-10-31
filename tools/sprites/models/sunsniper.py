"""sunsniper -- episode 3 sniper (box 24 x 40): a robed marksman automaton of the founders' vaults.

A slim figure in a sand-coloured hooded robe with a lapis hem, a gold sun mask with one turquoise eye in the hood's
shadow, a cape that stirs behind it, dark iron legs and a long brass rifle with a turquoise lens scope.

64 x 64 frames, anchor (32, 60). It patrols (move), takes aim for a second and fires one shot (attack: the rifle
level in every frame so the muzzle point holds; the engine draws the aim line), idle looks about, hurt jolts back.
Model space: x forward, y up, z towards the viewer (the right side, near, holds the grip).
"""
import math

from bake import Box, Capsule, Chamfer, Cylinder, Ellipsoid, Extrude, Lathe, Paint, Sphere, Union, material
from models._k2 import K2, Biped, bar_x, flash, spark
from models._k2_crew import TAU, assemble, crew_pose, hold2, march, world_of

E = K2("sunsniper", (64, 64), (32, 60), "robed marksman automaton (episode 3 sniper, faces right)", 3)

material("sunsniper_glint", ["white"], style="flat", prio=3.0, glow=True)
material("sunsniper_shade", ["outline", "brown:0", "brown:1"], bands=[0.0, 0.6])

BP = Biped(thigh=7.8, shin=7.6, ankle_h=2.0, upper=5.4, fore=5.2, hip_w=2.2, sh_w=3.8, sh_y=11.0, neck_y=12.8,
           hip_drop=0.6, sh_x=-0.2, sole=(-2.0, 3.6))
PY = BP.PELVIS_Y
GUN_L = 15.4
GRIP2 = 5.0


def head(eye="k2_turq"):
    hood = Ellipsoid(3.4, 3.8, 3.2).m("k2_cloth").at(-0.4, 2.6, 0)
    tip = Capsule((-2.4, 4.4, 0), (-4.8, 3.0, 0), 1.0).m("k2_cloth")
    shade = Ellipsoid(1.6, 2.6, 2.4).m("sunsniper_shade").at(2.4, 2.4, 0)
    mask = Union(Ellipsoid(1.0, 2.2, 1.8).m("k2_gold").at(2.8, 2.2, 0),
                 Sphere(0.8).m(eye).at(3.5, 2.8, 0.6))
    return Union(hood, tip, shade, mask)


def torso():
    chest = Chamfer(3.0, 4.6, 3.4, 1.4).m("k2_cloth").at(0, 7.4, 0)
    sash = Paint(Chamfer(3.05, 4.62, 3.45, 1.4).m("k2_cloth").at(0, 7.4, 0), Box(0.8, 6, 4).rot(0, 0, -35).at(0, 7.4, 0),
                 "k2_lapis")
    pouch = Box(1.0, 1.2, 0.9, r=0.3).m("k2_teak").at(1.4, 4.4, 3.2)
    return Union(chest, sash, pouch)


def robe(swing):
    prof = [(3.2, 1.2), (3.6, -1.0), (4.4, -5.0), (5.0, -8.6), (0.0, -8.6)]
    r = Lathe(prof).m("k2_cloth")
    r = Paint(r, Box(6, 0.7, 6).at(0, -8.0, 0), "k2_lapis")
    return r.rot(0, 0, -swing)


def cape(flap):
    c = Extrude([(-1.0, 12.0), (-3.0, 12.4), (-6.2 - flap, 2.0), (-5.4 - flap * 1.4, -2.0), (-2.6, -1.0)], 2.6, r=0.6)
    return c.m("k2_cloth")


def upper():
    return Capsule((0, -0.4, 0), (0, -BP.L_UPPER + 0.6, 0), 1.3).m("k2_cloth")


def fore():
    return Union(Capsule((0, 0, 0), (0, -BP.L_FORE + 1.2, 0), 1.0).m("k2_cloth"),
                 Sphere(1.0).m("k2_iron").at(0, -BP.L_FORE, 0))


def thigh():
    return Capsule((0, 0, 0), (0, -BP.L_THIGH + 1.0, 0), 1.3).m("k2_iron")


def shin():
    return Union(Sphere(1.2).m("k2_iron"), Capsule((0, -0.4, 0), (0, -BP.L_SHIN + 0.6, 0), 1.15).m("k2_iron"))


def boot():
    return Extrude([(-2.0, -2.0), (3.8, -2.0), (3.0, -0.6), (0.8, 0.8), (-1.8, 0.8)], 1.4, r=0.4).m("k2_teak")


def gun(recoil=0.0, glint=False):
    r = -recoil
    stock = Extrude([(-4.6, -1.0), (-0.6, 0.0), (-0.4, 1.2), (-3.8, 0.9)], 0.7, r=0.3).m("k2_teak").at(r, 0, 0)
    body = Chamfer(2.6, 0.9, 0.8, 0.3).m("k2_brass").at(1.6 + r, 0.5, 0)
    barrel = bar_x(0.5, 3.6, 15.0, y=0.7).m("k2_brass").at(r, 0, 0)
    tip = bar_x(0.75, 14.2, 15.4, y=0.7).m("k2_gold").at(r, 0, 0)
    scope = Union(bar_x(0.65, 0.2, 5.6, y=2.4).m("k2_brass_dk"),
                  Cylinder(0.75, 0.25).rot(0, 0, 90).at(5.8, 2.4, 0).m("sunsniper_glint" if glint else "k2_turq"))
    return Union(stock, body, barrel, tip, scope.at(r, 0, 0))


SH = {}


def shapes():
    if not SH:
        SH.update(torso=torso(), upper=upper(), fore=fore(), thigh=thigh(), shin=shin(), boot=boot())
    return SH


def pose(**kw):
    p = crew_pose(BP, eye="k2_turq", swing=0.0, flap=0.0, scope=False)
    p.update(kw)
    return p


def pieces(p):
    S = shapes()
    out = [(head(p["eye"]), "head", "head", 0, None, 0.0), (S["torso"], "spine", "torso", 0, None, 0.0),
           (robe(p["swing"]), "pelvis", "robe", 0, None, 0.0), (cape(p["flap"]), "spine", "cape", -1, None, -1.0)]
    for side, sh in (("l", -1), ("r", 0)):
        out += [(S["thigh"], f"hip_{side}", f"thigh_{side}", sh, None, 0.0),
                (S["shin"], f"kn_{side}", f"shin_{side}", sh, None, 0.0),
                (S["boot"], f"an_{side}", f"boot_{side}", sh, None, 0.0)]
    out += [(S["upper"], "sh_l", "upper_l", -1, None, 0.0), (S["fore"], "el_l", "fore_l", -1, None, 0.0)]
    if p["tool"] is not None:
        out.append((gun(p["recoil"], p["scope"]), "tool", "gun", 0, None, 0.0))
    out += [(S["upper"], "sh_r", "upper_r", 0, None, 0.0), (S["fore"], "el_r", "fore_r", 0, None, 0.0)]
    return out


def draw(p, **kw):
    ps, W = assemble(BP, p, pieces(p))
    return E.draw(ps, **kw)


def muzzle(p):
    return world_of(BP, p, "tool", (GUN_L + 0.2 - p["recoil"], 0.7, 0))


LOW = (2.2, 4.6, -32)
AIM = (1.4, 8.8, 0)


def move(i):
    m = march(BP, i, 8, 9.4, 3.0)
    p = pose(**m, swing=5 * math.sin(TAU * i / 8), flap=1.2 + 0.8 * math.sin(TAU * i / 4))
    gx, gy, ang = LOW
    return draw(hold2(BP, p, gx, gy, ang + 2 * math.cos(TAU * i / 8), GRIP2))


def idle(i):
    b = 0.5 - 0.5 * math.cos(TAU * i / 6)
    p = pose(pelvis_y=PY - 0.4 - 0.4 * b, spine=(0, 0, -1 - b), head=(0, [0, -10, -18, -10, 4, 10][i], 1 + b),
             flap=0.4 * b, eye="k2_turq" if i != 3 else "k2_turq_dim")
    gx, gy, ang = LOW
    return draw(hold2(BP, p, gx, gy - 0.3 * b, ang, GRIP2))


def aim_pose(i=0):
    b = math.sin(TAU * i / 8)
    p = pose(pelvis_y=PY - 0.8, spine=(0, 12, 1.8 + 0.4 * b), head=(0, 0, -3), foot_r=(3.6, 0, 0),
             foot_l=(-3.2, 0, 0), flap=0.6 + 0.3 * b, scope=i in (2, 3))
    return hold2(BP, p, *AIM, GRIP2)


def attack(i):
    """Aiming: the rifle level in every frame (the muzzle holds), breathing, the scope glints at 2-3."""
    return draw(aim_pose(i))


def hurt(i):
    k = [(-1.6, 18, 22), (-1.2, 13, 16), (-0.6, 7, 8), (-0.2, 3, 3)][i]
    p = pose(pelvis_x=k[0], pelvis_y=PY - 0.6, spine=(0, -8, k[1]), head=(0, 0, k[2]), foot_r=(4.0, 1.0, 16),
             foot_l=(-2.4, 0, 0), swing=k[1] * 0.4, flap=2.0, eye="k2_turq_dim")
    spr = draw(hold2(BP, p, LOW[0], LOW[1] + 1.0, LOW[2] + 20, GRIP2))
    if i == 0:
        flash(spr)
    if i < 2:
        spark(spr, 34 - i, 22 + i, 2 - i)
    return spr


E.anim("move", 14, "loop", 8, move, "patrol, rifle low, the robe and cape swing")
E.anim("attack", 8, "loop", 8, attack, "aiming: the rifle level in every frame, breathing, the scope glints")
E.anim("idle", 8, "loop", 6, idle, "looks about")
E.anim("hurt", 14, "loop", 4, hurt, "jolted back")
E.point("muzzle", *muzzle(aim_pose(0)), "the rifle's muzzle while aiming (attack, every frame)")
E.note("glow: the mask's turquoise eye, the scope lens")

jobs, frame, sheets = E.jobs, E.frame, E.sheets
