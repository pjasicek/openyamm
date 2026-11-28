# MG

Lane MG of the Hesper program: DECISIONS H-100, the seven rulings on Kreegan items under MAW's grades and implant
drops (2026-11-27). Brief for the deciders: `lanes/MG_decider_brief.md`. Backups of every Hesper file before the
change: `lanes/MG/orig/` (build_world.py, items.yml, monsters.yml, maw_item_bases.yml, hesper_common.lua,
hesper_data.lua). Lane files outside the project: `output/hesper_hive/MG/` (bin/, logs/, runs/, proot/, scripts).

## What changed

### Engine (shared code)

- **(2) Emerald of Power.** `CraftingContext::worldId` and `CraftingTables::worldId` (the current map's
  `MapStatsEntry::worldId`), filled by `GameplayCraftingBenchView::tables` (so `CraftingRuntime`, the bench view, the
  item service and the scenario driver get it) and by the MAW tooltip forecast (`MawItemRules.cpp`, from
  `MawRules::mapTable()` and `currentMap()`). `MawCraftingRules::upgradeBaseType`: both branches (the next id and the
  search) take only a candidate that `availableInWorld(worldId)` and that is no step down: a higher MAW rung, or the
  same rung and strength >= the item's. `devdocs/maw/DEVIATIONS.md` row 208 "The Emerald never downgrades".
  Python mirror (`/tmp/.../scratchpad/mg/emerald_count.py`, the decider's `emerald.py` with the new rule): on an
  MM6-MM8 map 56 of 548 base results change (34 MM6-MM8 rows, 22 MM9 rows; 40 by the rung rule alone, the rest
  were Kreegan or Xeen targets), 23 become "Already the strongest of its kind"; on Hesper 42 change, 3 refused. Top
  belts now go to MM9's rung-6 Dragon Belt instead of the Peasant Belt, hats to the Mogred Helm.
- **(5) Blaster Shotgun under MAW.** `MawItemRules::weaponDamage`: a base item flagged `ScatterBlaster` deals
  `ScatterBoltShare` = **0.45** of its base shot per bolt (the item's damage, so the tooltip, the character sheet and
  the shot agree). Measured in the engine on one character in both rules (level 110, Grandmaster Blaster 20, Might
  and Accuracy 100, MAW bank 110, the shotgun at item power 22; `buildCharacterAttackProfile`, Blaster Rifle 867):
  point-blank volley / rifle shot Standard 4.989, MAW 4.858 at 0.4 and 4.973 at 0.45. Engine 2201 has no MAW base:
  untouched. Note: MAW's ratio barely depends on the party (about 4.8-5.0); Standard's does (3.5 below
  Grandmaster, 5.0 at GM 20, 5.6 at GM 40), so 0.45 matches a Grandmaster gunner.
- **(6) Boss artifacts.** `MawItemData::loadWorldBases` also reads an `artifacts:` block (items.yml's artifact format)
  through the same parser as MAW's own (`loadArtifacts`); a world's artifact must have `drop: 0` and an id no one
  else gives. `MawArtifact::strength` (1-1.25, default 1) multiplies its weapon damage and armour like a base's.
  MAW keeps an artifact's powers (melee/ranged attack and damage, immunities, regeneration) and replaces its table
  stats and skills with the budget (`applyEquippedEnchantEffects`); its tooltip drops MMMerge's "(Special Powers:
  ...)" note, and now also a world artifact's "(Effects: ...)" note (`mawArtifactDescription`; only items with a
  MAW artifact row, so MM9's and Xeen's items are untouched).
- Unit tests (`tests/MawCraftingTests.cpp`): a world's artifacts load (drop 0, strength, refusals) and Xith's rifle is
  1.2 x MAW's Blaster Rifle; the Emerald on Hesper and MM7 (Shotgun -> Cannon on Hesper only, Archangel Broadsword ->
  Ember Blade only on Hesper, Sinew Girdle refused, Artificer's Belt never -> Peasant Belt); the shotgun ratio
  (within 2 %).

### Hesper data

- **(3)/(4)** `world/source/items.yml` `maw`: Chitin Plate [6,0,0,64,64,1.25], Chitin Mail 48, Hellhound Hide 32,
  Carapace Shield 44, Horned Helm 15, Ashwing Cloak 11, Talon Gauntlets 15, Clawed Greaves 15, Sinew Girdle
  [6,0,0,12,12,1.25] (base and reference AC both the class's top MAW row; checked against MAW's items.yml).
- **(6)** `maw_artifact: 3.6` on 11101-11113; `build_world.py` (`maw_artifact_row`) writes the `artifacts:` block of
  `source/maw_item_bases.yml`: the budget split over the item's table effects in proportion to their amounts (MAW's
  own split of MM's, e.g. Forge Gauntlets), "all resistances" giving its share to each of the six (as Archangel Wings,
  Glomenmail); melee/ranged damage stay powers outside the budget; weapons base `weapon` with the table's dice (Rifle
  5, Cleaver 3 two-handed slot 2, Fang, Hookblade and Maul 2) at strength 1.2 (budget / 3); helms flat 1.875, rings
  0.75, amulets 1 (no printed AC, as MAW's own Hera and Crown).
- **(7)** `monsters.yml`: `implant_drop: true` on the nine Kreegan caste families (kreegan, pyregogs, pitlords,
  lancers, harrowers, nobles, kreegan2, pyregogs2, pitlords2), tiers only, and the rule `implant_drops: {base: 0.01,
  per_level: 0.0003, from_level: 45, cap: 30, after_cap: 0.25}`. 27 rows: the ruling's 25 plus Pit Fiend 10141 and Pit
  Tyrant 10142, the pitlords family's unplaced B and C tiers (no effect on any campaign today; a later placement
  drops like its family). Verified: no Brood (kreegan theme, excluded), hounds, cinderlings, crawlers, bloats,
  machines, war machines, pods, eggs, hearts, ganglia or named boss. `build_world.py` writes
  `HesperData.implant_drops = {monsters = {[id] = {chance, name}}, sockets = {six lists}, cap, after_cap}`.
