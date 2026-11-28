# Hesper guide website

The player guide to Hesper, the Kreegan hive world ("Hesper Guide"), in the MM9 guide's format: the Directives (main
story by chapter, the optional Marked hunts and the boss objectives) with walkthroughs, interactive maps of Kreegfall,
Vharakesh and the dungeons D01-D14 with their points of interest, travel (the Brimstone Gap, dungeon doors, Web of
Worlds beacons, a schematic of the four regions, a route planner), the bestiary with in-game portraits and boss traits,
the Kreegan items, and three pages of its own: Getting there, Implants and Hesper's rules. It describes the world as
OpenYAMM plays it under the Standard ruleset; the Hesper's rules page notes what MAW changes, and the MAW guide stays
the MAW reference.

```sh
python3 tools/hesper_site/build_site.py                  # about 1 min the first time: floor plans of the dungeons
python3 tools/hesper_site/build_site.py --skip-images    # about 20 s: reuses plans, map, icon and capture images
python3 tools/hesper_site/capture_monsters.py --jobs 2   # bestiary portraits (isolated game runs)
python3 tools/hesper_site/capture_shots.py --jobs 2      # map arrival views
python3 tools/oy_guide/build.py                          # the OpenYAMM Guide with Hesper as a draft book
```

Writes `output/hesper_site` (plans cached in `output/hesper_site_work/plans`). Open `output/hesper_site/index.html`
directly or serve the folder. In the OpenYAMM Guide (`tools/oy_guide/build.py` `BOOKS`, id `hesper`) the book is a
draft: a local build includes it, `build.py --public` (what `deploy.sh` publishes) leaves it out until the user decides
to publish Hesper.

## Source

The built world in `output/hesper_hive/root` (read only), which `level_generation/projects/hesper_hive/build.py`
installs: `worlds/hesper/` and the Hesper root's MAW balance file. Rebuild the book after a Hesper install.

