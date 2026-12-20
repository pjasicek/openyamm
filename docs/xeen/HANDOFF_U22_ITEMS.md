# Handoff: the third contributed Xeen item delivery (U-22), 2026-12-10

The user delivered the last batch of Xeen items (`XEEN Assets 12-10.rar`) and asked for all of it to be checked and
integrated: "armours should be fitted already, weapons maybe need you to fit them for the respective doll types". The
slings are left out for now: "the slings - we will not yet include them". Rulings: DECISIONS **U-22** (the delivery)
and **D-249** (three deciders, one convergence round; `reviews/D249_DECISION.md`). Nothing is committed (never git
add/commit/stash/reset; the user commits).

## What the delivery is

- Armour sets 16-20 (Gold/Sunforged, Platinum/Argent Vanguard, Ruby/Crimson, Emerald/Verdant Sovereign,
  Sapphire/Celestial Aegis): 15 items, 12645-12659.
- 24 weapons: bardiches 12830-33, flamberges 12840-42, glaives 12850-53, katanas 12860-64, naginatas 12870-73, staves
  12880-83 (the contributor's Three-Section Nunchakas are the Three-Section Staff, D-249 Q2).
- 10 artifacts and relics 12814-12823: Sundering, Wyrmcleaver (the contributor's "Wyrmfang"; 12530 keeps that name),
  Axiom, Inferno, Tidebreaker, Silverbough, Destiny, Scorpion, Tranquility, Cataclysm.
- A new picture for the Xeen Slayer Sword (12500), in Iron Feather's 1x6 footprint, stats unchanged.
- Not integrated: Sling, Hunting Sling, Precision Sling, Pebble (reserved 12890-12899) and the relic Plunder (12824).
  Their originals were not copied; they are only in the user's archive.
- Originals: `assets_source/worlds/xeen/armour_contrib/16_gold ... 20_sapphire` and
  `assets_source/worlds/xeen/accessories_contrib/{bardiches,flamberges,glaives,katanas,naginatas,staves,
  xeen_slayer_sword}/` (uncommitted in the submodule).

## Done (verified)

| Part | Where | Check |
| --- | --- | --- |
| Engine: item-effect column `elemental_damage` ("Fire:20-40", pipe-separated; content-effect column 38), rolled per hit with the enchants and resisted by its element; `ElementalDamageBonuses::earth` everywhere elements are summed (Standard and MAW); flag `InsanityImmunity` | `game/tables/ItemTable.{h,cpp}`, `game/items/ItemEnchantRuntime.cpp`, `game/gameplay/GameMechanics.{h,cpp}`, `GameplayActionController.cpp`, `game/rules/maw/MawCombatRules.cpp`; tests in `tests/TechnologySkillTests.cpp` | `openyamm` and `openyamm_unit_tests` built; `--test-case='*elemental_damage*,*InsanityImmunity*'` pass; 727 item/enchant/damage/MAW/Xeen tests pass |
| gen_items: `weapons` section (12830-12899), own-art artifacts 12800-12829, `own_art: true` (12500), item_effects carries Hesper's columns 28-37 then `elemental_damage`, held weapons' grips scaled for every weapon slot | `tools/xeen/gen_items.py` | `build_world.py --check` clean except the stale `npc.txt` below |
| Art: sets 16-20; weapon kinds bardiche, flamberge, glaive, naginata, katana, staff, slayer_sword with D-249's boxes | `tools/xeen/armour_art.{py,yml}` | `armour_art.py --check` silent; footprints match the ruling |
| Rows: 15 armour, 24 weapons, 10 artifacts (the contributor's texts; "Kai Wu's monastery"), 12500's own art | `assets_dev/worlds/xeen/source/items.yml` | generated tables reviewed |
| Paper doll: sets 16-20 on doll types 0-4, both poses | `level_generation/props/items_xeen_claude/review/paperdoll_u22/sheet_set16..20.png` | in game, read |
| Grips: each weapon's `grip: [x, y]` is the centre of its shaft or hilt at the grip row, long weapons at row 115 or above (heads inside the panel) | items.yml rows; `review/paperdoll_u22/weapons_sheets2/` | in game on doll types 0-4, read |
| MAW: weapons take their like-items' bases | `tools/maw/xeen_balance.py`, `rulesets/maw/worlds/xeen/item_bases.yml` | `xeen_balance.py --check` clean |
| Quest gives: Tito (Q-C18) Silverbough, Medin (Q-C13) Tidebreaker (instead of a random item), Xenoc's death (Q-D14) Scorpion, Bosco (Q-D17) Sundering, Corak (M32) Axiom, Roland's coffin (M39) Destiny | `source/quests/*.yml`; side-quest scenarios q-c13, q-c18, q-d14 assert the items | the three scenarios pass |
| Held chests ART-5..8 (Cataclysm XD-12, Tranquility XD-17, Inferno P1, Wyrmcleaver FD-04) | `CHANGES_FOR_BUILT_MAPS.md` | waits for each map's rebuild |
| Ground models, sets 16-20 (5 relief, 10 Meshy, 50 credits; 375 of 450) | `level_generation/props/items_xeen_claude/` README "Armour sets 16-20" | installed, in-game drop check |
| Ground models, the 35 weapons, artifacts and the Slayer Sword (29 Blender `auto_weapon`, the Three-Section Staff on the nunchakas builder's `three_section` variant, 5 Meshy: 25 credits, 400 of 450); cooked for desktop and Android | props README "D-249"; review/final_u22w_*.png | installed, winding 0, in-game drop check (`ingame_check.py --u22w`) |

## Known and accepted

- The troll's hand (doll type 3) sits at the panel's left edge, so a polearm head reaching left of its shaft is cut
  there (Scorpion, Tranquility, Wyrmcleaver); the engine's own Grand Poleaxe and Minotaur Campaign Pole-axe are cut
  the same way.
- The minotaur (doll type 2) wears no helm or boots (`doll_types.txt`), as with every earlier set.
- `data_tables/npc.txt` was regenerated: Shinobu's second topic (46052) from committed quest sources (e5d333771b) had
  not been built into it.

## Open

- The least certain rulings (D249_DECISION.md): the katana prices, Inferno's name, the Imperial Katana at tier 6.
- Slings and Plunder when the user wants them (ids reserved).
