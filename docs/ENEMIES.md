# KIP KEPLER II -- enemies

Each kind has its own model (`tools/sprites/models/<id>.py`; shared kit `_k2.py`, `_k2_crew.py`, `_k2_crown.py`);
behaviour in src/Content.cpp (brain) and src/WorldEnemies.cpp. Names and how to beat them: the bestiary
(assets/text/<lang>/bestiary.txt).

| Ep | Kinds (brain) |
|---|---|
| 1 | deckhand (walker), skygunner (shooter), gullbot (flier), stormbuoy (floater), ballooner (bomber), cargoclaw (charger), ropemonkey (hopper), nestbarge (spawner), fanbot (guster) |
| 2 | shellcrab (armoured walker), squirter (lobber), jellyfloat (flier), urchin (dropper), puffer (floater), sharkbot (charger), diver (shooter), clamhatch (spawner), tidebiter (eel) |
| 3 | scarab (walker), vulturebot (swooper), sandhopper (hopper), sunturret (turret), tombguard (armoured walker), sandshark (burrower), jackal (charger), obelisk (spawner), sunsniper (sniper) |
| 4 | deckbot (walker), musketeer (shooter), parrotbot (flier), cannoneer (heavy), jetcorsair (gunship), phantom (blinker), echoeye (beamer), brig (spawner), riggerbot (rider), deflector (mirror) |
| bosses | stormcaller (e1, flier), leviathan (e2, slow giant), sphinx (e3, walker), echo (e4, final) |

## Looks

* **Nimbus** (brass, red lacquer, canvas): deckhand a keg robot with a mop; skygunner a red-coated gunner with a
  tricorn and a blunderbuss; gullbot a mechanical seagull; stormbuoy a striped sky buoy with a crackling storm cage;
  ballooner a striped balloon with a gondola; cargoclaw a tracked loader with a crane claw; ropemonkey a long-armed
  monkey in flying goggles; nestbarge a dovecote roost on barrels; fanbot a caged gale fan.
* **Pelagia** (coral, shell, bioluminescence, verdigris): shellcrab a hermit crab behind its big claw; squirter a
  giant sea squirt; jellyfloat a jellyfish; urchin a spiny urchin on a kelp cord; puffer a pufferfish; sharkbot a
  robot shark on four legs; diver a brass deep-diver with a harpoon gun; clamhatch a giant clam with a pearl;
  tidebiter an anglerfish.
* **Kharra** (sandstone, gold, lapis, turquoise): scarab a lapis-shelled beetle with a sun disc between its horns;
  vulturebot a bronze vulture that hangs under the vault; sandhopper a giant locust; sunturret a sun disc on a
  plinth; tombguard a stone guardian with a tall shield; sandshark a sand-swimming shark-skink; jackal a black and
  gold jackal automaton; obelisk an obelisk with an eye glyph; sunsniper a robed marksman with a gold mask.
* **The Hollow Crown** (timber, tarnished brass, navy and crimson, the Echo's violet): the clockwork crews share a
  cracked porcelain mask with violet eyes and a wind-up key -- deckbot a striped sailor with a cutlass, musketeer
  with a plumed hat and a long musket, riggerbot with a peg leg, a hook and a pistol, deflector behind a gilded
  looking-glass, jetcorsair under a twin-rocket pack, cannoneer an ironclad with a shoulder mortar; parrotbot a
  clockwork parrot; phantom a drowned captain's ghost with a lantern; echoeye the flagship's possessed telescope;
  brig a barred cell on deck.
* **Bosses**: stormcaller a brass weather machine; leviathan a mechanical sea serpent; sphinx a lion-bodied machine
  whose headcloth opens into missile pods; echo the crews' mask grown huge under the Hollow Crown, with a corona of
  broken masts, floating gauntlets and a mantle of torn sails.
