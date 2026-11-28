# Hesper slice 1: calibration to the agreed look

Written 2026-11-24 by the reviewing Claude session (openyamm-81) for Astra, the agent that built slice 1, after a
review the user asked for. Read this whole file before changing anything. It replaces nothing in `PLAN.md` except
where it says so; where this file and the concept page disagree, this file wins.

**Update 2026-11-25:** Hesper moves to two big outdoor maps on a new 160-cell grid (DECISIONS.md H-32 to H-39;
design page `concept/two_maps/`). Round 0 stands as written.
- **Rounds 1 and 2 (outdoors):** the targets, metrics and method below still apply, but they get done on map 1
  (working name Kreegfall) once it exists on the new grid, not on `hh_cinder.odm`. Don't spend more time on the old
  outdoor map.
- **Rounds 3 and 4 (dungeons):** go ahead on D01–D03. D05 grows to an L, so calibrate its existing nave and altar
  as the template for the new wings.

## Why this pass exists

Slice 1 works. The route, Directives, Web of Worlds, pod counter, shield link, Ward cinematic and the trip home are all
verified, and the numbers in your report matched the logs. The creatures (Drudge, Overseer, Vharg, Three-Jaws) and the
Meshy kit are good.

What does not work is the **look**. Put any game capture next to its concept painting and it does not read as the
same place: a beige daytime sky, a pale grey sand plain like a beach, little lava and no light from below, and box
buildings that look nothing like the grown hive in the paintings. Indoors the rooms are box-shaped and evenly lit, with one
busy texture everywhere. The previous pass spent its effort on measurements the player never sees (texel joins,
support gaps of 0.38 units). This pass spends it on what the player sees first.

**The rule for this whole pass:** you are judged on side-by-side sheets (concept left, game right) and on the look
metrics below, not on fit, join or support numbers. Do not report those unless something is visibly broken.

## The direction (the user's, 2026-11-23; restated, binding)

- **Dark.** Oxblood to charcoal overcast, never beige, tan, blue or daylight-cheerful. A swollen dim red sun low in
  the sky, or (Crown only) a black eclipse with an ember corona. Ash and embers falling.
- **Lit from below.** The light comes from lava cracks, fire pits, vents and braziers. Warm uplight against cold
  violet shadow. Most of the frame is dark; the lit parts glow.
- **Kreegan materials.** The MM6 Hive (`concept/art/ref_mm6_hive.png`): purple-black chitin plates in triangles,
  red flesh membranes veined with violet, bone ribs and horns, black basalt, glassy obsidian, cracked crust with lava
  seams. Heroes III Inferno shapes: crucibles, kennels, the demon gate.
- **Grown, not built.** Hives, rib arches, horn spires, jaw and iris doors, a crashed ship split open. No plain box,
  barn, Quonset hut or cylinder may be the thing the player sees.
- **"Ash grey" for Cinder Reach** (concept page, region key colours) means the **ground and the falling ash** are
  dark charcoal grey. It does not mean a grey or tan sky and it does not mean pale sand. The sky stays oxblood.
- Keep: creatures, Meshy kit, the Lantern, Web of Worlds, all gameplay wiring and tests.

## The measured gap

`tools/look_metrics.py` measures every frame the same way (game captures lose the HUD bands first). Run on the
current captures (`output/hesper_hive/O/native_views/`, `D/*_final/`) against the paintings
(`concept/site/art/`). Sheets: `output/hesper_hive/review/calibration/r0-outdoor.jpg`, `r0-indoor.jpg`.

| | Concept paintings | Slice 1 now | Target |
| --- | --- | --- | --- |
| **Outdoor** mean brightness (0–255) | 45–46 | 63–77 (Glassfall 42) | 36–54 |
| Outdoor share of frame darker than 40 | 47–54 % | 10–33 % | ≥ 40 % |
| Outdoor colour saturation | 0.50–0.57 | 0.24–0.36 | ≥ 0.42 |
| Sky redness (top quarter R ÷ max(G, B)) | 2.2–2.3, RGB about [73, 31, 31] | 1.34–1.42, RGB about [100, 72, 64] | ≥ 1.7 |
| **Indoor** mean brightness | 29–40 | 35–63, Derelict spine 106 | 26–46 |
| Indoor share darker than 40 | 61–82 % | 14–72 % | ≥ 55 % |
| Indoor darkest 16×9 cell (how dark the corners get) | 17–22 | 31–39 | ≤ 24 |
| Indoor saturation | 0.53–0.72 | 0.44–0.62 | ≥ 0.50 |

