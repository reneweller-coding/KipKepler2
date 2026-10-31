"""Shared kit of part 2's enemy sheets (KIP KEPLER II: The Far Lanes).

* `K2`        the sheet scaffold of models/_e34_common.Enemy, previews on part 2's tile sets per episode
              (1 Nimbus: sky, rig; 2 Pelagia: reef, sunken; 3 Kharra: dunes, vault; 4 Hollow Crown: wreck, crown)
* materials   one look per world, prefixed "k2_" (models add their own, prefixed with their sheet id)
* shapes      `chain` (a body of round cones along points), `wing`, `fin`, `bar_x` / `bar_z`, `ring_z`
* `lineup`    the first frames of many sheets side by side on part 2's backdrops (python models/_k2.py out.png a b c)

World units are target pixels, x forward (sheets face right), y up, z towards the viewer; origin = render anchor.
"""
import math
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parents[1]
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from bake import (Capsule, Cylinder, Extrude, RoundCone, Sheet, Torus, Union, material)  # noqa: E402
from models._e34_common import (TAU, Biped, Enemy, _read_sheet, backdrop, below_ground, chip, flash,  # noqa: E402,F401
                                glitch, puff, recolor, spark, sparkle, walk_feet, world_preview)

THEMES = {1: ("sky", "rig"), 2: ("reef", "sunken"), 3: ("dunes", "vault"), 4: ("wreck", "crown")}

# ---------------------------------------------------------------------------------------------------------- Nimbus
# The sky pirates' machines: polished brass, red lacquer, sail canvas, teak; amber lamps; storm light in cyan.
material("k2_brass", ["brown:1", "brown:3", "orange:4", "yellow:5", "yellow:6", "yellow:7"], style="metal",
         bands=[-0.45, -0.05, 0.35, 0.66], spec=0.9)
material("k2_brass_dk", ["outline", "brown:1", "brown:2", "orange:3", "yellow:5"], style="metal",
         bands=[-0.35, 0.05, 0.5], spec=0.9)
material("k2_red", ["crimson:1", "crimson:2", "red:3", "red:4", "red:5"], bands=[-0.45, -0.05, 0.4, 0.75])
material("k2_canvas", ["tan:3", "tan:4", "tan:5", "tan:6", "white"], bands=[-0.5, -0.1, 0.35, 0.8])
material("k2_teak", ["outline", "brown:1", "brown:2", "brown:3", "brown:4"], bands=[-0.4, 0.0, 0.4, 0.75])
material("k2_iron", ["outline", "slate:1", "slate:2", "steel:3", "steel:5"], style="metal", bands=[-0.4, 0.05, 0.5],
         spec=0.9)
material("k2_amber", ["orange:4", "yellow:6", "yellow:7", "white"], style="emit", bands=[0.3, 0.65, 0.9], prio=3.0)
material("k2_amber_dim", ["brown:2", "orange:3", "orange:4"], style="emit", bands=[0.4, 0.8], prio=2.5)
material("k2_storm", ["blue:4", "cyan:5", "cyan:6", "white"], style="emit", bands=[0.3, 0.6, 0.85], prio=3.0)
material("k2_storm_dim", ["blue:2", "blue:3", "cyan:4"], style="emit", bands=[0.4, 0.8], prio=2.5)
material("k2_rope", ["brown:2", "tan:3", "tan:4", "tan:5"], bands=[-0.3, 0.2, 0.7], inner=False)

# ---------------------------------------------------------------------------------------------------------- Pelagia
# Reef life (coral, shell, kelp; bioluminescence in cyan and rose) and the pirates' divers (brass gone verdigris).
material("k2_coral", ["crimson:2", "rose:3", "rose:4", "rose:5", "rose:6"], bands=[-0.45, -0.05, 0.4, 0.75])
material("k2_shell", ["brown:2", "tan:4", "tan:5", "rose:6", "white"], bands=[-0.45, -0.05, 0.4, 0.8])
material("k2_kelp", ["outline", "teal:1", "green:2", "teal:3", "green:4"], bands=[-0.4, 0.0, 0.4, 0.75])
material("k2_sea", ["blue:1", "blue:2", "teal:3", "teal:4", "cyan:5"], bands=[-0.45, -0.05, 0.4, 0.75])
material("k2_belly", ["slate:3", "ice:4", "ice:5", "ice:6"], bands=[-0.3, 0.2, 0.65])
material("k2_verdigris", ["teal:1", "teal:2", "teal:3", "cyan:4", "ice:6"], style="metal", bands=[-0.4, 0.05, 0.5],
         spec=0.9)
