"""Part 2's enemies drawn by part 1's models in the new worlds' colours: a model module's source with the ramp names
in its colour strings swapped ("steel:5" -> "tan:5"), its materials renamed (so two derived models never share a
material in one worker) and its sheet renamed, run as a fresh module. Materials it borrows from the shared modules
(_e12_common, _e34_common) are registered again under its own name in its own colours.

    from models._derive import derive
    globals().update(derive("sweeper", "deckhand", {"steel": "tan", "slate": "brown"}))
"""
import os
import re
import types

HERE = os.path.dirname(os.path.abspath(__file__))
_count = [0]


def _calls(src):
    """name -> the full text of each material("name", ...) call in src."""
    out = {}
    for m in re.finditer(r'material\(\s*"(\w+)"', src):
        i, depth = m.end(), 1
        while depth:
            c = src[i]
            depth += c == "("
            depth -= c == ")"
            i += 1
        out[m.group(1)] = src[m.start():i]
    return out


_SHARED = {}
for _f in ("_e12_common.py", "_e34_common.py"):
    _SHARED.update(_calls(open(os.path.join(HERE, _f), encoding="utf-8").read()))


def derive(base, new, ramps, title=None):
    path = os.path.join(HERE, base + ".py")
    src = open(path, encoding="utf-8").read()
    names = "|".join(sorted(ramps, key=len, reverse=True))

    def recolour(text):
        if not names:
            return text
        return re.sub(r'"(%s):(\d)"' % names, lambda m: '"%s:%s"' % (ramps[m.group(1)], m.group(2)), text)

    own = set(_calls(src))
    borrowed = [n for n in _SHARED if n not in own and re.search(r'"%s"' % n, src)]
    src = recolour(src)
    # Borrowed materials: registered again at the end of the module (before any frame is drawn).
    extra = []
    for n in borrowed:
        call = recolour(_SHARED[n])
        extra.append(call.replace('"%s"' % n, '"%s__%s"' % (new, n), 1))
    if extra:
        src += "\n\nfrom bake import material as _material_again  # noqa: E402\n"
        src += "\n".join(e.replace("material(", "_material_again(", 1) for e in extra) + "\n"
    for mat in sorted(own | set(borrowed), key=len, reverse=True):
        src = re.sub(r'"%s"' % mat, '"%s__%s"' % (new, mat), src)
    # The sheet.
    src = src.replace('"%s"' % base, '"%s"' % new)
    if title:
        src = re.sub(r'(make_sheet\("%s", *\w+, *\w+, *)"[^"]*"' % new, lambda m: m.group(1) + '"%s"' % title, src)
    _count[0] += 1
    mod = types.ModuleType("models.%s_from_%s_%d" % (new, base, _count[0]))
    mod.__file__ = path
    exec(compile(src, path, "exec"), mod.__dict__)
    return {k: v for k, v in mod.__dict__.items() if not k.startswith("__")}
