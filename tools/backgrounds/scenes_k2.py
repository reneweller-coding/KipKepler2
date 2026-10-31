"""Backgrounds of KIP KEPLER II: the eight worlds, each in two moods (_a and _b).

sky     Nimbus Skyharbor: a harbour city of brass and balloons floating over the cloud sea of a gas giant
rig     the gas rigs under it: towers, pipes and flare stacks in a storm
reef    Pelagia's reef: sunlit water with light shafts, coral and kelp
sunken  the drowned city: domes, towers and columns in the deep blue
dunes   Kharra: dunes and mesas with half-buried temples under two suns
vault   the founders' vaults: carved columns and gold in the dark
wreck   the Hollow Crown's fleet: wrecks and chains in a purple nebula
crown   the flagship's halls: gaudy towers and stained light in front of the nebula
"""
import numpy as np

from bgkit import (Layer, Noise, Spec, cloud_field, gas_field, ladder, levels, nebula, planet, stars, stretch, sun,
                   swoosh, vbands, wdx)
from shapes import blob, column_profile, crowns, light, peaks_profile, paint_peaks, ship, skyline


def flat_base(W, y):
    return np.full(W, float(y), np.float32)


def balloons(L, rng, n, y0, y1, lad, rope="outline"):
    """Little cargo balloons: a round envelope with a gondola on a rope."""
    for _ in range(n):
        x, y, r = rng.uniform(0, L.w), rng.uniform(y0, y1), rng.uniform(4, 9)
        m = blob(L, x, y, r, r * 1.1)
        u = np.clip((wdx(L.X, x, L.w) / r + (L.Y - y) / r) * 0.5 + 0.5, 0, 0.999)
        L.shade(m, 1 - u, lad)
        g = (np.abs(wdx(L.X, x, L.w)) < 0.6) & (L.Y > y + r) & (L.Y < y + r + 5)
        L.put(g, rope)
        L.put((np.abs(wdx(L.X, x, L.w)) < 2) & (L.Y >= y + r + 5) & (L.Y < y + r + 8), lad[0])


def cloud_sea(L, rng, top, cols, thresholds, cells=4, glow_from=None):
    """A cloud sea from `top` down: a lumpy field brightest at its upper edge."""
    f = cloud_field(L, rng, cells=cells, octaves=5, warp=60, stretch_y=2.4)
    v = np.clip(f * 0.9 + np.clip((L.Y - top) / 60, 0, 1) * 0.5, 0, 1) * (L.Y > top - 30)
    levels(L, stretch(v, 0, 99.5), cols, thresholds, dpx=0.04, glow_from=glow_from)


# ------------------------------------------------------------------------------------------------------- sky