- `hesper_common.lua`: `Hesper.implantDropChance(monsterId)` and `Hesper.rollImplantDrop(context, monsterId)`, called
  from `onMonsterKilled`. Party kills only (`context.byParty`); one roll per actor: a map variable
  `hh_implant_roll_<actor index>` stamped with the kill's game minute + 1 stops the second scope's run of the same
  kill and still lets a refilled map's new actor at that index roll on its own later kill; the socket evenly from
  the six, then evenly within it; `evt.GiveItem(id, {identified = true})`; the line `tr("Cut from the {monster}:
  {implant}.")`; global `hh_implant_drops` counts random drops, x0.25 from 30 on; global `hh_implant_drop_test`
  (per cent) forces the chance for scenarios. Co-op: outdoors `OutdoorSceneRuntime` runs kill hooks only when not a
  replica; indoors a guest's replica sends damage to the host (`ReplicaWorldCalls`), so `beginMapActorDyingState`
  and its hook run on the host only. The implant goes to the party the world holds during the hook (the host's,
  as every evt.GiveItem from a kill hook).
- Scenarios: `tests/mg_implant_drops.yml` (hh_d05, `actor kill` as party kills, forced 100 %: one identified
  implant and one line per caste kill though the hook runs in both scopes; none for a non-party kill, the Brood or
  boss rows, Vharg killed; socket spread over 1,200 rolls; the cap's quarter and the counter), `tests/mg_maw_load.yml`
  (Kreegfall under MAW with the artifact rows; the Workbench's Emerald there: Shotgun -> Cannon, Archangel
  Broadsword -> Ember Blade, Sinew Girdle refused).
- `build_world.py --check` and `build.py --check` clean after the install (0 differ, nothing to copy).

## Log

- 13:5x unit tests built in build-hesper (`MG/logs/build_unit1.log`); shotgun measured 4.989 / 4.858 at 0.4, set
  0.45: 4.989 / 4.973.
- 13:57 sources edited and `build_world.py` run under `world_install.lock` (2 files changed: hesper_data.lua,
  maw_item_bases.yml; KP's tables already built).
- 14:00:46 build-hesper openyamm + unit + runtime tests (`MG/build_game.sh`, under `locks/build.lock`): the new
  binary went to `MG/bin/openyamm.new` and the 11-26 binary back into build-hesper at once (copy and rename), so the
  shared root ran the old binary until the install.
- 14:0x private root `output/hesper_hive/MG/proot` (hard-linked `engine` and `worlds/hesper`, the three files written
  by copy and rename): Kreegfall load, `mg_implant_drops`, `mg_maw_load`, ki3_implant_sources, ki_implants,
  ki2_evolution, vw_bosses, kl_loot_hesper, kl_blaster_cannon, ki_boss_credit_d11: all pass.
- **14:04:37 shared install** (`MG/install_shared.sh`, both locks; the three root files checked equal to the lane's
  backups first): binary and the three data files within 0.06 s.
- After: shared root Kreegfall load, mg_implant_drops, mg_maw_load pass; windowed minimized Kreegfall (40 s): exit 0,
  0 "load failed", 0 Lua errors (`MG/logs/mg_win_kreegfall.game.log`).
- Unit tests 3283/3283, runtime tests 129/129; release scenarios 16/16 (`MG/release.sh`, assets_dev, the new
  binary).
- Parity (`MG/parity.sh`, KI's MM7/Xeen tours on assets_dev): 24 of 27 identical; the 3 differing are the known
  Xeen inn drift. The Xeen party tour hit its 25 s limit once under load (p6 missing); rerun at 40 s: identical.
  `implants_hidden_without_hesper.yml` passes.
- Hesper suite on the shared root (`lanes/MG/hesper_suite.sh`, `MG/suite/summary.txt`): 67 of 68 pass (66 before + the
  two new); ki_kinetic_coil failed on its hit-rate window (the known flake, 0.15 against 0.20) and passes rerun alone.
- V-LS rerun (400 campaigns): random implant drops Standard 22.7 (17-29), MAW 22.2 (17-28), Nightmare 25.0 (19-30);
  with the 14 scripted 36.7 / 36.2 / 39.0. README, loot_stats.json updated; `*.pre_mg.*` kept.

## Left open

- `tools/l10n.py extract` not run (Hesper's Lua is outside assets_dev): "Cut from the {monster}: {implant}." reaches
  the templates when Hesper's Lua is extracted.
- The shotgun share fits a Grandmaster gunner; a party without Grandmaster Blaster gets more out of the volley under
  MAW than under Standard (4.9 against 3.5).
- The implant roll's map variables (one per caste actor index killed) stay in each map's saved state.
