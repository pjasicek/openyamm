# Making a content mod for OpenYAMM (the modding root)

Read this page first, whole, then the topic page for the task at hand. It is written for an agent that makes a mod
for an author outside the OpenYAMM team, starting from nothing but a clone of this repository (the "core"). Run every
command below from the core's root unless it says otherwise; `<mod repo>` is the author's mod repository.

## Check support in this build

Use the game and Map Studio from the same checkout. This guide describes v3.30 and what comes after it.
v3.30 lacks `api: "1.3"` and what needs it: `defeats`, where a defeated party wakes
([Maps](MAPS.md#where-a-defeated-party-wakes)), and `renumbered`, new numbers for old saves
([below](#when-numbers-clash-or-a-block-is-full)). It also refuses a mod over 1 GiB unpacked
or 4096 files; later versions take 4 GiB and 16384 files.
v3.29 lacks `api: "1.2"` and what needs it: the title, place and link fields of `quests`
([Tables](TABLES.md)), a target's hit points in the damage hook, `evt.GetMapActorHp`, `evt.SetMapActorHp`,
`evt.ReviveMapActor`, `evt.QuestGold`, `evt.ShareGift`, `evt.LearnSpell`, `ReputationInCurrentLocation`, a price
multiplier with decimals, an item description over 200 bytes, MAW's `excluded_affixes` and topic titles from a script
([Lua](LUA.md#stock-event-functions-in-a-mod)). It asks the player to update the game for such a mod. In v3.29 a mod's
`evt.GetCurrentMapName()` and the `map` of some observers gave the name the game shows, not the file name.
v3.28 lacks `api: "1.1"` and what needs it: combat hooks, the gameplay observers (`observers: 3`), sets, `spells` patches,
player options, endings, actor behaviours, replacing an event of a shipped map, `map_objects` 2 and 3, `party: 1` and the
shop tables. `oymap mod check` says when a mod uses one with `api: "1.0"`, which `oymap mod new` writes.
Check the installed tools before promising a feature to an author.

| Task | Where to check |
|---|---|
| Add or change records | [Tables](TABLES.md) and `oymap mod tables <name>`. Look for `npc_greetings`, `transitions`, `transition_map_texts` and `scrolls`. |
| Build shops, docks or an Arcomage inn | [House rules](HOUSES_AND_NPCS.md#shops-guilds-training-halls-taverns-and-docks-with-their-own-rules) and the [working market](HOUSES_AND_NPCS.md#copy-a-working-inn-or-shop). |
| Make a minimap or custom walls and floors | [Outdoor minimaps](MAPS.md#minimap) use a prefixed icon. [Face textures](TEXTURES_AND_PROPS.md#new-face-textures) take one x4 PNG each. |
| Add a set, a formula, a spell damage patch or hooks | [Equipment and combat](COMBAT.md) covers hit order, fields, filters, execution cost and event extensions. |
| Add settings, a loot filter or a finale | [Player options and endings](OPTIONS_AND_ENDINGS.md) covers the manifest, saves, translation, stills and video. |
| Script a boss or a special monster | [Behaviours](MONSTERS.md#behaviours-the-mods-own-actor-scripts): phases, wards, timers and summons over the game's own monster AI. |
| Change what a door, altar or chest of a shipped map does | [Replacing an event](LUA.md#replacing-an-event-of-a-shipped-map): `replaces_events` in `mod.yml`, `mod.replaceEvent` and `mod.original`. To react only after it, the `event_completed` [observer](COMBAT.md#other-observers-and-queries). |
| See a feature in a working mod | The table in the [example's README](../../examples/mods/bloodmoon_isle/README.md) names the file that shows each one. |
| Script a quest | [NPC dialogue and moves, map timers, chest and actor flags, summons by ID](LUA.md#stock-event-functions-in-a-mod) and `oymap event-functions --mod --reference`. |

## What a content mod is

A content mod is a folder `mods/<id>/` with a `mod.yml` of `format: 2`. It never replaces a game file: the game reads
only the files the mod declares, from the mod's own private folder, and refuses the whole mod, with the reason, when
anything clashes. It plays from the next start of the game; a save records the mods it was made with and loads only
with the same mods, versions and bytes, or with a newer release that [accepts it](#updating-a-mod). The format, every table and every rule: [Named mods](../NAMED_MODS.md),
section "Content mods (format 2), as built so far"; manifest schema `openyamm-studio/schema/mod2.schema.json`; the
tables a mod may write are listed by `oymap mod tables`. Use `oymap mod tables <name>` for required fields,
patchable fields and attachment slots. See [Tables](TABLES.md) for the operation list, limits and a patch example.

**A mod can do today:**

- New maps made with Map Studio: dungeons (BLV) and outdoor maps (ODM), with their scene, script, lighting bake,
  terrain materials and sky theme; their `map_stats` and `bolster_maps` rows; patches of a shipped map's published
  `map_stats` fields; names over unique monsters (`placed_monster_names`).
- Additions to a shipped map, outdoor or indoor: decorations (a brazier or torch is a light), entrances to a map or a
  house, monsters and groups of them with a kill hook, chests, items on the ground, placed sounds ([MAPS.md](MAPS.md#adding-to-a-shipped-map); indoors each point
  lies in a sector of the map).
- Quests without Lua: journal lines (`quests`), `items` and their bonuses (`item_effects`), `npcs`, topics and
  answers (`npc_topics`, `npc_texts`, topics attached to any NPC), `houses` (with a still picture and sounds of
  their own, [HOUSES_AND_NPCS.md](HOUSES_AND_NPCS.md)), `hand_ins` (check QBits and an item,
  take it, reward item, gold, experience, set QBits, all or nothing), `kill_credits`.
- Travel: new destinations (`transport_locations`) attached to the game's boats and stables; walking over an edge
  of the mod's outdoor map onto another of its maps (`map_navigation`, [MAPS.md](MAPS.md#the-edge-of-an-outdoor-map));
  where a party defeated on its maps wakes, by QBits, and the movie shown (`defeats`,
  [MAPS.md](MAPS.md#where-a-defeated-party-wakes)).
- New monsters: `monster_stats`, `monster_descriptors`, `monster_drops`, the mod's own 3D models and sounds
  (`actor_models`, `actor_sounds` bindings), relations, modifiers, shields and Lua behaviours
  ([MONSTERS.md](MONSTERS.md)).
- New decorations (`decorations`, each drawn by a 3D model of the mod or the game: a mod brings no decoration sprites)
  and sounds (`sounds`, the mod's own WAV clips):
  [Named mods](../NAMED_MODS.md), "Decorations" and "Sounds".
- Music and sounds of its own on its maps: MP3 tracks (`music`) that its new maps play, placed sounds in its Map
  Studio projects and `ambient_sound` additions on shipped maps ([AUDIO.md](AUDIO.md)); loading pictures of its own
  for its new maps (`loading_pictures`, [MAPS.md](MAPS.md#music-placed-sounds-and-loading-pictures)). Outdoors a
  decoration model may carry its own collision mesh, so the party walks through a gatehouse's arch, along a ruin's walls and over a bridge
  ([Walkable decorations](TEXTURES_AND_PROPS.md#walkable-decorations-collision-meshes)); indoors decorations stay
  cylinders.
- Recruitable player characters: a portrait of its own face on a body of the game (`character_data`), an adventurer
  who wears it (`roster`) and a hand-in that recruits it (`recruit`), into the party or the Adventurer's Inn
  ([PCS_AND_PAPERDOLLS.md](PCS_AND_PAPERDOLLS.md#a-pc-in-a-content-mod)). Each doll slot of its portrait (body and
  hand layers) draws a layer of the game or an icon of the mod's own (`<mod>_...`) on one of the game's doll types;
  [equipment positions and voices](TABLES.md#choosing-a-table) can be added or patched.
- [Wall and floor textures](TEXTURES_AND_PROPS.md#new-face-textures) for dungeons and outdoor buildings.
  Put one x4 PNG per texture in `mods/<id>/assets/textures_x4/`. Run `pack.sh` to make both platform files.
  See [tables](TABLES.md) for journal entries, travel, loot and projectiles.
- Translations of the mod's texts: `languages/<lang>/text/mod.po`, also as a separate translation add-on.
- The mod's own Lua (`scripts:` in mod.yml, global or bound to a map): handlers, NPC topics with predicates and
  observers of arriving on a map, leaving it, kills, topics and the time of day, NPCs of its own who follow the
  party, damage rules and equipment sets ([COMBAT.md](COMBAT.md)), player options and endings
  ([OPTIONS_AND_ENDINGS.md](OPTIONS_AND_ENDINGS.md)), and its own handler for a clickable event of a shipped map, which
  can still run the game's ([LUA.md](LUA.md#replacing-an-event-of-a-shipped-map)), in an environment of the mod's own
  ([LUA.md](LUA.md)). The functions a script may call, each with its call
  forms, are in the [mod Lua API](../plans/MOD_LUA_API.md#the-functions-and-their-forms) (`oymap event-functions
  --mod --reference`).

**Not yet** (the package of the [finish plan](../plans/modding_finish/FINISH_PLAN.md) that adds it):

- New buildings on shipped outdoor maps. Use an entrance prop that leads to a new interior.
- Decoration sprites (2D art) of a mod's own.
- Replacing what a shipped map does by itself (on load, on leaving, on a timer), an NPC's topic of the game, or
  keeping the player in a dialogue.
- A whole continent from a mod (its own New Game entry, Town Portal page and dimensional travel landing): wave 8 of
  the finish plan, [design](../plans/modding_finish/MOD_CONTINENTS.md). The formats will be in `CONTINENTS.md` here
  as each part lands; until then a mod's new maps join a shipped continent.
- Co-op while a content mod is on: refused by the game, no package yet.

## The two repositories

The core is a clone of https://github.com/pjasicek/openyamm: the game, Map Studio, the tools and these pages. The mod
lives in its own repository, never inside the core; keep it beside the core, so that the files name the core as
`../openyamm` and the repository works on any machine laid out the same way (elsewhere they name it by its absolute
path, and `OPENYAMM=<core>` overrides it):

```
~/openyamm/                  the core (game and Map Studio built here)
~/<mod repo>/                the author's mod repository (git, published on GitHub)
  AGENTS.md, CLAUDE.md       point an agent at ../openyamm/docs/modding/README.md (this page)
  README.md                  for players: what it is, how to install
  pack.sh                    builds studio/* into mods/<id>/ (projects=(...) in build order)
  bake.sh                    bakes one project's lighting with Blender into studio/<project>/bake/
  studio/<project>/          Map Studio projects: the maps' sources
  source/                    art sources (GLB masters, Blender files, reference images)
  mods/enabled.yml           the mod on, for scenarios and test runs
  mods/<id>/                 the mod, what players install: mod.yml, listing.yml, listing/, maps/, tables/, assets/
  tests/<id>.yml             headless scenarios that play the mod
  output/, dist/             builds and release ZIPs (git-ignored)
```

`oymap mod new` writes this layout. The example mod's repository,
https://github.com/pjasicek/openyamm-mod-bloodmoon-isle, is the same layout filled in (a GitHub template); its source
of truth is `examples/mods/bloodmoon_isle/` here, which the tests use.
For [working shops and an Arcomage wager](HOUSES_AND_NPCS.md#copy-a-working-inn-or-shop) start at the pier.
For [custom face textures](TEXTURES_AND_PROPS.md#new-face-textures) see the inn roof and the dungeon's two
seal panels. Each starts as one PNG in `assets/textures_x4/`.

## Setup (once)

```sh
git clone --recurse-submodules --shallow-submodules https://github.com/pjasicek/openyamm ~/openyamm
cmake -S ~/openyamm -B ~/openyamm/build -DCMAKE_BUILD_TYPE=Release
cmake --build ~/openyamm/build --target openyamm -j8        # the game: build/game/openyamm
~/openyamm/openyamm-studio/build.sh                         # Map Studio: openyamm-studio/build/oymap
```

- On Windows build and cook in the MSYS2 UCRT64 shell ([Windows](TEXTURES_AND_PROPS.md#cooking-on-windows)).
- Python 3.11+ with PyYAML, Pillow, NumPy and SciPy; `rsync`; the GitHub CLI `gh`, logged in (`gh auth login`).
- For art: Blender 5.x (models, rigs, lighting bakes; `blender` on PATH or `BLENDER=<path>`), Node and Google Chrome
  (model viewers), Playwright (the paperdoll bench's checks). For donor animations a virtual environment with
  `pygltflib`, and Blender's MPFB extension for grafted hands ([MONSTERS.md](MONSTERS.md#donor-animations)).
  Optional: the `codex` CLI with its image generation, and the author's own Meshy key (`MESHY_API_KEY`).
- The game reads `assets_dev/` directly; scratch output goes to `output/` (git-ignored). `tools/heavy.sh` and the
  memory caps in `AGENTS.md` protect our shared machine; on the author's machine they are optional.

Not in a public clone, and what to use instead: `anim_library/` (donor clips from shipped models,
[MONSTERS.md](MONSTERS.md#donor-animations)), our Meshy credits (the author's key), `mm9/` (the converted MM9 models are in
`assets_source/worlds/mm9/models/`), `reference/`, and the generated data under `level_generation/**/{work,review,
meshy,native,renders}/` (the scripts and READMEs beside them are tracked: regenerate).

## The flow

Below `O=openyamm-studio/build/oymap`, `A=assets_dev`, `M=<mod repo>`, `ID=<mod id>`, `W=mm6|mm7|mm8`.

1. **New.** First fetch the registry's list of numbers other mods already took (it may not exist yet; the commands
   then note that and go on): `curl -fsSL https://mods.jasicek.net/allocations.json -o ../allocations.json`. Then
   `$O mod new $ID --world $W --dir ../<mod repo> --name "<Name>" --author "<author>" --domains maps,qbits,npcs
   --allocations ../allocations.json` writes the layout above: `mod.yml` (version `0.1.0`, an `idRanges` block for
   each domain in `--domains`, picked clear of every block the game keeps, of the mods in `--mods <folder>` and of the
   registry's list), a `listing.yml` to fill in, `pack.sh`, `bake.sh`, a `.gitattributes` that keeps the mod's bytes
   as they are (a save's fingerprint is over them), a scenario and the agent files. Then `git -C $M init`, and once
   the author agrees, `gh repo create <name> --public --source $M`. Give every record a number inside its `idRanges`
   block: the game refuses a mod (and `oymap mod check` says so) when a record it adds lies outside every block it
   declares for that record's lookup, so the declared blocks are all the numbers a mod takes, which is what the
   registry's allocation list compares. A changed field of a shipped row (a patch) needs no block. Declare a domain
   only when the mod has records in it: the game keeps a declared block from every other mod even while it is empty,
   so two mods with the same unused block cannot be on together. Leave a big mod room to grow, topics above all: a
   mod has one block for each lookup, and after a release it can hardly move
   ([when numbers clash or a block is full](#when-numbers-clash-or-a-block-is-full)). When a record needs a new
   domain, `$O mod ids $M/mods/$ID <domain>... --allocations ../allocations.json` adds its block to `mod.yml` (domains:
   maps, qbits, npcs, npc_topics, npc_texts, houses, items, transport_locations, monsters, decorations, sprites,
   sounds, music, roster, characters, player_bits, awards, autonotes, npc_greetings, transitions, house_movies,
   objects, voices).
2. **Design.** Agree with the author on a short design: what the player finds, where the way in is (a boat route, an
   entrance added to a shipped outdoor map), the quest, the rewards, the monsters. Copy patterns from the example
   ([its README](../../examples/mods/bloodmoon_isle/README.md) lists every file and what it does).
3. **Records.** Write the tables by hand under `$M/mods/$ID/tables/` and declare each in `mod.yml`: quests, items,
   NPCs, topics, hand-ins, houses, travel, sounds, monsters, additions to shipped maps (`maps/<stem>.yml`), placed
   names. Copy the example's files and change the numbers ([Named mods](../NAMED_MODS.md), "Content mods": fields
   and rules). Write first the records the maps name (the mod's sounds a project places, its monsters, a house a door
   enters, a placed monster's name, its decorations): `pack.sh` stages the declared tables into the build mount (`oymap mod stage`)
   before it builds the maps, and a project that names a record the mount lacks does not build. An NPC
   of the mod may live in a house of the game (its `house` field, as a shipped house's number in
   `assets_dev/engine/data_tables/house_data.txt`); its portrait, a house's picture and sounds, the rules of a shop
   or tavern of the mod and an NPC who follows the party: [HOUSES_AND_NPCS.md](HOUSES_AND_NPCS.md). Under the MAW
   ruleset the mod's items, maps and monsters scale from derived defaults; to set them yourself, add the MAW files
   of [RULESETS_MAW.md](RULESETS_MAW.md). What the tables cannot say goes in the mod's Lua: list each file under
   `scripts:` in `mod.yml`, call only the functions of the
   [mod Lua API](../plans/MOD_LUA_API.md#as-built-api-10-package-r-2026-12-20) in one of their call forms
   ([LUA.md](LUA.md); `$O event-functions --mod`), name the mod's numbers with `aliases:` and `mod.item("name")`,
   and let `$O mod check` (step 9) check the names and the calls.
4. **Maps.** Make each map as a Map Studio project in `$M/studio/<project>/` ([MAPS.md](MAPS.md): `$O new`, with
   `--kind outdoor` for an outdoor map; the example's `studio/isle/` is a finished outdoor map to learn from, not a
   starting copy; map numbers from the mod's range with `$O mod map-number --world $W --assets $A --mods $M/mods
   --mod $ID $M/studio/*`, which skips the numbers of the packed maps and of the projects named). List the projects
   in `$M/pack.sh` (`projects=(...)`, build order) and run `bash $M/pack.sh`: it stages the mod's records into
   `$M/output/mount`, builds the projects against that mount and packs them into `$M/mods/$ID/` (maps, their rows,
   terrain materials, sky). Every Studio command on a project of the mod takes the same `--mount $M/output/mount`
   (`validate`, `build`, `edit`, and the reading commands such as `audit`, `render` and `solve` given a project
   folder), or it builds the project without the mod's records. Declare each new map in `mod.yml` (`maps: [{world,
   file, kind: new}]`) and its tables (`{table: map_stats, append: tables/maps.yml}`, `bolster_maps`); the pack names
   what `mod.yml` misses.
5. **Finish the maps.** For each map: `$O audit <stem>.<blv|odm> --world $W --assets $A --mount $M/output/mount
   --strict --reach --solve --dressing` until clean, then the checklists of [MAP_FINISHING.md](MAP_FINISHING.md), then
   the player pass: the author plays it and marks problems with the game's `pin` console command, which the agent
   reads and answers with `$O pins` (MAP_FINISHING.md says how). Bake the lighting last
   ([MAPS.md](MAPS.md#lighting)): write the project's `lighting.json`, run `bash $M/pack.sh`, then
   `bash $M/bake.sh <project>` (Blender with Cycles and the game built; the bake stays in `studio/<project>/bake/`),
   then `bash $M/pack.sh` again, which copies the bake into the mod and keeps it while its map is unchanged.
6. **Art.** New monsters: [MONSTERS.md](MONSTERS.md) (Meshy route, Astra route, donor animations, binding into the
   mod with `tools/install_model.py --mod $M/mods/$ID <source.glb> --world $W`). Textures and props:
   [TEXTURES_AND_PROPS.md](TEXTURES_AND_PROPS.md). Portraits, paperdolls and equipment:
   [PCS_AND_PAPERDOLLS.md](PCS_AND_PAPERDOLLS.md). Keep working art under `$M/source/`. Put finished PNG
   masters for dungeon and outdoor building faces directly in `$M/mods/$ID/assets/textures_x4/`.
7. **Cook.** The generated `pack.sh` runs `python3 tools/cook_mod.py $M/mods/$ID` before building maps.
   It cooks installed models, portrait sets, loading pictures and [map faces](TEXTURES_AND_PROPS.md#new-face-textures).
   From each x4 surface PNG it makes x4 BC7 for desktop and half-size x2 ASTC for Android and iOS.
   The ZIP contains both cooked files and omits the master. Item icons and individual NPC portraits stay PNG.
   Receipts in `$M/.cook/` let a second cook skip unchanged files. Run the same command with `--verify`
   to check the outputs without changing them. See [Cooking](TEXTURES_AND_PROPS.md#cooking).
8. **Translations** (optional): each language is `languages/<lang>/text/mod.po` in the mod
   ([Named mods](../NAMED_MODS.md), "Translations"). `python3 tools/l10n.py update --mod $M/mods/$ID <lang>` starts a
   language (the template comes from `$O mod pot`, into `output/l10n_mods/$ID/`), and the same command without a
   language refreshes every catalogue after the texts change; `report --mod` and `check --mod` count what is left and
   check placeholders. A **translation add-on** (a mod of its own whose `mod.yml` has `translation_for: <target>` and
   holds only `mod.yml`, its catalogues and a listing) translates another mod's texts: it has none of its own, so the
   template is the target's. Keep the target's released folder in a mods folder (the add-on's own, or another named
   with `--mods`). Write the add-on's `mod.yml` by hand (`format: 2`, `id`, `name`, `version`, `api: "1.0"`,
   `author`, `translation_for`); `python3 tools/l10n.py update --mod <add-on> --mods <folder with the target> <lang>`
   then writes the first language from the target's texts into the add-on (a new catalogue, which the game needs to
   read an add-on at all), the same without `<lang>` updates every language after a
   new release of the target, and `$O mod check <add-on> --assets $A --mods <folder with the target>` reports an entry
   the target no longer has as stale. Without the target both refuse.
9. **Check.** `$O mod check $M/mods/$ID --assets $A --mods $M/mods --scenario $M/output/check.yml --allocations
   ../allocations.json` must say `clean`. It checks structure and selected references (the listing is
   checked by `mod zip`, step 12), and warns where the mod's numbers overlap another published mod's (change them
   before the first release; after it saves hold them:
   [when numbers clash or a block is full](#when-numbers-clash-or-a-block-is-full)). Then run the scenario it wrote, by the absolute
   path the check prints: the run holds exactly the mod and the mods it requires (`output/check_mods/` and the
   folders it names), starts a new game, loads every map the mod touches, saves, loads the save and checks again:
   `./build/game/openyamm --headless-run-scenario $M/output/check.yml --scenario-no-color`.
10. **Test.** Grow `$M/tests/$ID.yml` until it plays what the mod adds, from the way in to the reward, with a save and
   a load ([scenario steps for mods](../../tests/scenarios/README.md#mods-2026-12-20); the example's
   `tests/scenarios/mods/bloodmoon_isle.yml` plays a whole quest). Keep its `expect_contains` version equal to
   `mod.yml`'s. Run it by its absolute path (`$M` absolute: the game enters its own folders before it opens a
   relative one): `./build/game/openyamm --headless-run-scenario $M/tests/$ID.yml --scenario-no-color`. Then the
   author plays it in a window until they close it: `./tools/run_game.sh --isolated $ID --world $W --map <map> --mods
   $M/mods --visible --seconds 0 --set video.vsync=true --set debug.console=true` (the console's `mods` line lists
   the mod; [Desktop game runs](../../tools/RUN_GAME.md#mods)). Play it under MAW too: the check's `MAW:` lines and
   a scenario with `ruleset: {id: maw}` ([RULESETS_MAW.md](RULESETS_MAW.md#testing-under-maw)).
11. **Listing.** Fill in `$M/mods/$ID/listing.yml` (schema `openyamm-studio/schema/listing.schema.json`): a summary
    line, two or three plain paragraphs, what it adds, tags, a 1280x720 `listing/preview.png` and up to 8 gallery
    shots, taken in the game with the HUD off (the console's `render hud off` and `screenshot <name>`, or a tour:
    [Desktop game runs](../../tools/RUN_GAME.md)). Plain text, no Markdown; `example: true` only for a mod made to
    teach.
12. **Version and zip.** Set the release's `version` in `mod.yml` (`"1.0.0"` for the first release) and in the
    `expect_contains` lines of `$M/tests/*.yml`, then run `bash $M/pack.sh` (step 4: it rebuilds every project into
    the mod, cooks, and checks each map's bake: a bake that no longer matches its map, or whose source in
    `studio/<project>/bake/` was deleted, comes out of the mod and `pack.sh` exits with status 1 naming the
    `bake.sh` command; bake, then `pack.sh` again until it exits with 0), then steps 9 and 10 again, so that the final
    checks test exactly what is released. Then `$O mod zip $M/mods/$ID --out $M/dist`: it runs the installer's file
    checks, the game's reader and the listing's checks, refuses a half or stale cook and an archive over the registry's 2 GiB,
    and writes `dist/$ID-<version>.zip` with its SHA-256 (a face atlas's frames after the first stay out, as in the
    game's own packs). The same files always give the same bytes.
13. **Release.** Commit and push `$M`, then
    `gh release create v<version> $M/dist/$ID-<version>.zip --repo <owner>/<repo> --title "<Name> <version>"
    --notes "<what changed>"`.
14. **Submit.** `python3 tools/mod_submit.py $M/mods/$ID` fills in the registry's submission form from the mod and
    the release and prints its link: the author opens it, ticks the rights box and presses Create. With the author's
    explicit confirmation of the rights statement it prints, `--create --confirm-rights` opens the issue itself. The
    registry's bot comments its check on the issue within minutes; the owner reviews and merges
    ([CONTRIBUTING.md](https://github.com/pjasicek/openyamm-mods/blob/main/CONTRIBUTING.md)).
15. **Update.** A released version never changes (the registry pins its SHA-256). Change the mod, then steps 8 to 14
    again: step 12 raises `version` and the scenarios' expectation and runs `pack.sh`, so that a changed project's
    map and its lighting are rebuilt and checked before the final checks (a map edited after the last `pack.sh`, or a
    bake made for the old map, would otherwise ship). A save of an older version loads with the new one only when
    `compatible_from` covers it ([Updating a mod](#updating-a-mod)); otherwise say in the release notes that it needs
    the old one.

**Your own saves while you work.** A save loads only with the mods, versions and bytes it was made with, so a save
made before you changed a table or a script refuses to load. To keep testing with it on your machine, set
`allow_changed_mods = true` under `[debug]` in `settings.ini` (or the console's `config set allow_changed_mods
true`): a save whose mods differ only by a mod at the same `version` and `save_schema` with other files then loads,
with a log line and the status line "Loaded with changed files of the mod <name>: what the edit removed may be
missing." The risk is that: a record, map event or QBit the edit removed or renumbered is still named by the save
(an item in a pack, a follower, a quest's state, a map's saved state), and shows as missing or wrong until a new game.
A version its `compatible_from` does not cover, another save schema, another order and every co-op session still
refuse, and it does not combine with a mod turned off or added. It is for authors only: never ask players to turn it on; raise `version` (and `save_schema` when old saves cannot work)
instead.

## Updating a mod

Existing releases require exact files. To support older saves, set the following fields in the **new** gameplay
release. Leave both optional keys off translation add-ons.

```yaml
version: "0.2.7"
api: "1.1"
save_schema: 1
compatible_from: "0.2.2"
map_state_revisions:
  exiles_castle.blv: 2
```

This promises a direct load from every release starting with 0.2.2 in schema 1. Keep all old IDs and their
meanings, even when you stop dropping an item. Only NPC topics can move
([when numbers clash](#when-numbers-clash-or-a-block-is-full)). Increase the schema and withdraw the promise when campaign
data needs conversion. Changes to sound, dialogue and balance normally need only a new version.

A local revision starts at 1. Raise it when a saved map variable, timer or placement changes meaning, including
an actor reorder with the same actor count. Keep the higher value in future releases. Use the lowercase filename
of a map declared in `maps` or explicitly named by a script. Each changed map resets once on entry, including
the other mods' contents there. Reconstruct consumed keys and unique rewards from persistent quest flags.
A map reset cannot repair a reused campaign flag.

Compare the unpacked releases at the floor and at the previous version, with dependencies mounted.

```sh
oymap mod check mods/the_exiles --assets assets_dev --mods mods --against releases/0.2.2/the_exiles
```

With both release folders in their source trees under `mods/`, Studio compares the sibling
`studio/<project>/ids.lock.yml` files too. ZIPs omit those locks. Check warnings for new overlays, moved
placements and changes to the quest flags awarded for kills. Review scripts, shared maps and timer order.
Play an old save before publishing. See [save compatibility](../plans/MOD_SAVE_COMPATIBILITY.md) for examples.

## When numbers clash or a block is full

The game never turns two mods on together whose blocks of one lookup overlap, and the registry refuses the release. It
happens when a mod grows past its block into numbers another mod has. Extending `end` is only safe after a look at
`allocations.json` **and** at the open submissions of the
[registry](https://github.com/pjasicek/openyamm-mods/pulls): the list holds published releases only, and an update
that waits there may already claim the space.

1. **Not released yet, or no save to keep:** choose other numbers and change them everywhere.
2. **Room beside the block:** extend it (`end`, or `begin` downwards). No number changes, so saves go on.
3. **Released, no room, NPC topics:** move the whole block and tell the game with `renumbered` (below).
4. **Released, no room, any other lookup** (items, QBits, maps, NPCs, ...): saves hold those numbers in too many places,
   and the game cannot renumber them. Ask the other mod's author first, if theirs is the one not yet published. Else
   raise `save_schema`, drop `compatible_from` and say in the release notes that the version needs a new game.

A released number that is simply gone makes every older save refuse to load, whatever `compatible_from` says ("restore
the_exiles which supplied npc_topics 61201").

**Moving the topics.** A mod has one `npc_topics` block, so all its topics move, not only those that clash. Keep the
distances: take the same amount off every number. For example, topics 61201-61576 that become 60201-60576:

```yaml
version: "1.6.0"
api: "1.3"                    # OpenYAMM after v3.30
save_schema: 1                # unchanged
compatible_from: "0.5.0"      # needed: only saves of these releases are renumbered
idRanges:
  npc_topics: {begin: 60201, end: 60999}
renumbered:
  npc_topics:
    - {begin: 61201, end: 61576, to: 60201}   # the old block, and what its first number is now
```

- Pick the new block by hand, clear of the two lists above and of the old block, with room for every number moved and
  more to come (`oymap mod ids` only fills in a block `mod.yml` lacks). Taken by the game: 1-10099, 40000-49999 (Xeen),
  50000-50999 (Hesper) and 62000-64999 (the engine). `oymap mod check --allocations` confirms it.
- Change the numbers everywhere: `tables/npc_topics.yml`, the `topics` of the attach files, `hand_ins`, `aliases`,
  and in Lua every `RegisterGlobalEvent`, `SetNPCTopic` and `dialogue_topic`. `text` numbers are `npc_texts`, another
  lookup: they stay.
- The game renumbers what it keeps itself. A topic number your script stored with `mod.set` or in a variable is yours to
  convert.
- Keep the entry in every later release, for as long as `compatible_from` covers a release with the old numbers. A mod
  that moves again adds a second entry and points the first at the newest numbers.
- `oymap mod check --against <old release>` names each old topic without a record under its new number. Then load a save
  of the old release and talk to an NPC of the mod.

## Adding and removing a mod in a save

Players can turn your mod on in a save made without it, and off in one made with it. The game asks first and keeps a
copy of the save. Without the mod its items, maps, followers and timers are put away, and they return with it. Its
quest bits stay in the save.

- `new_game` hooks do not run for a mod added later: set up on `map_enter` or `RegisterMapOnLoadEvent`, guarded by a
  quest bit or `mod.get`.
- Set `allow_add_to_save: false` when the mod only works from a new game.
- Set `allow_remove_from_save: false` when it changes the game's own quests (`replaces_events`, `writes_qbits`) and
  leaving would strand one: the game cannot undo what a script did. `oymap mod check` reminds you.
- Both need `api: "1.3"`.
- A shipped map to which the mod adds only entrances and plain decorations keeps its saved state. One with its chests,
  items, monsters or decorations the party uses (barrels, crystals, camp fires) starts afresh.
- What a script changed on NPCs that are not the mod's own, such as a topic it hid, stays changed without the mod. Set
  it back yourself or do not allow the removal.

## What only the author does

- Owns the GitHub account: logs `gh` in, agrees to the repository and the release being public.
- Decides the content, plays the mod in a window and marks problems with `pin` (step 5), and judges the screenshots.
- Confirms the rights statement of the submission (only content they made or may share, nothing taken from other
  games or mods, the registry may mirror the ZIP), by ticking the box or by saying so to the agent.
- Pays for and holds any outside service: a Meshy account and key, Codex.

## Where to look things up

- Topic pages: [MAPS.md](MAPS.md) (Map Studio, minimaps, the square an outdoor map's party walks, lighting, additions
  to shipped maps, loading pictures), [LUA.md](LUA.md) (the mod's Lua, call forms and their checks, replacing
  a shipped event, `MoveToMap`,
  followers, NPCs, timers, flags and summons), [HOUSES_AND_NPCS.md](HOUSES_AND_NPCS.md) (houses, their pictures, sounds and rules, NPCs, portraits),
  [AUDIO.md](AUDIO.md) (music, clips, placed sounds),
  [MAP_FINISHING.md](MAP_FINISHING.md) (audits, checklists, the player pass),
  [TEXTURES_AND_PROPS.md](TEXTURES_AND_PROPS.md), [MONSTERS.md](MONSTERS.md),
  [PCS_AND_PAPERDOLLS.md](PCS_AND_PAPERDOLLS.md), [PORTRAIT_FRAMES.md](PORTRAIT_FRAMES.md) (which of a portrait's 56
  pictures the game shows when), [TABLES.md](TABLES.md) (every table and what may change),
  [COMBAT.md](COMBAT.md) (sets, formulas, damage hooks), [OPTIONS_AND_ENDINGS.md](OPTIONS_AND_ENDINGS.md) (settings,
  loot presets, endings), [SECURITY.md](SECURITY.md) (what the game checks in a mod's files),
  [RULESETS_MAW.md](RULESETS_MAW.md) (the mod under the MAW ruleset: derived defaults, its MAW files).
- The format: [Named mods](../NAMED_MODS.md) "Content mods"; schemas `openyamm-studio/schema/mod2.schema.json`,
  `listing.schema.json`; the map additions grammar at the top of `game/content/ContentModMapAdditions.h`.
- Tools: `$O help` lists every command, `$O mod` alone the `mod` commands;
  [tests/scenarios/README.md](../../tests/scenarios/README.md) "Mods"; [Desktop game runs](../../tools/RUN_GAME.md).
- The example: `examples/mods/bloodmoon_isle/` ([README](../../examples/mods/bloodmoon_isle/README.md); the
  `studio/*/README.md` say how each map was made) and its repository
  https://github.com/pjasicek/openyamm-mod-bloodmoon-isle. Smaller fixtures: `tests/fixtures/content_mods/` and
  `tests/scenarios/mods/fixtures/`.
- The registry: https://mods.jasicek.net/, its repository https://github.com/pjasicek/openyamm-mods.
- Old file-replacing mods (format 1, not for new work): [Named mods](../NAMED_MODS.md), `packaging/MODDING.md`.