def sky(seed, night):
    rng = np.random.default_rng(seed)
    W0, W = 960, 1280
    L0 = Layer(W0)
    if night:
        vbands(L0, "purple0", [(90, "violet1"), (200, "purple2"), (300, "magenta2")], dpx=8)
        stars(L0, rng, 160, y1=200, tints=("ice", "rose"))
        planet(L0, rng, 690, 210, 150, [ladder("purple1 purple2 violet2 rose3 rose4"),
                                        ladder("slate1 violet1 purple2 violet3 rose3")], rings=(1.3, 1.7),
               ring_lad=ladder("violet1 purple2 rose3"), rim="rose5")
        cloud_sea(L0, rng, 300, ["purple1", "violet2", "purple3", "rose3"], [0.15, 0.4, 0.62, 0.82])
    else:
        vbands(L0, "blue3", [(80, "cyan4"), (170, "cyan5"), (250, "yellow6"), (300, "orange6")], dpx=8)
        planet(L0, rng, 260, 190, 170, [ladder("brown2 orange3 orange4 tan5 yellow6"),
                                        ladder("brown2 brown3 orange4 tan4 tan5")], rings=(1.25, 1.6),
               ring_lad=ladder("tan3 tan4 yellow5"), rim="yellow7")
        cloud_sea(L0, rng, 300, ["tan4", "orange5", "tan6", "yellow7"], [0.15, 0.4, 0.62, 0.82])
    # layer 1: the harbour city far off, standing on its floating rafts, with balloons
    L1 = Layer(W)
    base1 = flat_base(W, 300) + 6 * np.sin(np.arange(W) / 90.0)
    lad1 = ladder("purple1 violet2 purple3 rose3") if night else ladder("brown3 tan4 tan5 yellow6")
    skyline(L1, rng, base1, lad1, hmin=10, hmax=60, wmin=10, wmax=26, gap=(10, 60), kinds=(0.35, 0.25, 0.25, 0.15),
            win=("yellow6", "orange5"), win_on=0.6 if night else 0.15)
    raft = (L1.Y >= base1[None, :]) & (L1.Y < base1[None, :] + 5) & (np.abs(np.sin(L1.X / 70.0)) > 0.15)
    L1.put(raft, lad1[0])
    balloons(L1, rng, 9, 150, 280, ladder("crimson2 red3 red4 orange5") if not night else ladder("crimson1 red2 red3 orange4"))
    # layer 2: a near cloud bank
    L2 = Layer(W)
    cloud_sea(L2, rng, 340, ["violet2", "purple3", "rose4"] if night else ["tan5", "tan6", "yellow7"], [0.3, 0.55, 0.8])
    # layer 3: a passing airship and wisps
    L3 = Layer(W)
    ship(L3, rng, 400, 120, 150, 26, 1, ladder("outline brown1 brown2 tan3 tan4 tan5") if not night
         else ladder("outline purple1 violet1 violet2 purple3 rose3"), accent="crimson3",
         wins=("yellow6", "orange6", "yellow7"), engine=("orange6", "orange5", "orange3"))
    cloud_sea(L3, rng, 372, ["violet3", "rose4"] if night else ["tan6", "yellow7"], [0.55, 0.8])
    layers = [L0, L1, L2, L3]
    specs = [Spec(0.04, 0.02), Spec(0.14, 0.05), Spec(0.3, 0.1), Spec(0.55, 0.2)]
    notes = "%s: Nimbus Skyharbor %s -- the gas giant over the cloud sea, the floating harbour city, balloons, an airship." % (
        "sky_b" if night else "sky_a", "at night" if night else "by day")
    return layers, specs, notes


def sky_a(seed):
    return sky(seed, False)


def sky_b(seed):
    return sky(seed, True)


# ------------------------------------------------------------------------------------------------------- rig

def rig(seed, flare):
    rng = np.random.default_rng(seed)
    W0, W = 960, 1280
    L0 = Layer(W0)
    vbands(L0, "slate0", [(110, "slate1"), (220, "violet1"), (300, "brown2")], dpx=8)
    storm = stretch(gas_field(L0, rng, cells=3, warp=200, streak=0.5, sy=2.2), 0, 99.6)
    levels(L0, storm, ["slate1", "slate2", "violet2", "steel3"], [0.35, 0.55, 0.72, 0.88], dpx=0.04)
    if flare:
        for x in (180, 640):
            light(L0, x, 150, "orange6", 3)
    cloud_sea(L0, rng, 330, ["brown1", "brown2", "olive2", "olive3"], [0.15, 0.4, 0.62, 0.82])
    L1 = Layer(W)
    base1 = flat_base(W, 330)
    skyline(L1, rng, base1, ladder("outline slate1 olive2 olive3"), hmin=40, hmax=150, wmin=8, wmax=18, gap=(20, 90),
            kinds=(0.2, 0.2, 0.0, 0.6), win=("orange5", "yellow6"), win_on=0.25, mast_light="orange5")
    L2 = Layer(W)
    base2 = flat_base(W, 370)
    skyline(L2, rng, base2, ladder("outline brown1 olive2 olive3"), hmin=60, hmax=200, wmin=14, wmax=30,
            gap=(80, 220), kinds=(0.3, 0.4, 0.0, 0.3), win=("orange6", "red5"), win_on=0.2, mast_light="red5")
    L3 = Layer(W)
    for y in (40, 300):
        L3.put((np.abs(L3.Y - y) < 3) & (np.sin(L3.X / 40.0) > -0.6), "outline")
    layers = [L0, L1, L2, L3]
    specs = [Spec(0.04, 0.02), Spec(0.15, 0.05), Spec(0.32, 0.1), Spec(0.6, 0.2)]
    notes = "rig_%s: gas rigs in a storm -- tower skylines with lamps, a cloud floor%s." % (
        "b" if flare else "a", ", flare stacks burning" if flare else "")
    return layers, specs, notes


