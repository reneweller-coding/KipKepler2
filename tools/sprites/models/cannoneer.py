"""cannoneer -- episode 4 heavy (box 40 x 50): a hulking ironclad gun-deck automaton of the Hollow Crown with a
mortar on its shoulder, possessed by the Echo.

A barrel-chested iron body with brass hoops and a crimson sash, huge arms with brass gauntlets, a small head with the
crews' cracked porcelain mask under a navy knit cap, a stubby mortar on its near shoulder and a smouldering linstock
in its near hand; a wind-up key the size of an anchor turns in its back.

96 x 96 frames, anchor (48, 92). attack = the 0.5 s wind-up (braces, tips the mortar up, puts the linstock to the
touch hole) and the BOOM at frame 6 (the engine lobs its shell at 0.5 s from `muzzle`); move = a heavy stomp;
idle = breathing steam, the key turns; hurt = jolted.
Model space: x forward, y up, z towards the viewer (the near side carries the mortar and the linstock).
"""
import math

from bake import Box, Capsule, Chamfer, Cylinder, Ellipsoid, Extrude, Part, Sphere, Torus, Union, material, rot, trans
from models._k2 import K2, Biped, flash, puff, spark
from models._k2_crew import TAU, assemble, crew_pose, march, reach, world_of
from models._k2_crown import key, mask

E = K2("cannoneer", (96, 96), (48, 92), "ironclad mortar automaton (episode 4 heavy, faces right)", 4)

BP = Biped(thigh=9.4, shin=9.0, ankle_h=3.0, upper=7.6, fore=7.4, hip_w=4.4, sh_w=7.8, sh_y=15.4, neck_y=17.0,
           hip_drop=0.8, sh_x=-0.4, sole=(-3.6, 5.6))
PY = BP.PELVIS_Y
MORTAR = (-0.6, 19.6)      # the mortar's trunnion in spine space


def head(p):
    m = mask(p["eye"])
    cap = Union(Ellipsoid(3.1, 2.0, 3.0).m("k2_navy").at(-0.2, 5.0, 0), Torus(2.9, 0.6).at(-0.1, 4.2, 0).m("k2_navy"))
    return Union(m, cap)


def torso():
    chest = Ellipsoid(8.0, 9.6, 8.0).m("k2_iron").at(0.4, 9.6, 0)
    hoops = Union(*[Torus(7.6 - abs(y - 9.6) * 0.25, 0.8).at(0.4, y, 0) for y in (4.0, 9.6, 15.0)]).m("k2_tarnish")
    sash = Box(1.0, 10.4, 8.4).rot(0, 0, -34).at(0.6, 9.6, 0).m("k2_crimson")
    rivets = Union(*[Sphere(0.6).at(7.6, y, z) for y in (6.6, 12.6) for z in (-2.4, 2.4)]).m("k2_tarnish")
    collar = Cylinder(4.0, 1.0, rr=0.5).m("k2_tarnish").at(0, 18.6, 0)
    return Union(chest, hoops, sash, rivets, collar)


def pelvis():
    return Chamfer(5.6, 2.6, 6.0, 1.0).m("k2_iron").at(0, -0.6, 0)


def upper():
    return Union(Capsule((0, -0.4, 0), (0, -BP.L_UPPER + 0.8, 0), 2.6).m("k2_iron"),
                 Ellipsoid(4.0, 3.0, 4.0).m("k2_tarnish").at(0, 0.6, 0))


def fore():
    return Union(Capsule((0, 0, 0), (0, -BP.L_FORE + 1.6, 0), 2.2).m("k2_iron"),
                 Cylinder(2.8, 2.0, rr=0.8).m("k2_tarnish").at(0, -BP.L_FORE + 2.0, 0),
                 Sphere(2.4).m("k2_tarnish").at(0, -BP.L_FORE, 0))


def thigh():
    return Capsule((0, 0, 0), (0, -BP.L_THIGH + 1.4, 0), 3.0).m("k2_navy")


def shin():
    return Union(Sphere(2.6).m("k2_tarnish"), Capsule((0, -0.6, 0), (0, -BP.L_SHIN + 0.8, 0), 2.5).m("k2_iron"))


def boot():
    return Extrude([(-3.6, -3.0), (6.0, -3.0), (5.6, -0.6), (2.0, 1.6), (-3.4, 1.6)], 3.0, r=0.8).m("k2_timber")


