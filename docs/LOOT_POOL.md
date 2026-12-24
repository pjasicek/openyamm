# One random loot pool

Format 2 mods opt new items into random loot with positive [random_items weights](modding/TABLES.md#adding-records).
The loader keeps the item's package and restricts it to the mod's declared worlds. Explicit `NoRandom` still wins.
A weight does not add the mod's package to a shop's stock pools.

Random loot (monster drops, random chest contents, random map treasure) rolls from one pool of every mounted world's
items, with one default exception: MM6–MM8 maps roll no MM9 equipment unless the Gameplay setting "MM9 loot in
MM6-MM8" is on (below). So in MM9 an MM6–MM8 sword may drop; in MM7 an MM9 one only with that setting. Artifacts and
relics drop only in their own world (below). The user chose one pool on 2026-11-08 in place of the earlier "Random loot
from other worlds" setting (own world, own artifacts, all worlds), which is gone; an old `[gameplay] loot_source` line
is ignored. It is part of the MM9 balance plan ([BALANCE_PLAN.md](mm9_rework/BALANCE_PLAN.md) section 3.5).

- **Shops** keep their world's own equipment (`ItemGenerationMode::Shop`, `ItemGenerator::shopPoolAllows`): weapons,
  armour, jewellery, artifacts and relics of the world's own package pool (`package_id`; MM6–MM8's merged base is
  `engine`; `ItemTable::lootPoolForWorld`), everything else from anywhere. Authored stock is untouched. A shop's
  random stock picks its candidates from those pools (`generateStockItems` in `HouseServiceRuntime.cpp`); until merge
  point 34 (2026-11-21, D-80) it did not, and a refused candidate was sold as a plain copy, so MM6–MM8's and Xeen's
  armour, weapon and magic shops sold plain MM9 equipment whenever MM9 was mounted (564 slots of a first stocking).
