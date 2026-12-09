# Handoff: the second contributed Xeen item delivery (U-21), 2026-12-08

The user asked for every item of the second delivery to be integrated ("in the end we want all xeen items from that
integrated. whatever they converge to the decision do that"). Rulings: DECISIONS **U-21** (the user), **D-246** (three
deciders, converged) and **D-247** (five deciders, converged), full text in `reviews/D246_DECISION.md` and
`reviews/D247_DECISION.md`. Since 2026-12-08 the user has lifted the Meshy cap for these models ("you can raise the
meshy limit i dont care, i want whats best for us"): Meshy wherever it gives the better model, retries instead of
compromises, no need to ask about credits.

The next session finishes it end to end: the ground models, the paper-doll check, a full verification, and the report
to the user. Nothing is committed (never git add/commit/stash/reset; the user commits).

## What the delivery is

- Armour ladder sets 11-15 (Silver/Nightwatch, Amber, Ebony, Steel, Quartz): 15 items, 12630-12644.
- 41 normal accessories, 12700-12783: gauntlets 12700-04, small shields 12710-14, large shields 12720-24, cloaks
  12730-35, belts 12740-43, rings 12750-53, amulets 12760-63, Wakazashi 12770-73 (Sword), Nunchakas 12780-83 (Mace).
- 14 artifacts and relics, 12800-12813: Solaris, Equinox, Glamour, Hexweave, Kensei, Monolith, Sentinel, Overlord,
  Harmony, Whisper, Malice, Aether, Panacea, Marrow.
- Originals, unchanged: `assets_source/worlds/xeen/armour_contrib/11_silver ... 15_quartz` and
  `assets_source/worlds/xeen/accessories_contrib/<kind>/` (each with the contributor's `item descriptions.txt`).
  `assets_source` is a git submodule; these copies are uncommitted there.

## Done (verified)

| Part | Where | Check |
| --- | --- | --- |
| Engine flag `HalfLearnedSkill<School>` ("School Magic x1.5": +half the learned skill) | `game/tables/ItemTable.{h,cpp}` (`itemHalfLearnedSkillFlagSkill`, accepted in `isSupportedContentEffectFlag`), `game/items/ItemEnchantRuntime.cpp` (`applyContentEffect` calls `addHalfLearnedSkillBonus`), test in `tests/TechnologySkillTests.cpp` | built (`openyamm`, `openyamm_unit_tests`); `--test-case='*HalfLearnedSkill*'` passes |
| Art installer: sets 11-15 and an `accessories` section (icon boxes per kind, cloaks v1a/v2a/v5a with types 2-3 drawn from v1a placed top-centre on the contributor's v3/v4 box, belts v1-v5) | `tools/xeen/armour_art.py`, `tools/xeen/armour_art.yml` | `python3 tools/xeen/armour_art.py --check` silent; icons reviewed on a contact sheet |
| gen_items: `accessories` section (12700-12799), own-art artifacts (12800-12899, `OWN_ART_ARTIFACT_RANGE`), held items' grip scaled from the like-item (`scaled_grip`), row override `grip: [x, y]` | `tools/xeen/gen_items.py` | `python3 tools/xeen/build_world.py --only gen_items` clean |
| Item rows (D-246 values, like-items, tiers, weights; D-247 artifact stats, text fixes) | `assets_dev/worlds/xeen/source/items.yml` (`armour`, `accessories`, `artifacts`) | generated `items.txt`, `item_effects.txt`, `random_items.txt`, `complex_item_pictures.txt` |
| MAW bases for the accessories (like-item's base) | `tools/maw/xeen_balance.py` -> `assets_dev/engine/rulesets/maw/worlds/xeen/item_bases.yml` | `python3 tools/maw/xeen_balance.py --check` clean |
| Ten quest gives | `source/quests/`: q-c4 (Kensei), q-c1 (Equinox), q-c17 (Glamour), m26 (Aether), m30 (Solaris), m15 (Panacea), t2-clan (Whisper: new topic n 2 and qbit 114542), m21 darzog hook (Malice, now `once: true`), q-d14 morgana hook (Hexweave), q-d23 release (Marrow) | `build_world.py --only gen_quests` clean; ids present in `events/common/xeen_quests.lua`, `quest_hooks.yml` |
| Held chest placements (next rebuild of each map) | `devdocs/xeen/CHANGES_FOR_BUILT_MAPS.md` ART-1..4: Harmony XD-22, Sentinel XD-13, Overlord DD-22, Monolith P3 | to do by the map lanes, not this handoff |
| Records | `DECISIONS.md` U-21, D-246, D-247; `AGENT_GUIDE.md` next numbers D-248 / U-22; `lanes/A2.md` log | |

## In flight when this session ended

Both finished. The later check of every hand on every doll type (280 captures, portraits per doll variant, off-hand
swords, weapon plus shield) also finished. Maces never go in the off hand, and type 5 holds nothing. It changed three
wide shields' grips (River Ward [57, 58], Sentinel [55, 58], Overlord [57, 55]). Sheets:
`review/paperdoll_u21/held_all_hands/`.

**Status 2026-12-08: the integration is complete.** All generators, MAW and the model cooks report no changes and no
problems. What is left is outside this task (below) and the user's commit. Judge from the files, not from memory:

1. **Ground models (70 designs): DONE (2026-12-08).**
   - All built, painted, installed and bound (141 bindings); in game no placeholder and no load error.
   - Routes: relief 22, Meshy 33 (the artifact rings and the belts moved to Meshy under the lifted cap), Blender 15.
   - Meshy: 190 credits this pass, 325 in total, lease limit 450.
   - README section D-247 in `level_generation/props/items_xeen_claude/README.md`; sheets `review/final_d247_*.png`,
     captures `review/ingame_d247/`.
   - Texture cooks are done too: desktop current (the install cooks it), Android 163 model textures cooked
     (`tools/cook_android.sh`, every verify 0 problems; no `--repack`).

2. **Paper-doll and in-hand check: DONE (2026-12-08).**
   - Every cloak, belt, shield and held weapon was captured in the real game on doll types 0-4, beside the engine
     like-items. The tools: input tours on `xeen_x1.odm` and the `doll` debug console command.
   - Cloak and belt offsets are right as installed: types 2-3 draw the v1a layer as the engine's cloak 1711 does, and
     belts sit on the hips as drawn.
   - Grips fixed with `grip: [x, y]` in `items.yml`: shields 12713, 12721, 12722, 12724, 12806, 12807; all Wakazashi
     (12770-12773, 12809, 12810); all Nunchakas (12780-12783, 12808), which are held by the left stick at about 60 % of
     its length so both sticks show.
   - Jewellery and inventory are fine.
   - Known, accepted:
     - The Sandstrider Shield (12711, 40 px wide) can show a sliver of the troll's fist.
     - Cloaks, belts, gauntlets and amulets draw up to about 6 logical px past their cells, as 118 engine items do.
   - Future Nunchakas, and shields shaped unlike their like-item, need a `grip`.
   - Sheets and the tour scripts: `level_generation/props/items_xeen_claude/review/paperdoll_u21/` (`worn_jewel_inventory/`,
     `held_final/`, `tools/`).
   - Done in the checklist below: item 2.

Before starting either again, check `ListAgents` and `ps` for a still-running worker (Blender, Meshy poller, game) and
let it finish; never kill a PID you did not start (AGENTS.md).

## Finish checklist

1. Ground models: all 70 installed and bound, `item_model_shapes.py` run, the in-game drop check passes (no
   placeholder, no load error), and you have looked at every review sheet yourself.
2. Paper doll: every cloak, belt, shield and held weapon captured and right on all five doll types; the inventory
   footprints are right.
3. Regenerate and check, in order:
   - `python3 tools/xeen/armour_art.py --check`
   - `python3 tools/xeen/build_world.py --only gen_items`, then `--only gen_quests`
   - `python3 tools/maw/xeen_balance.py --check`
   - unit tests `./build/tests/openyamm_unit_tests --test-case='*HalfLearnedSkill*,*slaying*'`
   - if C++ changed: `tools/heavy.sh 24 cmake --build build --target openyamm openyamm_unit_tests -j16`.
4. One game check of the gives: a scenario or input tour that runs the Q-C4 hand-in or Shinobu's topic and finds
   Kensei or Whisper in the pack, and wears Solaris on a Light Magic character, whose skill shows +half.
5. Report to the user:
   - what was built;
   - Meshy credits spent;
   - the least certain rulings: D-246's k values (1/2 for armour pieces and jewellery, 1 for weapons); Harmony's +20
     Speed and Accuracy (4/5); "Kai Wu's monastery" (3/5); cloaks on Meshy over the 3-2 majority (the user's
     playbook, then the lifted cap);
   - the open call below.

## Verification (2026-12-08)

Four read-only stats checks.
- Armour and gauntlets: one error, fixed: the Prismatic Helmet weights are now [0, 0, 2, 3, 2, 0].
- Shields, cloaks and jewellery: pass.
- Weapons: pass, except two balance calls settled by D-248 (3/3): Master Nunchakas tier 4; Harmony 2d3+16.
- Artifacts:
  - Sandro's release line was reworded.
  - "Faery" in Glamour's note.
  - Marrow's HP drain now spares Liches, as Ethric's Staff's does: `applyContentEffect` skips a negative content
    `healthRegenPerSecond` for a Lich. A new doctest covers it; it passes, and the build is current.

## Open, not part of this task

- **The Four Seasons set cannot be completed:** each druid in Q-C1 takes the previous token, so the party ends with only
  the Raindrop of Spring. Needs a decider call (D-249) for A2 and A3.
- The four held chests (ART-1..4) wait for their maps' rebuilds.

## Rules that bind the next session

AGENTS.md and CLAUDE.md:
- no git writes;
- heavy jobs through `tools/heavy.sh` (Blender bake 16, game run 6, C++ build 24);
- at most two Blender processes at once;
- game runs with `SDL_AUDIODRIVER=dummy ./tools/run_game.sh --isolated <name>`;
- other sessions share the checkout: targeted edits only, never whole-file restores.

Peer sessions also have uncommitted changes in the Xeen quest and data files, for example `english/quests.txt`, many
`events/maps/*.lua`, `m9.yml`, `m10.yml` and `m22.yml`. Leave them alone.
