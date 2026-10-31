"""THE ECHO -- the final boss of part 2 (sheet 160 x 160, anchor = bottom centre of its 68 x 84 box).

The last piece of the Gloam, woken in Captain Vesper Quill's flagship: it wears the face every clockwork crewman of
the Hollow Crown wears, a giant cracked porcelain mask with burning violet eyes, crowned by the Hollow Crown itself
(a ring of tarnished gold points tipped with violet crystals), a mantle of torn crimson sails flowing beneath it,
two floating brass gauntlets at its sides, and the Gloam's magenta-white core blazing through the crack. In the
attack the mask splits along the crack and the core bursts out.

Designed frontally: x to the right, y up, z towards the viewer; the whole figure is turned a little to the right
(TURN) so it faces right like every sheet. Lengths in target pixels; the origin is the anchor. It fights like the
Gloam of part 1 (World::stepBoss kind 4).
"""
import math

from bake import (Box, Capsule, Chamfer, Cone, Ellipsoid, Intersect, Lathe, Paint, Part, Sphere, Torus, Union,
                  bipyramid, material, rot)
from models._k2 import K2, TAU, chain, sparkle

E = K2("echo", (160, 160), (80, 132), "THE ECHO, the last piece of the Gloam in the Hollow Crown (faces right)", 4,
       ground=False)

material("echo_mantle", ["outline", "purple:1", "crimson:1", "crimson:2", "red:3"], bands=[-0.45, -0.05, 0.4, 0.8],
         line="purple:1")
material("echo_edge", ["purple:2", "violet:4", "violet:5", "ice:6"], style="emit", bands=[0.2, 0.5, 0.8], prio=1.8,
         inner=False)
material("echo_core", ["magenta:5", "rose:6", "rose:7", "white"], style="emit", bands=[0.2, 0.5, 0.8], prio=3.0)
material("echo_crystal", ["purple:3", "violet:5", "magenta:6", "white"], style="emit", bands=[0.2, 0.5, 0.82],
         prio=2.8)
material("echo_shut", ["slate:3", "grey:4", "grey:5"], bands=[0.0, 0.6], prio=2.6)

TURN = 24.0
MC = (0.0, 50.0)        # mask centre (before the overall scale S)
S = 1.24                # overall scale about the anchor


def mask_half(side, open_, eye):
    """One half of the mask (side +1 the right half), split along the crack down its middle."""
    m = Ellipsoid(15.0, 18.0, 8.0).m("k2_bone").at(0, MC[1], 0)
    cut = Box(16, 19, 9).at(side * 16.0, MC[1], 0)
    half = Intersect(m, cut).m("k2_bone")
    zs = 8.0 * math.sqrt(1 - (5.8 / 15.0) ** 2 - (4.0 / 18.0) ** 2)     # the mask's surface at the eye
    socket = Ellipsoid(5.4, 2.6, 1.0).rot(0, 0, side * -12).at(side * 5.8, MC[1] + 4.0, zs - 0.4).m("k2_timber")
    eye_s = Ellipsoid(4.2, 1.5, 1.0).rot(0, 0, side * -12).at(side * 5.8, MC[1] + 4.0, zs + 0.1).m(eye)
    lid = Box(5.8, 0.8, 1.2, r=0.3).rot(0, 0, side * -12).at(side * 5.8, MC[1] + 7.2, zs - 0.6).m("k2_tarnish")
    tear = Box(0.6, 4.0, 1.0, r=0.2).at(side * 7.4, MC[1] - 2.6, zs - 0.8).m("k2_echo_dim")
    cheek = Box(0.6, 6.0, 1.2, r=0.3).rot(0, 0, side * 10).at(side * 7.6, MC[1] - 4.0, 5.4).m("k2_tarnish")
    mouth = Box(3.6, 0.5, 1.4).at(side * 2.6, MC[1] - 9.0, 5.8).m("k2_timber")
    s = Union(half, socket, eye_s, lid, cheek, mouth, tear)
    return s.rot(0, side * -16 * open_, 0).at(side * 4.0 * open_, 0, -1.0 * open_)


def crown(flare, pulse):
    ring = Union(Torus(12.0, 1.8).at(0, 66.0, 0), Torus(12.6, 0.9).at(0, 63.6, 0)).m("k2_tarnish")
    points = []
    for k in range(9):
        a = TAU * k / 9 + 0.2
        x, z = 12.0 * math.sin(a), 12.0 * math.cos(a)
        h = 9.0 + (4.0 if k % 2 == 0 else 0.0) + 2.0 * flare
        points.append(Cone(2.2, 0.4, h / 2).at(x, 67.0 + h / 2, z).m("k2_tarnish"))
        mat = "echo_crystal" if (k + pulse) % 3 else "k2_echo"
        points.append(bipyramid(5, 1.6 + 0.4 * flare, 2.6 + flare, 1.2).at(x, 67.4 + h + 1.0, z).m(mat))
    gem = bipyramid(6, 2.6, 3.6, 2.0).at(0, 66.0, 12.8).m("echo_crystal")
    return Union(ring, *points, gem)


