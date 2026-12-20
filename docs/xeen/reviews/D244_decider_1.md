# D-244, decider 1

| Call | Decision | When |
|---|---|---|
| Toads A/B | height 102 (per tier) | now |
| Toad C | height 102 | held: XD-04 |
| Sewer Stalker B/C | height 90/102; radius 88/100 | radius now; height held: DD-18 + DD-20 |
| Guardian 11601 | height 100, radius 55 | radius now; height held: DD-02 + X8 + XD-10 |
| Sky Golem | height 270 | held: D7 + FD-03 |
| Bosco's Guard | binding fix: add `scale_reference: Xeen Mad Dwarf A` (draws 164 like Clan Guard); row stays | now |
| Great Hydra | height 346, radius 160 | now |
| Zombies | binding scale 125.1 → 102.8 (top 180); row 166/64 stays | now |
| Harpies | height 93 → 176 | held: X8 |
| Radius large | leave MM-convention radii; Mad Fool 89 → 60, Yak Master 83 → 60, Guardian 90 → 55 | now |
| Radius small | Annihilator 106, Hornet Queen 78, Stalkers as above; Iguanasaurus and Rocs stay | now |

## Reasons

- **Original sprites** (1.38 units per pixel, from the orc's 124 px drawn as 171): zombie ≈ 168, harpy ≈ 189,
  toad ≈ 109, stalker ≈ 81, Guardian ≈ 112. Rows follow the bodies, except the zombie. Its 219 comes from MM7's
  216 px sprite (same 125.1 scale there), so its binding shrinks.
- **Bindings apply at once; placed heights don't.** A placed actor draws at stored ÷ row height, so a row can change
  only with every map that places it. Bosco's Guard (`look: C`, same model and scale as Clan Guard) only lacks the
  `scale_reference`, hence 142.
- **Sky Golem:** golems B/C draw 240/260 on the same 215 row, so shrinking E would make it the smallest. FD-03's Sky
  Golems stand under 512–768; floor area under 270 is 6.8 % against 6.6 % under 215 (rims).
- **Great Hydra:** spawns only at X7, outdoors; launches from head sockets. Height sets only its cylinder and aim
  point. Radius 160 is about its trunk.
- **Indoor radius caps at 60** (`levelRadiusLimit`, D-32): walls and doors never see more, and radius never changes
  the drawn size. So radius-only edits are safe now.
- **Large radii copy MM rows** (Vampire 68, Zombie 64, Ghost 57; MM rows 150–200 tall mostly use 60, many 80–120).
  The earth elementals are MM's 150/85 scaled by height. Leave them. Only the three borrowed outliers are trimmed.
- **Small radii:** compact bodies get about 0.9 × trunk. The Hornet Queen gets the hornet ratio × 1.3. For long or
  winged bodies the trunk percentile measures span; their ≈0.5 matches MM's Roc 240/140 and Wyvern 160/100.

## Rollout (c)

- **Now:** binding fixes, unplaced rows, radius-only edits.
- **Held:** placed heights, 16 maps: D-243's 8 (DD-03, XD-24, D3, XD-06, FD-04, X3, X2, DD-11C) plus XD-04, DD-18,
  DD-20, DD-02, X8, XD-10, D7, FD-03.
- **Groups** {DD-03, XD-24}, {DD-18, DD-20}, {DD-02, X8, XD-10}, {D7, FD-03}: a member's scheduled rebuild takes the
  rest of its group in the same pass (actor-only changes).
- **Release gate:** whatever is still held goes in one coordinated pass before the next release.
- **Not (a):** 16 full §5.1 passes, and 8 of those maps hold other sessions' uncommitted work today. Until then
  players see correct bodies; only the invisible cylinder (aim and missile height) differs.
- **Scene-only refresh: no.** `scene.yml` is generated, so a script edit breaks AGENTS.md. It is also a recorded
  bake source, so it would need a re-bake anyway.

## Measured

`collision_fit.py` rerun: 54 of 110 outside the rules. Sprite heights from `unpacked/sprites/*/NNN.mon` alpha
boxes. `ceiling_check.py xeen_fd03 270/215`; XD-04's Swamp Toads stand under 962. `check_actor_heights.py`: Great
Hydra ok (socket).
