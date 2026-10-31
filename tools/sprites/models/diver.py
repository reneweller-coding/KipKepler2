"""diver -- episode 2 shooter (box 26 x 38): a pirate deep-diver automaton in a brass suit gone green with the sea.

A round brass helmet with a big glowing front porthole and two side ports, a bolted collar, a barrel-chested suit
of verdigris plates, an air hose from the helmet to a tank on its back, heavy weighted boots and a harpoon gun with
a barbed head and a coil of line.

64 x 64 frames, anchor (32, 60). It plods along (move), shoulders the harpoon gun and fires (attack, one-shot: the
harpoon leaves at frame 4, 0.45 s), the helmet looks about (idle), is jolted back (hurt).
Model space: x forward, y up, z towards the viewer (the right side, near, holds the grip).
"""
import math

from bake import Box, Capsule, Chamfer, Cylinder, Ellipsoid, Extrude, Part, Sphere, Torus, Union, material, rot
from models._k2 import K2, Biped, bar_x, flash, spark
from models._k2_crew import TAU, assemble, crew_pose, hold2, march, smoke, world_of

E = K2("diver", (64, 64), (32, 60), "pirate deep-diver automaton (episode 2 shooter, faces right)", 2)

material("diver_glint", ["white"], style="flat", prio=3.0, glow=True)

BP = Biped(thigh=6.6, shin=6.4, ankle_h=2.6, upper=4.8, fore=4.8, hip_w=2.9, sh_w=5.0, sh_y=10.0, neck_y=11.4,
           hip_drop=0.6, sh_x=-0.4, sole=(-2.6, 4.2))
PY = BP.PELVIS_Y
GUN_L = 13.0
GRIP2 = 4.2


def helmet(glow="k2_biolum"):
    dome = Sphere(4.6).m("k2_brass").at(0.2, 2.6, 0)
    port = Union(Torus(2.0, 0.6).rot(0, 0, 90).at(4.4, 2.8, 0.8).m("k2_brass_dk"),
                 Sphere(1.9).m(glow).at(3.6, 2.8, 0.8))
    side = Union(Torus(1.2, 0.45).rot(90, 0, 0).at(0.6, 2.8, 4.4).m("k2_brass_dk"),
                 Sphere(1.0).m("k2_glass").at(0.6, 2.8, 4.0))
    grill = Union(*[Box(0.25, 1.6, 0.25).at(4.9, 2.8, 0.8 + dz) for dz in (-0.9, 0.0, 0.9)]).m("k2_iron")
    collar = Cylinder(4.0, 0.9, rr=0.4).m("k2_verdigris").at(0, -1.4, 0)
    bolts = Union(*[Sphere(0.5).at(3.8 * math.cos(a), -1.0, 3.8 * math.sin(a)) for a in (0.3, 1.2, 2.1, -0.6)])
    valve = Cylinder(0.7, 0.8).m("k2_brass_dk").at(-0.4, 7.4, 0)
    return Union(dome, port, side, grill, collar, bolts.m("k2_brass"), valve)


def torso():
    chest = Ellipsoid(4.8, 5.6, 5.0).m("k2_verdigris").at(0.0, 7.0, 0)
    plate = Chamfer(1.4, 3.0, 3.4, 0.8).m("k2_brass").at(3.8, 7.4, 0)
    weights = Union(*[Box(1.0, 1.4, 1.2, r=0.3).at(3.6, 2.8, z) for z in (-2.4, 0.0, 2.4)]).m("k2_iron")
    belt = Torus(4.4, 0.7).at(0, 3.2, 0).m("k2_teak")
    tank = Union(Cylinder(2.2, 4.6, rr=1.0).m("k2_brass").at(-5.4, 7.6, 0),
                 Torus(2.3, 0.4).at(-5.4, 10.0, 0).m("k2_brass_dk"))
    return Union(chest, plate, weights, belt, tank)


def hose():
    pts = [(-5.4, 12.4, 0.4), (-5.6, 15.0, 0.8), (-4.2, 17.2, 1.4), (-2.6, 18.0, 1.8)]
    return Union(*[Capsule(a, b, 0.7) for a, b in zip(pts, pts[1:])]).m("k2_iron")