material("k2_biolum", ["teal:4", "cyan:5", "cyan:6", "white"], style="emit", bands=[0.3, 0.6, 0.85], prio=3.0)
material("k2_biolum_dim", ["teal:2", "teal:3", "cyan:4"], style="emit", bands=[0.4, 0.8], prio=2.5)
material("k2_rosy", ["magenta:4", "rose:5", "rose:6", "white"], style="emit", bands=[0.3, 0.6, 0.85], prio=3.0)
material("k2_glass", ["blue:2", "teal:3", "cyan:5", "ice:6", "white"], style="glass", bands=[-0.2, 0.3, 0.7],
         spec=0.92)

# ---------------------------------------------------------------------------------------------------------- Kharra
# The founders' guards (sandstone, gold, lapis, turquoise light) and desert creatures (sand, black chitin, gold).
material("k2_stone", ["brown:2", "brown:3", "tan:4", "tan:5", "tan:6"], bands=[-0.45, -0.05, 0.4, 0.78])
material("k2_gold", ["brown:2", "orange:3", "yellow:5", "yellow:6", "yellow:7"], style="metal",
         bands=[-0.4, 0.05, 0.5], spec=0.9)
material("k2_lapis", ["outline", "blue:1", "blue:2", "blue:3", "blue:4"], bands=[-0.4, 0.0, 0.4, 0.75])
material("k2_chitin", ["outline", "slate:1", "violet:1", "blue:2", "blue:4"], style="metal",
         bands=[-0.35, 0.05, 0.5], spec=0.88)
material("k2_sand", ["brown:2", "orange:3", "tan:4", "tan:5", "tan:6"], bands=[-0.45, -0.05, 0.4, 0.78])
material("k2_turq", ["teal:4", "cyan:5", "cyan:6", "white"], style="emit", bands=[0.3, 0.6, 0.85], prio=3.0)
material("k2_turq_dim", ["teal:2", "teal:3", "cyan:4"], style="emit", bands=[0.4, 0.8], prio=2.5)
material("k2_sun", ["orange:4", "yellow:6", "yellow:7", "white"], style="emit", bands=[0.25, 0.6, 0.88], prio=3.0)
material("k2_cloth", ["brown:1", "brown:3", "tan:4", "tan:5", "tan:6"], bands=[-0.5, -0.1, 0.35, 0.75])

# ---------------------------------------------------------------------------------------------------------- Hollow Crown
# The automaton crews of the wreck fleet: dark ship timber, tarnished brass, navy and crimson cloth, bone white,
# and the Echo's violet light in their eyes and seams.
material("k2_timber", ["outline", "brown:0", "brown:1", "brown:2", "brown:3"], bands=[-0.4, 0.0, 0.4, 0.75])
material("k2_tarnish", ["outline", "olive:1", "olive:3", "yellow:4", "yellow:6"], style="metal",
         bands=[-0.4, 0.05, 0.5], spec=0.9)
material("k2_navy", ["outline", "blue:1", "blue:2", "blue:3", "blue:4"], bands=[-0.45, -0.05, 0.4, 0.75])
material("k2_crimson", ["outline", "crimson:1", "crimson:2", "red:3", "red:4"], bands=[-0.45, -0.05, 0.4, 0.75])
material("k2_bone", ["slate:3", "grey:4", "grey:5", "grey:6", "white"], bands=[-0.5, -0.1, 0.35, 0.8])
material("k2_echo", ["violet:4", "magenta:5", "magenta:6", "white"], style="emit", bands=[0.3, 0.6, 0.85], prio=3.0)
material("k2_echo_dim", ["purple:2", "violet:3", "violet:4"], style="emit", bands=[0.4, 0.8], prio=2.5)
material("k2_ghost", ["purple:3", "violet:4", "violet:5", "violet:6", "ice:7"], style="emit",
         bands=[0.15, 0.4, 0.65, 0.88], prio=1.6, line="purple:1", line_lit="purple:2")


# ---------------------------------------------------------------------------------------------------------- scaffold

class K2(Enemy):
    """Enemy (models/_e34_common.py) with previews on part 2's tile sets; `episode` 1-4."""

    def sheets(self, frames):
        sh = Sheet(self.name, self.size, self.anchor, cols=16, title=self.title)
        for name, dx, dy, note in self.points:
            sh.point(name, dx, dy, note)
        for n in self.notes:
            sh.note(n)
        for name, fps, mode, count, note, order in self.anims:
            idx = sh.anim(name, fps, mode, [frames[(name, i)] for i in range(count)], note=note)
            if order is not None:
                sh.anims[-1] = (name, fps, mode, [idx[k] for k in order], note)
        try:
            ctx = [self.context.get(a[0], self.default_context) for a in self.anims]
            world_preview(sh, THEMES[self.episode], ctx)
        except Exception as ex:  # previews must never break a build
            print(f"{self.name}: world preview failed: {ex}")
        return [sh]


