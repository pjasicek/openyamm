# Houses, NPCs and followers in a content mod

Back to the [modding root](README.md). The tables' every field, with its range: [Named mods](../NAMED_MODS.md),
"Content mods", and the help that `oymap mod check` and the schema show (`game/content/ContentModTableCatalog.cpp`).
The example: `examples/mods/bloodmoon_isle/mods/bloodmoon_isle/tables/houses.yml`, `npcs.yml`, Vela's Hut on the isle.

## A house of the mod's own

A row of `houses` (`{table: houses, append: tables/houses.yml}`), numbered inside `idRanges houses`; a door of a map
enters it by that number (Map Studio: a building's `house` in `sketch.yml`, or a map addition's `to: {house:
<number>}`).

```yaml
- number: 2001
  type_index: 2001        # its row of the house's type in house_rules (below); a shipped row, or the mod's own
  type: House
  map: 9674               # the map it stands on (map_stats number)
  video: "246"            # a house_movies.txt row (246: human poor house 1) or a game video's name
  picture: bloodmoon_isle_vela_hut    # a still of the mod's own, drawn while no video frame shows
  enter_sound: bloodmoon_isle_door    # a sound by name, played on entering
  sound_base: 38010                   # base + 1 greets, + 2 too little gold, + 3 and + 4 goodbyes
  name: Vela's Hut
```

- **`video`**: a number names a row of the game's `house_movies.txt` (the shipped house videos by kind:
  246 is a poor human house); a name is a video of the game (`Videos/Houses/<name>.ogv`). A mod ships no video.
- **`picture`** (new houses only): an icon of the mod by name without `.png`, `assets/icons_x2/<picture>.png`, starting
  with the mod's id and an underscore like every mod icon. It is stretched over the video area (460 x 344 at the
  design size, so draw it at 920 x 688 or another 4:3-ish size of that shape) whenever no video frame shows: no
  `video`, or one the game cannot find. Without a picture and without a video the area stays grey.
