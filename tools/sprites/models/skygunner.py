"""skygunner -- episode 1 shooter (box 22 x 40): a sky-pirate gunner automaton of the Hollow Crown's Nimbus crews.

A brass head with one big amber goggle lens under a black tricorn with a brass edge, a red lacquered coat with long
tails and brass buttons, iron legs in tall boots, and a blunderbuss whose brass barrel flares into a wide bell.

64 x 64 frames, anchor (32, 60). It patrols (move), shoulders the blunderbuss and fires (attack: the shot leaves at
0.45 s, frame 4), looks about (idle), is jolted back (hurt).
Model space: x forward, y up, z towards the viewer (the right side, near, holds the grip).
"""
import math

from bake import Box, Capsule, Chamfer, Cone, Ellipsoid, Extrude, Paint, Sphere, Union, material
from models._k2 import K2, Biped, bar_x, flash, spark
from models._k2_crew import TAU, assemble, crew_pose, hold2, march, muzzle_flash, smoke, world_of

E = K2("skygunner", (64, 64), (32, 60), "sky-pirate gunner automaton (episode 1 shooter, faces right)", 1)

material("skygunner_glint", ["white"], style="flat", prio=3.0, glow=True)
material("skygunner_hat", ["outline", "slate:1", "slate:2", "violet:2", "slate:3"], bands=[-0.4, 0.0, 0.4, 0.75])

BP = Biped(thigh=7.6, shin=7.4, ankle_h=2.2, upper=5.4, fore=5.2, hip_w=2.4, sh_w=4.2, sh_y=10.8, neck_y=12.6,
           hip_drop=0.6, sh_x=-0.2, sole=(-2.2, 3.8))
PY = BP.PELVIS_Y
GUN_L = 12.6        # grip to the bell's mouth
GRIP2 = 4.4


def head(p):
    skull = Ellipsoid(3.0, 3.2, 2.9).m("k2_brass").at(0.4, 2.2, 0)
    jaw = Chamfer(2.0, 1.0, 2.0, 0.5).m("k2_brass_dk").at(1.0, 0.0, 0)
    lens = Union(Sphere(1.9).m("k2_iron").at(2.4, 2.6, 1.2), Sphere(1.45).m("k2_amber").at(3.0, 2.7, 1.3))
    if p["glint"] is not None:
        lens = Paint(lens, Box(0.8, 0.8, 0.8).at(3.3, 3.2 + p["glint"], 1.6), "skygunner_glint")
    crown = Ellipsoid(3.2, 1.9, 3.0).m("skygunner_hat").at(-0.2, 5.6, 0)
    brim = Extrude([(5.4, 0.0), (-2.6, 4.6), (-4.6, 0.0), (-2.6, -4.6)], 0.42, r=0.3).rot(90, 0, 0)
    brim = brim.m("skygunner_hat").at(0.0, 4.6, 0)
    edge = Union(Box(3.4, 0.4, 0.4, r=0.2).rot(0, 32, 22).at(2.4, 5.1, 2.0),
                 Box(3.4, 0.4, 0.4, r=0.2).rot(0, -32, 22).at(2.4, 5.1, -2.0)).m("k2_brass")
    return Union(skull, jaw, lens, crown, brim, edge)


def torso():
    coat = Chamfer(3.3, 4.4, 3.9, 1.4).m("k2_red").at(0.0, 7.6, 0)
    lapel = Extrude([(2.6, 11.4), (3.8, 10.6), (3.6, 5.0), (2.6, 4.4)], 2.9, r=0.4).m("k2_canvas")
    buttons = Union(*[Sphere(0.55).m("k2_brass").at(3.7, 9.6 - 1.7 * k, 1.4) for k in range(3)])
    belt = Chamfer(3.5, 0.75, 4.0, 0.3).m("k2_teak").at(0.1, 4.0, 0)
    buckle = Box(0.5, 0.65, 0.9).m("k2_brass").at(3.6, 4.0, 0.6)
    collar = Chamfer(2.5, 1.0, 3.0, 0.5).m("k2_red").at(-0.2, 12.0, 0)
    epaulette = Union(Ellipsoid(1.8, 0.7, 1.8).m("k2_brass").at(-0.2, 11.4, 4.0),
                      Ellipsoid(1.8, 0.7, 1.8).m("k2_brass").at(-0.2, 11.4, -4.0))
    return Union(coat, lapel, buttons, belt, buckle, collar, epaulette)