def mantle(billow, phase):
    prof = [(0.0, 36.0), (11.0, 36.0), (13.0, 30.0), (16.0 + billow, 18.0), (20.0 + 2 * billow, 6.0),
            (21.0 + 2 * billow, 1.0), (0.0, 1.0)]
    m = Lathe(prof).m("echo_mantle")
    edge = Union(*[Box(1.0, 3.0, 26).rot(0, a, 0).at(0, 2.0, 0) for a in (0, 40, 80, 120, 160)])
    m = Paint(m, edge, "echo_edge")
    strips = []
    for k in range(6):
        a = TAU * k / 6 + 0.4
        r = 18.0 + 2 * billow
        pts = [(r * math.sin(a), 3.0, r * math.cos(a), 1.8)]
        for j in range(1, 5):
            pts.append((r * math.sin(a) + 1.4 * math.sin(phase + j + k), 3.0 - 3.6 * j,
                        r * math.cos(a) + 1.0 * math.cos(phase + j), 1.7 - 0.3 * j))
        strips.append(chain(pts, "echo_mantle"))
    collar = Torus(11.0, 2.4).at(0, 35.0, 0).m("k2_tarnish")
    return Union(m, collar), Union(*strips)


def gauntlet(side, spread, grip, bob):
    """A floating brass gauntlet at the figure's side; spread lifts it out, grip closes the fingers."""
    X, Y = side * (27.0 + 8.0 * spread), 38.0 + 6.0 * spread + bob
    x, y = 0.0, 0.0
    cuff = Chamfer(3.4, 4.2, 3.4, 1.0).m("k2_tarnish").at(x, y + 4.0, 0)
    palm = Chamfer(3.6, 3.0, 2.4, 1.0).m("k2_brass").at(x, y, 0)
    fingers = []
    for k in range(4):
        fx = x + side * (-2.6 + 1.7 * k) * 0.8
        a = math.radians(20 + 70 * grip)
        tip = (fx, y - 3.0 - 4.0 * math.cos(a), 2.0 + 3.6 * math.sin(a))
        fingers.append(Capsule((fx, y - 2.4, 1.0), tip, 0.9))
    thumb = Capsule((x - side * 3.0, y, 1.6), (x - side * 5.6, y - 2.6 + 2.0 * grip, 3.0), 1.0)
    rune = Sphere(1.0).m("k2_echo").at(x, y + 4.4, 3.4)
    return Union(cuff, palm, Union(*fingers, thumb).m("k2_brass"), rune).scale(1.45).at(X, Y, 0)


def corona(spin, rag):
    """Behind the mask: broken masts and yards radiating from it, rags of sail between them, a ghost halo."""
    spars, rags = [], []
    for k in range(9):
        a = math.radians(spin + 40 * k)
        r0, r1 = 14.0, 31.0 + (5.0 if k % 2 else 0.0)
        p0 = (r0 * math.cos(a), MC[1] + 6.0 + r0 * math.sin(a), -6.0)
        p1 = (r1 * math.cos(a), MC[1] + 6.0 + r1 * math.sin(a), -6.0)
        spars.append(Capsule(p0, p1, 1.3))
        spars.append(Sphere(1.6).at(*p1))
        b = math.radians(spin + 40 * k + 20)
        rr = 22.0 + 2.0 * math.sin(rag + k)
        rags.append(Ellipsoid(5.0, 2.4, 0.6).rot(0, 0, math.degrees(b) + 90).at(rr * math.cos(b),
                                                                                 MC[1] + 6.0 + rr * math.sin(b), -7.0))
    halo = Torus(25.0, 1.0).rot(90, 0, 0).at(0, MC[1] + 6.0, -8.0)
    return Union(Union(*spars).m("k2_timber"), Union(*rags).m("echo_mantle"), halo.m("echo_edge"))


