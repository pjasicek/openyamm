# D-244, decider 3

## Calls

| Call | Decision | When |
| --- | --- | --- |
| Toads A/B | height 102 | now |
| Toad C | 102 (tier override) | XD-04 |
| Sewer Stalker B / C | height 90 / 102, radius 90 / 100 | radius now; height at DD-18 + DD-20 |
| Guardian 11601 | height 100, radius 60 | radius now; height at DD-02 + X8 + XD-10 |
| Sky Golem 11594 | leave 215 | — |
| Bosco's Guard | 142 / 51 (Mad Dwarf B on the same body) | DD-25 |
| Great Hydra | 346 | now |
| Zombies | binding scale 125.1 → **95.0** (drawn 166); row stays | now |
| Harpies | row 93 → **170** | X8 |
| Humanoid radii | leave | — |
| Guardian, Yak Master, earth elementals | max(reach, 1.3 × trunk): 60, 66, A 92, B/C 114, G 69 | now |
| Mad Fool | 57 (the Polter-Fool's, same body) | now |
| Annihilator / Hornet Queen | 106 / 80 | now |
| Iguanasaurus, Rocs | leave | — |
| Rollout | (c) | |

## Reasons

- **Radius rows can go in now:** the drawn size follows height only.
- **Radius matters little.** Indoors, walls see at most 60 (`levelRadiusLimit`). Outdoors, walking monsters use 40. The rest is crowding, party blocking and hit size. MM6–MM8 give bodies 160–200 tall a radius of 60–90 (Vampire 68, Zombie 64, Cleric Moon 74, Lich 79), so the humanoid rows stay. The Guardian's 90 and the elementals' 111–140 came from other bodies.
- **Zombie: rescale.** Its original sprite is 119 px, like the orc (drawn 171) and shorter than the barbarian (148 px, drawn 168). 125.1 is MM7's scale for a 216 px sprite. A rescale reaches every zombie without a rebuild.
- **Harpy: the row.** The original sprite is 137 px (man-sized), and D-243 gave the Bat Queen on the same model about 160. Applied before X8's rebuild, the row would draw X8's placed harpies at half size.
- **Great Hydra.** It releases from `head3`, so only its hit cylinder changes. It spawns on X7 and in the XD-20 arena (floors clear 382 or more).
- **Sky Golem.** 270/215 is at the tolerance edge, and Golems B and C (drawn 240 and 260) share the row. It is melee only: two rebuilds buy nothing visible.
- **Rows on several maps go in together.** Lowering the Guardian at DD-02's rebuild would draw X8's and XD-10's Guardians at 1.6× until those maps are rebuilt.

## Rollout (c)

- **Now, no map rebuild:** the zombie rescale, the unplaced rows and the radius-only rows.
- **Held:** each placed height row goes in at its map's next scheduled rebuild (D-243). A row placed on several maps goes in at one pass when any of them is due, and that pass rebuilds its group: DD-03 + XD-24, DD-18 + DD-20, DD-02 + X8 + XD-10. That adds 7 maps to remake_d's 8.
- **Not (a):** 15 rebuilds, each with a bake, playtests and story segments, on maps other sessions are editing. Meanwhile bodies are right-sized; only the cylinder is off.
- **Scene-only refresh:** patching `.scene.yml` is a hand edit of a generated file. Rebuilding from the unchanged L4 is legitimate but not cheap: the scene is a bake dependency, and the other sessions' work would ship with it.
- **Saves** keep actor heights, and the layout identity ignores them. A visited map keeps its old heights until it refills; accept this while Xeen is alpha.

## Measured

- **Original sprite heights (px):** orc 114–121, barbarian 148, ogre 132, zombie 119, harpy 137, Bat Queen 147.
- **`check_monster_fit` with overridden heights:** Sky Golem 270 at FD-03, harpies 170 at X8 and Hydra 346 at XD-20 give 0 stuck. A control run at 5000 wedges FD-03's golems at openings 384–448 high.
- **`ceiling_check`:** at XD-20, 1.2 % of the floor is under 346 (rims only). X8 clears more than 5,000 over every harpy.