The indoor brightness is not far off; the problem indoors is that nothing is really dark (the ambient light keeps every
corner above 30) and the light is spread evenly instead of pooling round its sources.

The metrics are a floor, not the goal. A frame can pass them and still look wrong; the sheet and the reviewer decide.
Do not game them (for example by darkening the whole frame with fog): each fix below says which knob is meant.

```sh
python3 level_generation/projects/hesper_hive/tools/look_metrics.py --kind outdoor \
  --sheet output/hesper_hive/review/calibration/r1-outdoor.jpg \
  --pair "Arrival" level_generation/projects/hesper_hive/concept/site/art/o00_arrival.webp output/hesper_hive/O/native_views/02-ancient_gate.png \
  --pair "Cinder road" level_generation/projects/hesper_hive/concept/site/art/o01_cinder_reach.webp output/hesper_hive/O/native_views/04-kennel_yard.png \
  output/hesper_hive/O/native_views/*.png
```

## How each round works

1. **Fixed cameras.** The review cameras are `maps/cinder/tour.yml` (13 views) and `maps/d0*/tour.yml`. Do not move
   them, so before and after compare. Add, do not replace: three outdoor cameras composed like the paintings
   (`o00_arrival`: from the gate platform looking over the lowland; `o01_cinder_reach`: down the road toward the
   kennels with the chimney and the arch behind; a Derelict view from the ridge foot), and one per dungeon composed like
   its painting (`d01`–`d05` in `concept/site/art/`).
2. **One time of day for review:** 10:00 game time, and the 22:00 night view for the sky only. Captures at 9:00 today
   are fine to keep as the baseline.
3. **Deliverable per round:** the side-by-side sheet from `look_metrics.py` (every `--pair` a painting and its matched
   camera, then all tour views measured), a before/after strip of the same cameras, and at most ten lines of text:
   what changed, what still fails and why. Put the sheets in `output/hesper_hive/review/calibration/` as
   `r<N>-*.jpg` and add them to the HTML viewer as a "Calibration" section at the top.
4. **Stop at each gate** and wait for review. Do not start the next round until the round's sheet is accepted.
5. Keep the slice playable: rerun `tests/slice_route.yml` at the end of every round that touches a map, and say if it
   needed changes.

## Round 0: engine fixes (parallel with Round 1, no gate)

From the code review of the uncommitted engine work. Hesper must not change other worlds.

1. **Terrain projection (`game/outdoor/OutdoorTerrainMaterials.cpp`, `outdoor_terrain_materials.sh`).** The
   flattest-neighbour projection and the 36-byte vertex now apply to every outdoor map in MM6–MM9 and Xeen. Make it
   opt-in from the world's terrain material data (Hesper turns it on), so other worlds render byte-identically and keep
   the 32-byte vertex. Also guard the read at line 716: `outdoorTerrainVertexFaceUp` returns an empty list on bad input
   and the caller indexes it. If you think every world should have it, say so with a before/after sheet of at least 20
   bank views across MM6, MM7, MM8, MM9 and Xeen. The user decides; until then it stays off for them.
2. **Headless runs.** Outdoor headless runs now load and pose decoration models every frame
   (`OutdoorGameView.cpp` near 2572 and 2906), and headless Town Portal pins read their icon file on every call
   (`GameplayUiRuntime.cpp` 1463–1481). Limit both to what a scenario needs, cache the icon size, and show that the
   43 stock release scenarios give the same picks and results as before.
3. **Cleansed sky:** works only outdoors (`OutdoorRenderer.cpp:1320`) and builds a `std::function` every frame on
   every outdoor map. Move the QBit check to an event (map load, QBit change) and serve indoor open skies too.
