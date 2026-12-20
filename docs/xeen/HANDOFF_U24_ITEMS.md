# Handoff: the fourth and final contributed Xeen item delivery (U-24), 2026-12-17

The contributor's "Xeen Final Items batch", taken in end to end (DECISIONS **U-24**). The user also asked for bonuses
for the two artifact boots that came with art only ("generate bonuses for them", adapted from the original Xeen).
Ruling: **D-255** (three deciders, one convergence round; `reviews/D255_DECISION.md`, brief `reviews/D255_BRIEF.md`,
answers in `output/xeen_items_u24/`). Nothing is committed (never git add/commit/stash/reset; the user commits).

## What the delivery is

- Armour sets 21 Adamantine Paragon (Hector the Diamond Gemsmith) and 22 Volcanin: 6 items, 12660-12665.
- Four two-handed maces 12790-12793 (Great Mace, Heavy Morningstar, Dwarven Pulverizer, Sovereign Greatmace): Weapon2,
  skill Mace on the four-dice two-handed peer (6, 809, 1609, 810; the Heavy Morningstar moved from 37, a 3d7 axe, to
  809 Great Sword 4d5+2 by the ruling's own rule, value 450 kept), in the `accessories` block after the Nunchakas.
- 13 artifacts and relics, own art: Dawnbringer 12550 and The Many-Jawed King 12551 (two-handed maces), Kabuto 12552,
  Paradox 12553 (helms), Shogun 12554, Dominion 12555 (plate), Silent Lotus Garb 12556, Midnight 12557 (the
  contributor's "Sphinx"; leather), Warbound 12558, Galvanus 12559 (chain), Zephyr 12560, Permafrost 12561 (boots, the
  generated pair), and Concordia over 12521 (was "Queen Kalindra's Crown", which no quest gave).
- Originals, unchanged: `assets_source/worlds/xeen/armour_contrib/21_diamond`, `22_volcanin`,
  `accessories_contrib/great_maces/`, `accessories_contrib/artifact_armour/<name>/` (uncommitted in the submodule).

## Done (verified)

| Part | Where | Check |
| --- | --- | --- |
| Engine (the engine lane): flags CurseImmunity, DeathImmunity, EradicationImmunity; column `physical_damage_taken_pct` (Standard and MAW); `evt.GiveItem(level, type, id, {enchant = true, identified = true})` | `game/tables/ItemTable.*`, `game/items/ItemEnchantRuntime.cpp`, `game/events/EventRuntime.cpp` (`luaGiveItem`), MAW rules; doctest in `tests/GameplayRuleRegressionTests.cpp` | built by that lane; see its report |
| Installer: an `accessories` entry of kind armor/helm/boots goes through the ladder's worn-piece path (`install_worn`, `doll:` prefix); kind `great_mace` 154x532; accessory ids 12500-12599 and 12700-12899 | `tools/xeen/armour_art.{py,yml}` | `armour_art.py --check` silent; icons and doll layers on contact sheets (`review/paperdoll_u24/icons_u24.png`, `doll_layers_u24.png`) |
| gen_items: row field `skill:` (skill group; a Weapon2 reads "Two-Handed <skill>" unidentified), `Weapon2` in the accessories block, own-art artifacts 12550-12599 (`OWN_ART_ARTIFACT_RANGES`; Concordia `own_art: true`), worn own-art artifacts take their doll offsets from `item_dolls.yml` (the existing `own_art` path) | `tools/xeen/gen_items.py` | `build_world.py --only gen_items` clean; generated rows reviewed |
| Rows: sets 21-22, the four maces (bardiche weights per tier, the contributor's texts), the 13 artifacts (subtitle, contributor's text with "Kai Wu's monastery", "(Effects: ...)"; Zephyr and Permafrost decider 3's texts with D-255's effects) | `assets_dev/worlds/xeen/source/items.yml` | `items.txt`, `item_effects.txt`, `complex_item_pictures.txt`, `random_items.txt` |
| MAW bases | `tools/maw/xeen_balance.py` -> `rulesets/maw/worlds/xeen/item_bases.yml` | `xeen_balance.py --check` clean |
| Quest gives (each once): Dimitri T2-A end Dawnbringer; `q-c4.clan_master` death Kabuto; the Queen at M27's end Concordia; King Burlock's "My brother" after M39 Shogun (new qbit `m39.shogun_given` 111782); `m35.lord_xeen` death Dominion; Brother Reger Q-D3 Silent Lotus Garb; Q-D12 violent route Warbound (new hooks `q-d12.warbound`, once, qbit 113246, called by `q-d12.camp` and the new `q-d12.yog` death hook); Falagar Q-C11 Galvanus instead of the treasure-level-3 item | `source/quests/t2-a, q-c4, m27, m39, m35, q-d3, q-d12, q-c11.yml` | `build_world.py --only gen_quests` clean; `quests.py` exit 0; the eight ids in `events/common/xeen_quests.lua` |
| Gemsmiths Q-D7: one random piece (1/3) of sets 18/19/20/21, identified, loot enchantment at treasure level 5 (`evt.GiveItem(5, 0, <first-1> + evt.RandomBetween(1, 3), {enchant = true, identified = true})`); 12540-12543 kept as rows for saves | `source/quests/q-d7.yml`, `items.yml` `crafted` comment | scenarios below |
| Held chests ART-9..13 (Paradox XD-19, Midnight DD-15, The Many-Jawed King X7, Zephyr P2, Permafrost P4) | `CHANGES_FOR_BUILT_MAPS.md` | wait for each map's rebuild |
| D1's wiring of Yog's death (done in D1's pass of 2026-12-17, lane `xeen-p11`): `evt:yog_death` polls his row and runs `q-d12.yog` | `level_generation/projects/xeen/d1/gen.py` | `tests/scenarios/xeen/d1_yog_death_warbound.yml` (in `regressions.sh`) |
| Paper doll: sets 21-22 and every artifact piece on doll types 0-4, both poses | `level_generation/props/items_xeen_claude/review/paperdoll_u24/sheet_{set21,set22,shogun,dominion,lotus,midnight,warbound,galvanus}.png` | in game (tour `armour.yml`), read: offsets right as installed |
| Grips: the six maces `grip: [38-39, 110-115]`, the shaft's centre, the head inside the panel | items.yml rows; `review/paperdoll_u24/sheet_maces.png`, `sheet_maces_hands.png` | in game on doll types 0-4 beside the Iron Two-Handed Sword and the Royal Bardiche, read |
| Scenarios: q-c4, q-c5/q-c11, q-d12 peace and war, q-d3, q-d7 gemsmiths and God of Minerals, `xeen/q-d7_gem_gear_identified`, `xeen/quests_smoke` (new assertions: Kabuto, Galvanus, Warbound once and not on the peace route, Silent Lotus Garb, the random set pieces identified) | `tests/scenarios/xeen/...` | all pass with `build/game/openyamm` |

## Known and accepted

- The minotaur (doll type 2) wears no helm or boots; forced onto it with the `doll` console command they draw at the
  panel's top-left, as every earlier set's do.
- A mace head reaches about 38 logical px left of the hand, so on the human male (type 0) and the troll (type 3) it
  touches the panel's left edge, as the engine's polearms do.
- Lord Xeen's death text is voiced (`locked`): only a sentence after the quoted words was added; the voice is unchanged.

## Open

- The map lanes: ART-9..13 at each map's next rebuild. D1 wires Yog's death to `q-d12.yog` since its pass of
  2026-12-17; `q-d12.warbound` is never placed on a map (`q-d12.camp` and `q-d12.yog` call it).
- Not run: the long playthroughs that touch these quests (`tests/playthrough/xeen/53_gemstone_mines.yml` and
  `promotions/31_dimitri_test.yml` were updated for the new gives; M27, M35 and M39 have no side-quest scenario).
- Ground models (`level_generation/props/items_xeen_claude/README.md` "U-24 / D-255"): 12 of 23 installed, cooked
  for desktop and Android and checked in game (`review/ingame_u24/`): the 8 body-armour reliefs and the 4 great maces
  (Blender `auto_weapon`). The 11 Meshy models (helms and boots 12661, 12662, 12664, 12665, 12552, 12521, 12553,
  12560, 12561; the maces 12550, 12551) wait: Meshy refused every task on 2026-12-17 ("Task creation on the free plan
  is no longer supported"; the account holds credits, the plan lapsed). Masters and requests are ready; until then
  those 11 drop as the "no 3D model" placeholder. The user decides: renew Meshy, build them in Blender, or ship later.