def tails(swing):
    """The coat's skirt: hangs from the waist behind the hips to the knees, swings back as it walks."""
    s = Extrude([(-3.4, 2.4), (2.8, 2.4), (1.4, -7.0), (-1.6, -9.4), (-4.8, -8.0)], 3.6, r=0.6).m("k2_red")
    trim = Extrude([(1.2, -6.4), (-1.6, -8.8), (-4.8, -7.4), (-4.9, -8.4), (-1.6, -9.9), (1.3, -7.2)], 3.7, r=0.3)
    return Union(s, trim.m("k2_brass_dk")).rot(0, 0, -swing).at(-0.6, 0, 0)


def pelvis():
    return Chamfer(2.7, 1.8, 3.4, 0.8).m("k2_iron").at(0, -0.4, 0)


def upper():
    return Capsule((0, -0.4, 0), (0, -BP.L_UPPER + 0.6, 0), 1.35).m("k2_red")


def fore():
    cuff = Chamfer(1.45, 0.8, 1.45, 0.3).m("k2_brass").at(0, -BP.L_FORE + 1.8, 0)
    return Union(Capsule((0, 0, 0), (0, -BP.L_FORE + 1.2, 0), 1.05).m("k2_red"), cuff,
                 Sphere(1.15).m("k2_iron").at(0, -BP.L_FORE, 0))


def thigh():
    return Capsule((0, 0, 0), (0, -BP.L_THIGH + 1.0, 0), 1.55).m("k2_iron")


def shin():
    return Union(Sphere(1.35).m("k2_brass"),
                 Chamfer(1.6, BP.L_SHIN / 2 - 0.4, 1.5, 0.6).m("k2_teak").at(0, -BP.L_SHIN / 2 - 0.4, 0),
                 Chamfer(1.9, 0.9, 1.8, 0.4).m("k2_teak").at(0.3, -0.9, 0))


def boot():
    return Extrude([(-2.2, -2.2), (4.0, -2.2), (3.4, -0.8), (1.0, 0.9), (-1.8, 0.9)], 1.6, r=0.4).m("k2_teak")


def gun(recoil=0.0, hot=False):
    r = -recoil
    stock = Extrude([(-5.0, -0.9), (-0.6, 0.0), (-0.4, 1.4), (-4.0, 1.0)], 0.75, r=0.3).m("k2_teak").at(r, 0, 0)
    body = Chamfer(2.6, 1.0, 0.85, 0.4).m("k2_teak").at(1.6 + r, 0.5, 0)
    barrel = bar_x(0.85, 3.4, 9.6, y=0.9).m("k2_brass").at(r, 0, 0)
    bell = Cone(0.9, 2.1, 1.6).rot(0, 0, -90).at(11.0 + r, 0.9, 0).m("k2_brass")
    mouth = Cone(0.4, 1.4, 0.3).rot(0, 0, -90).at(12.4 + r, 0.9, 0).m("k2_amber" if hot else "k2_iron")
    bands = Union(*[Box(0.3, 1.05, 1.05).at(x + r, 0.9, 0) for x in (4.6, 7.4)]).m("k2_brass_dk")
    hammer = Box(0.5, 0.8, 0.35, r=0.15).rot(0, 0, -25).at(0.6 + r, 1.8, 0).m("k2_iron")
    return Union(stock, body, barrel, bell, mouth, bands, hammer)


SH = {}


def shapes():
    if not SH:
        SH.update(torso=torso(), pelvis=pelvis(), upper=upper(), fore=fore(), thigh=thigh(), shin=shin(),
                  boot=boot())
    return SH


def pose(**kw):
    p = crew_pose(BP, swing=0.0)
    p.update(kw)
    return p


def pieces(p):
    S = shapes()
    out = [(head(p), "head", "head", 0, None, 0.0), (S["torso"], "spine", "torso", 0, None, 0.0),
           (S["pelvis"], "pelvis", "pelvis", 0, None, 0.0),
           (tails(p["swing"]), "pelvis", "tails", 0, None, -0.5)]
    for side, sh in (("l", -1), ("r", 0)):
        out += [(S["thigh"], f"hip_{side}", f"thigh_{side}", sh, None, 0.0),
                (S["shin"], f"kn_{side}", f"shin_{side}", sh, None, 0.0),
                (S["boot"], f"an_{side}", f"boot_{side}", sh, None, 0.0)]
    out += [(S["upper"], "sh_l", "upper_l", -1, None, 0.0), (S["fore"], "el_l", "fore_l", -1, None, 0.0)]
    if p["tool"] is not None:
        out.append((gun(p["recoil"], p["hot"]), "tool", "gun", 0, None, 0.0))
    out += [(S["upper"], "sh_r", "upper_r", 0, None, 0.0), (S["fore"], "el_r", "fore_r", 0, None, 0.0)]
    return out


