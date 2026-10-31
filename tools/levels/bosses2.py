"""KIP KEPLER II's boss levels: part 1's four arenas, each given to the part-2 boss that fights the way the old one
did (World::stepBoss by kind): the STORMCALLER flies like the Broodmother, the LEVIATHAN slams like the Colossus,
the SPHINX ENGINE walks and fires missiles like the Warden, the ECHO hovers like the Gloam. Header, legend (the
escorts become the new worlds' kinds), signs and the logbook page are rewritten; the maps stay.

    python tools/levels/bosses2.py
"""
import os
import re

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PART1 = os.path.join(os.path.dirname(ROOT), "KipKepler", "assets", "levels")
OUT = os.path.join(ROOT, "assets", "levels")

# new level: (part 1 arena, header, legend kind renames)
BOSSES = {
    "e1l9": ("e2l9", {"name": "The Stormcaller", "name.de": "Der Sturmrufer", "theme": "sky", "tint": "3", "bg": "sky_b",
                      "music": "e1_sky", "bossmusic": "boss_e1", "dark": "0.15", "par": "180"},
             {"broodmother": "stormcaller", "leaper": "ropemonkey", "mothling": "gullbot", "spitter": "skygunner"}),
    "e2l9": ("e3l9", {"name": "The Leviathan", "name.de": "Der Leviathan", "theme": "sunken", "tint": "0", "bg": "sunken_a",
                      "music": "e2_sunken", "bossmusic": "boss_e2", "dark": "0.3", "par": "150"},
             {"colossus": "leviathan", "wisp": "jellyfloat", "crystalcrab": "shellcrab", "shardling": "puffer",
              "minerbot": "diver"}),
    "e3l9": ("e1l9", {"name": "The Sphinx Engine", "name.de": "Die Sphinxmaschine", "theme": "vault", "tint": "3",
                      "bg": "vault_b", "music": "e3_vault", "bossmusic": "boss_e3", "dark": "0.3", "par": "180"},
             {"warden": "sphinx", "sentry": "tombguard", "hoverdrone": "vulturebot", "turret": "sunturret"}),
    "e4l9": ("e4l9", {"name": "The Echo", "name.de": "Das Echo", "theme": "crown", "tint": "3", "bg": "crown_b",
                      "music": "e4_crown", "bossmusic": "boss_e4", "dark": "0.35", "par": "240"},
             {"gloam": "echo", "trooper": "musketeer", "blinker": "phantom", "jetpacker": "jetcorsair",
              "lasereye": "echoeye"}),
}
LIGHTS = {"cyan": "yellow", "violet": "orange", "red": "orange", "magenta": "magenta"}


def main():
    for new, (old, header, kinds) in BOSSES.items():
        lines = open(os.path.join(PART1, old + ".txt"), encoding="utf-8").read().split("\n")
        a = lines.index("map")
        legend = [l for l in lines[:a] if l.startswith("legend")]
        out = ["# %s -- part 1's %s arena for part 2 (tools/levels/bosses2.py)" % (new, old)]
        out += ["%-9s %s" % kv for kv in header.items()]
        for l in legend:
            w = l.split()
            ch, kind, rest = w[1], w[2], w[3:]
            if kind in ("enemy", "boss") and rest and rest[0] in kinds:
                rest[0] = kinds[rest[0]]
            if kind == "sign":
                rest = ["sign.%s.boss" % new]
            if kind == "lore":
                rest = ["%s_page" % new]
            if kind == "light" and rest and rest[0] in LIGHTS:
                rest[0] = LIGHTS[rest[0]]
            out.append("legend %s  %s" % (ch, " ".join([kind] + rest)))
        out += lines[a:]
        text = "\n".join(out)
        if not text.endswith("\n"):
            text += "\n"
        open(os.path.join(OUT, new + ".txt"), "w", encoding="utf-8", newline="\n").write(text)
        print(new, "<-", old)


if __name__ == "__main__":
    main()
