# Kore baseline: brief for the three pass agents (2026-12-04)

Kore is the second Web of Worlds planet for OpenYAMM (repository root `/home/pjasicek/github/OpenYAMM`). The user
chose it from three proposals and wants a verified, buildable baseline before any map, model or code is made. Three
agents each take one lane, verify the concept against the real engine and data, fix or adapt what does not hold, and
fill in what the concept leaves open. Afterwards each reviews the other two lanes and the orchestrator merges the
result.

## Read first, in this order

1. `AGENTS.md` at the repository root (the project's rules; they apply to you).
2. `level_generation/projects/web_world2/README.md` and `BRIEF.md` (what was asked, how Kore was chosen).
3. `level_generation/projects/web_world2/kore/kore_data.py`: the whole concept as tables (maps with coordinates,
   14 dungeons with room flows, bestiary, Cradles, Directives, engine list, build order). The published page is
   built from it. The paintings are in `kore/site/art/*.webp` (look at the ones for your lane).
4. `level_generation/projects/web_world2/kore/DECISIONS.md`: rulings K-1 onward. They are settled; build on them.
5. `devdocs/hesper/README.md`: Hesper, the first planet, is the precedent for everything (world package, id
   ranges, the Lantern, Directives, how maps are generated in Map Studio from `gen.py` scripts).

## What the user said (verbatim, 2026-12-04)

> OK I like Kore. [...] in the end, it will be played be real people. if there will be this "fruit-growing"
> mechanic, player needs to understand and there needs to be a UI for this making stuff ultra simple. if the world
> (outdoor maps) are meant to be like some "outside" and some "inside" - like the garden or what it is - then flying
> would be an issue, since we likely cannot show way too much detail from neighboring map which cant really be
> acessed (is beyond the map bounds), so maybe fleet foot approach here - not sure. saying like gravity is a bitch
> so we use fleet foot. but this is me not reallyunderstanding the outdoor map layout and can be a moot point.
> --- and since we picked this direction, I want after this additional 3 agents to have passes there and verify
> everything or fix the design or adapt the design and converge to the best possible and doable baseline. we should
> have already in place like which monsters where, the monster stats monster special abiliteis (we can even invent
> new projectiles or spells or visual effects like i dont care), what environmental factors and stuff. before we
> start doing the work.dungeons - i would like like some more "spacious" rooms compared to hesper I guess (some of
> the dungeons there felt a bit cramped) etc.

Earlier constraints that still hold: no friendly faction, towns, shops or quest NPCs; the Lantern gives Directives
that complete themselves; difficulty like Hesper (for parties that finished MM6, MM7 or MM8); do not convolute the
game; what matters most is atmosphere, tile sets, dungeons, weather, skies and use of the engine's newer features.

## Rules for all three

- Write only inside your own lane folder `level_generation/projects/web_world2/kore/baseline/<lane>/`. Do not
  edit `kore_data.py`, the page, the game code, `assets_dev`, or another lane's folder.
- No git commands. No game builds, no game runs, no Blender, no lighting bakes. No Meshy, ElevenLabs or any paid
  service. This is a design and verification pass done by reading code, data and docs.
- Verify, do not assume. Every statement that the engine "can" do something must name the doc or source file that
  shows it, or be listed as engine work with a size (S: data or a few lines; M: a contained feature; L: a system).
  Search `devdocs/`, `game/`, `core/`, `engine/`, `openyamm-studio/` and Hesper's project before concluding.
- You may change the concept where it does not hold or where something clearly better exists. Record every change
  in your `CHANGES.md` with the reason. Do not reopen a K-n decision; if one cannot be built, say so in
  `CHANGES.md` under "Blocked decisions" and propose the smallest adjustment.
- Numbers must be concrete and derived: start from Hesper's and the MM6-MM8 tables, state the rule you used.
- Prose for people: plain, short sentences, defined terms. Tables and YAML for data.
- Finish with a reply of at most 350 words: what you verified, what you changed, what is still open, file list.

## Lane C: combat (`baseline/combat/`)

Which monsters, how strong, what they do, and where they are.

- `monsters.yml`: every Kore monster row in the schema of Hesper's source
  `level_generation/projects/hesper_hive/world/source/monsters.yml` (read its header and curves; reuse the curves or
  justify new ones): family, tiers A/B/C, bosses and marked hunts, level, HP, AC, attacks and damage, missile,
  spells, resistances, speed, flight, XP, the reused 3D body (`borrow` and the model binding the bestiary names) and
  scale, relations group (Gardener, stock, neutral), drops (seed kind, loot tier).
- `abilities.md`: each special ability and each boss trick in engine terms: an existing monster modifier
  (`devdocs/MONSTER_MODIFIERS.md`), energy shield or relation (`devdocs/ENERGY_SHIELDS_AND_RELATIONS.md`), an actor
  script (`devdocs/ACTOR_SCRIPTING_INVESTIGATION.md`, Hesper's `world/behaviors/`), or new work. New projectiles,
  spells and visual effects are welcome; describe each (shape, colour, motion, sound, damage type) the way
  `devdocs/PROJECTILE_VFX_ALL_PROPOSAL.md` and Hesper's `monster_projectiles.yml` do.
- `placement.yml` and `placement.md`: which monsters where. Per outdoor zone (use the zone names and coordinates in
  `kore_data.py` MAPS) and per dungeon room: groups, counts, tiers, patrols, respawn. Where Gardeners and stock meet
  and fight. Totals per map, compared with Hesper's Kreegfall and Vharakesh spawn counts.
- `bosses.md`: every boss and marked hunt: phases, numbers, the arena it needs (size, features), what it drops.
- `difficulty.md`: the curve from the Rind to Midsummer against Hesper's (levels, damage per hit, HP pools), for
  Standard and MAW (`devdocs/maw/MM9_BALANCE_DESIGN.md` shows how a world is balanced for MAW).
- `ENGINE_WORK.md`, `CHANGES.md`.

## Lane W: world and dungeons (`baseline/world/`)

The three outdoor maps and fourteen dungeons as buildable space, and everything in the environment that acts on the
party.

- `outdoor.md` and `outdoor.yml`: for each map: zones with sizes in cells and units, heights, how every edge is
  closed (walls, ceiling, the Rind's horizon) and what the player sees there on foot and, if K-n allows it, in the
  air; landmarks as terrain, BModels or props; walking times between sites; the monorail; mist volumes, liquids,
  weather and sky per K-n; lighting; a performance budget for grass, trees and draw distance
  (`level_generation/terrain/MEADOW.md`, `GRASS_LOD.md`, `tools/PERF_PROFILING.md`). The Great Skylight needs a
  recommendation among real options (a miniature under glass, a painted panel, a rendered view) with their cost.
- `dungeons.md` and `dungeons.yml`: for each dungeon: every room with floor size, ceiling height and door size in
  game units, a floor plan sketch, what the set-piece moment needs from the engine (movers, destructibles, mist,
  liquids, open sky, translucent faces: `devdocs/INDOOR_*.md`), the boss arena. **Rooms must be more spacious than
  Hesper's**: measure Hesper's dungeons first (`level_generation/projects/hesper_hive/maps/common.py`,
  `maps/d01..d14/gen.py`, and its `REVISION_D01_D03.md`), report their typical room, corridor and arena sizes, and
  set Kore's minimums clearly above them (fight rooms, corridors, ceilings, arenas), with the party's body size
  and the largest monster in each room in mind. Check Map Studio can build each shape
  (`devdocs/map_studio/HANDOFF.md`).
- `environment.md` and `environment.yml`: every environmental factor with numbers: hazards (leaks, the Regard,
  honey, cold, mist, flour dust, coolant), buffs and wells (taps, basins, windfall), destructibles, things to shoot
  down, valves; where each is and what it does.
- `ENGINE_WORK.md`, `CHANGES.md`.

## Lane S: systems and the player (`baseline/systems/`)

What a real first-time player does, sees and understands, and the rules behind it.

- `cradles.md`: the final rules and numbers (compare with MM's permanent stat sources and Hesper's casks and
  wells), and the UI per K-n: every state the player sees (empty, planted, growing, ripe, harvested), the words on
  screen, how they learn it in the first five minutes, how they find a ripe tree later, what happens on save and
  load, on leaving Kore, in co-op (`devdocs/plans/MULTIPLAYER_LISTEN_SERVER_ARCHITECTURE.md`) and under MAW. A mock-up
  as one self-contained `cradle_ui.html` in the game's UI style (`devdocs/agents/UI_DESIGN_BASELINE.md`,
  `devdocs/HUD_RENDERING.md`), showing each state at the game's 1600 x 900 canvas scale.
- `items.yml`: seeds, fruit, type fruit, relics, Gardener arms, the armour set, reagents, the optional implants per
  K-n: stats in the terms of `assets_dev/engine/data_tables/items.txt` and Hesper's `world/source/items.yml`; where
  each comes from.
- `directives.yml`: the final Directives in the schema of Hesper's `world/source/directives.yml`: trigger, QBit,
  reward, the Lantern's line, and for each one what tells the player where to go next.
- `progression.md`: the first hour walked through as a player; the whole critical path with gates; where a player
  can get lost or stuck and the fix; travel (per K-n), beacons and the star chart data
  (`assets_dev/worlds/hesper/data_tables/web_of_worlds.yml`); respawn and refill rules; the unlock per K-n; ids and
  ranges for the world package.
- `ENGINE_WORK.md`, `CHANGES.md`.

## Second pass (the orchestrator will ask for it)

Each agent reads the other two lanes and writes `REVIEW.md` in its own folder: contradictions between lanes, things
one lane needs from another, and the fixes it has made to its own files as a result.
