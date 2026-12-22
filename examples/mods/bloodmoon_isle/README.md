# Bloodmoon Isle: the example content mod

**Version 1.2.0 requires an OpenYAMM newer than 3.28** (content API and mod Lua API 1.1). A save made with 1.1.2 goes
on with it; Evenmorn Island is rebuilt once. For saves started with 1.1.1, keep that version installed.
On your first visit to the House of the Blood Moon, a bell calls a guard into the well. Defeat Abbot Corvin
and ask Sister Vela about the silent bell.

An example content mod (`format: 2`) for MM7. Build the game and Map Studio from the same checkout for the
market and its saved Arcomage win query. The modding root is
[docs/modding/README.md](../../../docs/modding/README.md), and the format itself is described in
[Named mods](../../../docs/NAMED_MODS.md), section "Content mods".

This folder is the example's source of truth; the tests read it. Its own repository,
https://github.com/pjasicek/openyamm-mod-bloodmoon-isle, shows it in a modder's layout and is a GitHub template.
`bash examples/mods/bloodmoon_isle/sync_demo_repo.sh [<checkout of it>]` refreshes that repository from here; then
commit there. A release needs a new `version` in `mod.yml` and in the scenarios' `expect_contains`
(`tests/scenarios/mods/*.yml`, `grep -n "bloodmoon_isle 1\."`).

## What it shows

