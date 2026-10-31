"""echoeye -- episode 4 beamer (box 28 x 28): a flagship's great brass telescope on its binnacle, through which the
Echo now looks. It charges its lens and fires a beam.

A turned timber pedestal with brass bands, a brass binnacle head with its two iron corrector spheres (they glow
violet as it charges), a swivel yoke and a long brass telescope with draw tubes whose objective lens burns violet.
As it charges, the draw tubes run out and the lens blazes.

64 x 64 frames, anchor (32, 60). The engine fires the beam from (x + 12, box centre = 14 px up): the lens sits there.
idle = watching (the telescope sways a little, the lens pulses), attack = charging (0-10, 0.9 s) then firing
(11-15, 0.45 s), hurt = jolted. Model space: x forward (faces right), y up, z towards the viewer.
"""
import math

from bake import Box, Capsule, Cylinder, Lathe, Part, Sphere, Torus, Union, material, rot
from models._k2 import K2, TAU, bar_x, flash, spark

E = K2("echoeye", (64, 64), (32, 60), "the flagship's possessed telescope (episode 4 beamer, faces right)", 4)

material("echoeye_lens", ["purple:2", "violet:4", "magenta:5", "magenta:6", "white"], style="emit",
         bands=[0.2, 0.45, 0.7, 0.9], prio=3.0)
material("echoeye_hot", ["magenta:6", "rose:7", "white"], style="emit", bands=[0.3, 0.6], prio=3.0)

YAW = -16.0
LENS_Y = 14.0


def scope(ext=0.0, lens="echoeye_lens", sway=0.0):
    """Along +x from the yoke pivot; the objective lens at x = 11.6 + ext."""
    body = bar_x(2.6, -5.0, 3.4).m("k2_tarnish")
    tube1 = bar_x(2.1, 3.0, 7.4 + ext * 0.5).m("k2_brass")
    tube2 = bar_x(1.7, 7.0 + ext * 0.5, 11.0 + ext).m("k2_tarnish")
    rings = Union(Torus(2.7, 0.5).rot(0, 0, 90).at(-4.6, 0, 0), Torus(2.7, 0.5).rot(0, 0, 90).at(3.2, 0, 0),
                  Torus(2.2, 0.45).rot(0, 0, 90).at(7.2 + ext * 0.5, 0, 0)).m("k2_brass_dk")
    hood = Torus(1.9, 0.6).rot(0, 0, 90).at(11.2 + ext, 0, 0).m("k2_brass")
    glass = Cylinder(1.6, 0.4).rot(0, 0, 90).at(11.4 + ext, 0, 0).m(lens)
    eyepiece = bar_x(1.0, -7.0, -5.0).m("k2_timber")
    return Union(body, tube1, tube2, rings, hood, glass, eyepiece).rot(0, 0, sway)


def stand(spheres="k2_echo_dim"):
    ped = Lathe([(0.0, 0.0), (5.0, 0.0), (5.2, 1.4), (3.0, 2.6), (2.4, 6.0), (3.2, 7.4), (0.0, 7.6)]).m("k2_timber")
    bands = Union(Torus(5.0, 0.5).at(0, 0.8, 0), Torus(2.6, 0.45).at(0, 6.2, 0)).m("k2_brass")
    head = Union(Cylinder(4.0, 1.4, rr=0.6).m("k2_brass").at(0, 8.8, 0), Cylinder(3.0, 0.5).m("k2_brass_dk").at(0, 10.4, 0))
    corr = Union(Sphere(1.6).m(spheres).at(0, 9.0, 5.4), Sphere(1.6).m(spheres).at(0, 9.0, -5.4),
                 Capsule((0, 9.0, 3.8), (0, 9.0, 4.2), 0.5).m("k2_brass"))
    yoke = Union(Box(0.7, 2.6, 0.6, r=0.2).at(0, 12.6, 2.9), Box(0.7, 2.6, 0.6, r=0.2).at(0, 12.6, -2.9)).m("k2_brass")
    return Union(ped, bands, head, corr, yoke)


def parts(ext=0.0, lens="echoeye_lens", sway=0.0, spheres="k2_echo_dim", push=0.0, tilt=0.0):
    R = rot(0, YAW, 0)
    s = scope(ext, lens, sway).at(push, LENS_Y, 0)
    st = stand(spheres)
    if tilt:
        s, st = s.rot(0, 0, tilt), st.rot(0, 0, tilt)
    return [Part(st.xform(R), name="stand"), Part(s.xform(R), name="scope")]


def lens_px(ext=0.0):
    return E.px((11.8 + ext) * math.cos(math.radians(YAW)), LENS_Y)


def idle(i):
    return E.draw(parts(sway=2.0 * math.sin(TAU * i / 8), lens="echoeye_lens" if i % 4 < 3 else "k2_echo_dim"))


def attack(i):
    """Charging (0-10): the draw tubes run out, the correctors glow, the lens brightens; firing (11-15)."""
    if i <= 10:
        u = i / 10
        spr = E.draw(parts(ext=1.0 * u, lens="echoeye_hot" if u > 0.6 else "echoeye_lens",
                           spheres="k2_echo" if (i % 2 or u > 0.7) else "k2_echo_dim"))
        x, y = lens_px(1.0 * u)
        if u > 0.3:
            for k in range(3):
                a = TAU * (i / 5 + k / 3)
                r = 5 * (1.2 - u)
                spr.put(x + 1 + round(r * math.cos(a)), y + round(r * math.sin(a)), "magenta:6", glow=True)
        return spr
    spr = E.draw(parts(ext=1.0, lens="echoeye_hot", spheres="k2_echo", push=-0.6 if i == 11 else -0.2))
    x, y = lens_px(1.0)
    for d in range(3):
        for dy in (-1, 0, 1):
            spr.put(x + 1 + d, y + dy, "white" if dy == 0 else "rose:7", glow=True)
    return spr


def hurt(i):
    spr = E.draw(parts(tilt=[10, 6, 2][i], sway=[12, 6, 2][i], lens="k2_echo_dim"))
    if i == 0:
        flash(spr)
    if i < 2:
        x, y = E.px(4, 20)
        spark(spr, x + 2 - 3 * i, y - i, 2 - i, hot="magenta:6", cold="violet:5")
    return spr


E.anim("idle", 6, "loop", 8, idle, "watching: the telescope sways, the lens pulses")
E.anim("attack", 12, "loop", 16, attack, "charging (0-10, 0.9 s): tubes run out, lens brightens; firing (11-15)")
E.anim("hurt", 12, "once", 3, hurt, "jolted")
E.point("muzzle", 12.0, LENS_Y, "the objective lens (the beam leaves at x + 12, 14 px up)")
E.note("anchor = bottom centre of the box (the pedestal on the ground line)")
E.note("glow: the lens, the corrector spheres")

jobs, frame, sheets = E.jobs, E.frame, E.sheets