4. **Localisation:** the chart legend passes a variable to `Engine::tr` (about `GameplayWebOfWorlds.cpp:533`), so
   "Known worlds (Town Portal)", "Infested", "Cleansed" and "Signal" are never extracted; mark them with `trNoop`. Same
   for the CLEANSED/INFESTED fallbacks. The greeting and tab hint are localised twice (`setStatusBarEvent` localises
   again).
5. **HUD:** planet progress is recomputed two or three times per frame while the chart is open; compute it once when
   the page opens or a QBit changes. Group the glow ellipses and the disc/text calls per `devdocs/HUD_RENDERING.md`.
6. **Housekeeping:** lines over 120 columns (`GameApplication.cpp` 6094, 6154; `SkyPresets.cpp:411`;
   `terrain_material_layers.sh:242`; `GameplayOverlayTypes.h:445`); `auto` where the type is plain; the
   `townportal` help text must not name Hesper's "Gate Master"; the ember pulse shader should skip its two `sin`
   calls when no pulse is set. Move `tests/scenarios/hesper/*.yml` into `level_generation/projects/hesper_hive/tests/`
   (they need a root that is not in the repo, so they fail on a plain checkout).

## Round 1: Cinder Reach sky, ground and light (gate)

Goal: from every tour camera, Cinder Reach reads as the paintings' world before any building changes. Only sky, terrain
materials, terrain shape, lava and lighting change in this round.

1. **Sky (`art/tools/hh_sky.py`, preset `hh_cinder`).** All daytime keys (05:00–19:00) dark oxblood. Today noon is
   zenith [0.03, 0.013, 0.013], horizon [0.2, 0.1, 0.072], fog [0.15, 0.095, 0.08], cloud_lit [0.3, 0.13, 0.085]
   (linear): that is the tan. Aim for the paintings' sky, about sRGB [70–80, 28–35, 28–35] across the upper sky:
   zenith near black-red, a dull ember band low on the horizon with a sulphur tint just above the land, clouds lit
   dark red-brown underneath with charcoal tops. A large dim red sun disc low in the sky (visible from the arrival
   camera), glow strength well under today's. Fog colour follows the horizon, darker. There is no bright noon on
   Hesper: the daytime keys may differ only slightly from each other. Night darker still, with no stars.
   Do the same for `hh_creep`, `hh_brim` (each with its key colour on a dark base) and check that `hh_crown` shows
   its eclipse disc in the sky capture (it does not show in `T/sky-compare.jpg` today). `hh_cinder_cleansed` may
   be brighter, but not blue.
2. **Outdoor lighting bake (`maps/bake.py`, outdoor profile).** Today sun_energy 2.6 at 45° elevation, sky 0.35:
   a daylight bake. Lower and redden the sun (low elevation, about a third of the energy) so the ground is in
   shadow and the lava and emissive layers carry the frame. If the runtime sun follows the sky preset's time of day
   (`tools/lighting/baked_outdoors/README.md`, "Runtime contract"), make the Hesper preset's sun match.
3. **Ground materials (`art/tools/hh_terrain.py`, `art/terrain/world.yml`).** `ash` uses the `sand_ripples` library
   with a pale blue-grey tint: that is the beach. Replace it with a dark charcoal ash with no ripple pattern
   (crushed ash and cinders, sRGB luminance of the lit albedo about 45–60). Basalt (`slag_crust`) is the dominant
   material on every rise and slope, darker than today. `crust` (`hh_ember_crust`, glowing cracks, pulse on) borders
   every lava cell for two to three cells and runs in thin seams across the plain, as in the paintings' foreground.
   Roads stay readable: a lighter trodden ash, not lighter than the ash is today.
4. **Terrain shape (`maps/cinder/gen.py`, `base_height`).** Today: a 1100 plain with three sine waves (±340), which
   reads as rolling dunes. Replace the dune waves with broken shelves: flat-topped basalt terraces with short steep
   faces (Studio cliffs), boulder outcrops (`hh_glass_shards`, black glass and basalt rocks), and lava running in
   cracks sunk below the shelves. From the Gate Mesa the lowland must look like the arrival painting: a network of
   lava cracks across dark ground, not three rivers. Keep every door position, road connection and spawn area working;
   update the arrival and dungeon return points if heights change.