| Feature | Where |
|---|---|
| A new outdoor map and a new dungeon, made in Map Studio | `studio/isle`, `studio/house` → `maps/` (`pack.sh`) |
| An addition to a shipped map: a signal brazier (an entrance), a campfire, an altar and its hum, a ruined arch on Evenmorn | `maps/out09.yml` |
| A walkable decoration: a ruined arch with its own collision mesh, which the party walks through and onto | `source/make_arch.py`, `tables/decorations.yml` (5002), `models/decorations.yml` (`collision: mesh`), `maps/out09.yml` (`ruined_arch`) |
| Music of its own on the isle, a loading picture of its own for both maps | `tables/music.yml`, `assets/music/`, `tables/loading_pictures.yml`, `assets/icons_x2/bloodmoon_isle_loading.*` |
| Placed sounds of its own: shore waves round the isle, a hum in the ossuary | `studio/isle/sketch.yml`, `studio/house/objects.yml` (`sounds`), `tables/sounds.yml` |
| A travel route attached to a shipped boat | `tables/transport_locations.yml`, `tables/boat_routes.yml` |
| A quest without Lua: NPC, house, topics, a hand-in with rewards, journal lines | `tables/npcs.yml` … `tables/hand_ins.yml`, `tables/quests.yml` |
| A topic added to an NPC's record | `tables/npc_topic_slots.yml` (`attach`) |
| A house with a still picture and sounds of its own instead of a video | `tables/houses.yml` (`picture`, `enter_sound`, `sound_base`), `assets/icons_x2/bloodmoon_isle_vela_hut.png` (`source/make_hut_picture.py`) |
| A follower who joins from a topic (feature `followers`) | `scripts/wren.lua` (`evt.AddFollower`, `evt.HasFollower`), `tables/npcs.yml` (7003) |
| The isle's edge and its minimap, both from the Map Studio build | `studio/isle/project.yml` (`bounds`) → `tables/map_navigation.yml`, `assets/icons_x2/bloodmoon_isle_bloodmoonisle.png` (`pack.sh`) |
| Items with icons, a ground model and a MAW base | `tables/items.yml`, `assets/icons_x2/`, `world_items/`, `rulesets/maw/items.yml` |
| A monster family in three tiers, with its own model, drops and sound | `tables/monster_*.yml`, `models/actors.yml`, `assets/models/`, `tables/sounds.yml` |
| Monsters placed and spawned by the Map Studio projects, one with a name of its own | `studio/*/project.yml` (slots), `studio/house/objects.yml`, `tables/placed_monster_names.yml` |
| A decoration with its own model, outdoors and indoors | `tables/decorations.yml`, `models/decorations.yml`, `models/indoor_decorations.yml` |
| An adventurer who joins the party, on an MM7 body with a portrait of her own | `tables/roster.yml`, `tables/character_data.yml`, hand-in 61005 (`recruit`) |
| A timed summon in the well, a disarmed trap and a new greeting and topic for Vela | `scripts/revenant.lua` (`map_timers`, `summons`, `map_objects` and `npc_dialogue`) |
| The mod's own Lua: an observer on the named monster's death | `scripts/revenant.lua`, `aliases:` in `mod.yml` |
| A question before an effect (`evt.AskQuestion`, typed yes/no) and an effect once per character (a PlayerBit) | `studio/isle/sketch.yml` (`thing:stone_ring`'s `lua`, packed into `maps/bloodmoonisle.lua` event 6), `player_bits` in `mod.yml` (`idRanges`, `aliases`) |
| A script told how the party arrived (`map_enter` with `cause: travel`, not a loaded save) | `scripts/isle.lua` (a map-bound script: `scripts:` in `mod.yml`) |
| A sky theme | `rendering/sky.yml` (`pack.sh`, from `studio/isle/atmosphere.yml`) |
| Baked lighting: the dungeon's, and the isle's outdoor bake with its torches' lamps | `maps/*.lighting`, `maps/bloodmoonisle.lamps` (from `studio/*/bake/`: `bake.sh`, `pack.sh`) |
| A translation (Czech) | `languages/cs/text/mod.po` |
| Three working businesses with their own rules, prices and restocks | `tables/houses.yml`, `tables/arcomage_taverns.yml`, `tables/spellbook_shops.yml`, `tables/weapon_shop_*.yml` |
| A wager that reads a saved win and pays once | `studio/isle/sketch.yml` (`thing:wager`), `mod.yml` aliases, `tables/quests.yml` |
| A roof and two dungeon seal indicators | `source/make_surfaces.py` → `assets/textures_x4/bloo_*.png`, used by `studio/isle/sketch.yml` and `studio/house/rooms.yml` |
| The game's own event replaced: before it, after it, or not at all | `replaces_events` in `mod.yml`, `scripts/evenmorn.lua` (`mod.replaceEvent`, `mod.original`: Evenmorn's altar, event 452) |
| A line after an event of the game | `scripts/evenmorn.lua` (`event_completed`: the two wells) |
| A boss script on top of the game's AI: phases, a ward, a call for help, saved state | `models/behaviors.yml`, `assets/behaviors/corvin.lua`, attached to one actor and driven by `scripts/revenant.lua` (`evt.SetActorBehavior`, `evt.TriggerActor`, `self:runEvent`) |
| How monsters fight, without a script: a frenzy, no staggering, a shield, whom they notice on Evenmorn before and after a quest | `models/modifiers.yml`, `models/shields.yml`, `models/relations.yml` |
| Matched gear: a bonus that grows with a skill, bonuses for two and three pieces | `tables/item_effects.yml`, `tables/item_sets.yml`, `set_id` in `tables/items.yml` |
| A rule for one kind of hit, and observers of hits, equipment and spells | `scripts/hunters.lua` (`mod.modify`, `mod.on`) |
| A patch of a shipped record | `tables/spells.yml` (Destroy Undead) |
| Options in the game's Settings: a number, a switch, a choice and a loot rule | `settings` in `mod.yml`, read with `mod.setting` in `scripts/` |
| An ending with a certificate and a film | `endings` in `mod.yml`, `source/make_ending.py`, `mod.ending` in `scripts/evenmorn.lua` |
| A chest, an item on the ground and a group of monsters on a shipped map, with a QBit when the last one dies | `maps/out09.yml` (`hunters_cache`, `washed_up_letter`, `shore_ghouls`) |
| A quest on a shipped map from tables alone | `tables/hand_ins.yml` (61009, 61010), `maps/out09.yml` (`on_killed`) |
| A kill that sets a QBit without a script | `tables/kill_credits.yml` |
| A letter to read | `tables/scrolls.yml`, item 14005 |
| The time of day, leaving a map, the ruleset, a member's spells, a face and the quest fanfare in Lua | `scripts/isle.lua`, `scripts/revenant.lua`, `scripts/evenmorn.lua` |
| An update that keeps older saves | `compatible_from`, `map_state_revisions` in `mod.yml` |
| A listing for the Mods screen and the registry | `listing.yml`, `listing/` |

