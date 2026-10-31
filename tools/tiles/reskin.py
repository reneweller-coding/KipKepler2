"""Part 2's tile themes are drawn by part 1's theme painters with other ramps: a theme module's source with its
ramp assignments (`ST = RAMPS["steel"]` ...) renamed is run as a fresh module, so every colour table built from the
ramps changes too; plus a liquid of the new world's own colour.

    from reskin import derive
    globals().update(derive("station", {"ST": "tan", "SL": "brown"}, liquid=("violet", "magenta", True, 31)))
"""
import os
import re
import types

from parts import liquid_tiles
from tilelib import RAMPS

HERE = os.path.dirname(os.path.abspath(__file__))
PARTS = ("terrain_a", "terrain_b", "back", "platform", "blocks", "liquid", "deco", "TINTS")
_count = [0]


def derive(base, swaps, liquid=None):
    """The painters of theme `base` with the ramps renamed in `swaps` (global name -> palette ramp name).
    liquid = (body ramp, crest ramp, glows, seed) replaces the base's liquid."""
    path = os.path.join(HERE, "theme_%s.py" % base)
    src = open(path, encoding="utf-8").read()
    for name, ramp in swaps.items():
        src, n = re.subn(r'^%s = RAMPS\["\w+"\]' % name, '%s = RAMPS["%s"]' % (name, ramp), src, flags=re.M)
        assert n, (base, name)
    _count[0] += 1
    mod = types.ModuleType("theme_%s_copy%d" % (base, _count[0]))
    mod.__file__ = path
    exec(compile(src, path, "exec"), mod.__dict__)
    out = {p: getattr(mod, p) for p in PARTS if hasattr(mod, p)}
    if liquid is not None:
        body, crest, glow, seed = liquid
        B, K = RAMPS[body], RAMPS[crest]

        def own_liquid():
            ramp = [B[1], B[2], B[3], B[4], K[4], K[5]]
            return liquid_tiles(ramp, (K[5], K[7]), glow=glow, seed=seed, line_col=B[4], bubble_cols=(K[5], K[7]))
        out["liquid"] = own_liquid
    return out