def rig_a(seed):
    return rig(seed, False)


def rig_b(seed):
    return rig(seed, True)


# ------------------------------------------------------------------------------------------------------- reef

def water(L, top_col, steps, rng, shafts=True, rays=None):
    vbands(L, top_col, steps, dpx=8)
    if shafts:
        f = cloud_field(L, rng, cells=6, octaves=3, warp=20, stretch_y=0.3)
        for k, x0 in enumerate(rays or (120, 380, 640, 860)):
            d = np.abs(wdx(L.X - L.Y * 0.35, x0, L.w))
            m = (d < 18 + 10 * f) & (L.Y < 330) & (L.by < np.clip(1 - L.Y / 330, 0, 1) * 0.6)
            L.put(m, "cyan6" if k % 2 else "ice6", keep=True)


def reef(seed, deep):
    rng = np.random.default_rng(seed)
    W0, W = 960, 1280
    L0 = Layer(W0)
    if deep:
        water(L0, "blue2", [(120, "blue1"), (240, "slate1"), (330, "slate0")], rng, shafts=False)
        for _ in range(40):
            light(L0, rng.uniform(0, W0), rng.uniform(40, 330), "magenta5" if rng.random() < 0.5 else "cyan5", 1)
    else:
        water(L0, "cyan6", [(70, "cyan5"), (160, "teal4"), (260, "teal3"), (330, "blue2")], rng)
    L1 = Layer(W)
    top1 = crowns(W, rng, 300, 18, 14, 40)
    m1 = L1.Y > top1[None, :]
    L1.shade(m1, np.clip((L1.Y - top1[None, :]) / 80, 0, 0.999),
             ladder("slate2 blue2 teal3") if deep else ladder("teal3 teal4 cyan5"))
    L2 = Layer(W)
    top2 = crowns(W, rng, 340, 12, 16, 46)
    m2 = L2.Y > top2[None, :]
    lad2 = ladder("purple1 crimson2 rose3 rose4") if not deep else ladder("slate1 purple1 violet2 magenta3")
    L2.shade(m2, np.clip(0.9 - (L2.Y - top2[None, :]) / 70, 0, 0.999), lad2)
    for _ in range(24):   # kelp
        x = rng.uniform(0, W)
        h = rng.uniform(60, 160)
        sway = 6 * np.sin((L2.Y - 400) / 28.0 + x)
        k = (np.abs(wdx(L2.X, x + sway, W)) < 1.6) & (L2.Y > 400 - h) & (L2.Y < 400)
        L2.put(k, "olive3" if not deep else "teal2")
    L3 = Layer(W)
    top3 = crowns(W, rng, 380, 8, 12, 30)
    L3.put(L3.Y > top3[None, :], "outline")
    layers = [L0, L1, L2, L3]
    specs = [Spec(0.04, 0.02), Spec(0.15, 0.05), Spec(0.32, 0.1), Spec(0.6, 0.2)]
    notes = "reef_%s: Pelagia's reef %s -- coral crowns, kelp, %s." % (
        "b" if deep else "a", "in the deep" if deep else "in sunlit water", "glowing plankton" if deep else "light shafts")
    return layers, specs, notes


def reef_a(seed):
    return reef(seed, False)


def reef_b(seed):
    return reef(seed, True)


# ------------------------------------------------------------------------------------------------------- sunken

