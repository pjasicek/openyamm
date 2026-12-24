# Quest journal: design study brief (22 December 2026)

**Mockup study only.** Do not change game code, layouts, tables or `assets_dev`. Work only in your own
`proposal_<letter>/` folder.

## What the user asked for

> Check how we display the quest list in-game and if we could/should provide a better UI. Some list per location, in the
> locations print maybe "???" when a quest is not yet taken, mark if finished, mark if in progress; on click, the right
> side of the window would be the description and maybe the map location of the quest giver to finish it. And per
> continent as we have for trainers. It needs to be generated from data, somehow, like the markers on the map for visited
> shops/trainers.

Players asked for the same: OY-56 (active and completed split, own notes), OY-1004 (a completion log of all quests by
category and location, marked assigned or completed). An earlier plan said not-yet-met quests should appear as a count
only; the user now suggests "???" rows. Show how your design treats the unmet ones, with a `spoilers` switch (below).

## Today

`shared/refs/current_quests.png`: continent tabs, then the raw sentences of the active quests, stacked and paged. No
status, no title, no giver, no place, nothing once a quest is done. `current_trainers_list.png` and
`current_trainers_map.png` are the approved trainer finder: continent tabs, search, rows, a status strip, and a click
opens a zoomable map with a pulsing marker. The new page should feel like its sibling.

## Data (all real; use it, invent no quests)

`shared/data/quests.js` sets `window.QUEST_DATA = {maps: {stem: name}, quests: [...]}`. Load it with a script tag. Each
quest: `id` (QBit), `title`, `text` (the game's journal sentence), `continent`, `region` (outdoor map of the giver; null
for a few), `state`, `giver` / `handIn` (either may be missing) with `name`, `portrait` (file in `shared/portraits/`),
`says` (giver: what they say when they give it), `needsItems`, `gold`, `experience`, `award` (hand-in), `place` =
`{house, mapName, kind, markerMapName, mapImage, u, v}`; `mapImage` is a file in `shared/maps/` and u, v (0..1) the
marker's position on it. `kind`: `door`/`actor` = on that map; `entrance` = inside a dungeon or castle, marked at its
outdoor entrance; no `u` = position unknown (show the names without a map). `giverMaps`: given by a map event, no NPC.

- Titles are drafts for the mockups. MM6-MM8 quests have no titles in the game; MM9's (Chedian) have. A native version
  would add a `Title` column. Say what your design does when a title is missing.
- States in the review save: `done`, `active`, `ready` (can be handed in now), `closed` (cannot be done any more: the
  party chose the other side), `unknown` (not met yet). Jadame 71 quests, Antagarich 77, Enroth 61, Chedian 144 (all
  unknown in the fixture, giver only), Xeen 122 (text only: hide the tab or show how sparse data looks).
- The nine "Prices: ..." rows (1515-1523) are progress lines of quest 1140, not quests: fold them in.
- Some quests exclude each other (14/15, 16/17, 31/33); some follow each other (85 > 3 > 9 > 284 > 11 > 25 > 13).

**What the native game would know.** Active and ready: today (`questHandIns` metadata, `docs/QUEST_MARKERS.md`). Done and
closed: it would record when a quest's QBit is set and cleared; old saves infer some. Giver, hand-in and place: from a
table a tool generates out of the event scripts, npc.txt and the maps, like `trainer_places.txt`
(`shared/scripts/build_quests.py` is the prototype). It does **not** know objectives in the middle (which dungeon, how
many wolves are left), so do not draw objective checklists or target markers, beyond required items the data lists.

## Frame and look

- The Carved Obsidian journal: 640 x 480 logical at 1.875 = 1200 x 900 px centred on a 1600 x 900 stage. Copy the CSS
  for the frame, rail, main buttons, tabs, search, map box, pin, status strip and fonts from
  `../journal_trainers_20261105/index.html`; the art is in `shared/art/` (same file names; `quest-marker.png` is the
  game's `?`, tinted grey or gold). Keep the outer frame, the right-hand Map/Quests/Story/Notes rail and Close.
- Everything left of that rail is yours: the MAW Progress page already uses logical 518 x 456 at (34, 12), that is
  971 x 855 px at (64, 22) in the journal. The Previous/Next column may go if you scroll or page another way. The large
  "Current Quests" title and emblem may shrink or go.
- Stone, brass, ivory text, native fonts. It must not look like a web page: no rounded cards, no web chips.
- Status must read without colour alone (shape or glyph plus colour). Follow the game's markers: grey `?` = open, gold
  `?` = ready to hand in.
- Text at least 20 px on the stage (about 11 logical units); titles must survive translation 30 % longer.
- Everything must be drawable natively: textured quads, bitmap/TTF text, clipping. No blur or blend effects. Mouse
  wheel, keyboard, gamepad D-pad and touch must all be able to use it (touch rows at least 40 px).
- No paid image generation. New glyphs in SVG/CSS.

## Page contract (the shared viewer relies on it)

`proposal_<letter>/index.html` is the 1600 x 900 stage alone, no study text around it, scaled to fit the window
(at 1600 x 900 exactly 1:1). It is fully interactive (tabs, filters, rows, search, map, keyboard arrows). URL parameters:

- `land=Jadame|Antagarich|Enroth|Chedian` (default Jadame, the party stands in Ravenshore);
- `spoilers=rows|count|hint`: unmet quests as "???" rows per location (default), as one count per location, or as "???"
  rows whose detail names the giver's town and shows where to ask, without the quest itself;
- `state=` one of: `overview` (as the page opens), `ready` (a ready quest selected: 129 The Ogres of Alvar),
  `active` (68 or 39), `done` (3), `closed` (14), `unknown` (an unmet quest selected), `chain` (13 with its history),
  `search` ("dragon"), `map` (the large map with the marker), `empty` (a new game: only 85 active);
- your own extra parameters, if you need them;
- `capture=1` is accepted and stops animations.

Never crash on a missing field. Use relative paths (`../shared/...`), so the page works from any static host.

## Deliver

1. `index.html` (plus own `.css`/`.js` if you like).
2. `README.md`, at most a page: the idea; how it answers each point of the request; how unmet quests, completed ones,
   long titles, 144 quests in one land and quests without a place work; how it is used by mouse, pad and touch; what
   native work it needs (code, `journal.yml`, data, save); its weaknesses, honestly.
3. `viewer_entry.json`: `{"id", "name", "summary" (one sentence), "about" (2-4 sentences, HTML allowed),
   "extraControls": [{"param", "label", "values": [["value", "Label"], ...]}]}` (extraControls only for your own
   parameters).
4. `previews/*.png` from the shared tool, all your states in one call (it runs them in parallel, about a second each):
   `python3 -I <study>/shared/scripts/capture.py <study>/proposal_<x> overview='state=overview' ready='state=ready' ...`
   Include `land=Enroth`, `land=Chedian` and both other `spoilers` values. It reports script errors and missing files.

**Look at your captures with the Read tool**, fix overlaps, cut text and weak contrast, and capture again until clean.
Do not start other servers or browsers. No `git add`/`commit`. Your final message: the idea in three sentences, what
you are unsure about, and anything in the data that looked wrong.
