# HG: the Hesper guide book

Lane HG (session openyamm-b4), brief `lanes/HG_brief.md`, 2026-11-27.

## State

Done 2026-11-27. `tools/hesper_site/` builds `output/hesper_site/` ("Hesper Guide"); a draft book in `output/oy_guide`.

## Composite (peer openyamm-4e, terms relayed by the orchestrator)

- I add the Hesper entry to `tools/oy_guide/build.py` `BOOKS` myself (the only `tools/oy_guide` file I touch), after
  "xeen" and before "maw", id `hesper`, `app: world`, `draft: True`.
- Never run `tools/oy_guide/deploy.sh` or any deploy; `build.py --public` leaves draft books out.
- Shared front end `tools/mm9_site/web/app.js`: changes keep listeners on `on()` and routes on `here()`/`goTo()`;
  after a change, rebuild and check the MM6-MM9 and Xeen books.
- Leave `tools/mm678_site` and the rest of `tools/oy_guide` alone. No git staging or commits.

## Done

- Generator `tools/hesper_site/build_site.py` (loads the MM6-MM8 generator as a module, with it the MM9 and Xeen
  generators; `dungeon_plans`/`trainer_places` pointed at the Hesper root), `site_config.yml`, `extra_pois.yml`,
  `pages.yml` (Getting there, Implants, Hesper's rules), `README.md`, `story/BRIEF.md`. First build 2026-11-27:
  16 maps, 1,640 points, 23 Directives + 3 optional + 9 boss/graft objectives, 88 monsters, 51 items, 3 pages.
- Shared front end `tools/mm9_site/web/app.js`: `GUIDE.pages` (`#page-<id>`), `site.hideSections`,
  `site.questTabs`, `site.homeCards`, a quest's `group`, a region's `thumb`, an item's `from`, travel without ships
  when no schedules. Check: the MM6, MM7, MM8, MM9 and Xeen books' standalone pages with the old and the new app.js,
  13 routes each in headless Chrome (`--dump-dom`): 61 of 65 DOMs identical, the other 4 differ only in inline-map
  fit transforms (timing; old against old differs the same way).
- `tools/oy_guide/build.py` `BOOKS`: the `hesper` entry (draft) after xeen; `build.py` assembles 7 books.
- Captures (capture sub-agent, 2026-11-27): `tools/hesper_site/capture_monsters.py` and `capture_shots.py`, the
  MM6-MM8 and Xeen capture scripts loaded as modules with the `build-hesper` binary and `output/hesper_hive/root`
  (read only); at most 2 game runs at once, each through `tools/heavy.sh 6`. Both read `output/hesper_site/data/
  guide.js` (fallback: monsters placed on live maps, the 16 maps).
  - `python3 tools/hesper_site/capture_monsters.py --jobs 2 [--ids ..] [--missing]`: MM6's Arena pit (`zarena.blv`,
    the MM6-MM8 script's AI arena; Hesper mounts MM6). 88 of 88 guide monsters shot (plus 40 rows the guide leaves
    out: pods, hearts, eggs, columns, unplaced variants). Fliers use the shared pitch sweep; `CLOSER` brings hounds,
    cerberi, hellwyrms, cinderlings and ashkites nearer. All models loaded and textured (0 "load failed").
    Out: `output/hesper_site_monsters/<id>.png`, `load_failures.txt`.
  - `python3 tools/hesper_site/capture_shots.py --jobs 2 [--maps ..] [--no-landmarks]`: 16 arrivals (`01-arrival.png`,
    HUD off; dungeons from their party start, the Xeen `open_view`) plus 11 dungeon-entrance views on the two outdoor
    maps (`NN-entrance-dXX.png`; D07, D13, D14 skipped, cluttered). D04, D11 and D13 start with a monster in the
    camera's face: those runs hide every actor with a monster-less AI arena (`render actors off` and
    `render creature_models off` do not hide indoor 3D creatures, nor does a console `evt.SetMonsterBit`).
    Out: `output/hesper_site_shots/<map>/`. Contact sheets: `output/hesper_site_work/*.jpg`.
  - Not shot: none. Weak but kept: D09's arrival is dark with a rib in the foreground; Kreegfall's arrival is plain.

- Walkthroughs (sub-agent): `story/main.yml` (8 chapters, 23 Directives), `story/side.yml` (3 optional Directives,
  9 boss/graft objectives), `faq/faq.yml` (14 questions). Its corrections applied: chapter titles from the config,
  the Derelict armoury point, turret texts (only the gun ridges' six count), pages.yml (the Lantern stays on Hesper,
  mind immunity, meteors also on Vharakesh). The Archive vault is a lectern point, not a chest.
- Final build: 16 maps, 1,641 points (23 bosses, 63 Directive targets, 164 caches, 88 casks, 26 fonts/wells, 51
  hazards, 33 exits, 4 beacons, 1,012 monsters), 35 quests with 35 walkthroughs, 88 monsters with 88 portraits,
  51 items (13 relics, 13 implants, the 9-piece chitin set), 16 arrival views, 3 pages, 14 FAQ entries. Build checks
  pass (player text, references, links); headless Chrome: 86 routes standalone and 86 in the composite, no console
  lines, no missing pages.

## Next

- Rebuild after any Hesper install into the shared root (MG, MU, map rebuilds):
  `python3 tools/hesper_site/build_site.py --skip-images && python3 tools/oy_guide/build.py`.

## Requests (to the orchestrator; found while writing, not fixed: the root is read only for this lane)

- D05's Brood Court Brood Mother completes Crack the Clutch, after which the Spawning Pits' Brood Mother is hidden on
  every load (Hesper.keepDead); on the campaign route's order (Hall before Pits) the Pits lose their boss.
- The Lantern's Purge the Ruins line still promises "Grandmaster grafts" (no implant masteries since H-91).
