# KIP KEPLER II: THE FAR LANES

The second 2D action platformer of Kip Kepler in HD pixel art. Half a year after the Gloam fell, Lieutenant Kepler
flies to the rim of the Spiral: the Lodestar, the first beacon of the Corps, has gone dark -- its light stolen,
bottled and sold by the Hollow Crown, a fleet of salvage pirates under Captain Vesper Quill. Four new worlds of nine
levels each (Nimbus Skyharbor in the clouds of a gas giant, Pelagia the drowned moon, the ember wastes of Kharra and
the Hollow Crown's fleet itself), a secret level per episode, 37 new enemy kinds and four new bosses (the
Stormcaller, the Leviathan, the Sphinx Engine and the Echo), wind and updrafts that push and carry Kip, pools that
cost health instead of a life, new music, story pictures and the Commodore's radio messages (German and English).
Everything part 1 has stays: weapons and the Quartermaster, medals, awards, the logbook and bestiary, high scores,
New Game+, boss rush, time trials, challenges, the pause map, quick save, the assist mode and the level editor.
Windows, Linux and the Steam Deck.

Part 2 grew out of part 1 (G:\Tools\Games\KipKepler, 1.3.0): the same engine, checker, autopilot and generators;
every enemy and boss has its own new model (tools/sprites/models/, kit _k2.py, _k2_crew.py, _k2_crown.py), part 1's
tile painters draw the worlds in new colours (tools/tiles/reskin.py), the levels are built by tools/levels/gen2.py
and checked by KeplerTool.

## Build

    .\build.ps1                 # Windows, MSVC: bin\msvc\KipKepler2.exe and bin\msvc\KeplerTool.exe
    bash Deploy/build_linux.sh  # Linux / Steam Deck (WSL Ubuntu 22.04, GCC 12): dist/KipKepler2-<v>-linux-x86_64.tar.gz
    .\Deploy\build_release.ps1  # both packages into dist/

C++20 on raylib 5.5 (its sources in third_party/raylib, no download). The game reads assets/ beside the program, else
the source tree's.

## Play

Keyboard: arrows/WASD run, Up aims up, Down + jump drops through platforms, Space/K/Z jump, Ctrl/J/X or the left
mouse button fire (hold the blaster to charge), L/C or the right mouse button alt fire, Q/E or the wheel switch
weapons, Esc/P pause, F11 or Alt+Enter fullscreen. Gamepad / Steam Deck: stick or d-pad, A jump, X/B/R2 fire, Y/L2
alt fire, LB/RB weapons, Start pause. On the Deck
(`SteamDeck=1`) the game runs fullscreen at 1280 x 800 (640 x 400 virtual pixels).

The saves and settings live in %APPDATA%\KipKepler2 (Linux: ~/.local/share/KipKepler2).

## Layout

| Path | What |
|---|---|
| src/ | the game: App* (menus and flow; AppExtras: radio, medals, awards, logbook, rush, trials; AppMore: death records, ghosts, challenges, bestiary, pause map, quick save, performance display), World* (one level in play: hero, weapons, enemies, bosses, drawing), Physics (shared with the checker), Level (the file format), Checker, Screen (virtual pixels, light, bloom), Assets, Audio, Text, Save, Input |
| src/Editor* | the level editor (Extras > Level editor, 9 slots in the user folder; F1 shows its keys) |
| src/Bot.* | the autopilot (title demo, `--autotest`) on the checker's graph |
| src/tool/ | KeplerTool: `check` (reachability with the hero's own physics), `checkall`, `render` (CPU picture of a level) |
| docs/DESIGN.md | the contract between engine and generators: pixels, physics, the level format, sheets, tiles, sounds |
| docs/LEVELS.md | part 2's worlds, levels and how gen2.py builds them |
| tools/ | the asset generators (Python): common/palette.py, sprites/ (a signed-distance-field baker: 3D parts -> pixel art), tiles/, backgrounds/, sfx/, fonts/, ui/, music/ (ACE-Step via the AudioGenerator), story/ (FLUX stills, pixelated), voices/ (Qwen3-TTS), sfx/make_ambience.py; gpu_queue.py runs the GPU jobs one after another when the GPU is free; autotest_all.py runs the autopilot over all 40 levels |
| assets/ | what the game reads: levels, sprites, tiles, bg, sound, music, fonts, ui, text |

## Test options

    KipKepler2 --level FILE | --episode N --stage M      play a level directly
    KipKepler2 --shot OUT.png [--at X,Y] [--warm S] [--hold rljfu] [--weapons]   a picture after S seconds (tiles for --at)
    KipKepler2 --menu title|main|episodes|levels|shop|options|difficulty|story|tally|pause|map|extras|awards|logbook|bestiary|challenge|radio --shot OUT.png
    KipKepler2 --autotest REPORT [--limit S] [--level FILE | --episode N]   the autopilot: no window, no sound, processor only
    KipKepler2 --demo --perf --seconds S                                    the demo with the performance log, hidden, ended after S
    KipKepler2 --help-look                                                  colour help and large text on (pictures; settings untouched)
    KipKepler2 --editor FILE                                                the level editor on a file
    KipKepler2 --mute --windowed --w W --h H --lang de|en --difficulty 0-2
    KeplerTool check LEVEL [overview.png] | checkall DIR | render LEVEL OUT.png [scale | x y w h]
    KeplerTool deaths LEVEL deaths.txt OUT.png [scale]                    a level with its knockouts (the death map)