| Data | Source |
| --- | --- |
| Maps, names, refills, encounter slots | `data_tables/map_stats.txt` (the retired `hh_cinder.odm` left out: `site_config.yml` `skip_maps`) |
| Map images | Outdoor: the journal maps `icons_x2/<stem>.png` (the v2 grid: ±40,960 units, north up). Dungeons: floor plans drawn from the BLV, one per storey where storeys lie over one another (the MM6-MM8 books' `plan_storeys`), named from the arrival's storey (`<stem>.studio.yml` `arrivals`: Entry, Up 1, Down 1) |
| Map events | `events/maps/<stem>.lua` (Map Studio's output: `RegisterEvent` with its `-- evt:` name); positions from the faces and entities carrying each event (`trainer_places.outdoor_event_points`, `dungeon_plans.indoor_event_points`) |
| Exits | `evt.MoveToMap` to another map; the Gap's jaw gate (`Hesper.gapGate`) and its way back (`Hesper.toKreegfall`) |
| Caches and chests | `evt.OpenChest`: outdoors the scene's chests (random items by treasure level), indoors the scene's `loot_containers` (level, item count, gold, fixed items, position) |
| Casks, wells, fonts | `Hesper.drinkCask` (+4 to a stat); `Hesper.drinkFont` and `blackIchorPool`: the font's limit and the line it says (`Hesper.FONTS` in `hesper_common.lua`, `hesper_crown.lua`), names from `site_config.yml` `font_names`; what a click waits for from the quest bits it checks ("Opens after Raze Ashgate") |
| Lecterns | `Hesper.archiveTerminal` (the Implant Lectern), `Hesper.archiveVault` (the Archive spire) |
| Doors, levers, secret doors | titled events that move a door (`site_config.yml` `lever_words`, `secret_titles`), their texts as the detail; same names numbered in reading order |
| Landmarks, signs, hazards | names a map shows on hover only, gathered by name (`landmarks`, `dressing` left out, `hazard_names` with what they do; geysers and lightning circles one point per cluster) and clickable Studio objects by name (`tag_kinds`: brood tents, imp vents) |
| Monsters, bosses, Directive targets | the scenes' actors (bosses are `HesperData.bosses`; pods, brood hearts, ganglia, columns, conduits, egg sacs as Directive targets; turrets and cannons as hazards), outdoor spawn points (a group of the encounter slot's family), the scripts' `SummonMonsters` at fixed places, the scenes' destructibles (`site_config.yml` `destructibles`: Ward Hearts, cradles, anchors, the reactor) |
| Web beacons | `data_tables/web_of_worlds.yml` (Hesper's beacons; the Gate Mesa at the party start), how each is lit in `beacon_lit` |
| Quests | `HesperData.directives` in `events/common/hesper_data.lua` (parsed as a Lua table): one quest `q<done bit>` per Directive, its journal line from `english/quests.txt`, experience and items as the reward; chapters by `site_config.yml` `chapter_of`; the optional ones are side quests (`quest_groups`). `site_config.yml` `objectives`: the boss kills that pay a relic or a graft (`HesperData.kills`) and the Archive's lectern and vault |
| Quest steps | the points tagged with the quest: its bosses, pods, hearts, Ward Hearts, lecterns, chests holding its items |
| Bestiary | `data_tables/monster_data.txt` (the MM9 generator's reader; family and tier from the picture "HH Kreegan B", a family's D is its brood mother, map 2's twin of a map-1 family named "(Vharakesh)"), traits from `modifiers.yml` in words (`modifier_words`), the implant drop chance (`HesperData.implant_drops`), MAW's boss hit point factor, the relic a boss pays |
| Items | `data_tables/items.txt`, `item_effects.txt` (Hesper's energy columns added), `item_sets.txt`, icons from `icons_x2` (the MM9 generator's `build_items`), sorted into `item_categories`; a relic names its boss |
| Implants | `data_tables/implants.txt` (socket, effect per stage at skill 0 and 50, MAW's columns), `HesperData.implants`; where each comes from: the Directives' and kills' items, `implant_sources`; the random drops from `HesperData.implant_drops` |
| MAW | `engine/rulesets/maw/worlds/hesper/balance.yml` of the Hesper root: map bands, Beyond Madness levels, boss hit points, the implant evolve factor |

## Files

- `build_site.py`: the generator. It loads the MM6-MM8 generator as a module (which brings the MM9 generator and the
  Xeen generator: plans, point placement, story and FAQ loaders, items, portraits, shots, the player-text check and
  `write_site`) and points `dungeon_plans` and `trainer_places` at the Hesper root. It stops on developer wording (in
  points, quests, pages, walkthroughs and the FAQ), on references that do not resolve and on `[text](#route)` links
  that open nothing.
- `site_config.yml`: the hand-kept parts: site texts and the sections this world hides (teachers, shops,
  promotions), marker types, regions with their crop of the journal map and the schematic's links, chapters, objective
  quests, names of fonts, hazards, landmarks, destructibles, monster traits in words, item categories, implant words.
- `extra_pois.yml`: map points no event names or places (the Strike Field, the Demon Gate's surges) and renames.
- `pages.yml`: the Getting there, Implants and Hesper's rules pages: hand-written paragraphs with tables the generator
  fills (`table: implants | implant_drops | fonts | casks | bosses | beacons | maw_bands`) and pictures
  (`visual: sockets | evolution | implants | adrenaline | drops`, the Implants page).
- `implants_page.py`: the Implants page's pictures as a section's `html` (the in-game socket view with numbered
  sockets, the two stages with both rulesets' kill marks, a card per implant by socket with its effect bars and
  sources, the Adrenaline Gland's costs against its speed, the drop chance by caste and level), styled by the `.imp`
  rules in the shared `style.css`; it checks its own links and wording. `implants/`: its two in-game crops (from the
  2026-11-26 implant review captures in `output/hesper_hive/review/implants/ki2`).
- `story/main.yml`, `story/side.yml`: the walkthroughs, written to `story/BRIEF.md`; `faq/faq.yml`: the FAQ.
- `capture_monsters.py`, `capture_shots.py`: the portraits (`output/hesper_site_monsters/<id>.png`) and arrival
  views (`output/hesper_site_shots/<map>/`), isolated game runs with `build-hesper/game/openyamm` on the Hesper root;
  their docstrings say how.

## Front end

The MM9 guide's `web/app.js` and `style.css`, shared with the MM6-MM9 and Xeen books. This book added, all inert for a
book whose data lacks them: `GUIDE.pages` (document pages with tables, `#page-<id>`, in the rail and the search),
`site.hideSections`, `site.questTabs` (the tabs' names), `site.homeCards`, a quest's `group` (side quests' heading), a
region's `thumb`, an item's `from`, and the travel page without the ships section when a world has no schedules.

## Known limits

- The world map is a schematic: four regions, parts of the two outdoor maps, joined as the story opens them.
- Hazards that strike at random (meteors, lightning) are shown by their zones, not their impacts.
- A door's number is its place in reading order, not a name the game shows.