5. **Lava.** More of it, lower and brighter: branching cracks (at least five visible from the arrival camera), the lava
   surface clearly brighter than anything else in the frame, steam/ember effects where the kit has them. If the
   outdoor renderer cannot light nearby ground from lava (find out; do not guess), say so and propose the cheapest
   Hesper-only way (emissive crust near lava is the first choice; light-emitting decorations along the banks second;
   engine work third, opt-in by world data, with no cost for other worlds).
6. **Ash fall:** keep, but darker flakes and some rising embers near lava.

**Gate R1:** all 13 tour views and the three new painting-matched views pass the outdoor metrics, and the two sheets
(arrival, Cinder road) read as the same world as the paintings to the reviewer. Buildings may still be boxes at this
point. Send the sheets and stop.

## Round 2: Cinder Reach landmarks (gate)

Goal: every landmark the player walks to is a grown Kreegan shape. Box BModels stay only where they are needed for
collision and doors, and then hidden inside or behind dressing; nothing reads as a box from the tour cameras.

A decoration binding with `collision: model` (and a `collision_model:` gltf) collides with its own triangles, so a big
Meshy dressing model can be a solid wall, as the gate ring, kennels, chimney and rib arch already are. The method
for each landmark: a small BModel shell only where a door event needs a face, set inside or behind the dressing, its
visible faces in flesh, chitin or basalt; big kit and new Meshy models with model collision around and over it to
make the silhouette. New models follow the texture quality pass and the
modelling guidelines as before. Meshy budget left: about 4,450 of 5,000 credits.

| Landmark | Today | Wanted (painting) |
| --- | --- | --- |
| **Kennels** | A purple Quonset hut with a ribbed vault, kennels in a row on sand | Painting `o01`, left: a low hive mound of dark chitin plates and flesh, ribbed with bone, glowing from inside its openings. Lower and longer than now, its roof broken up by rib arches (`hh_rib_arch` scaled), horn spires and membrane banners; the jaw door framed by horns and two fire bowls. Bone cages in a cluster against it, not a row on open sand. |
| **Imp Crucible** | A cube under the chimney | The chimney (`hh_crucible_chimney`, larger) is the landmark: it stands on a basalt and crust mound, smoke and a glowing top. The furnace mouth (the door) is set into the mound's face, glowing. No visible cube. |
| **Derelict** | Two pale cylinders lying on the ridge | An Ancient ship broken across the ridge: dark weathered alloy (darker than the hull texture is now, with scorch), torn open at the break with ribs and girders showing, the hive's flesh crawling up its sides from the ground (flesh grafts in long tongues, as indoors). One end higher than the other, as if it slid. A Meshy torn-hull-end model at each break is the expected route. |
| **Hall of Sins** | A stepped box with brick courses | Keep the ziggurat (the concept asks for it) but in dark basalt and chitin panels, not brick; horn spires at the tier corners, fire bowls on the tiers, the red beam glowing (emissive) and visible from most of the map. |
| **Palisade, gate, roads** | Palisade panels on flat sand | The horn palisade along the road as in `o01` (tusks curving inward, flesh between); the road winding over the shelves, not straight across a plain. |
| **Fallen Pod, vents, pods, Glassfall** | Fine as models | Re-seat in the new ground (cracks and crust round them, glow). |

**Gate R2:** the eleven landmark views plus the painting-matched views; the reviewer must not see a box, barn or plain
cylinder as the main shape from any of them. Outdoor metrics still pass. Rerun the slice route.

## Round 3: dungeon light (gate)

Goal: the dungeons are dark with pools of fire light, as in the paintings. Geometry and textures do not change yet.

1. **Ambient and bounce.** All four maps use room ambient 10 and the indoor profile `bounce_scale 2.2`,
   `ambient_scale 0.75`. Lower the ambient floor so corners go dark (darkest 16×9 cell ≤ 24), and lower bounce so the
   light pools round its source instead of filling the room. Use `tools/lighting/indoor_bake_brightness.py` as well
   as the look metrics.
2. **Every light has a visible source.** A light without a brazier, lava, vent, lamp or glowing crack in view is
   removed or moved onto one. Fewer, smaller-radius lights beat many large ones. Lava rooms are lit from the lava
   (low, orange, strong); flesh rooms are dark with a brazier or vent glow; the Hall's nave alternates lit braziers
   and dark gaps between the pillars.