def sunken(seed, lit):
    rng = np.random.default_rng(seed)
    W0, W = 960, 1280
    L0 = Layer(W0)
    water(L0, "blue2" if lit else "blue1", [(140, "slate1"), (280, "slate0")], rng, shafts=lit, rays=(300, 700))
    L1 = Layer(W)
    base1 = flat_base(W, 330)
    skyline(L1, rng, base1, ladder("slate0 slate1 teal2 teal3"), hmin=30, hmax=110, wmin=16, wmax=40, gap=(10, 50),
            kinds=(0.3, 0.2, 0.4, 0.1), win=("cyan5", "teal5"), win_on=0.25 if lit else 0.45, mast_light="cyan5")
    L2 = Layer(W)
    for cx in np.linspace(60, W - 60, 6):
        m, u = column_profile(L2, cx + rng.uniform(-30, 30), 26, rng, bulge=0.1, flare=0.6, ret_u=True)
        m &= L2.Y > rng.uniform(40, 160)
        L2.shade(m, np.clip(0.6 - u * 0.4, 0, 0.999), ladder("slate0 slate1 teal2 teal3"))
    L3 = Layer(W)
    top3 = crowns(W, rng, 382, 9, 10, 26)
    L3.put(L3.Y > top3[None, :], "outline")
    for _ in range(14):
        light(L3, rng.uniform(0, W), rng.uniform(80, 300), "cyan6", 1)
    layers = [L0, L1, L2, L3]
    specs = [Spec(0.04, 0.02), Spec(0.15, 0.05), Spec(0.32, 0.1), Spec(0.6, 0.2)]
    notes = "sunken_%s: the drowned city -- domed towers with lit windows, broken columns, glowing fish." % (
        "a" if lit else "b")
    return layers, specs, notes


def sunken_a(seed):
    return sunken(seed, True)


def sunken_b(seed):
    return sunken(seed, False)


# ------------------------------------------------------------------------------------------------------- dunes

def dunes(seed, dusk):
    rng = np.random.default_rng(seed)
    W0, W = 960, 1280
    L0 = Layer(W0)
    if dusk:
        vbands(L0, "violet2", [(90, "purple3"), (170, "crimson3"), (240, "orange4"), (300, "orange5")], dpx=8)
        stars(L0, rng, 60, y1=120, tints=("yellow", "rose"))
        sun(L0, 300, 250, (14, 20, 28), ("yellow7", "orange6", "orange5"))
        sun(L0, 700, 270, (8, 12), ("yellow6", "orange5"), spikes=(40, 20))
    else:
        vbands(L0, "orange6", [(80, "yellow6"), (180, "yellow7"), (280, "tan6")], dpx=8)
        sun(L0, 240, 90, (16, 24, 34), ("white", "yellow7", "yellow6"))
        sun(L0, 690, 140, (9, 14), ("yellow7", "yellow6"), spikes=(50, 26))
    top0, rel0, hw0 = peaks_profile(W0, rng, 320, [(x, rng.uniform(12, 30), rng.uniform(80, 160))
                                                   for x in np.linspace(0, W0, 8, endpoint=False)], rough=0.6)
    paint_peaks(L0, top0, rel0, hw0, ladder("brown3 orange4 tan5 tan6") if not dusk else ladder("purple2 crimson3 orange4 tan5"),
                cracks=False, rng=rng)
    L1 = Layer(W)
    top1, rel1, hw1 = peaks_profile(W, rng, 340, [(x, rng.uniform(20, 50), rng.uniform(100, 200))
                                                  for x in np.linspace(0, W, 9, endpoint=False)], rough=0.8)
    paint_peaks(L1, top1, rel1, hw1, ladder("brown2 brown3 orange4 tan5"), cracks=False, rng=rng)
    skyline(L1, rng, top1 + 4, ladder("brown2 tan3 tan4 yellow5"), x0=200, x1=520, hmin=12, hmax=40, wmin=10, wmax=24,
            gap=(4, 20), kinds=(0.4, 0.4, 0.2, 0.0), win=("yellow6",), win_on=0.0)
    L2 = Layer(W)
    top2, rel2, hw2 = peaks_profile(W, rng, 370, [(x, rng.uniform(20, 60), rng.uniform(140, 260))
                                                  for x in np.linspace(0, W, 6, endpoint=False)], rough=1.0)
    paint_peaks(L2, top2, rel2, hw2, ladder("brown1 brown2 orange3 tan4"), cracks=False, rng=rng)
    L3 = Layer(W)
    top3, rel3, hw3 = peaks_profile(W, rng, 395, [(x, rng.uniform(10, 40), rng.uniform(120, 220))
                                                  for x in np.linspace(0, W, 5, endpoint=False)], rough=1.0)
    paint_peaks(L3, top3, rel3, hw3, ladder("outline brown1 brown2 orange3"), cracks=False)
    layers = [L0, L1, L2, L3]
    specs = [Spec(0.04, 0.02), Spec(0.15, 0.05), Spec(0.32, 0.1), Spec(0.6, 0.2)]
    notes = "dunes_%s: Kharra %s -- two suns, dune ridges, a half-buried temple town." % (
        "b" if dusk else "a", "at dusk" if dusk else "at noon")
    return layers, specs, notes


