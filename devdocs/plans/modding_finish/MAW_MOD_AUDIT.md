# MAW hooks and content mods: audit (RM, 2026-12-20)

Every place MAW reads data per item id, per map or per monster, and what a content mod's own item, map or monster gets
there. Classes: **(a)** works already; **(b)** works through a derived default RM added
(`game/content/ContentModMaw.*`); **(c)** works through a mod-side MAW file RM added (bindings `maw_items`,
`maw_balance`); **(d)** not for mods now, with the reason (the larger ones have a size estimate). The modder's view is
[RULESETS_MAW.md](../../modding/RULESETS_MAW.md); line numbers are of 2026-12-20.

## Items

| Hook | Where | Class | Notes |
|---|---|---|---|
| Base item (rung, dice, hands, armour) | `MawItemData::baseItem`, `MawItemRules.cpp:1692-1796` (`baseStats`, `weaponDamage`, `armorClass`) | b, c | Borrowed from the nearest shipped peer; `maw_items` `bases:` wins |
| Level requirement | `MawItemRules.cpp:2130` | b, c | Follows the base |
| Value, shop buy price | `MawItemRules.cpp:2152-2215` (`fullValue`, `shopBuyValue`) | b, c | Follows the base |
| Enchant rolls | `MawItemRules.cpp:1373` (`rollEnchantments`) | a | Mod items are NoRandom (H): placed, never rolled |
| Artifact budget, level scaling | `MawItemRules.cpp:1798` (`artifactBonuses`), `:1905-2004` (`applyItemEffects`) | b, c | Derived from the item_effects row for material artifact/relic; `maw_items` `artifacts:` wins |
| Relic drawbacks | same; relics are artifacts with negative coefficients | b, c | Derived drawbacks scale with the budget |
| Artifact on-hit, spell bonus, attack delay | `MawArtifact::onHit*`, `spellBonus`; `MawCombatRules.cpp:636, 675, 908, 1228, 2213, 4055` | c | Explicit entry only; never derived |
| Shown rarity | `MawItemRules.cpp:90-104` | a | From ItemRarity (material) |
| Artifact tooltip | `MawItemRules.cpp:2546-2684` | a | Keys on `artifact(id)`: mod artifacts included |
| Identify, repair, loot filter of artifacts | `ItemRuntime.cpp:161`, `MawItemRules.cpp:3338` | a | `isArtifact` by rarity |
| Austerity | `MawItemFormulas.cpp:220, 1444, 1804`; identify/repair rows | a | No per-id rule: the budget's curve and `isArtifact` cover mod artifacts |
| Horadric Cube on artifacts | `MawCraftingRules.cpp:506, 877` | a | By `artifact(id)` |
| Emerald of Power upgrade | `MawCraftingRules.cpp:905-978` (`upgradeBaseType`) | b | A mod item upgrades along its borrowed base; RM keeps NoRandom items out of the targets |
| Emerald declared steps | `items.yml emerald_steps` | d | MAW's own ladders; a mod has none |
| Pouches, sealed books, gems in shops | `MawItemRules.cpp:3418, 1093-1240, 3016-3086` | a | By value, QuestItem, equip stat, mod1 `S<n>` |
| Regeneration artifacts | `MawItemRules.cpp:762-768` (id list), `:785-790` (`contentEffect` regen) | d | The id list is MAW's; mod item_effects publish no regen column. ~0.5 day (publish the column) |
| Halberd rule | `MawItemRules.cpp:729-733`, `MawCombatRules.cpp:1783`, `MawCharacterSheet.cpp:247` | d | Id list; a mod spear is a spear. ~0.5 day (an item flag) |
| Excalibur/Galahad/Pellinore effects | `MawItemRules.cpp:1943-1970` | d | Unique artifacts; ~0.5-1 day with new artifact fields |
| Vampiric, immunity, special id hooks | `MawCombatRules.cpp:1094, 3472, 3499, 3506, 3629, 3647, 4091-4098`, `MawSkillRules.cpp:567`, `MawClassRules.cpp:986` | d | Per-artifact powers; same ~0.5-1 day as above |
| Items that sell once, travel and dimension items | `MawItemRules.cpp:1281-1366, 3092-3262, 3405` | d | MAW's own items |
| Crafting recipes | `rulesets/maw/data/crafting.yml` | d | Fixed MAW ids; a mod adds no recipe |
| Starting item power | `MawExperienceRules.cpp:541` | a | Party state, not per item |

