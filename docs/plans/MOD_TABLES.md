# Which tables can a mod extend?

For the current implementation see [the format 2 table guide](../modding/TABLES.md) or run
`oymap mod tables`. The working build exposes every file in the first-release table below, with the
published fields and operation limits printed by `oymap mod tables <name>`.

Proposal for [content mods](CONTENT_MODS.md). This is a decision list for all 104 files under
`assets_dev/engine/data_tables/` on 2026-12-19. It describes **what to support**, not what works in the
current [named mod format](../NAMED_MODS.md). Paths below identify the implementation. Authors would see
logical table and field names, types, keys, examples and supported operations from the game.

For each ID field distinguish a definition from a reference to an existing key. Apply the
[collision checks by consumer](MODDING_IMPLEMENTATION.md#checks-by-consumer) across tables.

- **Row** means add a keyed record. Allow a patch to a published non-key field of an existing record.
- **Group** means add a child, collection or linked set through its own schema. Underneath, these can be
  multiple rows, columns or YAML entries. Never replace the parent list just to insert one member.
- **Patch** means change only selected fields of existing records. No new kinds of gameplay.
- **Private** means no public write contract. Some are inputs to tools, positional layouts or legacy files.
  Being present here does not establish that the game consumes a file.

## First release targets

Start with the quest and dungeon rows. Add each subsequent group when it passes the [release checks](CONTENT_MODS.md#release-checks).
A row in this section still needs a working route to its consumer, including related game data.

| Content | Files | Operation and identity |
|---|---|---|
| Map | `map_stats.txt` | Row by canonical world and map stem. Reserve its map number and filename too. Publish names like `refill_days`, never the repeated header `#`. |
| Map entry | `english/trans.txt`, `transition_map_texts.txt` | Row by transition ID and by destination map respectively. |
| Travel | `map_navigation.txt`, `outdoor_travels.txt`, `house_exits.txt` | Row by map. Patch a single named direction or exit with a destination check. Skip the exit file's preamble. |
| Journal | `english/quests.txt`, `english/autonote.txt`, `english/awards.txt` | Row by QBit, note or award. Validate required and forbidden bits, owner and display category. |
| Readable | `english/scroll.txt` | Row by readable item. Preserve quoted multiline text. |
| Conversation | `npc.txt`, `npc_greet.txt`, `npc_topic.txt`, `npc_topic_text.txt` | Row by the respective NPC, greeting, topic or text ID. Group for attaching a topic to an existing NPC. Check actual free slots and event ownership. |
| Venue | `house_data.txt`, `house_animations.txt`, `house_movies.txt` | Row by house or movie. Link to entrance, residents, audio and an existing service kind. |
| Decoration | `decoration_data.txt` | Row by decoration number with unique internal name. Resolve sprite, model and sound. Map list ID is number minus one. |
| Object | `object_list.txt` | Row by object ID in column 2, also check sprite/name lookups. Defines an object type, separate from placing one. |
| Monster | `monster_data.txt`, `monster_descriptors.txt` | Group by monster ID. Require matching stats and descriptor, valid attacks, family, presentation and sound. |
| Monster extras | `english/place_mon.txt`, `monster_projectiles.txt` | Row by placed name ID or projectile token. Reference real objects. |
| Drops | `monster_death_drops.txt` | Group under monster. Give each drop a local key, check duplicate monster/item pairs. Monster 85 already has multiple drops. |
| Equipment and quest items | `items.txt` | Row by canonical item key. Resolve the numeric ID internally. Check package and source aliases and the extended columns. |
| Treasure | `random_items.txt` | Row by item. Patch only the named tier weights. Keep the table's summary rows outside the data. |
| Item art | `item_visuals.txt`, `complex_item_pictures.txt`, `complex_item_picture_offsets.txt` | Group by item. Inventory size once, placement per doll and slot, portrait exceptions by portrait and item. |
| Adventurers | `roster.txt`, `character_data.txt` | Row by recruit or portrait. Reuse an existing race, class and equipment layout. A roster entry needs a way to recruit the PC. |
| Voices | `character_voices.txt` | Group by voice set. Add a column keyed by voice ID with clips for named reactions, including its world metadata. |
| Audio | `sounds.txt` | Row by scoped sound ID in column 1. Check names and actual files too. Use the scoped sound loader. |

### Additional contributions needed alongside those tables

Some of the best extension points have **no base file** under that directory. Register only the following
parts of the corresponding world features for the first release. Mods declare ownership of new entries,
without masquerading as a world or replacing a world's manifest.

| Contribution | Unit to add |
|---|---|
| `item_effects`, `item_sets` | One named profile per item and one bonus per set and piece threshold. Use the existing effect vocabulary. |
| `world_items/items.yml`, icon tiers, sprite frames | A binding per icon, an asset per tier and a named sequence. Validate ground and equipped art separately. |
| `models/actors.yml`, decoration model bindings, projectile visuals | A presentation for an owned monster, decoration or projectile. Allow explicit reuse of public assets. |
| `modifiers.yml`, `relations.yml`, `shields.yml` | A validated modifier list, faction relationship or shield for owned content. Only documented existing behaviors. |
| `loot.yml` and shop stock | An entry in a named pool or authored stock list. Respect the world's loot rules. No default insertion into all shops. |
| Map files, scene operations, event bindings, hints, cinematics, quest hand-ins | A map, a named placement, event, clip or hand-in. Use the map's own scope and identities. |
| [Localized text](CONTENT_MODS.md#translations) | One PO entry per target mod, language, context and English string. Mark display fields for extraction and retain their owner through patches. Accept bundled and standalone translations. |

## Second wave

These have useful content applications but need a specific consumer, stronger validation or a design decision.
Keep them out of the first compatibility promise.

| Content | Files | Operation and identity |
|---|---|---|
| Body layouts | `doll_types.txt` | Group by new doll type with equipment slot coverage and fallback placements. Remove fixed 0–5 assumptions first. |
| Expressions | `face_animations.txt`, `portrait_frame_data.txt` | Group by animation and frame sequence. Verify that a new sequence can actually be selected. |
| News | `npc_news.txt`, `english/npc_group.txt`, `news_topics_area.txt`, `news_topics_continent.txt`, `news_topics_profession.txt` | Row for news and groups, group for area, continent and profession schedules. Areas repeat. |
| Names and faces | `npc_names.txt`, `english/pc_names.txt`, `monster_portraits.txt` | Group by name pool or monster family. Add individual candidates with stable ordering. |
| Chronicle | `english/history.txt`, `english/mm7_history.txt`, `english/award_display_aliases.txt` | Row by scoped history ID or alias key, with a way to unlock the entry. |
| Services | `house_rules.txt`, `solo_shop_stock.yml` | Group by shop kind, quality and stock list or house. Add stock without overwriting existing sections. |
| Routes | `transport_index.txt`, `transport_locations.txt` | Group by house, route and schedule. Validate capacity, days and endpoints. |
| Teachers | `teacher_topics.txt`, `teacher_autonotes.txt`, `trainer_places.txt` | Group by topic and place. Teach existing skills only. |
| Portals | `town_portal_switch.txt`, `dimension_doors.yml`, `continent_settings.txt` | Group by continent with named portal groups, doors and screens. A portal group includes its `@` row. |
| Scaling | `bolster_maps.txt`, `bolster_monsters.txt` | Row by map or monster only where a ruleset consumes it. Require a ruleset-specific check. |
| Alchemy | `potion_settings.txt`, `reagent_settings.txt`, `potion_effects.yml`, `english/potion.txt`, `english/potnotes.txt` | Group by potion or reagent. A recipe names the two ingredients, result and note. Generate both matrix dimensions consistently. |
| Animated art | `icon_frame_data.txt`, `texture_frame_data.txt`, `overlay.txt` | Group by sequence or overlay. Repeated frame names are deliberate. |
| Materials | `melee_hit_materials.txt`, `hw_water_textures.txt` | Row by material or source texture when selectable by contributed content. |
| Chests | `chest_data.txt` | Row by chest layout after UI and grid constraints are checked. Placing an existing chest type is independent. |
| Cards | `arcomage_cards.txt` | Group by card and deck slot once selection, deck size and effects support additions. |

World-specific candidates for this wave include `map_entrances`, `edge_spans`, `new_game_continents`,
`web_of_worlds`, `enchantments.yml` and vendor offers. Give each its own identity and scope. Import aliases,
implant definitions, workshop modifications and world-specific service implementations stay private until a
second independent content author needs them.

## Existing records only, if balance mods are opened later

| Files | Allow only |
|---|---|
| `class_extra.txt`, `class_multipliers.txt`, `class_skills.txt`, `class_starting_skills.txt`, `class_starting_stats.txt`, `character_selection.yml`, `race_skills.yml` | Patch an existing class, race or skill relationship. New classes and races require coordinated layers. |
| `spells.txt`, `english/spells.txt`, `spell_fx.txt` | Patch documented costs, text or existing effect bindings for known spells. |
| `standard_item_enchants.txt`, `special_item_enchants.txt` | Patch values for known effects. A row alone does not implement a new enchantment. |
| `hostile.txt` | Patch a directed pair by named group. Prefer scoped relations for new monsters. |
| `character_speech_events.txt`, `portrait_fx_events.txt` | Patch a binding for a known event. |
| `npc_professions.txt`, `npc_btb.txt` | Patch existing profession fields or conversation choices. |
| `english/class.txt`, `english/skill_des.txt`, `english/stats.txt`, `english/merchant.txt` | Patch text for known identifiers, preserving placeholders. |

## Private

| Files | Reason |
|---|---|
| `SPCITEMS.TXT`, `additional_ui.txt`, `english/Global.txt`, `english/INTRO.TXT`, `english/credits.txt`, `english/launcher.txt` | Legacy, UI or positional text. Mod translations and credits belong to the mod. |
| `terrain_tile_data.txt`, `terrain_tile_data_2.txt`, `terrain_tile_data_3.txt` | Indexed terrain sets with build and rendering dependencies. Use authored map materials. |
| `bolster_formulas.txt`, `talents.yml`, `teacher_ledger.yml` | Formulas, progression or global configuration with specialized consumers. |

When implementing this list, make the descriptor catalogue the source of the published reference. A coverage test
should fail when a new engine table lacks a disposition, including an explicit private one. A public descriptor
must also have a test that observes its effect in the game. A successfully parsed file is insufficient.
