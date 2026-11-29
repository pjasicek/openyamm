# OpenYAMM Guide: one site for every world

Started 2026-11-25. One player guide for all of OpenYAMM, replacing the three separate sites (MM9, Xeen, MAW) and adding
MM6, MM7 and MM8. Public target: `https://jasicek.net/openyamm/guide/`; the old guide URLs redirect into it.

## Layout

- A top bar with one tab per book: **MM6 · MM7 · MM8 · MM9 · Xeen · MAW**. Each book keeps its own left rail of
  sections, as the separate guides have now (Quests: main / side / promotions, Maps, Travel, Teachers, Shops, Bestiary,
  Items, FAQ; MAW keeps its own sections).
- Routes are `#<book>/<route>`: `#mm9/quest-<id>`, `#mm7/map-<map>-<poi>`, `#maw/classes`. A bare old route
  (`#map-x`) opens in the book the page was reached from (the old guides' redirects pass their book).
- Each book's data is its own file (`<book>/data/guide.js`, `window.GUIDES[<book>]`), loaded when the book is first
  opened; its images live under `<book>/img/`. The shell prefixes the book's asset paths.
- One stylesheet and one look for every book. Two front-end modules: the world guide (MM6–MM9 and Xeen, today's
  `tools/mm9_site/web/app.js`) and the MAW handbook (today's `tools/maw_site/web/app.js`), both mounted per book by the
  shell instead of reading `window.GUIDE` once.

## Books and their generators

| Book | Generator | Content |
| --- | --- | --- |
| MM6 Enroth | `tools/mm678_site/` (new) | same data schema as the MM9 guide |
| MM7 Antagarich | `tools/mm678_site/` (new) | same |
| MM8 Jadame | `tools/mm678_site/` (new) | same |
| MM9 Chedian | `tools/mm9_site/` | unchanged |
| Xeen | `tools/xeen_site/` | unchanged |
| MAW | `tools/maw_site/` | unchanged |

`tools/oy_guide/build.py` assembles the books' outputs (`output/<book>_site/`) into `output/oy_guide/`.

MM6–MM8 describe the game as OpenYAMM plays it under the Standard (MMMerge) ruleset: the merged engine tables, the
world packages' maps and Lua events (MMMerge overlays included). MAW's differences stay in the MAW book.

## Phases

1. Shell: top bar, per-book mounting, lazy data, one stylesheet; MM9, Xeen and MAW books working in it. Old routes
   keep working.
2. MM6–MM8 generated data: maps with points (houses, teachers, shops, services, quest givers, exits, chests, wells,
   fountains, shrines, obelisks, monsters), regions, travel (coaches, boats, map edges), teachers, shops and services,
   bestiary, items, quests from `quests.txt` (owner Enroth / Antagarich / Jadame) with givers from the NPC topics, and
   promotions (`tools/maw_site/promotions.yml` lines, Standard ruleset).
3. MM6–MM8 walkthroughs: main story (MM7 Light and Dark paths), promotions, side quests and FAQ, hand-written in the
   MM9 guide's `story/` format and brief (blind-playthrough detail, map scripts first, GrayFace's decompiled scripts and
   online guides second).
4. Captures: monster portraits and arrival / quest-giver shots for MM6–MM8 (isolated game runs through
   `tools/heavy.sh`).
5. Deploy to the server and redirect the old guide URLs (asks the user first).

## Status

- 2026-11-25: plan written; phase 1 (shell) and phase 2 (MM6–MM8 generator) started.
- 2026-11-25: phase 1 done: `tools/oy_guide/` (shell, `build.py`, README); `tools/mm9_site/web/app.js` and
  `tools/maw_site/web/app.js` are mountable books and still run standalone. MM9, Xeen and MAW checked in headless
  Chrome: book switching, rail and page links, search, map dialog, map pins, MAW maps, dark theme, phone layout.
- 2026-11-25: phase 2 data built: `tools/mm678_site/` (`build_site.py --world mm6|mm7|mm8|all [--skip-images]`) writes
  `output/mm6_site`, `mm7_site`, `mm8_site` in the MM9 data schema (standalone `index.html` each; README there lists
  sources, limits and the generic fields the front end could use: `xmap` exits to another book, empty set tab).
- 2026-11-25: MM6–MM8 books in the guide. `world.js` gained cross-book exits (`xmap`), Light/Dark chips on quests and
  hides an empty Set bonuses tab. `build_site.py` of MM6–MM8 loads `story/<world>/*.yml` and `faq/<world>/faq.yml`
  (brief: `tools/mm678_site/story/BRIEF.md`); phase 3 started, one writer per book. The shared quest-level pick now
  breaks ties the same way every build (it varied run to run).
- 2026-11-25: phase 3 written: walkthroughs and FAQ for every MM6 (52), MM7 (76) and MM8 (67) quest, checked in the
  guide in headless Chrome. Book bar stays on top while scrolling. Generator fix pass running: floor items, dimensional
  travel pedestals, about 50 script points the walkthroughs name, MM6 Oracle bounds, MM7 path/promotion fixes.
- 2026-11-25: generator fix pass done (`tools/mm678_site/README.md`): floor items (quest objectives, loot, hidden
  pickups), dimensional travel pedestals, quest-item chest names, item-checking and message events, numbered levers and
  buttons, `extra_pois.yml` renames, Oracle bounds, MM7 q551/q707/q699. Points: MM6 4,377, MM7 4,312, MM8 3,733.
  Next: phase 4 (captures), phase 5 (deploy, ask the user).
- 2026-11-27: phase 4 done: `tools/mm678_site/capture_monsters.py` (every bestiary monster in its continent's Arena
  pit; fliers by a pitch burst against the empty pit) and `capture_shots.py` (arrival views, HUD off, dark dungeons
  lifted; 19 views that show nothing excluded in `site_config.yml`): 488 portraits, 167 arrival views. Hesper joins
  as a draft book (lane HG of the Hesper orchestrator; `"draft": True` keeps it off the public site).
- 2026-11-27: phase 5 done (the user asked to finish the guide end to end): published at
  https://jasicek.net/openyamm/guide/ by `tools/oy_guide/deploy.sh`; the MM9, Xeen and MAW guides' old addresses
  redirect into their books and their `deploy.sh` publish the whole guide. Old copies backed up on the server
  (`~/guide-backups-20261127/`).
- 2026-11-27: Hesper public at the user's request (`draft` flag dropped): seven books live.