def mortar(tilt, hot=False):
    """Built along +x from the trunnion, tipped up by `tilt` degrees."""
    barrel = Cylinder(3.6, 4.6, rr=1.0).rot(0, 0, -90).m("k2_iron").at(3.2, 0, 0)
    bands = Union(*[Torus(3.7, 0.7).rot(0, 0, 90).at(x, 0, 0) for x in (0.4, 4.0, 7.6)]).m("k2_tarnish")
    mouth = Union(Torus(3.4, 1.0).rot(0, 0, 90).at(8.2, 0, 0).m("k2_tarnish"),
                  Cylinder(2.6, 0.3).rot(0, 0, 90).at(8.5, 0, 0).m("k2_echo" if hot else "k2_timber"))
    breech = Sphere(3.4).m("k2_iron").at(-1.2, 0, 0)
    touch = Sphere(0.6).m("k2_amber" if hot else "k2_tarnish").at(-1.0, 3.2, 0)
    yoke = Box(1.2, 3.0, 4.4, r=0.4).m("k2_timber").at(0, -2.6, 0)
    return Union(barrel, bands, mouth, breech, touch, yoke).rot(0, 0, tilt)


def linstock(lit=True):
    staff = Capsule((0, -3.0, 0), (0, 9.0, 0), 0.5).m("k2_timber")
    fork = Union(Capsule((0, 9.0, 0), (1.0, 10.6, 0), 0.35), Capsule((0, 9.0, 0), (-1.0, 10.6, 0), 0.35)).m("k2_tarnish")
    match = Sphere(0.8).m("k2_amber" if lit else "k2_amber_dim").at(1.0, 11.0, 0)
    return Union(staff, fork, match)


SH = {}


def shapes():
    if not SH:
        SH.update(torso=torso(), pelvis=pelvis(), upper=upper(), fore=fore(), thigh=thigh(), shin=shin(), boot=boot())
    return SH


def pose(**kw):
    p = crew_pose(BP, eye="k2_echo", key=0.0, tilt=10.0, hot=False, lit=True, stick=0.0)
    p.update(kw)
    return p


def M_mortar():
    return trans(MORTAR[0], MORTAR[1], 5.2)


def pieces(p):
    S = shapes()
    out = [(head(p), "head", "head", 0, None, 0.0), (S["torso"], "spine", "torso", 0, None, 0.0),
           (key(p["key"]).scale(2.0), "spine", "key", -1, trans(-7.6, 10.4, 0), 0.0),
           (S["pelvis"], "pelvis", "pelvis", 0, None, 0.0)]
    for side, sh in (("l", -1), ("r", 0)):
        out += [(S["thigh"], f"hip_{side}", f"thigh_{side}", sh, None, 0.0),
                (S["shin"], f"kn_{side}", f"shin_{side}", sh, None, 0.0),
                (S["boot"], f"an_{side}", f"boot_{side}", sh, None, 0.0)]
    out += [(S["upper"], "sh_l", "upper_l", -1, None, 0.0), (S["fore"], "el_l", "fore_l", -1, None, 0.0),
            (mortar(p["tilt"], p["hot"]), "spine", "mortar", 0, M_mortar(), 1.0),
            (S["upper"], "sh_r", "upper_r", 0, None, 0.0), (S["fore"], "el_r", "fore_r", 0, None, 0.0),
            (linstock(p["lit"]), "wr_r", "linstock", 0, rot(0, 0, 180 + p["stick"]), 0.5)]
    return out


def arms(p, near):
    tx = MORTAR[0] + 5.0 * math.cos(math.radians(p["tilt"]))
    ty = MORTAR[1] + 5.0 * math.sin(math.radians(p["tilt"])) - 2.0
    p = reach(BP, p, "l", tx, ty, bend=-1.0, rx=10)
    return reach(BP, p, "r", *near, bend=-1.0, rx=-8)


def draw(p, **kw):
    ps, W = assemble(BP, p, pieces(p))
    return E.draw(ps, **kw)


def muzzle(p):
    return world_of(BP, p, "spine", (9.0, 0, 0), M=M_mortar() @ rot(0, 0, p["tilt"]))