# ---------------------------------------------------------------------------------------------------------- shapes

def chain(pts, mat):
    """A body of round cones through points (x, y, z, r): eels, tails, tentacles, necks."""
    return Union(*[RoundCone(a[:3], b[:3], a[3], b[3]).m(mat) for a, b in zip(pts[:-1], pts[1:])])


def bar_x(r, x0, x1, y=0.0, z=0.0, rr=0.0):
    return Cylinder(r, abs(x1 - x0) / 2, rr=rr).rot(0, 0, -90).at((x0 + x1) / 2, y, z)


def bar_z(r, z0, z1, x=0.0, y=0.0, rr=0.0):
    return Cylinder(r, abs(z1 - z0) / 2, rr=rr).rot(90, 0, 0).at(x, y, (z0 + z1) / 2)


def ring_z(R, r, x=0.0, y=0.0, z=0.0):
    return Torus(R, r).rot(90, 0, 0).at(x, y, z)


def wing(outline, t=0.45, r=0.2):
    """A flat wing from a 2D outline (x along the body, y = span outwards) lying in the xz plane (span towards +z).
    Flap it with .rot(angle, 0, 0) about the body axis (positive raises a +z wing)."""
    return Extrude([(x, y) for x, y in outline], t, r=r).rot(90, 0, 0)


def fin(outline, t=0.4, r=0.15):
    """A flat fin in the xy plane (dorsal fins, crests, tail flukes)."""
    return Extrude(outline, t, r=r)


def tube(a, b, r):
    return Capsule(a, b, r)


# ---------------------------------------------------------------------------------------------------------- lineup

def lineup(names, out, anim=None, scale=3, frame_k=0, episodes=(1, 2, 3, 4)):
    """All sheets side by side at 1x, feet on one floor line, on the backdrops of the given episodes."""
    sheets = [_read_sheet(n) for n in names]
    gap = 6
    W = sum(s[0] for s in sheets) + gap * (len(sheets) + 1)
    top = max(s[2][1] for s in sheets)
    H = top + 16
    rows = []
    for ep in episodes:
        for th in THEMES[ep]:
            for wall in (True, False):
                gy = 6 + top
                im = backdrop(th, W, H, gy, wall)
                x = gap
                for (fw, fh, anchor, anims, get), n in zip(sheets, names):
                    a = anim if anim in anims else next(iter(anims))
                    idx = anims[a]
                    f = get(idx[min(frame_k, len(idx) - 1)])
                    im.alpha_composite(Image.fromarray(f, "RGBA"), (x, gy - anchor[1]))
                    x += fw + gap
                rows.append(im.convert("RGB"))
    img = Image.new("RGB", (W, sum(r.height for r in rows)))
    y = 0
    for r in rows:
        img.paste(r, (0, y))
        y += r.height
    img.resize((W * scale, img.height * scale), Image.NEAREST).save(out)


def contact(name, out, scale=3, bg=(40, 44, 60)):
    """Every animation of one sheet as a row of frames at `scale` (frame borders in a darker tone)."""
    fw, fh, anchor, anims, get = _read_sheet(name)
    n = max(len(v) for v in anims.values())
    uniq = {k: list(dict.fromkeys(v)) for k, v in anims.items()}
    n = max(len(v) for v in uniq.values())
    img = Image.new("RGBA", ((fw + 2) * n, (fh + 2) * len(uniq)), bg + (255,))
    for r, (a, idx) in enumerate(uniq.items()):
        for c, i in enumerate(idx):
            img.alpha_composite(Image.fromarray(get(i), "RGBA"), (c * (fw + 2) + 1, r * (fh + 2) + 1))
    img = img.convert("RGB")
    img.resize((img.width * scale, img.height * scale), Image.NEAREST).save(out)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="lineup / contact sheets of part 2's enemies")
    ap.add_argument("out")
    ap.add_argument("names", nargs="+")
    ap.add_argument("--anim", default=None)
    ap.add_argument("--k", type=int, default=0)
    ap.add_argument("--scale", type=int, default=3)
    ap.add_argument("--ep", default="1,2,3,4")
    ap.add_argument("--contact", action="store_true", help="one contact sheet per name: <out>_<name>.png")
    a = ap.parse_args()
    if a.contact:
        for n in a.names:
            contact(n, a.out.replace(".png", f"_{n}.png"), a.scale)
    else:
        lineup(a.names, a.out, a.anim, a.scale, a.k, tuple(int(v) for v in a.ep.split(",")))