def parts(open_=0.0, eye="k2_echo", core="k2_echo", flare=0.0, pulse=0, billow=0.0, phase=0.0, spread=0.0,
          grip=0.0, bob=0.0, core_r=5.0, spin=0.0):
    R = rot(0, TURN, 0)
    m, strips = mantle(billow, phase)
    core_s = Sphere(core_r).m(core).at(0, MC[1] + 1.0, 2.0 + 2.0 * open_)
    face = [mask_half(1, open_, eye), mask_half(-1, open_, eye)]
    if open_ < 0.2:
        face.append(Union(Box(0.6, 8.0, 0.8).rot(0, 0, 8).at(0.6, MC[1] + 9.0, 7.0),
                          Box(0.6, 6.0, 0.8).rot(0, 0, -12).at(-0.4, MC[1] - 2.0, 7.0)).m(core))
    out = [Part(corona(spin, phase).at(0, bob, 0).xform(R), name="corona", shade=-1, inner=False),
           Part(m.at(0, bob * 0.5, 0).xform(R), name="mantle"),
           Part(strips.at(0, bob * 0.5, 0).xform(R), name="strips", shade=-1, inner=False),
           Part(core_s.at(0, bob, 0).xform(R), name="core"),
           Part(Union(*face).at(0, bob, 0).xform(R), name="mask"),
           Part(crown(flare, pulse).at(0, bob, 0).xform(R), name="crown"),
           Part(gauntlet(1, spread, grip, bob).xform(R), name="hand_r", zbias=2.0),
           Part(gauntlet(-1, spread, grip, bob).xform(R), name="hand_l", shade=-1)]
    for p in out:
        p.shape = p.shape.scale(S)
    return out


def motes(spr, i, n=6, r=46.0, cols=("magenta:6", "violet:5")):
    cx, cy = E.px(0, MC[1] * S)
    for k in range(n):
        a = TAU * (k / n) + i * 0.35
        x, y = cx + round(r * math.cos(a)), cy + round(r * 0.45 * math.sin(a))
        if spr.get(x, y) < 0:
            spr.put(x, y, cols[0], glow=True)
            if spr.get(x + 1, y) < 0:
                spr.put(x + 1, y, cols[1], glow=True)


def fly(i):
    b = math.sin(TAU * i / 8)
    spr = E.draw(parts(core="k2_echo" if i % 4 < 2 else "echo_core", pulse=i, billow=1.0 + 0.8 * b, phase=TAU * i / 8,
                       spread=0.2 + 0.1 * b, grip=0.3 + 0.2 * math.cos(TAU * i / 8), bob=1.6 * b, spin=5.0 * i))
    motes(spr, i)
    return spr


ATTACK = [  # open, spread, grip, core radius, flare
    (0.0, -0.2, 0.9, 5.0, 0.0), (0.9, 1.0, 0.0, 9.0, 1.0), (1.0, 1.0, 0.0, 9.6, 1.0), (1.0, 1.0, 0.1, 9.0, 0.9),
    (1.0, 0.9, 0.1, 9.6, 1.0), (1.0, 1.0, 0.0, 9.2, 1.0)]


def attack(i):
    """Flinches in (0), BURSTS open at 1 (orbs, bolts), holds blazing (2-5; 0.6 s, then the blink)."""
    op, sp, gr, cr, fl = ATTACK[i]
    spr = E.draw(parts(open_=op, core="echo_core", flare=fl, pulse=i, billow=2.4 if i else 0.4, phase=i * 1.3,
                       spread=sp, grip=gr, core_r=cr, spin=12.0 * i))
    cx, cy = E.px(0, (MC[1] + 1) * S)
    if i >= 1:
        for k in range(8):
            a = TAU * k / 8 + i * 0.4
            d = 19 + 4 * (i % 2)
            sparkle(spr, cx + round(d * math.cos(a)), cy + round(d * math.sin(a)), 1 + (k % 2), "white", "magenta:6")
    motes(spr, i, 8, 52.0)
    return spr


def idle(i):
    b = math.sin(TAU * i / 8)
    return E.draw(parts(eye="echo_shut", core="k2_echo_dim", pulse=0, billow=0.2 + 0.2 * b, phase=TAU * i / 8,
                        spread=-0.3, grip=1.0, bob=0.8 * b, core_r=4.0))


E.anim("fly", 10, "loop", 8, fly, "hovering: the mantle billows, the gauntlets float, the crown's crystals pulse")
E.anim("attack", 10, "once", 6, attack, "flinches in, BURSTS open at frame 1 (orbs/bolts), holds blazing (0.6 s)")
E.anim("idle", 8, "loop", 8, idle, "dormant: eyes shut, the core dim, the hands closed, slow drift")
E.point("muzzle", 0, (MC[1] + 1.0) * S, "the core (orb rings, bolts; WorldBoss fires from the box centre, 0 -42)")
E.point("crown", 0, 82.0 * S, "the crown's crystals (missiles)")
E.note("anchor = bottom centre of the 68 x 84 box; the mantle's hem touches it, torn strips hang below")
E.note("attack is one-shot (0.6 s, WorldBoss state 1 before the blink): play it from frame 0, it holds frame 5")
E.note("glow: eyes, the crack and the core, the crown's crystals, the mantle's edge, the gauntlets' runes")

jobs, frame, sheets = E.jobs, E.frame, E.sheets
