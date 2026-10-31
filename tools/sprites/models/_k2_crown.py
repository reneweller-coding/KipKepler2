"""The Hollow Crown's clockwork crews (episode 4 of part 2): shared skeleton, pieces and poses.

Every automaton of the wreck fleet has a cracked porcelain face mask whose eye slits (and the crack) burn with the
Echo's violet light, tarnished brass joints and hands, dark timber shins, and a brass wind-up key turning in its
back. Each model (deckbot, musketeer, riggerbot, deflector, jetcorsair) adds its own clothes, hat and weapon.

    from models._k2_crown import BP, PY, mask, key, limbs, boots, base_pieces, draw_with
"""
import math

from bake import Box, Capsule, Chamfer, Ellipsoid, Extrude, Sphere, Union, material
from models._k2 import Biped
from models._k2_crew import assemble

material("crown_glint", ["white"], style="flat", prio=3.0, glow=True)

BP = Biped(thigh=8.0, shin=7.6, ankle_h=2.2, upper=5.6, fore=5.4, hip_w=2.6, sh_w=4.4, sh_y=11.2, neck_y=13.2,
           hip_drop=0.6, sh_x=-0.2, sole=(-2.2, 3.6))
PY = BP.PELVIS_Y


def mask(eye="k2_echo", crack=True):
    """The porcelain face around the head joint: a smooth oval mask, two slanted eye slits, a crack."""
    face = Ellipsoid(2.9, 3.4, 2.7).m("k2_bone").at(0.8, 2.4, 0)
    back = Ellipsoid(2.6, 3.0, 2.6).m("k2_tarnish").at(-0.8, 2.6, 0)
    eyes = Union(Box(0.45, 0.4, 0.75, r=0.1).rot(0, 0, -12).at(3.5, 3.0, 1.1),
                 Box(0.45, 0.4, 0.75, r=0.1).rot(0, 0, 12).at(3.5, 3.0, -1.1)).m(eye)
    out = [face, back, eyes]
    if crack:
        out.append(Box(0.3, 1.6, 0.25).rot(0, 0, 25).at(3.2, 1.2, 1.6).m("k2_echo_dim"))
    mouth = Box(0.35, 0.2, 1.0).at(3.5, 0.9, 0).m("k2_timber")
    neck = Capsule((0, -1.6, 0), (0.2, 0.4, 0), 1.0).m("k2_tarnish")
    return Union(*out, mouth, neck)


def key(turn=0.0):
    """The wind-up key in the back (spine space): a shaft and a bow of two loops, turning about x."""
    bow = Union(Ellipsoid(0.5, 1.6, 1.0).at(0, 1.4, 0), Ellipsoid(0.5, 1.6, 1.0).at(0, -1.4, 0)).m("k2_tarnish")
    return Union(Capsule((0, 0, 0), (-2.4, 0, 0), 0.45).m("k2_tarnish"), bow.rot(turn, 0, 0).at(-2.8, 0, 0))


def limbs(sleeve="k2_navy"):
    upper = Capsule((0, -0.4, 0), (0, -BP.L_UPPER + 0.6, 0), 1.3).m(sleeve)
    fore = Union(Capsule((0, 0, 0), (0, -BP.L_FORE + 1.4, 0), 1.05).m(sleeve),
                 Chamfer(1.3, 0.7, 1.3, 0.3).m("k2_tarnish").at(0, -BP.L_FORE + 1.6, 0),
                 Sphere(1.1).m("k2_tarnish").at(0, -BP.L_FORE, 0))
    thigh = Capsule((0, 0, 0), (0, -BP.L_THIGH + 1.0, 0), 1.5).m("k2_navy")
    shin = Union(Sphere(1.3).m("k2_tarnish"), Capsule((0, -0.6, 0), (0, -BP.L_SHIN + 0.6, 0), 1.15).m("k2_timber"))
    return dict(upper=upper, fore=fore, thigh=thigh, shin=shin)


def boots():
    return Extrude([(-2.2, -2.2), (4.0, -2.2), (3.4, -0.8), (1.0, 0.9), (-1.8, 0.9)], 1.6, r=0.4).m("k2_timber")


def peg():
    """A wooden peg leg below the knee (riggerbot's near leg)."""
    return Union(Sphere(1.3).m("k2_tarnish"), Capsule((0, -0.4, 0), (0, -BP.L_SHIN - BP.ANKLE_H + 0.6, 0), 0.75)
                 .m("k2_teak"), Sphere(0.9).m("k2_tarnish").at(0, -BP.L_SHIN - BP.ANKLE_H + 0.8, 0))


def base_pieces(p, head, torso, pelvis, L, extra_back=(), near_shin=None, near_boot=None):
    """The body in draw order: far arm, legs, torso, head, back extras, near arm (the tool goes between)."""
    out = [(head, "head", "head", 0, None, 0.0), (torso, "spine", "torso", 0, None, 0.0),
           (key(p.get("key", 0.0)), "spine", "key", -1, _key_at(), 0.0), (pelvis, "pelvis", "pelvis", 0, None, 0.0)]
    for side, sh in (("l", -1), ("r", 0)):
        shin = near_shin if (side == "r" and near_shin is not None) else L["shin"]
        out += [(L["thigh"], f"hip_{side}", f"thigh_{side}", sh, None, 0.0),
                (shin, f"kn_{side}", f"shin_{side}", sh, None, 0.0)]
        if not (side == "r" and near_shin is not None):
            out.append((near_boot if (side == "r" and near_boot is not None) else boots(), f"an_{side}",
                        f"boot_{side}", sh, None, 0.0))
    out += list(extra_back)
    out += [(L["upper"], "sh_l", "upper_l", -1, None, 0.0), (L["fore"], "el_l", "fore_l", -1, None, 0.0)]
    return out


def near_arm(L):
    return [(L["upper"], "sh_r", "upper_r", 0, None, 0.0), (L["fore"], "el_r", "fore_r", 0, None, 0.0)]


def _key_at():
    from bake import trans
    return trans(-3.2, 8.4, 0)


def draw_with(E, p, pieces, **kw):
    ps, W = assemble(BP, p, pieces)
    return E.draw(ps, **kw)


def flash_violet(spr, px, py, size=2):
    from models._k2_crew import muzzle_flash
    muzzle_flash(spr, px, py, size, cols=("white", "rose:7", "magenta:6", "magenta:5", "violet:4"))


_ = math