def pelvis():
    return Chamfer(3.2, 1.8, 3.8, 0.8).m("k2_verdigris").at(0, -0.4, 0)


def upper():
    return Capsule((0, -0.4, 0), (0, -BP.L_UPPER + 0.6, 0), 1.7).m("k2_verdigris")


def fore():
    return Union(Capsule((0, 0, 0), (0, -BP.L_FORE + 1.2, 0), 1.45).m("k2_verdigris"),
                 Torus(1.4, 0.4).at(0, -BP.L_FORE + 2.0, 0).m("k2_brass"),
                 Sphere(1.5).m("k2_teak").at(0, -BP.L_FORE, 0))


def thigh():
    return Capsule((0, 0, 0), (0, -BP.L_THIGH + 1.0, 0), 1.9).m("k2_verdigris")


def shin():
    return Union(Sphere(1.7).m("k2_brass"),
                 Capsule((0, -0.6, 0), (0, -BP.L_SHIN + 0.6, 0), 1.75).m("k2_verdigris"))


def boot():
    b = Extrude([(-2.6, -2.6), (4.4, -2.6), (4.2, -0.8), (2.0, 1.2), (-2.4, 1.2)], 2.2, r=0.6).m("k2_iron")
    return Union(b, Box(3.2, 0.5, 2.3, r=0.2).m("k2_brass").at(0.8, -0.6, 0))


def gun(recoil=0.0, loaded=True):
    r = -recoil
    stock = Extrude([(-4.0, -1.0), (-0.4, 0.0), (-0.4, 1.4), (-3.4, 1.0)], 0.8, r=0.3).m("k2_teak").at(r, 0, 0)
    tube = bar_x(1.0, -0.6, 8.6, y=0.9).m("k2_brass").at(r, 0, 0)
    bands = Union(*[Torus(1.05, 0.3).rot(0, 0, 90).at(x + r, 0.9, 0) for x in (1.0, 5.0, 8.4)]).m("k2_brass_dk")
    coil = Torus(1.2, 0.45).rot(90, 0, 0).at(2.6 + r, -0.8, 0.6).m("k2_rope")
    out = [stock, tube, bands, coil]
    if loaded:
        shaft = bar_x(0.35, 8.6, 11.8, y=0.9).m("k2_iron").at(r, 0, 0)
        head = Extrude([(11.6, 0.0), (13.4, 0.9), (11.6, 1.8), (12.2, 0.9)], 0.35, r=0.1).m("k2_iron").at(r, 0, 0)
        out += [shaft, head]
    return Union(*out)


SH = {}


def shapes():
    if not SH:
        SH.update(torso=torso(), hose=hose(), pelvis=pelvis(), upper=upper(), fore=fore(), thigh=thigh(),
                  shin=shin(), boot=boot())
    return SH


def pose(**kw):
    p = crew_pose(BP, port="k2_biolum", loaded=True)
    p.update(kw)
    return p


def pieces(p):
    S = shapes()
    out = [(helmet(p["port"]), "head", "helmet", 0, None, 0.0), (S["torso"], "spine", "torso", 0, None, 0.0),
           (S["hose"], "spine", "hose", -1, None, 0.0), (S["pelvis"], "pelvis", "pelvis", 0, None, 0.0)]
    for side, sh in (("l", -1), ("r", 0)):
        out += [(S["thigh"], f"hip_{side}", f"thigh_{side}", sh, None, 0.0),
                (S["shin"], f"kn_{side}", f"shin_{side}", sh, None, 0.0),
                (S["boot"], f"an_{side}", f"boot_{side}", sh, None, 0.0)]
    out += [(S["upper"], "sh_l", "upper_l", -1, None, 0.0), (S["fore"], "el_l", "fore_l", -1, None, 0.0)]
    if p["tool"] is not None:
        out.append((gun(p["recoil"], p["loaded"]), "tool", "gun", 0, None, 0.0))
    out += [(S["upper"], "sh_r", "upper_r", 0, None, 0.0), (S["fore"], "el_r", "fore_r", 0, None, 0.0)]
    return out