- **Artifacts and relics drop only in their own world** (user, 2026-11-08): each carries its world's `World:<id>`
  content flag (`ItemDefinition::availableInWorld`, which random loot and shops check), so MM6's relics roll only in
  MM6, MM7's only in MM7, MM8's only in MM8 and MM9's only in MM9. The engine's merged table has them by id range
  (MM8 500–537, MM7 1302–1338, MM6 2020–2049); `import_mm9_items.py` flags MM9's. A world with `chestArtifactsOnly`
  (MM9) still rolls none at level 6, items with `NoRandom` never roll, and a found artifact does not roll again. The
  unique "Special" items (Mace of the Sun, Clanker's Amulet and the like) are not artifacts and stay in the pool.
- **Spellbooks** are world-flagged the same way: every world has its own book of each spell (MM6, MM7 and MM8 in the
  merged table, MM9's from `tools/mm9_import_discovery/mm9_spellbooks.py`, Xeen's 12901-12999 and 12433-12443 from
  `tools/xeen/gen_items.py`, copies of MM8's), so a book drops only in its world. A guild sells only its world's books
  (`ItemTable::spellbookItemIdForSpell`): a world without books of its own has empty guild shelves (Xeen until
  2026-11-21, feedback F7).
- **Setting: "MM9 loot in MM6-MM8"** (user, 2026-11-13; Settings → Gameplay → Loot, `[gameplay]
  mm9_loot_in_older_worlds`, off by default; it changes at any time, existing saves included). Off, random loot on
  maps of the merged base's pool (`engine`: MM6–MM8) keeps to the base's equipment as their shops do
  (`shopPoolAllows`), so MM6–MM8 play as before MM9; MM9's maps always roll every world's items, a mix of MM6–MM9.
  On, MM6–MM8 maps roll every world's too. Shops ignore it: MM6–MM8 shops sell only the base's equipment, and
  MM9's books are world-flagged. The party carries it (`Party::mm9LootInOlderWorlds`, set from the
  settings in `GameApplication::bindPartyDependencies` and `applyCurrentSettingsToActiveRuntime`). Items already
  found stay.
- **Setting: "MM6-MM8 loot from its own game only"** (user, 2026-12-10; Settings → Gameplay → Loot, `[gameplay]
  own_game_loot`, off by default; it changes at any time, existing saves included). The merged base is MMMerge's one
  table of all three games (MM8 rows 1–802, MM7 803–1602, MM6 1603–2245), so off, an MM6 map's drops, chests and shops
  hold MM7's and MM8's equipment too, as in MMMerge. On, random loot and the shops' random stock on an MM6–MM8 map take
  the base's weapons, armour, jewellery and rare items only from that world's own rows; potions, scrolls, books,
  reagents, gems and wands still come from anywhere (`ItemGenerator::ownGameAllows`, used by
  `generateRandomInventoryItem` and the shops' `generateStockItems`). Each world.yml names its rows as `baseItemIds:
  [first, last]` (`WorldManifest::baseItemIds`, `ItemTable::baseItemRange`); a world without them (MM9, Xeen) is not
  limited, and MM9's own equipment follows "MM9 loot in MM6-MM8". Every equipment family has rows of each game at every
  treasure level (2026-12-10 count of `random_items.txt`: MM6 206/495/696/755/722/501 equipment weight at levels 1–6,
  MM7 286/497/633/682/663/508, MM8 231/495/699/796/753/587), so no family vanishes. The party carries it
  (`Party::ownGameLoot`, set where `mm9LootInOlderWorlds` is). Items already found and authored shop stock stay.
- **A world that borrows MM6–MM8** (its world.yml `dependencies` name mounted worlds: Xeen's `mm6, mm7, mm8`, D-44)
  draws on their pools as well as its own (`ItemTable::lootPoolsForWorld`; the dependencies reach the table through
  `ItemTable::setWorldDependencies` in `GameDataLoader`). Xeen's pools are `xeen` and `engine`: its shops stock the
  merged base's equipment beside its own, enchanted at the shop's level, and its random loot keeps to the same two
  pools. **Xeen never rolls MM9 equipment; the setting is MM6–MM8's** (D-80, 2026-11-21: a world with more than one
  pool always keeps to them, `ItemGenerator::generateRandomInventoryItem`). Merge point 33 brought the pools (before,
  Xeen rolled every world's items and its shops gave plain copies of the base's); merge point 34 took the setting off
  Xeen. The `engine` dependency is the base layer, not a world, so MM9 (`dependencies: engine`) keeps its own pool
  and rolls every world's.
- **The per-game "Loot from other worlds" is retired** (user, 2026-11-13). The new-game Rules panel offered it from
  2026-11-09 (`RulesetOptions::otherWorldsLoot`, fixed for the adventure; off, every world kept to its own pool, MM9
  too). The setting above replaced it; saves 172 to 177 hold its byte, which loading skips
  (`SaveVersionOtherWorldsLootRetired` = 178), and the scenario key `other_worlds_loot` is gone.
- Tests: `tests/LootPoolTests.cpp` (the real shops' stock per world: "the installed worlds' shops stock no equipment
  ..."; the own-game setting on the real tables: "the installed MM6-MM8 worlds keep to their own game's equipment ..."); MM9's mix in `tests/Mm9RudeDialogueTests.cpp`; the retired choice's saves in `tests/RulesetTests.cpp`.

## World random-treasure weights

A world weights its own items for random treasure with a `random_items` table contribution, rows in the engine's
`random_items.txt` format (item id, picture, weights for treasure levels 1–6), composed after the engine rows. The ids
must lie in the world's item id range and may not repeat another package's rows:

```yaml
tableContributions:
  - table: random_items
    idDomain: items
    mode: append
    path: data_tables/random_items.txt
```

Without it a world's items carry no weights and never roll as random loot. Items with the `NoRandom` content flag never
roll, whatever their weights.

All weights compete in the one pool, so a world's item should weigh what an MM6–MM8 item of its family and tier
weighs; MM9's take those weights at import (`mm9_item_balance.EngineReference.weights`). Xeen's are written the same
way in `source/items.yml` and then raised by its `loot_share` (`raise_loot_share` in `tools/xeen/gen_items.py`):
Xeen's own items aim at 38 % of each equipment slot in Xeen, at most three times their weight (the user,
2026-12-23). With MM9 mounted, MM9's items
are about a fifth to a third of the equipment that drops (more at low levels, where MM9 has an item of every family),
and an untyped drop is equipment a little more often than in MM6–MM8 alone (68–81% against 58–78%: MM9 brings
equipment but no consumables). The balance report's "Random loot pool" section measures both.
