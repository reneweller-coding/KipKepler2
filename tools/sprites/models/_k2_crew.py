"""Posing helpers of part 2's two-legged crews (sky gunners, divers, guards, the Hollow Crown's automatons).

A model builds its `Biped` (models/_e34_common.py), its pieces (shapes attached to joints) and its anims; this
module solves the arms onto a held tool, collects the pieces into Parts and paints muzzle flashes and smoke.

    p = crew_pose(BP, yaw=-30, foot_r=(2, 0, 0), foot_l=(-2, 0, 0))
    p = hold2(BP, p, gx, gy, ang, grip2=4.5)             # two hands on a long gun (spine space)
    p = reach(BP, p, "l", tx, ty)                        # one hand to a point (spine space)
    parts, W = assemble(BP, p, pieces(p))                # pieces: [(shape, joint, name, shade, M, zbias)]
"""
import math

import numpy as np

from bake import Part, ik2, rot, trans
from models._k2 import TAU, puff, spark, walk_feet  # noqa: F401


def crew_pose(BP, **kw):
    p = BP.pose(yaw=-30.0, leg_ry=12.0, head=(0, 0, 0), spine=(0, 0, 0), foot_r=(2.4, 0, 0), foot_l=(-2.2, 0, 0),
                tool=None, recoil=0.0, hot=False, glint=None, lamp=True)
    p.update(kw)
    return p


def _arm(BP, p, side, tgt, bend, rx):
    s = (BP.rig.joints[f"sh_{side}"][1][0], BP.rig.joints[f"sh_{side}"][1][1])
    a1, a2 = ik2(s, tgt, BP.L_UPPER, BP.L_FORE, bend=bend)
    p[f"sh_{side}"] = (rx, 0, a1)
    p[f"el_{side}"] = (0, 0, a2)


def hold2(BP, p, gx, gy, ang, grip2, rx=(-6, 8)):
    """The tool's grip at (gx, gy) in spine space pointing at ang degrees; near hand on the grip, far hand on the
    foregrip grip2 ahead along the tool."""
    p = dict(p)
    a = math.radians(ang)
    _arm(BP, p, "r", (gx, gy), -1.0, rx[0])
    _arm(BP, p, "l", (gx + grip2 * math.cos(a), gy + grip2 * math.sin(a)), -1.0, rx[1])
    p["tool"] = (gx, gy, ang)
    return p


def reach(BP, p, side, tx, ty, bend=-1.0, rx=0.0):
    """One hand to (tx, ty) in spine space."""
    p = dict(p)
    _arm(BP, p, side, (tx, ty), bend, rx)
    return p


def assemble(BP, p, pieces):
    """pieces: [(shape, joint, name, shade, M, zbias)] -> ([Part], W). joint "tool" = spine @ the held tool's frame."""
    W, q = BP.solve(p)
    out = []
    for shape, joint, name, shade, M, zbias in pieces:
        if shape is None:
            continue
        if joint == "tool":
            gx, gy, ang = p["tool"]
            X = W["spine"] @ trans(gx, gy, 1.6) @ rot(0, 0, ang)
        else:
            X = W[joint]
        if M is not None:
            X = X @ M
        out.append(Part(shape.xform(X), name=name, shade=shade, zbias=zbias))
    return out, W


def world_of(BP, p, joint, local, M=None):
    """World (x, y) of a point given in a joint's frame (joint "tool" as in assemble)."""
    W, _ = BP.solve(p)
    if joint == "tool":
        gx, gy, ang = p["tool"]
        X = W["spine"] @ trans(gx, gy, 1.6) @ rot(0, 0, ang)
    else:
        X = W[joint]
    if M is not None:
        X = X @ M
    q = X @ np.array([*local, 1.0])
    return float(q[0]), float(q[1])


def march(BP, i, n=8, stride=9.0, lift=3.0, sway=5.0, bob=0.5, duty=0.55):
    """Pose keywords of walk frame i: planted feet, pelvis bob, counter-swinging spine."""
    W = walk_feet(n, stride, lift, duty=duty)
    ph = TAU * i / n
    b = math.cos(2 * ph)
    return dict(pelvis_y=BP.PELVIS_Y - 0.6 - bob * b, spine=(0, -sway * math.cos(ph), -3),
                head=(0, 0, 2 + bob * 2 * b), foot_r=W[i], foot_l=W[(i + n // 2) % n])


def muzzle_flash(spr, px, py, size=2, cols=("white", "yellow:7", "yellow:6", "orange:5", "orange:4"), up=0):
    """A forward cone of fire from frame pixel (px, py) (facing right)."""
    for d in range(size + 3):
        c = cols[min(d, len(cols) - 1)]
        h = max(0, (size - abs(d - 1)) // 1) if d < size + 1 else 0
        for dy in range(-h, h + 1):
            spr.put(px + d, py + dy - (up * d) // 3, c, glow=True)
    spark(spr, px + size + 2, py - 2, 1, hot=cols[2], cold=cols[3])


def smoke(spr, px, py, r=2, cols=("grey:6", "grey:5", "grey:4")):
    puff(spr, px, py, r, cols)
