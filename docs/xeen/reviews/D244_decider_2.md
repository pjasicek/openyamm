# D-244, decider 2

| Call | Decision | When |
|---|---|---|
| Toads A/B | height 102 | now |
| Toad C | height 102 | XD-04 |
| Sewer Stalker B/C | height 90/102, radius 80/90 | DD-18, DD-20 |
| Guardian 11601 | height 100, radius 60 | DD-02, X8, XD-10 |
| Sky Golem | leave 215 | - |
| Bosco's Guard | height 142, radius 48 | DD-25 |
| Great Hydra | height 346 | now |
| Zombies | binding scale 125.1 → 100 (drawn ~175), row stays | now |
| Harpies | row 93 → 168 | X8 |
| Mad Fool | radius 60 | now |
| Yak Master | radius 60 (add to its held file) | XD-06 |
| Earth Elem. A, B/C, G | radius 90, 115, 70 | P3, DD-17, XD-19 |
| Other wide radii | leave | - |
| Annihilator | radius 105 | D6, DD-17, DD-22, FD-01 |
| Hornet Queen | radius 85 | now |
| Iguanasaurus, Rocs | leave | - |
| Rollout | (b), keep D-243 | - |

## Reasons

- **Placed rows wait.** A placed actor draws at scale × stored ÷ row. A row change before the rebuild resizes it on screen: harpies would shrink to 93. A binding rescale shows at once.
- **Zombies:** 219 towers over skeletons (195) and barbarians (168). Rescaling keeps X1 right with no rebuild.
- **Harpies:** at 93 they would be half a man's height. MM's Harpy is 200. Bat Queen, same model: 160 for a drawn 168. Harpies fire from sockets.
- **Sky Golem:** golems A–E all draw 240–270 on 215. 270 would change which 256-high openings (D-32) it passes on D7 and FD-03.
- **Great Hydra:** walks, spawns only on outdoor X7. At 346, missiles leave at the necks (0.7 × h = 242). MM's Hydra C is 530.
- **Radius rule:** change only where radius > max(60, reach) + 15, and set it to that. Indoors, D-32's limit already makes every body meet walls and doors at 60. Above 60, radius only sets melee standoff, crowding, the hit cylinder and outdoor collision. 60–74 is MM's humanoid norm (121 engine rows at 60).
- **Long bodies:** Rocs match MM exactly (100/120/140). A 200 trunk radius would be a 400-wide disc.
- **Stalkers, Annihilator:** about 0.8 × trunk, so the party stops at the body.

## Rollout

(a) means 13 new maps plus D-243's 8: 21 rebuilds. Each needs a bake, playtests, story segments and a save-state reset. Some have other sessions' uncommitted work.

Until then, bodies draw at the right size; only the cylinders are off (missiles hit air over a toad, the party walks into a robot's flank). Nothing blocks progress.

A script that rewrites only stored sizes in a scene would hand-edit generated files (AGENTS.md). It is legitimate only as an `oymap build` mode with the full checks. Not worth it.

Ask: one held file per map in `remake_d/bindings/held/`, and `check_actor_heights.py` lists them per map.

## Measured

- Values: `collision_fit.json`.
- Trunk probe: zombie, harpy and witch tops are their heads.
- Placed: Annihilator 56 (FD-01 28, DD-17 20), Guardian 28, harpies 29, Stalker B 40. None for the "now" rows.
- `check_actor_heights --all`: harpies, Guardian and Sky Golem fire from sockets.
- X8, P3, XD-04 are BLVs; D6 is outdoor.