def move(i):
    m = march(BP, i, 8, 11.0, 3.0, sway=3.0, bob=1.0)
    ph = TAU * i / 8
    p = pose(**m, key=45.0 * i, tilt=10 + 3 * math.sin(ph), stick=-20)
    return draw(arms(p, (4.0 + 2 * math.cos(ph), 1.0)))


def idle(i):
    b = 0.5 - 0.5 * math.cos(TAU * i / 8)
    p = pose(pelvis_y=PY - 0.6 - 0.8 * b, spine=(0, 0, -1 - 2 * b), key=22.5 * i, stick=-20,
             eye="k2_echo" if i % 4 < 3 else "k2_echo_dim", lit=i % 2 == 0)
    spr = draw(arms(p, (4.4, 1.0 - 0.6 * b)))
    if i in (2, 3, 4):
        x, y = E.px(4.0, 44.0)
        puff(spr, x - (i - 2), y - 2 * (i - 2), 1 + (i == 3), ("grey:7", "grey:6", "grey:5"))
    return spr


ATTACK = [  # tilt, near hand (spine space), stick angle, lean, hot
    (10, (4.4, 1.0), -20, 0, False), (22, (2.0, 8.0), 10, -2, False), (34, (-2.0, 14.0), 30, -4, False),
    (40, (-4.0, 18.0), 40, -5, False), (42, (-4.4, 19.6), 46, -6, True), (42, (-4.4, 19.6), 46, -6, True),
    (36, (2.0, 8.0), 0, 6, True)]


def attack(i):
    """Braces, tips the mortar up and puts the linstock to the touch hole (0-5), BOOM at 6."""
    tilt, near, stick, lean, hot = ATTACK[i]
    p = pose(pelvis_y=PY - 1.0, spine=(0, 8, lean), foot_r=(5.0, 0, 0), foot_l=(-4.6, 0, 0), tilt=tilt, hot=hot,
             stick=stick, key=30.0 * i)
    spr = draw(arms(p, near))
    px, py = E.px(*muzzle(p))
    if i in (4, 5):
        x, y = E.px(*world_of(BP, p, "spine", (-1.0, 3.6, 0), M=M_mortar() @ rot(0, 0, tilt)))
        spark(spr, x, y - 1, 1 + (i == 5), hot="yellow:7", cold="orange:5")
    if i == 6:
        for k, (dx, dy, r) in enumerate(((1, -1, 3), (4, -3, 2), (-1, -4, 2), (5, 1, 1))):
            puff(spr, px + dx, py + dy, r, ("grey:6", "grey:5", "violet:4"))
        for d in range(3):
            spr.put(px + d, py - d, "rose:7", glow=True)
            spr.put(px + d + 1, py - d, "magenta:6", glow=True)
    return spr


def hurt(i):
    k = [(-2.0, 12, 14), (-1.2, 7, 8), (-0.4, 3, 3)][i]
    p = pose(pelvis_x=k[0], pelvis_y=PY - 0.8, spine=(0, -6, k[1]), head=(0, 0, k[2]), foot_r=(5.0, 1.4, 14),
             foot_l=(-3.6, 0, 0), eye="k2_echo_dim", tilt=0, stick=-40, lit=False)
    spr = draw(arms(p, (3.0, 2.0)))
    if i == 0:
        flash(spr)
    if i < 2:
        x, y = E.px(6, 40)
        spark(spr, x - 3 * i, y + 2 * i, 2 - i, hot="magenta:6", cold="violet:5")
    return spr


E.anim("move", 10, "loop", 8, move, "a heavy stomp, the mortar rocks, the key turns")
E.anim("attack", 12, "once", 7, attack, "braces, tips the mortar up, linstock to the touch hole (0-5), BOOM at 6")
E.anim("idle", 8, "loop", 8, idle, "breathing steam, the key turns, the match smoulders")
E.anim("hurt", 12, "once", 3, hurt, "jolted")
_p = pose(pelvis_y=PY - 1.0, spine=(0, 8, -6), foot_r=(5.0, 0, 0), foot_l=(-4.6, 0, 0), tilt=42)
E.point("muzzle", *muzzle(_p), "the mortar's mouth at the shot (attack 5-6)")
E.note("anchor = bottom centre of the box (boots on the ground line)")
E.note("glow: the violet eye slits, the mortar's mouth at the shot, the match")

jobs, frame, sheets = E.jobs, E.frame, E.sheets
_ = Part