def draw(p, **kw):
    ps, W = assemble(BP, p, pieces(p))
    return E.draw(ps, **kw)


def muzzle(p):
    return world_of(BP, p, "tool", (GUN_L - p["recoil"], 0.9, 0))


LOW = (2.6, 3.8, -22)
AIM = (2.0, 7.6, 0)


def move(i):
    m = march(BP, i, 8, 7.4, 2.4, sway=4.0, bob=0.7)
    p = pose(**m)
    gx, gy, ang = LOW
    return draw(hold2(BP, p, gx, gy, ang + 3 * math.cos(TAU * i / 8), GRIP2))


def idle(i):
    b = 0.5 - 0.5 * math.cos(TAU * i / 8)
    p = pose(pelvis_y=PY - 0.4 - 0.5 * b, spine=(0, 0, -1 - b), head=(0, [0, -8, -16, -16, -8, 6, 12, 6][i], b),
             port="k2_biolum" if i % 4 else "k2_biolum_dim")
    gx, gy, ang = LOW
    return draw(hold2(BP, p, gx, gy - 0.3 * b, ang, GRIP2))


ATTACK = [(0.0, 0, 0.0, 1), (0.4, 2, 0.0, 1), (0.8, 3, 0.0, 1), (1.0, 3, 0.0, 1),
          (1.0, 7, 1.8, 0), (1.0, 5, 1.0, 0), (1.0, 3, 0.3, 0), (1.0, 3, 0.0, 0)]


def attack(i):
    """Shoulder the harpoon gun (0-3), fire at 4 (the engine shoots at 0.45 s), the empty gun held."""
    u, lean, rec, loaded = ATTACK[i]
    g = [LOW[k] + (AIM[k] - LOW[k]) * u for k in range(3)]
    p = pose(pelvis_y=PY - 0.7, pelvis_x=-0.3 * lean / 3, spine=(0, 10 * u, lean * 0.6), head=(0, 0, -2 * u),
             foot_r=(3.4, 0, 0), foot_l=(-3.0, 0, 0), recoil=rec, loaded=bool(loaded))
    p = hold2(BP, p, g[0] - rec * 0.5, g[1], g[2], GRIP2)
    spr = draw(p)
    px, py = E.px(*muzzle(p))
    if i == 4:
        for d in range(4):
            spr.put(px + d, py, "white" if d < 2 else "ice:6", glow=True)
        smoke(spr, px + 1, py - 2, 1, ("ice:7", "ice:6", "ice:5"))
    elif i == 5:
        smoke(spr, px + 2, py - 2, 1, ("ice:7", "ice:6", "ice:5"))
    return spr


def hurt(i):
    k = [(-1.6, 16, 18), (-1.0, 10, 10), (-0.4, 4, 4)][i]
    p = pose(pelvis_x=k[0], pelvis_y=PY - 0.6, spine=(0, -8, k[1]), head=(0, 0, k[2]), foot_r=(4.0, 1.0, 14),
             foot_l=(-2.4, 0, 0), port="k2_biolum_dim")
    spr = draw(hold2(BP, p, LOW[0], LOW[1] + 1.0, LOW[2] + 20, GRIP2))
    if i == 0:
        flash(spr)
    if i < 2:
        spark(spr, 34 - i, 24 + i, 2 - i)
    return spr


E.anim("move", 12, "loop", 8, move, "a heavy plod, harpoon gun at low ready")
E.anim("idle", 6, "loop", 8, idle, "the helmet turns, the porthole flickers")
E.anim("attack", 10, "once", 8, attack, "shoulder (0-3), FIRE at 4 (0.45 s), the empty gun held")
E.anim("hurt", 12, "once", 3, hurt, "jolted back")

_aim = hold2(BP, pose(pelvis_y=PY - 0.7, spine=(0, 10, 1.8), head=(0, 0, -2), foot_r=(3.4, 0, 0),
                      foot_l=(-3.0, 0, 0)), *AIM, GRIP2)
E.point("muzzle", *muzzle(_aim), "the harpoon gun's mouth, shouldered (attack 3-7)")
E.note("glow: the helmet's front porthole")

jobs, frame, sheets = E.jobs, E.frame, E.sheets
_ = (Part, rot)