def dunes_a(seed):
    return dunes(seed, False)


def dunes_b(seed):
    return dunes(seed, True)


# ------------------------------------------------------------------------------------------------------- vault

def vault(seed, gold):
    rng = np.random.default_rng(seed)
    W0, W = 960, 1280
    L0 = Layer(W0)
    vbands(L0, "brown0", [(150, "brown1"), (300, "brown2")], dpx=8)
    f = Noise(W0, 10, rng, 4, 0.5)(L0.X, L0.Y * 0.5)
    levels(L0, f, ["brown2", "tan3"], [0.62, 0.8], dpx=0.03)
    if gold:
        for _ in range(70):
            light(L0, rng.uniform(0, W0), rng.uniform(20, 380), "yellow6", 1)
    L1 = Layer(W)
    for cx in np.linspace(40, W - 40, 9):
        m, u = column_profile(L1, cx, 22, rng, bulge=0.05, flare=0.9, ret_u=True)
        L1.shade(m, np.clip(0.6 - u * 0.45, 0, 0.999), ladder("brown1 brown2 tan3 tan4"))
    L2 = Layer(W)
    for cx in np.linspace(100, W - 100, 4):
        m, u = column_profile(L2, cx + rng.uniform(-40, 40), 40, rng, bulge=0.05, flare=1.2, ret_u=True)
        L2.shade(m, np.clip(0.6 - u * 0.45, 0, 0.999), ladder("brown0 brown1 tan2 tan3"))
        if gold:
            L2.put(m & (np.abs(L2.Y - 200) < 2), "yellow5", glow=True)
    L3 = Layer(W)
    L3.put((L3.Y < 30) | (L3.Y > 385), "outline")
    layers = [L0, L1, L2, L3]
    specs = [Spec(0.04, 0.02), Spec(0.16, 0.05), Spec(0.34, 0.1), Spec(0.6, 0.2)]
    notes = "vault_%s: the founders' vaults -- rows of carved columns in sandstone%s." % (
        "b" if gold else "a", ", glints of gold" if gold else "")
    return layers, specs, notes


def vault_a(seed):
    return vault(seed, False)


def vault_b(seed):
    return vault(seed, True)


# ------------------------------------------------------------------------------------------------------- wreck

def space(L, rng, cols, envelope_y, amp):
    vbands(L, "outline", [(200, "slate0")], dpx=8)
    stars(L, rng, 260, tints=("ice", "rose", "yellow"))
    env = swoosh(L, rng, envelope_y, amp, 120, wvar=0.5)
    nebula(L, rng, cols, env, cells=3, warp=180, streak=0.4, sy=1.8)