## Maps

| Hook | Where | Class | Notes |
|---|---|---|---|
| Level band | `MawMapLevels::band` (`MawMonsterLevels.cpp:421`; unlisted gives 1/1/1) | b, c | Derived from the arrival map; `maw_balance` `maps:` wins |
| Beyond Madness level | `MawMapLevels::madnessLevel` | b, c | Copied from the same arrival map |
| Natives, story bands, story empty | `MawMonsterLevels.cpp:357, 402`, `MawRules.cpp:832-838, 874-885` | c | Per map in `maw_balance` |
| Completion, density, ranged-free, horizontal starter, madness start | `MawMonsterLevels.cpp:326, 363, 445-465`, `MawMonsterRules.cpp:609` | c | Per map in `maw_balance` |
| Drop level | `MawRules.cpp:452-500` (`mapDropLevel`) | a | From the band |
| Continent (banks, x2 experience) | `MapStats.cpp:739-751` (bolster_maps col 2), `MawMonsterRules.cpp:637` | a | A mod's bolster_maps row |
| Progress tab cards, maplevels table | `MawProgress.cpp:76-128`, `MawRules.cpp:927, 973` | a | Lists derived maps with the rest |
| Flight maps | `MawCombatRules.cpp:1665` (`mawFlightMap`) | d | Hard list; no world has one either |
| Dimension map pool | `MawRules.cpp:372`, `dimension_maps.yml` | d | MAW's curated dungeons. ~0.5 day (a `dimension: true` key) |
| Arena maps and families, rifts | `MawMonsterLevels.cpp:528-537, 675`, `MawItemRules.cpp:3220`, `MawCraftingRules.cpp:636` | d | MAW's own pools |
| Map reset, levelOutside | `MawMonsterRules.cpp:184, 548, 670, 1505` | a | Per map by file |
| map_stats patches | `rulesets/maw/patches/map_stats.txt`, `content/map_stats_patch.txt` | d | Rows 1-207 only; a mod writes its own row |

## Monsters

| Hook | Where | Class | Notes |
|---|---|---|---|
| Levelled by band | `resolveMawMonsterLevels`, `mawLevelsMonster` (`MawMonsterLevels.cpp:471`) | a | Ids from 1000 qualify; family from the picture suffix A/B/C |
| Boss health | `MawMonsterLevels.cpp:320` (`bossHealthMultiplier`) | c | `maw_balance` `bosses:` for the mod's own monsters |
| Madness map-level exclusions | `madness_map_level_exclusions` | c | Own monsters only |
| Boss candidates, gold, bounty | `MawMonsterRules.cpp:316, 1036-1045, 1922-1945` | a | By hostility, level |
| MAW AI and stealing patch | `rulesets/maw/content/monster_data_patch.txt` (rows 5-906) | d | MAW's flee/steal rewrite covers its rows only, as for MM9 and Xeen monsters |
| Placed monster names | `place_mon_names` rows 212-301 | d | MAW's rows; a mod uses its own range |
| Promotions, trainer hints, class quests | `MawPromotions.cpp:23-49`, `MawTrainerHints.cpp:272`, `MawClassRules.cpp:627` | d | MAW's QBits and maps |

## Data the mod may not touch

`band_overrides`, `implants`, top-level `density` and `completion_exclude` (they change MAW's own maps or every map),
`legendary_affixes` and `emerald_steps`: refused in a mod's MAW files at preflight.