**Not in the example**, because each works like something above: training halls, armour, magic and alchemist shops (as the
weapon shop), stables (as the boat), `random_items`, `item_visuals`, `item_placements`, `character_voices`, projectiles,
house presentation, `complex_item_pictures` and outdoor map edges ([tables](../../../docs/modding/TABLES.md)). Other
things to look up: a translation as a mod of its own (`translation_for`), `writes_qbits` and `requires`
([Named mods](../../../docs/NAMED_MODS.md)), `supersedes` ([LUA.md](../../../docs/modding/LUA.md#replacing-an-event-of-a-shipped-map)),
`maw_balance` ([RULESETS_MAW.md](../../../docs/modding/RULESETS_MAW.md)), `actor_sounds`
([MONSTERS.md](../../../docs/modding/MONSTERS.md)), and `mod.supports`, `evt.DamageMonstersInBox`, `evt.MoveNPC` and
`evt.SpeakNPC` ([LUA.md](../../../docs/modding/LUA.md)). Cinematics, movers and
destructibles of a new map are in [MAPS.md](../../../docs/modding/MAPS.md) and the
[Lua reference](../../../docs/plans/MOD_LUA_API.md#the-functions-and-their-forms).

What the player finds:

- **Two ways in from Evenmorn Island.** The boat *Sacred Sails* (house 489) sails to the isle on Mondays and
  Thursdays. On Evenmorn's beach, a signal brazier calls a rowboat on any day. The isle's own boat sails back.
- **Bloodmoon Isle** (`bloodmoonisle.odm`, map 9674): sea on all sides, hills, roads, rain and red mist, a shrine over
  the dungeon's door, a cult camp, Vela's hut, chests, and packs of Blood Moon Ghouls south-west of the shrine.
- **The pier road market.** Walk south from the boat. On the west side, click the barrel outside the red-roofed
  **Red Lantern** to start a wager. Inside, play Arcomage to a tower of 25, 55 of one resource or a destroyed
  enemy tower. The first victory earns 1,000 gold. Click the barrel after winning for the hunters' 250 gold and
  an award. An earlier win here counts too. Across the road, **Tidebound Books** sells spellbooks without guild
  membership and refreshes weekly. **Strand Outfitters** sells bows on the standard shelf and swords and axes on
  the special shelf, with fresh stock every fortnight.
- **The House of the Blood Moon** (`bloodmoon.blv`, map 9673): 24 rooms, doors, switches, traps and five chests. In
  its ossuary waits Abbot Corvin, a Blood Moon Revenant. When the party kills him, `scripts/revenant.lua` sets a
  journal line, disarms the burial chest and gives Vela a new greeting and topic. Ask her about the silent bell.
  The first visit calls one guard into the well by monster ID. The timer stops after the summon.
- **Vela's Hut** shows a picture of the hut, hums with the moon as the party enters and greets it with a healer's
  voice. **Wren**, her acolyte, comes along when asked ("Come with us") and follows the party from then on.
- **Sister Vela's quest.** She asks for the Blood Moon Seal from the dungeon's treasury chest. Handing it in gives the
  Moonsilver Blade, 1000 gold and 5000 experience to each member, once.
- **Ysolde the moon hunter** in Evenmorn's tavern (house 247). She joins the party once the pact is broken and her shore watch is done. If the
  party is full, she waits at the Adventurer's Inn.
- **The Blood Moon altar** on Evenmorn's south shore, facing the isle, and the **ruined arch** of the old pilgrims'
  road west of the Temple of the Moon: the party walks through it and up onto its threshold, and its pillars and
  fallen stone block the way.
- **The blood-stained altar** on the isle asks each member whether to offer blood to the Blood Moon. Whoever says yes
  is marked, once, for +5 Might. The oarsman's line greets every landing, not a loaded save.

- **The moon hunters.** Ysolde, in the same tavern, asks the party to clear three ghouls from Evenmorn's south shore. Her
  talisman, the ring from the hunters' cache by the campfire and the Moonsilver Blade are a set. With two pieces on
  one member the blade does a quarter more damage to Blood Moon Ghouls.
- **The altar on Evenmorn** (the game's own, +10 Accuracy and Speed) stays cold while the party carries the letter that
  washed up on the beach. After the pact is broken it answers once: 1000 experience and the mod's ending.
- **Abbot Corvin** fights in phases. A red veil takes the first blows. At half health he raises a ward that stops
  missiles and calls ghouls, as many as *Settings, Rules* says. Near death he is back at his altar and faster.

## Files

```
examples/mods/bloodmoon_isle/
  README.md               this page
  pack.sh                 builds both Studio projects under output/ and packs the maps, their rows and bakes into the mod
  bake.sh                 bakes one map's lighting with Blender (isle or house) into its studio/<project>/bake/
  sync_demo_repo.sh       refreshes the example's own repository from this folder
  demo_repo/README.md     that repository's README
  studio/isle/            the island's Map Studio project; README.md: how it was made (outdoor) and its bake
  studio/house/           the dungeon's Map Studio project; README.md: how it was made (indoor) and its bake
  studio/*/lighting.json  each map's bake profile
  studio/*/bake/          each map's accepted bake, the source pack.sh checks and copies: <map>.lighting, its recipe
                          <map>.bake.json (not a mod file type), the isle's bloodmoonisle.lamps
  source/                 the art's makers (README.md): ghoul model, blade, altar, howl, from the game's own art;
                          the ruined arch (modelled in Blender, make_arch.py); the track and two ambient clips
                          (synthesised), the loading picture (from a capture)
  source/portraits/       Ysolde's portrait route (Codex image generation; README.md); stays in this repository
  mods/enabled.yml        a mods folder for tests: bloodmoon_isle on
  mods/bloodmoon_isle/    the mod itself: what a player installs
    mod.yml               the manifest: numbers it owns, tables, maps, bindings, scripts, aliases
    listing.yml, listing/ how it shows on the Mods screen and in the registry (`example: true`)
    maps/                 the two maps (scene, script, bake; the isle's lamps) from pack.sh, and out09.yml (by hand)
    tables/               the records it adds or attaches (below)
    models/               bindings of its models: actors.yml (the ghoul's tiers), decorations, indoor decorations; how
                          the ghouls fight: modifiers, shields, relations, behaviors
    world_items/          the blade's ground model binding and bounds (items.yml)
    assets/               models/ and their textures, icons_x2/ (blade icon, Ysolde's 56 frames, the loading
                          picture), audio/, music/, terrain_materials/ (the isle's, from pack.sh)
    assets/textures_x4/   the three PNG masters for the roof and the Rain and Ash seals, cooked by pack.sh
    rendering/sky.yml     the isle's sky theme (pack.sh)
    rulesets/maw/items.yml  the blade's base under the MAW ruleset
    scripts/revenant.lua  dungeon only, the bell guard and Corvin's death
    scripts/isle.lua      the mod's Lua for the isle only: the landings
    scripts/wren.lua      the acolyte's recruitment topic in Vela's Hut
    scripts/evenmorn.lua  Evenmorn only: the replaced altar, the wells
    scripts/hunters.lua   the moon hunters' gear, on every map
    assets/behaviors/     corvin.lua, the abbot's behaviour
    assets/endings/, videos/  the ending's certificate and film
    languages/cs/text/mod.po  the Czech catalogue
```

| Table file | Table, operation | Records |
|---|---|---|
| `maps.yml`, `bolster_maps.yml` | `map_stats`, `bolster_maps`, append | the two maps' rows, both maps' continent (Antagarich, 2: a party defeated there wakes on MM7's death map) and the isle's weather (`pack.sh`) |
| `quests.yml` | `quests`, append | 140001 quest taken, 140002 quest done, 140010 the Revenant destroyed, 140011 wager open, 140012 wager paid, 140020 and 140022 the shore watch taken and done, 140023 the horned one, 140024 the altar's answer (140021, the shore cleared, has no line) |
| `items.yml` | `items`, append | 14001 Moonsilver Blade, 14002 Blood Moon Seal (`QuestItem`), 14003 and 14004 the moon hunters' ring and talisman, 14005 the letter |
| `item_effects.yml`, `item_sets.yml`, `scrolls.yml` | append | the ring's and the talisman's bonuses, the set's two thresholds, the letter's text |
| `spells.yml` | `spells`, patch | 79 Destroy Undead, a tenth more damage |
| `kill_credits.yml` | append | group 61 of the dungeon, the horned one |
| `houses.yml` | `houses`, append | 2001 Vela's Hut (the isle's `thing:hut` enters it): its picture, the moon hum (38003) on entering, a temple healer's greeting (`sound_base` 30100), plus the pier road's three houses (2002–2004) |
| `arcomage_taverns.yml`, `npc_texts.yml` | append | 2002 Red Lantern starting resources, AI and win conditions, described by text 61007 |
| `spellbook_shops.yml`, `weapon_shop_standard.yml`, `weapon_shop_special.yml` | append | 2003 spellbooks, 2004 bows and blades |
| `awards.yml`, `autonotes.yml` | append | 42021 wager and 42022 Abbot Corvin awards, 42021 first landing note |
| `npc_greetings.yml` | append | Vela's first and repeat greetings |
| `transitions.yml`, `transition_map_texts.yml` | append | 42021 entrance text for the dungeon |
| `npcs.yml`, `npc_topic_slots.yml` | `npcs`, append and attach | 7001 Sister Vela, 7003 Wren (both in the hut), 7002 Ysolde (in house 247); their topics |
| `npc_topics.yml`, `npc_texts.yml` | append | 61001-61006 and 61008-61010 with their answers (61006 "Come with us" is Wren's, run by `scripts/wren.lua`) |
| `map_navigation.yml` | `map_navigation`, append | the isle's edge, ±20480 (`pack.sh`, from `studio/isle/project.yml` `bounds`) |
| `hand_ins.yml` | `hand_ins`, append | 61002 gives the quest, 61003 takes the seal and rewards, 61005 recruits Ysolde, 61009 and 61010 her shore watch |
| `roster.yml`, `character_data.yml` | append | 7001 Ysolde (Ranger, level 6) and her portrait on the `7pc07` body |
| `transport_locations.yml`, `boat_routes.yml` | append, attach | 900 the isle's pier; boat 11 gains it |
| `monster_stats.yml`, `monster_descriptors.yml`, `monster_drops.yml` | append | 20401-20403 Blood Moon Ghast, Ghoul, Revenant |
| `decorations.yml`, `sounds.yml` | append | 5001 the Blood Moon altar, 5002 the ruined arch; 38001 the ghouls' howl, 38002 shore waves, 38003 the moon hum |
| `music.yml`, `loading_pictures.yml` | `music`, `loading_pictures`, append | 100011 the isle's track; the picture of both maps |
| `placed_monster_names.yml` | append | 2001 Abbot Corvin |

Not a table: player bits 51520-51539 (`idRanges.player_bits`, from `oymap mod ids <mod> player_bits`); 51520 is the
Blood Moon's mark (alias `moon_mark`), and the scripts' `mod.set` counters (`landings`, `altar_marks`) are named
variables of the mod, which need no range.

The mod's numbers lie in its `idRanges` (`mod.yml`); no world, ruleset or other mod may hold them, and the game
refuses the mod and names the clash otherwise. A mod of your own takes other blocks: `oymap mod map-number` finds a
free map number.

How the quest works: a topic's number is also the event its click runs, and the game writes that event. A topic with
a hand-in runs it and says `text` or `not_ready_text`; any other topic says its answer from `npc_texts`. A hand-in is
checked whole before anything changes (`requires_qbits`, `forbids_qbits`, `consume_item`), then takes the items,
gives the rewards (or `recruit`s an adventurer), and sets and clears its QBits together. `show: quest_state` offers
the topic only while the QBits allow it. A mod sets and clears only QBits in its own range; it may read any.

## Play it

From the repository root, an isolated game run with the example's mods folder and a new MM7 game on Evenmorn Island:

```sh
./tools/run_game.sh --isolated bloodmoon --world mm7 --map out09.odm \
    --mods "$PWD/examples/mods/bloodmoon_isle/mods" --set video.vsync=true --set debug.console=true --seconds 0
```

The run's `game.log` says `Mods: bloodmoon_isle 1.2.0 is on`, and the console's `mods` command lists it. Add
`--set gameplay.language=cs` to play it in Czech. To install it into a user data folder the way a player does, use
`oymap mod install <mod folder or .zip> --mods <user data>/mods --layout named` and `oymap mod enable bloodmoon_isle
--mods <user data>/mods --layout named` ([NAMED_MODS.md](../../../docs/NAMED_MODS.md)). A save made with the mod loads only with it.

## Rebuild it

- **Maps.** After changing either Studio project, run `bash examples/mods/bloodmoon_isle/pack.sh`. It needs Map
  Studio (`openyamm-studio/build.sh`), `openyamm_model_texture_cook` and python3 with PyYAML, NumPy, SciPy and Pillow.
  It cooks the mod’s art, including any [x4 PNG masters](../../../docs/modding/TEXTURES_AND_PROPS.md#new-face-textures)
  you add for dungeon and building faces. Step 0 stages the mod’s
  own records into the build mount (`oymap mod stage`), because the dungeon names the mod's monsters. Then it
  validates, builds and installs the isle and the dungeon under `output/bloodmoon_isle/`, makes the isle's terrain
  material file, and runs `oymap mod pack`. The pack writes only its own files (`maps/`, `assets/terrain_materials/`,
  `tables/maps.yml`, `tables/bolster_maps.yml`, `rendering/sky.yml`), keeps `mod.yml` and the hand-written tables,
  and rewrites them byte for byte when the sources are unchanged.
- **Lighting.** Both maps are baked with Blender: `bash examples/mods/bloodmoon_isle/bake.sh isle` (outdoor: sun,
  sky, decoration shadows, and the torches' lamps) or `... bake.sh house` (indoor). It bakes the build `pack.sh` left
  under `output/bloodmoon_isle/builds/` in a private asset root and keeps the result in `studio/<project>/bake/`, the
  bake's source of truth (`HEAVY=16` for the memory guard, arguments after the project go to the baker, such as
  `--samples 16` for a draft). Each bake records the hash of every file it was made from. Step 4 of `pack.sh` checks
  them (`tools/lighting/mod_bakes.py`) against the maps it just packed and the game's assets: a fresh bake is copied
  into `maps/`; a stale or missing one is taken out of `maps/` (the map plays unbaked), and `pack.sh` names the
  changed sources, prints the `bake.sh` command and exits with status 1. So after changing a project: `pack.sh`,
  `bake.sh <project>`, `pack.sh`. Details: [studio/isle/README.md](studio/isle/README.md) step 10,
  [studio/house/README.md](studio/house/README.md) "Lighting", [MAPS.md](../../../docs/modding/MAPS.md)
  "Lighting".
- **Art.** `bash examples/mods/bloodmoon_isle/source/build.sh` remakes the ghoul model, the blade's icon and model, the
  altar and the howl from the game's own art, models the ruined arch and its collision mesh in Blender, synthesises
  the track, the waves and the hum, frames the loading picture and cooks them into `assets/`
  ([source/README.md](source/README.md)).
  Ysolde's portrait frames have their own route ([source/portraits/README.md](source/portraits/README.md)).
- **Translation.** After changing any player-visible text: `python3 tools/l10n.py update --mod
  examples/mods/bloodmoon_isle/mods/bloodmoon_isle cs`, translate the new entries, then `tools/l10n.py check --mod ...`
  ([LOCALIZATION.md](../../../docs/LOCALIZATION.md)). `oymap mod pot` writes the template.
- **Memory guard.** `HEAVY=<cap GB> bash .../pack.sh` runs every oymap step through `tools/heavy.sh <cap>` (Linux with
  systemd only).

## Check it

```sh
openyamm-studio/build/oymap mod check examples/mods/bloodmoon_isle/mods/bloodmoon_isle --assets assets_dev
./build/game/openyamm --headless-run-scenario "$PWD/tests/scenarios/mods/bloodmoon_isle.yml" --scenario-no-color
./build/game/openyamm --headless-run-scenario "$PWD/tests/scenarios/mods/bloodmoon_isle_hunters.yml" --scenario-no-color
```

The scenario takes the boat to the isle and back, checks the ghouls at their spawn markers and the altar on
Evenmorn, walks through the ruined arch onto its threshold and into its pillar, lights the brazier, counts the
landings (travel, not a load), answers the isle altar's question no and then yes, takes the quest, checks Vela's quest marker (also on the isle's map door, which the
journal map draws), loots the seal, saves and loads. It also checks the dungeon's ghouls and Abbot Corvin, kills him
and checks the script's QBit, sound and status line, then hands the seal in and recruits Ysolde, whom the altar
marks while Ariel, marked before, is refused. At the Red Lantern it reads the victory conditions and records
a win with the console, saves and reloads, then claims the wager twice to check that it only pays once.
It buys a spellbook and a weapon, checks the price, inventory and emptied slot, and brings Wren along.
The second scenario plays the moon hunters' set with real blows, Corvin's phases across a save, the replaced altar and
the ending. `content_maw.yml` checks the blade's MAW entry. Scenarios run in English: check the Czech text in a desktop run.

## Make your own from it

Start a mod repository with `openyamm-studio/build/oymap mod new <your id> --world mm7 --dir ../<repo>` and follow
the [modding root](../../../docs/modding/README.md), "The flow". Copy files from here and renumber every record and
reference into your `idRanges`. A new map's stem must not be another map's stem plus `_<suffix>`, because the game
reads such a file as an overlay of the other map.