def draw(p, **kw):
    ps, W = assemble(BP, p, pieces(p))
    return E.draw(ps, **kw)


def muzzle(p):
    return world_of(BP, p, "tool", (GUN_L + 0.2 - p["recoil"], 0.9, 0))


LOW = (2.4, 4.6, -26)
AIM = (1.6, 8.4, 0)


def move(i):
    m = march(BP, i, 8, 9.0, 3.0)
    p = pose(**m, swing=6 + 6 * math.sin(TAU * i / 4))
    gx, gy, ang = LOW
    return draw(hold2(BP, p, gx, gy, ang + 3 * math.cos(TAU * i / 8), GRIP2))


def idle(i):
    b = 0.5 - 0.5 * math.cos(TAU * i / 6)
    p = pose(pelvis_y=PY - 0.4 - 0.4 * b, spine=(0, 0, -1 - b), head=(0, [0, -10, -16, -10, 4, 8][i], 1 + b),
             glint={1: 0.6, 2: -0.4}.get(i), swing=2 * b)
    gx, gy, ang = LOW
    return draw(hold2(BP, p, gx, gy - 0.3 * b, ang, GRIP2))


ATTACK = [(0.0, 0, 0.0, 0, 0), (0.4, 2, 0.0, 0, 0), (0.8, 3, 0.0, 0, 0), (1.0, 3, 0.0, 1, 0),
          (1.0, 7, 2.0, 1, 2), (1.0, 5, 1.0, 0, 1), (1.0, 3, 0.3, 0, 3), (1.0, 3, 0.0, 0, 0)]


def attack(i):
    """Shoulder the blunderbuss (0-3), fire at 4 (the engine shoots at 0.45 s), smoke, hold."""
    u, lean, rec, hot, fx = ATTACK[i]
    g = [LOW[k] + (AIM[k] - LOW[k]) * u for k in range(3)]
    p = pose(pelvis_y=PY - 0.7, pelvis_x=-0.3 * lean / 3, spine=(0, 10 * u, lean * 0.6), head=(0, 0, -2 * u),
             foot_r=(3.4, 0, 0), foot_l=(-3.0, 0, 0), recoil=rec, hot=bool(hot), swing=lean)
    p = hold2(BP, p, g[0] - rec * 0.5, g[1], g[2], GRIP2)
    spr = draw(p)
    px, py = E.px(*muzzle(p))
    if fx == 2:
        muzzle_flash(spr, px, py, 2)
    elif fx == 1:
        smoke(spr, px + 2, py - 1, 2)
    elif fx == 3:
        smoke(spr, px + 3, py - 3, 1)
    return spr


def hurt(i):
    k = [(-1.6, 18, 22), (-1.2, 13, 16), (-0.6, 7, 8), (-0.2, 3, 3)][i]
    p = pose(pelvis_x=k[0], pelvis_y=PY - 0.6, spine=(0, -8, k[1]), head=(0, 0, k[2]), foot_r=(4.0, 1.0, 16),
             foot_l=(-2.4, 0, 0), swing=k[1] * 0.6)
    spr = draw(hold2(BP, p, LOW[0], LOW[1] + 1.0, LOW[2] + 20, GRIP2))
    if i == 0:
        flash(spr)
    if i < 2:
        spark(spr, 34 - i, 22 + i, 2 - i)
    return spr


E.anim("move", 14, "loop", 8, move, "patrol march, blunderbuss at low ready, coat tails swinging")
E.anim("attack", 10, "loop", 8, attack, "shoulder (0-3), FIRE at 4 (0.45 s), smoke, hold")
E.anim("idle", 8, "loop", 6, idle, "looks about, the goggle glints")
E.anim("hurt", 14, "loop", 4, hurt, "jolted back")

_aim = hold2(BP, pose(pelvis_y=PY - 0.7, spine=(0, 10, 1.8), head=(0, 0, -2), foot_r=(3.4, 0, 0),
                      foot_l=(-3.0, 0, 0)), *AIM, GRIP2)
E.point("muzzle", *muzzle(_aim), "the blunderbuss bell, shouldered (attack 3-7)")
E.note("glow: the amber goggle, the bell's mouth when hot")

jobs, frame, sheets = E.jobs, E.frame, E.sheets
