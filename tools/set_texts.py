"""KIP KEPLER II: sets text keys in assets/text/<lang>.txt and the per-episode/radio files (replaces the value of a
key that exists, appends one that does not). Usage: python tools/set_texts.py <module.py> -- the module defines TEXT =
{file: {key: value}} with file relative to assets/text."""
import importlib.util
import sys

ROOT = "G:/Tools/Games/KipKepler2/assets/text/"


def set_keys(path, keys):
    p = ROOT + path
    try:
        s = open(p, "rb").read().decode("utf-8")
    except FileNotFoundError:
        s = ""
    crlf = "\r\n" in s
    lines = s.replace("\r\n", "\n").split("\n")
    index = {}
    for i, l in enumerate(lines):
        if " = " in l and not l.startswith("#"):
            index[l.split(" = ", 1)[0].strip()] = i
    added = 0
    for k, v in keys.items():
        if k in index:
            lines[index[k]] = "%s = %s" % (k, v)
        else:
            if lines and lines[-1] == "":
                lines.insert(len(lines) - 1, "%s = %s" % (k, v))
            else:
                lines.append("%s = %s" % (k, v))
            added += 1
    s = "\n".join(lines)
    if crlf:
        s = s.replace("\n", "\r\n")
    open(p, "wb").write(s.encode("utf-8"))
    print("%-20s %d keys (%d new)" % (path, len(keys), added))


spec = importlib.util.spec_from_file_location("texts", sys.argv[1])
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
for path, keys in mod.TEXT.items():
    set_keys(path, keys)
