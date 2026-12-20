# D-244: collision cylinders of the remade Xeen monsters (2026-12-01)

The user, after the model remake and triangle reduction: check the collision shapes and radii; "do what you proposed;
if not sure ask 3 deciders which converge to a best solution". Brief: `DECIDER_BRIEF_20261201b.md`. Measurements:
`level_generation/creatures/xeen_tiers_claude/remake_viewer/collision_fit.py` (110 bindings; 54 outside the rules).
Answers: `D244_decider_1.md`, `_2.md`, `_3.md`. Reconciled by majority. Values where all three differed take the
middle value. One factual split was settled by checking the file.

| Call | D1 | D2 | D3 | Outcome |
|---|---|---|---|---|
| Rollout | (b) no rebuilds, all held | (c) hybrid | (c) hybrid | **(c):** bindings, unplaced rows and radius-only edits now (radius never changes the drawn size); placed heights held for each map's scheduled rebuild (D-243 stands). A row placed on several maps goes in on all of them in one pass. No scene-only refresh (a generated file; also a bake input) |
| Toads A/B / C | 102 now / held | same | same | **102 now; Toad C held (XD-04)** |
| Sewer Stalkers B/C | 90/102, r 80/90, held | 90/102 held, r 88/100 now | 90/102 held, r 90/100 now | **r 88/100 now; height 90/102 held (DD-18 + DD-20)** |
| Guardian 11601 | 100, r 60, held | h held, r 55 now | h held, r 60 now | **r 60 now; height 100 held (DD-02 + X8 + XD-10)** |
| Sky Golem | leave | 270 at rebuild | leave | **leave** (215, edge of tolerance, shared with B/C) |
| Bosco's Guard | 142/48 held | binding lacks `scale_reference` | 142/51 held | **binding fixed now** (`scale_reference: Xeen Mad Dwarf A`, as its look C siblings; drawn 142 -> 164 on a 181 row, no rebuild): verified in actors.yml |
| Great Hydra | 346 now | 346 now (r 160) | 346 now | **346 now** (spawns only; fires from a socket) |
| Zombies | binding 125.1 -> 100 | -> 102.8 | -> 95 | **binding 100.0 now** (drawn 219 -> 175, row 166 kept; Xeen's sprite is orc-sized, 125.1 was MM7's) |
| Harpies | 168 at X8 | 176 at X8 | 170 at X8 | **170, held for X8** |
| Large radii | trim Mad Fool, Yak, earth elementals | trim Mad Fool, Yak, Guardian | trim borrowed radii | **Mad Fool 60, Yak Master 60, earth elementals A 90 / B, C 115 / G 70 now**; humanoids (witches, vampires, Crodo, Ellinger, Clan Guard/King, zombies, Screamer, Ghost Rider) left: MM6-MM8 values, and indoor walls see at most 60 |
| Small radii | Annihilator 105, Hornet Queen 85 | 106, 78 | 106, 80 | **Annihilator 106, Hornet Queen 80 now**; Iguanasaurus and Rocs left |

Noted by D3: saves store each actor's height and radius, so a visited map keeps its old values until it refills,
even after a rebuild. Accepted while Xeen is alpha.

## Applied 2026-12-01

- Rows and bindings: `source/monsters.yml` (14 edits), `models/actors.yml` (zombies A-C scale, Mad Dwarf D
  `scale_reference`); `build_world.py` 0 differ; actor-model check 342 / 0 refused; `check_actor_heights.py` 0 errors.
- Held edits: `level_generation/creatures/xeen_tiers_claude/remake_d/bindings/held/`, 12 files. D-243's 8, plus
  `xd04_toad_c`, `dd18_dd20_sewer_stalkers`, `dd02_x8_xd10_guardian`, `x8_harpies`. Each applies in its map's
  rebuild pass (`remake_d/lock_apply.sh - <file> "-"`). The four new ones were checked to match the current rows
  exactly.
