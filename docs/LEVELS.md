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
an early flat stretch and its door stands before the last section; galleries with crystals hang over other flat
stretches; a hollow block with fake walls hides each level's secret.