def wreck(seed, teal):
    rng = np.random.default_rng(seed)
    W0, W = 960, 1280
    L0 = Layer(W0)
    space(L0, rng, ["violet1", "purple2", "magenta3", "rose4"] if not teal else ["slate1", "teal2", "cyan3", "ice5"],
          190, 80)
    L1 = Layer(W)
    for k in range(5):
        ship(L1, rng, 120 + k * 260 + rng.uniform(-40, 40), rng.uniform(90, 300), rng.uniform(90, 160),
             rng.uniform(16, 26), 1 if k % 2 else -1, ladder("outline slate1 brown1 brown2 olive2 tan3"),
             accent="crimson3", wins=("yellow5", "orange5"), engine=("orange4", "red3", "red2"))
    L2 = Layer(W)
    for y0 in (120, 260):   # chains between the hulls
        y = y0 + 18 * np.sin(L2.X / 160.0)
        L2.put((np.abs(L2.Y - y) < 1.5) & (np.sin(L2.X / 5.0) > -0.3), "slate2")
    L3 = Layer(W)
    ship(L3, rng, 700, 360, 420, 70, -1, ladder("outline outline slate0 slate1 brown1 brown2"), accent="crimson2",
         wins=("orange5", "yellow5"), engine=("red3", "red2", "crimson1"))
    layers = [L0, L1, L2, L3]
    specs = [Spec(0.04, 0.02), Spec(0.16, 0.05), Spec(0.34, 0.1), Spec(0.62, 0.2)]
    notes = "wreck_%s: the Hollow Crown in the %s nebula -- patched pirate hulks chained together." % (
        "b" if teal else "a", "teal" if teal else "purple")
    return layers, specs, notes


def wreck_a(seed):
    return wreck(seed, False)


def wreck_b(seed):
    return wreck(seed, True)


# ------------------------------------------------------------------------------------------------------- crown

def crown(seed, echo):
    rng = np.random.default_rng(seed)
    W0, W = 960, 1280
    L0 = Layer(W0)
    space(L0, rng, ["purple1", "crimson2", "magenta3", "yellow5"] if not echo else ["slate1", "magenta2", "magenta4", "rose5"],
          170, 90)
    L1 = Layer(W)
    base1 = flat_base(W, 360)
    skyline(L1, rng, base1, ladder("outline purple1 purple2 crimson3"), hmin=60, hmax=230, wmin=14, wmax=34,
            gap=(4, 30), kinds=(0.3, 0.3, 0.3, 0.1), win=("yellow6", "yellow5") if not echo else ("magenta5", "rose5"),
            win_on=0.5, mast_light="yellow6" if not echo else "magenta5")
    L2 = Layer(W)
    for cx in np.linspace(80, W - 80, 5):
        m, u = column_profile(L2, cx, 30, rng, bulge=0.05, flare=1.4, ret_u=True)
        L2.shade(m, np.clip(0.6 - u * 0.45, 0, 0.999), ladder("outline purple1 crimson2 yellow4"))
    L3 = Layer(W)
    L3.put((L3.Y < 24) | (L3.Y > 388), "outline")
    for x in np.linspace(0, W, 16, endpoint=False):   # banners
        L3.put((np.abs(wdx(L3.X, x, W)) < 6) & (L3.Y >= 24) & (L3.Y < 70 - np.abs(wdx(L3.X, x, W)) * 2),
               "crimson2" if not echo else "purple1")
    layers = [L0, L1, L2, L3]
    specs = [Spec(0.04, 0.02), Spec(0.16, 0.05), Spec(0.34, 0.1), Spec(0.6, 0.2)]
    notes = "crown_%s: the flagship's throne halls -- gaudy towers%s, columns, banners." % (
        "b" if echo else "a", " gone cold magenta under the Echo" if echo else " with golden windows")
    return layers, specs, notes


def crown_a(seed):
    return crown(seed, False)


def crown_b(seed):
    return crown(seed, True)


SCENES = {f.__name__: f for f in (sky_a, sky_b, rig_a, rig_b, reef_a, reef_b, sunken_a, sunken_b, dunes_a, dunes_b,
                                  vault_a, vault_b, wreck_a, wreck_b, crown_a, crown_b)}