- **`enter_sound`** (new houses only): a sound by name, the game's (`sounds.txt`) or the mod's own `sounds` row (or a
  required mod's), played on entering beside the door's sound and the greeting.
- **`sound_base`** (new houses only): the number before the house's speech: `base + 1` greets the party, `+ 2` says
  it has too little gold, `+ 3` and `+ 4` say goodbye. `base + 1` must be a sound of the game or of the mod; the
  game's own house voices start at 30200, 30300, ...; the mod's own lines are rows of its `sounds` table (inside
  `idRanges sounds`, [AUDIO.md](AUDIO.md#sounds-clips)) numbered `base + 1` to `base + 4`.

To change the sounds of a shipped house, patch its `house_animations` row with `expect`. The entry
audio (door, `enter_sound`, greeting) plays for every house, with a video, a picture or neither.

## Shops, guilds, training halls, taverns and docks with their own rules

A house of a trading type names its row of that type's section of the game's `house_rules.txt` with `type_index`. A
mod reuses a shipped row (another town's stock) or adds rows of its own: one table per section, append only, each row
numbered inside the mod's `idRanges houses` (the house's own number suits) and named by the house's `type_index`.

| Table | For a house of type | Fields |
|---|---|---|
| `weapon_shop_standard`, `weapon_shop_special` | Weapon Shop | `quality` (1 the poorest; the game's go to 6), `item_kind_1` to `item_kind_4` (1 any weapon, 2 two-handed, 3 missile, 23 sword, 24 dagger, 25 axe, 26 spear, 27 bow, 28 mace, 29 club, 30 staff; 0 none) |
| `armor_shop_standard`, `armor_shop_special` | Armor Shop | `quality` and `item_kind_1` to `_4` for the top shelf, `second_quality` and `second_item_kind_1` to `_4` for the bottom one (31 leather, 32 chain, 33 plate, 34 shield, 35 helm, 36 belt, 37 cloak, 38 gauntlets, 39 boots) |
| `magic_shop_standard`, `magic_shop_special` | Magic Shop | `quality` |
| `alchemist_standard`, `alchemist_special` | Alchemist | `quality` |
| `spellbook_shops` | a guild or spell shop | `quality` (the game's guilds use 1-11: higher sells books of higher circles) |
| `training_halls` | Training | `max_level`: the highest level it trains to |
| `arcomage_taverns` | Tavern (one without a row has no Arcomage) | `tower_to_win`, `resources_to_win`, `tower_at_start`, `wall_at_start`, `quarry`, `magic`, `dungeon`, `bricks`, `gems`, `recruits`, `ai` (0-2, 2 the best), `rules_text` (the text that states the victory rules: an `npc_texts` row of the mod, or the game's) |

On the `houses` row, `price_multiplier` sets the multiplier for goods and services and `skill_price_multiplier` sets
it for skill training. Both take a number from 1 to 100 with at most two decimals (`1.5`, the game's most common); a
fraction needs `api: "1.2"`. A tavern fills the packs to the multiplier's whole part in days of food. Weapon, armor,
magic and alchemist shops need a `price_multiplier` of at most 5 for the repair price formula. A new shop can set
`stock_refresh_days` from 1 to 365.
A spell shop needs one `spellbook_shops` row and sells to visitors without a guild membership.

Weapon, armor, magic and alchemist shops need both the standard and special rows of the same number.
Run `oymap mod check` against the game assets to catch a missing shelf. Under MAW a mod's rows apply unchanged.
For a tavern without Arcomage omit `type_index`. Boats and stables have `boat_routes`
and `stable_routes`: attach the mod's destinations (`transport_locations`) to a boat or stable of the game, or append
a row of the mod's own (`number` inside `idRanges houses`, `destination_1` required, `destination_2` to `_4`
optional; each a `transport_locations` number) for a new dock or stable. Example, a bowyer and a tavern with their
own rules: `tests/scenarios/mods/fixtures/mr2_house/mr2_hut/tables/` and `tests/scenarios/mods/mr2_house.yml`.

```yaml
# mod.yml tables: {table: weapon_shop_standard, append: tables/weapon_shop_standard.yml}, the same for _special
- {number: 2122, quality: 1, item_kind_1: 27}     # tables/weapon_shop_standard.yml: bows only
# tables/houses.yml
- {number: 2122, type_index: 2122, type: Weapon Shop, map: 68, video: "246", name: Moon Bowyer}
```

### Open directly on the services

For a shop, training hall (`Training`) or healer's tent (`Temple`) that only offers services, put the keeper
on the `houses` row. Leave the house out of `npcs`. It needs no topic. For example, these fields on
[Strand Outfitters](../../examples/mods/bloodmoon_isle/mods/bloodmoon_isle/tables/houses.yml) give the bowyer
his name, title and portrait.

```yaml
  proprietor_name: Orin
  proprietor_title: Bowyer
  proprietor_picture: 536
```

For a keeper who also talks, add a resident to `npcs` with the **same nonzero portrait number** and attach
topics to that NPC. For example, to give Orin dialogue in a copy of Bloodmoon Isle, use this row in `npcs.yml`.

```yaml
- {number: 7004, name: Orin, title: Bowyer, house: 2004, portrait: 536}
```

As the only resident, Orin opens directly with services first and his topics below. A resident with a different
portrait is a separate person, so the player must choose whom to visit. If `proprietor_picture` is missing,
the keeper's place in that chooser can look empty. Adding a topic to the other resident won't fix it.

### Copy a working inn or shop

In [Bloodmoon Isle](../../examples/mods/bloodmoon_isle/README.md), follow the door's `house` from
`studio/isle/sketch.yml` to `mods/bloodmoon_isle/tables/houses.yml`. Use that row's `type_index` to find its rules.

- **2002, The Red Lantern.** `arcomage_taverns.yml` sets the starting resources, AI and victory targets.
  `rules_text: 61007` points to the explanation in `npc_texts.yml`. Update both together. The game pays
  the first win automatically. For a separate quest, declare `arcomage: 1` under `lua_api.features` and call
  `evt.HasArcomageWin(2002)` with the **house number**. It reads the saved party record. The example's
  `thing:wager` barrel tracks the open and paid journal entries with two QBits so the bonus pays only once.
- **2003, Tidebound Books.** `spellbook_shops.yml` sets quality 4. The house refreshes stock every seven days.
- **2004, Strand Outfitters.** `weapon_shop_standard.yml` selects bows (27). `weapon_shop_special.yml` selects
  swords (23) and axes (25). The house refreshes every fourteen days.

## NPCs

A row of `npcs` (`{table: npcs, append: tables/npcs.yml}`), inside `idRanges npcs`: its `name`, `house` (the house it
stands in: one of the mod's or a shipped one, as a number of `assets_dev/engine/data_tables/house_data.txt`; 0 none),
its portrait and its topics (`npc_topics`, attached with `{table: npcs, attach: tables/npc_topic_slots.yml}`).

To move an NPC after a quest, start a conversation or change a greeting or topic, declare
`npc_dialogue: 1` and use the [NPC actions](LUA.md#stock-event-functions-in-a-mod).

**Portraits.** `portrait` is a number: the picture `npc<number>.png` (at least four digits: `npc0042`, `npc7001`).
Either a portrait of the game (copy the number of a similar NPC in `assets_dev/engine/data_tables/npc.txt`, as
NPC 1's 1465), or the mod's own `assets/icons_x2/npc<number>.png` (126 x 146) under a number of its own
`idRanges npcs`: the NPC's own number suits. No other mod's range overlaps it, so two mods never clash. The number
stays a number everywhere (dialogue, followers, `SetNPCPicture`, saves), so there is no picture name to give.

The game refuses the mod at the start when its portrait has a number outside its npcs range ("a mod's portrait
npc0698.png has a number of the mod's own idRanges npcs") or the number of one of the game's portraits ("the game
has an icon named npc0698"); `oymap mod check` reports both first. Every other icon the mod ships straight in
`assets/icons/` or `assets/icons_x2/` (a house picture, a minimap, an item's art) is named `<mod>_<name>.png`.

## Followers

An NPC of the mod can follow the party (no profession, no fee): `evt.AddFollower(npc)` from a topic, with
`evt.HasFollower` to hide the topic once it follows and `evt.RemoveFollower` to send it away. The call forms and a
full example: [LUA.md](LUA.md#forms-that-are-easy-to-get-wrong). A recruitable player character (a member of the
party, not a follower) is a `roster` row instead: [PCS_AND_PAPERDOLLS.md](PCS_AND_PAPERDOLLS.md#a-pc-in-a-content-mod).
