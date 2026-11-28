# Writing the Hesper walkthroughs

The Hesper book of the OpenYAMM Guide renders hand-written walkthroughs from `story/*.yml` (read in the order
`main.yml`, `side.yml`) and a FAQ from `faq/faq.yml`. `python3 tools/hesper_site/build_site.py --skip-images` loads
and checks them (every quest id, map, marker type, point name and link must exist in the generated data; developer
wording stops the build) and writes `output/hesper_site/`.

## Reader and tone

A player on a first visit to Hesper, arriving from a finished MM6, MM7 or MM8 campaign through Town Portal's Web of
Worlds, under the Standard ruleset. They want to know exactly what to do: where to go on the map, which door, what to
click, kill or break, the order of things, boss mechanics and how to beat them, what is easy to miss (casks, fonts,
caches, the implants), and when a Directive completes. Concise and factual, no fluff, no story retelling, no headings
inside steps. Plain sentences, second person ("Take the east door"). 3-8 steps per quest; tips only when genuinely
useful (boss tips belong here). Name quests, places and monsters as the game does. Compass directions as the maps
show them (north up).

## Sources, in order of authority

1. **The built world** (authoritative), `output/hesper_hive/root/worlds/hesper/`:
   - map scripts `events/maps/<map>.lua` (doors, levers, seals, triggers, waves, what a click needs: the
     `StatusText` lines say it in the game's words);
   - `events/common/hesper_common.lua`, `hesper_crown.lua` (Directives' completion, the Lantern, fonts, casks,
     meteors, lightning, geysers, gate surges, the Archive lectern and vault, implant drops) and `hesper_data.lua` (the
     Directive table: names, conditions, experience, items, the Lantern's lines and hints);
   - `behaviors/*.lua` (boss scripts: phases, adds, shields, grafts), `modifiers.yml` (boss traits: detonate, charge),
     `shields.yml` (energy shields and their links), `data_tables/monster_data.txt`;
   - `data_tables/english/quests.txt` (the journal lines), `items.txt`, `implants.txt`.
2. **The design and the build notes**, `level_generation/projects/hesper_hive/`: `DECISIONS.md` (H-xx rulings),
   `MAP1_PLAN.md`, `MAP2_PLAN.md`, `maps/<map>/PLAN.md` and `NOTES.md` (each dungeon's rooms, fights and puzzles),
   `concept/map2/design.py`, `lanes/*.md`. Where they disagree with the built world, the built world wins.
3. **The campaign route** `level_generation/projects/hesper_hive/tests/campaign_route.yml` and `campaign_route.md`:
   it plays the whole campaign from the finished MM6 save; use it for the order and for what is really required.
4. **The generated book** `output/hesper_site/data/guide.js` (`window.GUIDE` JSON): maps with their points
   (`maps[].pois`: `t` type, `n` name, `d` detail, `quests`), quests (`id`, `cat`, `chapter`, `steps`, `stages`,
   `reward`), monsters, items, pages. Map images in `output/hesper_site/img/maps/` (look at them for directions).

There are no online walkthroughs of Hesper: it is OpenYAMM's own world.

## Files

- `story/main.yml`: the main story, `chapters:` with `id` matching `site_config.yml`'s chapters (their names win),
  `intro`, and `sections` (one per area or dungeon) holding `quests:` entries, one per Directive of that chapter (ids
  `q<done bit>`, see guide.js `quests`, `cat: main`).
- `story/side.yml`: a flat `quests:` list: the Marked hunts and Slay the Matriarch, and the boss objectives
  (`qarchive`, `qvault`, `q120033`, `q120080`, `q120040`, `q120045`-`q120048`).
- `faq/faq.yml`: `questions:` with `id`, `short`, `q`, `answer` (list of paragraphs, `[text](#route)` links:
  `#map-<map>`, `#map-<map>-<point id>`, `#quest-<id>`, `#monster-<id>`, `#item-<id>`, `#page-getting-there`,
  `#page-implants`, `#page-systems`, `#travel`, `#bestiary`), optional `figures`. 8-14 questions a new player of
  Hesper asks: how to get there and home, what level, the Lantern and the Directives, why fire does nothing, the
  Implants skill, healing and resting with no towns, money and selling, meteors and lightning, refills, what happens
  after the Queen, MAW.

Entry format (the MM9 guide's; `tools/mm678_site/story/mm6/main.yml` is a model):

```yaml
chapters:
  - id: 1
    intro: "One or two sentences: the chapter's goal and structure."
    sections:
      - title: "The Gate Mesa"
        quests:
          - quest: q120001
            requires: "optional"
            steps: ["...", "..."]
            tips: ["optional: boss mechanics, what to bring"]
            reward: "optional, from the Directive table"
            maps:                                     # 1-2 compact maps the player needs
              - map: hh_kreegfall
                show: [objective, boss, exit, beacon]
                focus: "optional point name substring"
                caption: "What the map shows."
```

Marker types: `poiTypes` in guide.js (exit, beacon, boss, objective, lectern, chest, cask, bonus, hazard, landmark,
lever, secret, door, teleporter, sign, pickup, monster). A section `giver:` is not used (the Lantern gives every
Directive and stands on no map). Reference only map ids and point names that exist in guide.js.

## Rules

- Player text: no developer wording (quest bits, event numbers, identifiers with underscores, "the script", file
  names, "map variable", "QBit", "hook"). The build refuses it.
- Spoilers live in the walkthroughs (they are folded by default); the FAQ stays light on boss solutions.
- Rebuild with `python3 tools/hesper_site/build_site.py --skip-images` (Python only, about 20 s) until it passes; then
  check your pages render in the standalone page (`output/hesper_site/index.html#quests-main`, headless Chrome is
  available as `google-chrome`). Do not run `tools/oy_guide/build.py`.
- Only edit `story/` and `faq/`. No git commands.
