# Tables in a format 2 mod

Back to [Making a content mod](README.md). From the core checkout, run the first command for every table,
operation and record key. The second shows one table's fields. `[required]` applies on append, `[patch]` marks
fields you can change on an existing row and `[attach]` marks a group with slots.

```sh
openyamm-studio/build/oymap mod tables
openyamm-studio/build/oymap mod tables items
```

The [game catalog](../../game/content/ContentModTableCatalog.cpp) supplies both lists. The game refuses
unlisted tables and operations. The [inventory of engine files](../plans/MOD_TABLES.md) also lists proposals.
Studio also rejects unsupported tables when staging, extracting translations and building a ZIP. ZIP creation
doesn't check references against game assets, so run `mod check` first. Putting a TXT file under `assets/` has
no effect on a table. Format 2 has no whole-file replacement or delete.
The older [format 1](../NAMED_MODS.md#table-rows) uses different rules.

## What can change

The [spell damage table](COMBAT.md#a-two-piece-set-and-a-spell-patch) accepts only patches to
`party_damage_percent` on supported existing spells. The tables below also accept `append`. Use a new key and declare the appropriate `idRanges` for new numbered records.
Some rows refer to an existing number, such as a map's `bolster_maps` row or the stock of a mod's shop.

| Other operations | Tables |
|---|---|
| Patch selected fields | `map_stats`, `placed_monster_names`, `quests`, `npc_topics`, `npc_texts`, `houses`, `items`, `transport_locations`, `bolster_maps`, `hand_ins`, `character_data`, `roster` |
| Patch journal and dialogue fields | `awards`, `autonotes`, `npc_greetings`, `scrolls`, `transitions`, `transition_map_texts` |
| Patch travel and house fields | `outdoor_travels`, `house_exits`, `house_movies`, `house_animations` |
| Patch loot and equipment fields | `random_items`, `item_visuals`, `item_placements`, `complex_item_pictures`, `complex_item_picture_offsets` |
| Patch voice, object and projectile fields | `character_voices`, `object_list`, `monster_projectiles` |
| Patch fields or attach a topic | `npcs` |
| Attach a destination | `boat_routes`, `stable_routes` |
| Append only | `map_navigation`, `kill_credits`, `item_effects`, `item_sets`, `monster_stats`, `monster_descriptors`, `monster_drops`, `sounds`, `decorations`, `music`, `loading_pictures` |
| Append only, for a mod's own houses | `weapon_shop_standard`, `weapon_shop_special`, `armor_shop_standard`, `armor_shop_special`, `magic_shop_standard`, `magic_shop_special`, `alchemist_standard`, `alchemist_special`, `spellbook_shops`, `training_halls`, `arcomage_taverns` |

See [set thresholds and computed bonuses](COMBAT.md) for both effect tables. v3.29 has 56 tables. v3.28 has 43: it lacks
`item_sets`, `spells` and the eleven shop, training and tavern tables.

## Changing one field

To rename the first sword, declare this file under `tables` in `mod.yml`. A patch needs no new item ID.

```yaml
tables:
  - {table: items, patch: tables/rename.yml}
```

In `tables/rename.yml`, use the key printed by `oymap mod tables items`. Supply the current value for each field
you change. The game checks those values after the active ruleset and earlier changes have applied.

```yaml
- target: engine:item/1
  expect: {name: Iron Longsword}
  set: {name: Iron Sword}
```

A stale expectation fails. Two mods writing the same field conflict unless the later mod requires the earlier
one, names it in `supersedes` and expects its value. Use `attach` for a free slot in a topic list or route.
See [houses and NPCs](HOUSES_AND_NPCS.md) and [the composition rules](../NAMED_MODS.md#content-mods-format-2-as-built-so-far).
Released numbers stay. For a full block or a clash with another mod, see
[when numbers clash](README.md#when-numbers-clash-or-a-block-is-full).

## Adding records

For example, give an award a journal entry and put an existing mod item into the level two treasure pool.
Use free numbers in your own ranges. Add these entries to your existing manifest.

```yaml
idRanges:
  awards: {begin: 42012, end: 42012}
tables:
  - {table: awards, append: tables/medals.yml}
  - {table: random_items, append: tables/weights.yml}
```

```yaml
# tables/medals.yml
- {number: 42012, text: Saved the lighthouse, sort: 7}
```

```yaml
# tables/weights.yml
- {number: 14001, level_2: 10}
```

The example assumes item 14001 is already defined and has no weights row. The award becomes visible when
the player earns it. A weight is relative to the other eligible items at that level. Use `patch` with
`target: engine:random_item/14001` if a weights row already exists.

### Choosing a table

- **Journal and dialogue.** Give `awards` and `autonotes` their own ID ranges. Set an autonote's `category`
  to Misc, Potion, Stat, Obelisk, Seer or Teacher. For NPC dialogue, point `npcs.greeting` at a
  `npc_greetings` number with `first` and optional `again` text. For readable items, use the item number
  in `scrolls` and `equip_stat: Mscroll` on the item. For a destination prompt, give `transitions` a number
  and text, then link it with `transition_map_texts` using `map: cave.blv` and `transition: <number>`.
- **Quests.** A `quests` line needs only `number` and `text`. With `api: "1.2"` (v3.30) it may also say where
  the quest is turned in, for the map in the journal: `turn_in_map: out09.odm` with `turn_in_x` and `turn_in_y`.
  Without them the journal says that the location is unknown. `title` names the quest, `given_in` lists it as `???`
  before the party has it, and `given_by` and `turn_in_to` take an `npcs` number or a name; without those two the
  journal shows the NPCs whose topics set and clear the QBit. A line that tells that a quest is over ("You brought
  her the seal") takes the same `title` as the quest and `links: finished`; else it stands as an open quest. All fields, with `links` for story chains:
  [the Quests page](../QUEST_JOURNAL.md#the-optional-columns-of-queststxt).

  ```yaml
  - number: 140001
    text: Bring Sister Vela the Blood Moon Seal.
    title: The Blood Moon Seal
    given_in: out09.odm
    turn_in_map: out09.odm
    turn_in_x: 10240
    turn_in_y: -3072
  ```
- **Travel.** For [your own outdoor edges](MAPS.md#the-edge-of-an-outdoor-map), use `map_navigation`.
  For the merged travel table use `outdoor_travels` with a source `map` and e.g. `up_map: reef.odm`,
  `up_side: down` and `up_days: 1`. Its patch key includes the extension, e.g.
  `engine:outdoor_travels/7out02.odm`. For an extra house exit set both `houses.exit_map` (map number)
  and `exit_picture` (slot). A negative `exit_restriction` selects a point in the destination's
  `house_exits` row. Supply consecutive triples from `x_1`, `y_1`, `z_1` through point 6.
- **Inns and shops.** See the [pier road market](HOUSES_AND_NPCS.md#copy-a-working-inn-or-shop). The
  `houses` row sets `price_multiplier`, `skill_price_multiplier` and, for new shops, `stock_refresh_days`.
  Its `type_index` selects the matching stock, training or Arcomage rules.
- **Houses and speech.** Use `house_movies` to number an existing video stem. In `house_animations`,
  `number` is the house ID, `movie` is the movie ID and a direct `video` stem takes precedence. Its
  sounds replace those in `houses`. For a new voice, reserve `voices`, add a `character_voices` record with
  `number`, `name` and reaction sound IDs, then reference it in `character_data.voice` or `roster.voice`.
  Each row represents one voice set. Repeated cues use suffixes, e.g. `disarmed` and `disarmed_2`.
- **Items.** A `description` takes up to 700 characters (the popup has no scroll:
  look at a long one in the game), an item's other texts 200; over 200 needs `api: "1.2"`. New items stay out of random loot until given a
  positive `level_1` through `level_6` weight
  in `random_items`. The mod's worlds and the usual item eligibility rules apply. `NoRandom` always wins.
  Use `item_visuals` for inventory cells and draw scales, `item_placements` for offsets by item, doll and
  slot (`engine:item_placements/10/2/Helm`). Both write sections of the same file.
  `complex_item_pictures` sets the six doll positions (`x_0`, `y_0` through `x_5`, `y_5`).
  `complex_item_picture_offsets` adds an adjustment for one item and portrait. See [icons](TEXTURES_AND_PROPS.md).
- **Objects and projectiles.** Reserve `objects` for `object_list` records. Use an existing sprite and
  its ID. Give `monster_projectiles` a unique `token`, an `object` number and optionally an `impact_object`.
  A monster can use that token for a ranged attack. A table row does not install new sprite or video files.

Use `oymap mod ids` for new ranges. Rows that refer to existing items, houses, maps or portraits use those
records' numbers. Declare `requires` when you refer to another mod's records.

Run `oymap mod check` with `--scenario` and play the generated check in the game. Studio checks the structure
and selected references. The game loads the composed rows through the gameplay readers. Exercise each new
service or item in a scenario too, since loading a map alone cannot prove its contents work.
