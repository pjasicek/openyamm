# Kore baseline, revision 2 (2026-12-04)

The user read the baseline and asked for four things. They are rulings K-11 to K-14 in `../DECISIONS.md`; read them
first. The three lanes revise their own files in order: lane W, then lane C, then lane S. Same rules as before
(write only in your own lane folder; no git commands of any kind, no builds, no game runs, no paid services; verify
against code and data and name the file that shows a thing).

## The user's words (verbatim)

> what I would like to see more there: 1) destructible geometry, both outdoor, and indoor - we already support that.
> 2) likely 2 outdoor maps are sufficient (bigger ones), not sure how you imagined this, if it can be sanely adapted.
> 3) swimmable water - check if that makes sense somewhere, even in dungeons. (we already support that). 4) the
> "surprise" encounters - e.g. check verhoffin ruins - like you go and suddenly wall explodes and skeletons from them
> go after you, or they fall through a ceiling. I liked that.

## Where to look

- **Verhoffin Ruins**, the user's example: `assets_dev/worlds/mm9/events/maps/verhoffinruins.lua` (the busts whose
  monsters break the ceiling slab they stand on and fall through, `evt.DestroyDestructible`; cells whose bars open
  on groups of monsters; a breakable bolt; a door that falls flat; water that rises to the ceiling until a button
  drains it; a saw arm; a paddle), its project `level_generation/projects/mm9r_verhoffinruins/` (README: "the busts
  fall through the ceiling", play-test note "3 skeletons just appear"), and `mm9r_ruinedtemple`. Kore's maps are
  Map Studio maps, not MM9 conversions: say for each mechanism how a Studio map does it.
- **Destructibles**: `devdocs/INDOOR_DESTRUCTIBLES.md` (indoor faces and props with `destroyed_event` and
  `damaged_event`, hit points, what stands on a broken face falls; outdoor `OutdoorDestructible` BModels with scene
  `destructibles` and `binding`), `openyamm-studio/README.md` "Destructibles", and how Hesper uses them (Ward Hearts,
  vents, anchor horns, crumbling ledges: `level_generation/projects/hesper_hive/maps/`).
- **Swimming**: `devdocs/INDOOR_OPEN_SKY.md` "Swimming" (`water_volumes`: swimming, diving, 15 seconds of breath,
  currents, a volume whose surface follows a mover), `devdocs/mm9_rework/MM9_WATER_SWIMMING_DESIGN.md`. Check what
  an outdoor map's water can and cannot do.
- **Open-sky indoor maps**: `devdocs/INDOOR_OPEN_SKY.md` (sky, daylight, terrain, weather, party movement) and
  `level_generation/terrain/MEADOW.md` "Open-air BLVs", for the Rind's new form.

## Lane W (first)

1. **K-11.** Rebuild the world as two outdoor maps and the arrival map. Decide and write down: the Rind's form
   (with D01 or on its own), its rooms and sizes, how the look down is done there (it may be easier than on an
   outdoor map: say so if it is), where the Cold Stacks, the Rimeworks and the Spill attach, where the gate beacon
   is. Check whether an outdoor map can be larger than 160 cells and whether the decks should be. Remove the Rind
   from `outdoor.yml`; keep everything of it that is worth keeping.
2. **K-12.** A destructibles list per map, indoor and outdoor: what it is, hit points, what breaking it does
   (opens a way, drops something, reveals, releases), and how it is built. Correct the first pass's claims after
   reading the code and Hesper's maps again. Outdoors think of hedge walls, glasshouse panes, cracked silo walls,
   canisters, pylons; indoors of walls, floor and ceiling slabs, tubes, drawers, comb cells, root lattices.
3. **K-13.** Where the party swims and dives, with sizes and depths and what is down there. At least the Sunken
   Terraces; weigh the Lilymere, the pool under the Spill, the lily tank, the sap cistern and others, and take only
   those that make play. Withdraw "nobody swims".
4. **K-14.** The spaces ambushes need: pockets above ceilings with their slabs, sealed rooms behind breakable
   walls, cells, pits, with sizes, placed where lane C can use them. Propose where each dungeon's ambushes go and
   say what triggers each; lane C decides who is in them.
5. Update the checker, regenerate the documents, and add "Revision 2" sections to `CHANGES.md`, `ENGINE_WORK.md`
   and `REVIEW.md` (what changed, what lanes C and S must now do).

## Lane C (second)

1. Read lane W's revision. Re-place every monster for the new maps; move what the Rind held; keep the totals and
   the experience parallel to Hesper (regenerate `TOTALS.md`).
2. **K-14.** An ambush table: for every dungeon and both decks, each ambush with its trigger, what breaks, who
   comes out or falls, how many, the tell, and why it is fair. Use lane W's pockets and add requests where a
   dungeon needs one more. Say how each is scripted in a Studio map. Vary them: not every one is a bursting wall.
3. **K-12, K-13.** Fights that use breakables, and monsters in and under the water (the koi serpents, the
   Seven-Crowned, the Thawed). Rules for a party that is swimming: what can hit it, what it can do.
4. Regenerate, and add "Revision 2" sections to `CHANGES.md`, `ENGINE_WORK.md` and `REVIEW.md`.

## Lane S (third)

1. Read both revisions. Rework the opening for the new arrival (the first hour, the Directives of the Rind, the
   gate beacon, what the star chart shows), and anything that named the Rind as an outdoor map.
2. What a first-time player must be told about breaking things, swimming and breath, and ambushes, and how the
   Lantern says it without a tutorial.
3. Experience and seed totals against lane C's new numbers; Cradles stay fourteen unless lane W moved a halt.
4. Add "Revision 2" sections to `CHANGES.md`, `ENGINE_WORK.md` and `REVIEW.md`, ending with whatever still disagrees
   across the lanes.

Reply with at most 250 words: what you changed, what you could not do, and what the next lane must know.
