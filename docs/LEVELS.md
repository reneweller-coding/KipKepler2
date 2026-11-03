# KIP KEPLER II -- the levels

Built by `tools/levels/gen2.py` (36 levels and the 4 secret levels) and `tools/levels/bosses2.py` (the 4 boss
arenas, taken from part 1). Each level is checked with `bin/msvc/KeplerTool.exe check`: every crystal and the exit
reachable, no traps, no way-back gaps, and every pool left with at most two hits (`deep pool cells 0`); a level that
fails is built again with the next seed. `python tools/autotest_all.py` runs the autopilot over all 40.

| Episode | Themes | Sections it likes |
|---|---|---|
| 1 Nimbus Skyharbor | sky (outdoor), rig | updrafts, wind runs, movers over storm gas, laser fences, springs |
| 2 Pelagia | reef (outdoor), sunken | pools with tide biters, pillars, bubble updrafts, crumbling bridges |
| 3 Kharra | dunes (outdoor), vault | crumbling sandstone, quicksand pools, springs, spikes, sandstorm runs |
| 4 The Hollow Crown | wreck (outdoor), crown | conveyors, movers with riggers, laser fences, coolant pools |

Rules the sections keep (physics in docs/DESIGN.md): gaps at most 4 cells (2 against wind), steps at most 3 cells,
pool surfaces one cell below the floor, ladders of one-way platforms every 3 rows with the top one next to the way
on, updraft columns right in front of the ledge they lift to (and plain air beside them to drop back down), the
hero's start on a flat landing, the exit on a flat stretch at the end. From stage 2 a blue key waits in a loft over
an early flat stretch, a gold one too from stage 5, each door in a plain room further on; galleries with crystals
hang over most other flat stretches.

The puzzles, put into every level's chain of sections: a vault (a teleporter pad on a ledge over the way -- walking
under it never beams -- to a sealed room ten rows down in the rock: rows of treasure, a special treasure, a
power-up, from stage 3 sometimes a guard; a pad back) in every level and a second one from stage 5; a lever puzzle
from stage 2 and a second one from stage 6: either a wall across the way that a lever on a high shelf opens
(platforms up to it; the wall stands far enough off that a jump from the shelf does not land in it), or a pit too
wide to jump whose bridge (`toggle <group> empty`) appears when the lever on the far bank is shot. Crusher halls
(low, crushers slamming from the ceiling or a gantry, treasure under them as bait) in every episode, most in Kharra.

Secrets: hollow blocks with fake walls (the secret zone, treasure and a power-up, big health or a special treasure)
on up to two flat stretches, and hollows at the foot of the climbing shafts -- about three a level. Treasure arcs
over gaps and spikes, rows along the movers and conveyors and over crumbling bridges, a sign with a word from the
locals in every level (sign.e<N>.f1-f8). About 15-25 crystals and 40-90 treasures a level.

Weapons lie in e1l3 e1l6 e2l2 e2l5 e3l2 e3l6 e4l2 e4l5, part 2's own in e1l5 (storm cannon), e2l3 (harpoon), e3l4
(sandblaster) and e4l3 (parrot drone), each with a sign beside it.