3. **Derelict (D03):** the concept asks for cold blue emergency light on one side of each room and warm red rot on
   the other. Today the spine is the brightest frame of the slice (mean 106). Bring it into the indoor targets and give
   each room its two colours.
4. **Imp Crucible lava:** the lava surface in D01 reads as flat orange plastic. Make it read as molten (the liquid
   shader's lava, glow, a crust rim where it meets the floor, embers over it). Find out what the BLV lava liquid can do
   before proposing changes.

**Gate R3:** every tour view of the four dungeons passes the indoor metrics, and the four painting-matched sheets
read as the same places. Rerun the slice route.

## Round 4: dungeon form and surfaces (gate)

1. **Texture mix.** No single texture on more than about 45 % of a room's wall area. The MM6 Hive pattern is the model:
   chitin girders and plates as the structure, flesh membrane between them, basalt at the base, ribs on the ceiling.
   D01 and D02 are today almost all `hh_fleshwl`, whose busy high-contrast stripes make every room noisy. Make a
   calmer flesh variant for large areas (lower contrast, larger veins) and keep the busy one for accents.
2. **Room shape.** Today most rooms are boxes with flat ceilings. Vary ceiling heights, vault or rib the larger
   ceilings (rib and horn decorations along walls and over spans), add niches and nest alcoves where the concept says
   so (D01: "low, round chambers with nest niches"; D02: raised overseer walkway, rows of bone cages; D05: tall nave,
   horn pillars, two gallery levels). D05 is the closest to the target today; use it as the reference for the others.
3. **D03 engine room:** the riveted brown cube is a placeholder; make it read as a ship's engine (Ancient alloy
   machinery, conduits, a cracked core with flesh through it).
4. **Off-style props:** D02 uses stock MM chests (`kind: ch1`). Use the Kreegan pod chest look (find out whether an
   indoor chest can take a world model; if not, say what it needs). Check all five maps for any other stock MM
   prop.
5. **Ward Heart:** the crystal is a low-poly Valentine heart. Make it a tall faceted crystal heart with organic veins
   growing into it (the cage stays), glowing.

**Gate R4:** the dungeon tour views and painting sheets again, plus a texture-share table per room. Rerun the
slice route.

## Round 5: play by hand (after the user has looked)

The route test proves the wiring, not the play. Prepare it, do not do it yourself:

1. Write `HANDPLAY.md`: one save at the Gate Mesa, the launch command, what to try (walk to each dungeon without
   teleports, kill two pods, each boss), and what to note.
2. Measure on the prepared party with normal play (no scripted damage): time and Attack presses per pod, per boss,
   per dungeon. Today a pod takes 52–63 presses; ten pods at that rate may be a grind. Propose pod HP and boss numbers
   with the measurements; the user decides.
3. The Trooper gallops on all fours while carrying the carbine. Propose an upright run for the armed Trooper (keep
   the gallop for the Drudge) and show both in the motion films; the user decides.

## Do not

- Do not report or add work on fit, join, support-gap or texel measurements unless the reviewer sees a fault.
- Do not darken frames with fog or post-processing to pass the metrics: fix sky, materials, bake and lights.
- Do not change other worlds (Round 0, item 1 is the only place this is discussed, and the user decides).
- Do not start a round before the previous gate is accepted.
- Do not commit, stage or stash: the user commits. Other sessions share this working tree; make targeted edits only.
- Heavy jobs go through `tools/slot.sh` / `tools/heavy.sh` as before.
- Map Studio's decoration collision (`openyamm-studio/core/OutdoorDecorationCollision.*`) belongs to session
  openyamm-c7, which builds Xeen's 3.3 maps on it (2026-11-24). Before relinking `openyamm-studio/build-xeen`, take
  `output/xeen_locks/cpp_build.lock`. Keep `oymap_tests` green, including c7's "decoration collision: ..." cases in
  `tests/OutdoorTests.cpp`. Keep `collision: model` meaning a structure decoration's own triangles, hidden: Xeen's
  `xeen_hull*` bindings rely on it.
