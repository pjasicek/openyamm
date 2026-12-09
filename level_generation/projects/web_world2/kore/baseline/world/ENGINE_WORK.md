# Lane W: engine and Studio work

Kore baseline, 2026-12-04. What the world and dungeons of this lane need that does not exist today, with sizes
(S: data or a few lines; M: a contained feature; L: a system), and what must be proven in slice 1. Nothing here was
built or run: every statement names the file that shows it.

| # | Item | Kind | Size | Needed by | Without it |
| --- | --- | --- | --- | --- | --- |
| W-1 | A held hour per map, released by QBit | engine | S | slice 1 (the Rind, Firstleaf) | K-2 cannot be built |
| W-2 | The turned year's lighting | decision, no work | 0 | slice 4 | - |
| W-3 | The deck miniature and its three proofs | tool and proofs | M | slice 1 | painted panels; the Skylight loses its depth |
| W-4 | Data to try in slice 1 (built sky, void, flakes, view distance, plant atlas) | data | S each | slice 1 | fallbacks named below |
| W-5 | Slowing the party from a script | withdrawn | 0 | nobody: lane C's Mister leaves `Weak` instead | - |
| W-6 | Studio: movers that keep turning and push, started and stopped by an event | Studio | S | slice 3 (D08, D12), slice 4 (D14) | wheels turn in steps on a timer; no brake levers |
| W-7 | Studio: a water volume tied to a mover (ruled in, K-20) | Studio | S to M | before slice 3 (D09) | - |
| W-8 | Things the baseline does without | none | 0 | - | - |
| W-9 | Outdoor destructibles to the indoor contract, with trigger volumes and the bake (ruled in, K-15) | engine, Studio and the bake tool, a lane of its own | M | before slice 2; it gates no slice | - |
| W-10 | Studio: a `dormant` key for monsters (ruled in, K-20; the box trigger is out) | Studio | S | slice 1 | `hidden` groups behind bars |
| W-11 | Studio: a breakable slab in a hole between two rooms | Studio | M | not needed | the hanging slab in one room |
| W-12 | A script may place a walker in the air (K-19) | engine | S | slice 0, only if the first form of the drop fails | the drop rooms take their last resort |

Slice 0 (ruling K-27) is specified in [SLICE_0.md](SLICE_0.md): two throwaway maps that run every proof named in
this file before a real map is generated.

## W-1 A held hour per map (K-2)

**Today.** The clock drives everything a map shows. `OutdoorWorldRuntime::refreshAtmosphereState`
(`game/outdoor/OutdoorWorldRuntime.cpp:10505`) takes the minute of the day and sets night, twilight fog, ambient
brightness and the sun's direction from it; `outdoorBakedLightingWeights` (`game/outdoor/OutdoorSunlight.h:38`)
turns those into the weight of the baked sun and sky. The sky reads the same clock
(`game/outdoor/OutdoorRenderer.cpp:1450`, `game/render/SkyState.cpp:340`). A preset can pin the sun's direction
(`sun_direction`, as every Hesper preset does) but not the hour: at clock night the baked sun still goes to 0 and
the clouds still darken (`skyNightAmount`, `SkyState.cpp:382`). The `always_light` and `always_dark` map flags are
no answer: they pick the engine's own special presets ahead of the map's theme (`SkyState.cpp:208`) and allow only
two brightnesses.

**The change.**

1. **Data.** A map's entry in the world's `rendering/weather/weather.yml` takes `hold_time: "HH:MM"`. That file
   already has per-map stages ended by a QBit (`until_qbit`, `then`; parsed in `game/outdoor/WeatherModel.cpp:362`
   and `:496`, resolved in `:811`), and both the outdoor and the open-sky indoor runtime read it. A stage without
   the key lets the clock run.

   ```yaml
   maps:
     kr_rind.odm: {hold_time: "00:00", always: ash, ash_look: kr_air_snow, peak: 0.25}
     kr_firstleaf.odm:
       hold_time: "08:30"
       always: ash
       ash_look: kr_petals
       peak: 0.35
       until_qbit: 121060   # the year turned (lane S's number)
       then: {rain: 25}     # no hold_time: day and night
     kr_d04.blv: {hold_time: "08:30", until_qbit: 121060, then: {}}
   ```

   The other keys are the file's own (`always`, `ash_look`, `peak`, `rain`, `until_qbit`, `then`:
   `WeatherModel.cpp:361`). Whether an empty `then` and an entry with no weather of its own parse today is part of
   the change.

2. **One accessor.** `shownGameMinutes()` on the outdoor and indoor world runtimes: the clock's day with the held
   minute while a hold stands, else `gameMinutes()`.
3. **Its callers**, each one line:
   - `refreshAtmosphereState` (`OutdoorWorldRuntime.cpp:10505`): night, twilight, brightness, sun, and with them the
     baked weights and the visibility distance.
   - The weather's day or night state (`OutdoorWorldRuntime.cpp:1135`) and the sky texture's time rule (`:10581`).
   - The sky's inputs (`OutdoorRenderer.cpp:1450`, `:1530`; `game/indoor/IndoorRenderer.cpp:7219`, `:11751`;
     `game/indoor/IndoorDaylight.cpp:36`).
   - `currentHour()` (`OutdoorWorldRuntime.cpp:9933`, `game/indoor/IndoorWorldRuntime.cpp:13126`). It has five
     callers and all five are rules about what the sky shows: Sunray's daylight check
     (`game/party/PartySpellSystem.cpp:2848`, `:3072`, `:4043`), MAW's vampire night
     (`game/rules/maw/MawClassRules.cpp:604`) and the greeting voice
     (`game/outdoor/OutdoorInteractionController.cpp:1424`).
4. **Untouched.** `gameMinutes()` and `evt.CurrentGameMinutes`: rest, buff lengths, Cradles, daily wells, map
   refills and the calendar keep running, as K-2 rules. A map without the key takes one branch and behaves as
   today.

**What it settles.**

- Sunray (the flag for lanes W and S): it can be cast on both decks at any clock hour before the ending, and never
  on the Rind. MAW's night rules see day on the decks and night on the Rind.
- The Rind is a held night with its own theme, so it needs no `always_dark`.
- The held hour is also a brightness dial. Weight of the baked sun by hour: 08:30 gives 0.80, 12:00 gives 1.0,
  17:00 gives 0.63, 18:30 gives 0.44. The lamp's place in the sky is the preset's `sun_direction`, set apart from
  the hour.
- The release. When the ending's QBit is set, the shown time jumps to the clock's time and the sky snaps (its
  rule for jumps over 30 game minutes, `SkyState.cpp:300`). The ending's script first moves the clock to the next
  21:30 with `evt.AdvanceGameMinutes`, inside the cinematic's fade, so what the player sees first is night.

**Size.** S: one parsed key, one accessor, about ten call sites, unit tests (the parser; the atmosphere at clock
02:00 under a hold of 08:30; `currentHour`; Sunray) and one headless scenario. MM6 to MM8, MM9, Xeen and Hesper
have no `hold_time` and draw as before.

## W-2 What the turned year does to lighting

A map has one `<map>.lighting` (`game/maps/MapAssetLoader.cpp:5401`) baked with one sun direction; the concept's
"second bake after the ending" does not exist.

**Decision: one bake per map, with the lamp where it has always stood.** After the ending the clock runs, and
Kore's maps behave as all 42 MM6 to MM8 outdoor maps already do: "Sun intensity follows daylight and twilight,
reaching zero at night. This is a fixed-direction approximation, not a moving sun"
(`tools/lighting/baked_outdoors/README.md`, "Runtime contract"). The turned year's sky themes keep `sun_direction`
pinned at the lamp's dock, so the light in the sky and the shadows on the ground agree at every hour. In the
fiction (second-pass ruling 9) the Lantern cannot move the lamp, but it can turn it down: the lamp stands in its
dock over the Season Lock wall, is turned down at dusk and up at dawn, and at night the panels clear to stars. It
does not cross the sky.

| Option | Work | Why not |
| --- | --- | --- |
| One bake, fixed direction (chosen) | none | - |
| A second `.lighting` picked by QBit | M: loader, `.lamps` and `.landshade` pairs, `stale_bakes.py`, twice the bake files | It buys a different fixed direction, not a moving sun |
| A sun that moves (real-time shadows) | L | The renderer is baked by design |

Consequences, recorded in CHANGES.md: the ending's cinematic cannot show "shadows move across Firstleaf". It
shows the lamp dimming and the panels clearing. Snow does not settle and grass does not change at the ending: only
sky themes (`when_qbit`), weather (`until_qbit`, `then`) and the world's ambience and music lists change by QBit;
terrain materials, plant layers and mist have no such key (`game/maps/MistYml.cpp`; mist is lifted from a load
event with `evt.SetMist`).

Bake recipe per map (the bake takes azimuth, elevation and energies per map, as Hesper's `maps/bake.py` passes
them): Firstleaf sun due east at 40 degrees; Lastleaf due west at 30 degrees; the Rind any direction, since its
held night gives the sun weight 0. Lamps on decorations are baked beside it (`<map>.lamps`).

## W-3 The deck miniature

*Revised by K-11: the Skylight is on an indoor map now. Read "Revision 2" at the end with this section.*

Five set pieces look onto a deck from another map (outdoor.md, "The look down"). One asset serves all five.

**The asset.** `kore/tools/mini_deck.py` (to write), per deck:

- Input: the deck's heights (its `gen.py` writes `heights.json`, as Kreegfall's does), its water outlines,
  structure footprints and tree positions from the sketch.
- Mesh: the walkable square as a grid of two-cell quads (67 by 67 on the 180 grid of K-33, about 9,000 triangles),
  the four walls, blocks for the landmarks (the Tree with a crown, spires, glasshouses, the Combine, silos, the
  tower), one eight-triangle cone for every four trees (Lastleaf's 1,482 trees: about 3,000). Under 15,000
  triangles.
- Texture: one 4,096 picture of the deck from straight above, rendered in Blender from the same mesh with the
  terrain materials' colours and the lamp's shadows (17 units of deck to a texel at 180). The same picture is the
  emissive map of every copy: every miniature lights itself (below).
- The land outside the walls (the four cells raised for the engine's stop) is flattened to the walls' foot in the
  mesh: it is there for the closure, not the picture, and raised it would stand between D01's window and the
  valley.
- Output: one GLB per deck, installed with `tools/install_model.py` into Kore's world package, bound as decoration
  rows at the scales used (0.135, 1:4.5, 1:10, 1:16 since K-33: a 180 deck's walked square is 68,096 across, and
  the view rooms keep their size). No collision. D06's 1:4.5 row is a copy without the First Tree's blocks: the
  party stands in that tree's crown.

**How a copy lies and is lit (revision 4, from the intended views).**

- Every copy lies with its deck's north at the map's north, so Firstleaf lies west of the Season Lock wall and
  Lastleaf east of it wherever both are shown. The one exception is D13: the Sun Rail runs south along the top of
  the Lock wall, so `kr_d13.blv` is laid along the rail and its decks' north is the map's west (Firstleaf south of
  the rail, Lastleaf north).
- Every copy lights itself: its picture already carries its own lamp's light and shadows (Firstleaf's from the east,
  Lastleaf's from the west, both from the Lock wall's side), so the model is emissive at all five scales and kept
  out of its room's light bake. It reads the same at night on the Rind, under D06's low lamp, beside D13's lamp
  ahead and in D14, which has no sun.
- A view room keeps true what lies left, right, ahead and below, and where the lamp is; distances are scaled to fit
  the room.

**Where it goes.**

- Outdoors (the Skylight): the miniature as a decoration in a well of terrain; over it 24 wedge-shaped `deck`
  structures with `translucent: true`, whose texture's alpha is the glass
  (`openyamm-studio/core/OutdoorBuild.cpp:1268`; "No opacity number outdoors: the texture's alpha is the opacity").
  Precedent for a huge blended decoration outdoors: Hesper's Crown Shield, a dome 25,600 across
  (`hesper_hive/maps/vharakesh/sketch.yml:5186`). Hesper never used a translucent structure.
- Indoors: a view room of sky surfaces holding the miniature as a decoration. A window is a translucent surface
  set in an opening: it stays solid and the room behind it is drawn (`devdocs/INDOOR_TRANSLUCENT_FACES.md`).
  Decks over a view (D06's crown, D13's gantries) are floating platforms inside the view room, some of them
  translucent.

**Three proofs in slice 1**, in this order, each a small test before the real map depends on it:

1. Walk on glass over the miniature on the Rind at night: the glass draws over the model, the model glows, the
   party stands on the glass and not on the model, the far side fades cleanly at `view_distance` 1.6. The model is
   seen from the glass; from the rim walk only its glow is (the steepest line through the glass is about 9 degrees).
2. D01's Window gallery: a view room 16,384 square builds, stays out of the light bake or bakes in reasonable
   time, and shows the miniature (1:4.5) through the pane, whose sill (64) is below the eye.
3. One translucent platform over that view room, walked on (for D13).

**If a proof fails.** The window takes a painted panel. The Skylight's well takes a floor of terrain painted as a
simple valley with glowing materials (Hesper's terrain glow), under the same glass. D06, D13 and D14 keep their
rooms with open sky only.

**Size.** M: about a week for the script, two meshes, the bindings and the three proofs. No engine code if the
proofs pass.

## W-4 Data to try in slice 1

*Revised by K-11: the Skylight is on an indoor map now. Read "Revision 2" at the end with this section.*

| Item | What | Fallback |
| --- | --- | --- |
| The built sky | Panel seams, the broken panel and the lamp's rail as a painted cloud layer with speed 0; hull ribs as the horizon ring | A small shader overlay (the concept's "built-sky overlay", S) |
| The aurora | The Rind theme's `rim_glow` | A cloud layer |
| The Limb | `terrain.void` in the outer eight cells of the Rind, over a hull that falls to 0 (Studio's sketch `void`) | Ridges all round and no view of the Limb |
| Petals, leaves, air-snow | Three `flakes` looks in Kore's `weather.yml` used through `always: ash` and `ash_look`: discs in pink, amber and white | A textured flake (S, shader) if discs do not read as petals |
| Rain beside petals | A rolled rain day (`rain: 15`) on a map whose entry has `always: ash` | No sunshowers before the ending |
| View distance | `view_distance` 2.4 on the decks, 1.6 on the Rind (Vharakesh ships 1.4) | 1.8 |
| Plant atlas | Sixteen cells of Kore's own: three meadow mixes, clover, reeds, frost grass, grain, stubble, ferns | - |
| Trees | Four new skeletons from the existing scripts; MM8's autumn maples as they are | - |
| Hull wall module, hedge wall | One GLB each; the hedge's top edge cut by alpha | - |
| Lift travel 3,072 | D01 and D13 (Hesper's longest is 1,536) | Two lifts with a landing between |

## W-5 Slowing the party from a script (withdrawn)

The party's speed is rules times spell times talent (`game/party/Party.cpp:4030`); scripts have no share and there
is no slowed condition. Lane W's honey tap takes Speed instead, and honey slows by `wade_speed` indoors. Lane C's
Mister now leaves `Weak` and asks for no slow (`combat/ENGINE_WORK.md` E-2, withdrawn), so nothing on Kore needs
this.

## W-6 Studio: movers that keep turning

The engine turns movers about any axis, lets them spin without end and gives them `bodies: ignore`, `hold`,
`reverse` or `push` (`devdocs/INDOOR_ROTATING_MOVERS_AND_LADDERS.md`). Studio writes only a turn by degrees with
easing, and refuses anything riding a turning mover (`openyamm-studio/core/IndoorBuild.cpp:940`). Expose `spin`
and `bodies` on `movers[].turn`. S. Used by D03's impellers and D14's orrery (look only), D08's sweep and D12's
drum (which push). Movers deal no damage in either case: the hurt is map Lua.

A spin must also start and stop from an event: D12's drum starts when the Harvest Warden starts the engine, and
lane C's Miller has two brake levers that stall D08's sweep for 20 s (its script calls this `evt.SpinMover`). If a
spinning mover does not obey `evt.SetDoorState`, that call is the engine's share of this item, still S.

## W-7 Studio: a water level that falls

The engine ties a water volume to a door mover (`mover_door_id`, `game/maps/IndoorSceneYml.cpp:1428`); Studio's
`water` has no key for it. Add one. S. Used by D09's three cisterns. Until then the water is two liquid faces
swapped by `hide` and `show` events, which drops in one step.

## W-8 What the baseline does without

Each was in the concept or would be natural to want. None is planned.

| Thing | Why not | What Kore does |
| --- | --- | --- |
| See-through water outdoors | `opacity` is for indoor faces; terrain and outdoor structures draw water opaque (`assets_dev/engine/liquids/liquids.yml`) | The clear pools are indoors |
| A liquid that slows outdoors | `wade_speed` is read for indoor faces only (`game/maps/MapAssetLoader.cpp:5103`) | No honey outdoors |
| Snow cover, ground or grass that changes at the ending | No QBit key on terrain materials or plant layers | Sky and weather change; the ground stays |
| The lamp's rail as the orbit ring | The ring fades with the stars and is a ghost by day (`SKY_RENDERING.md`) | Painted into the sky layer |
| Outdoor things that break and run an event | Outdoor destructibles are BModels with no destroyed event, and Studio cannot place them | Stationary monster rows, as Hesper's pods |
| Petals falling inside a dungeon | An indoor open sky's weather is rain or snow (`game/maps/IndoorSceneYml.cpp:2019`) | Mist and scrolling shells |
| Anything that moves outdoors | The outdoor bake refuses maps with moving mechanisms | Gates open by hiding faces |
| A ground circle for the Regard | No decal call | A world effect and a beam, as Hesper's lightning |

## Revision 2 (2026-12-04): K-11 to K-14, with the rulings K-15 to K-30 written in

What the four new rulings change in this list. The facts behind them are in `breakables.md` and in `dungeons.md`,
"The arrival map".

**W-1, the held hour.** The Rind is now `kr_rind.blv`, so the indoor half of W-1 (the accessor on
`IndoorWorldRuntime` and the three indoor callers) is needed in slice 1, not later. Nothing else changes: the map's
entry in `weather.yml` is keyed by its file name whether the map is indoor or outdoor.

**W-3, the deck miniature.** Easier. The Skylight is indoors, so all five views are built one way: a translucent
platform or pane with a decoration model behind it. The outdoor pieces of the first pass (a translucent `deck`
structure over a model, the outdoor far clip, `view_distance` 1.6) are gone. View rooms of this size are no longer
a question: Studio's open-air maps for Xeen are larger (D7, one room 65,280 by 45,056). The three proofs are now:
the party walks on a translucent platform over a self-lit model in a sunk level (the Skylight); a glass wall onto a
view room (D01); and the same platform over a view at height (D13, or a test room). Scale on the Rind is 0.16 for
a glass 9,216 across (0.135 since K-33's 180 deck).

**W-4, data to try.** Out: `terrain.void`, the Rind's `view_distance`. In: `open_sky` on `kr_rind.blv` with a preset
that has `below_horizon: sky` (for the Limb overlook), `weather: snow`, and `openAirMaps: [kr_rind.blv]` in Kore's
`world.yml`.

**W-7, a water volume tied to a mover (ruled in by K-20, before slice 3).** Now the Sunken Terraces' own subject, since K-13 makes its cisterns deep.
The engine reads `mover_door_id` on a water volume and moves its surface with the door
(`game/maps/IndoorSceneYml.cpp:1428`, `game/indoor/IndoorWater.h:46`); MM9's Verhoffin Ruins raises water 415 in
16 s this way. Studio's `water` has no key for it (`openyamm-studio/schema/objects.schema.json:2863`,
`additionalProperties: false`). Add `follows: <mover or door id>` and write the scene key. S to M.

**W-9, outdoor destructibles (ruled in by K-15; scope as ruled).** A lane of its own beside slice 1, done before
slice 2. It gates no slice, and no deck is released with a monster row standing in for a structure.

What exists and stays: `OutdoorDestructible`, whole BModels with hit points that the party's blows, missiles and
blasts break; `evt.DestroyDestructible`, `evt.DamageDestructible`, `evt.IsDestructibleDestroyed`; saved state
(`game/outdoor/OutdoorWorldRuntime.cpp:15730` to `15910`).

| Part | The work | Where |
| --- | --- | --- |
| 1. The indoor contract | Ordinary outdoor maps may carry `destructibles` (today refused unless `scene_profile: bmodel_world`). Each has hit points, a **title**, an **event when broken** and one when hit (the indoor `destroyed_event`, `damaged_event`), a break sound and effect, and is **saved with the map**, a refill included | `game/maps/OutdoorSceneYml.cpp:3445` (the refusal), `:955` (the keys); `OutdoorWorldRuntime.cpp:15867`; `game/app/GameApplication.cpp:12173` (the refill drops the state today) |
| 2. Trigger volumes | The same check refuses outdoor `trigger_volumes`. Free them too and give them an **event output**, so a deck can say "the party is here" without a timer | `OutdoorSceneYml.cpp:3445`; `OutdoorWorldRuntime.cpp:15972` |
| 3. Map Studio | A `destructible` on a sketch structure (hit points, title, `on_destroyed`, `on_damaged`), the cog numbering and the scene writer; a `trigger volume` with its event | to copy: `openyamm-studio/core/IndoorBuild.cpp:1090`; today `openyamm-studio/schema/sketch.schema.json` has no such key |
| 4. The bake | The outdoor bake **reads the scene's destructibles**: each is a land-shade state of its own, as hidden faces are today, so a broken structure's shadow goes with it. **Thin panels cast no baked shadow** (hedge panels, panes, fence panels, wax caps: 44 of the 61), which keeps the states few | `tools/lighting/bake_outdoor.py:177` (refuses the profile today); `tools/lighting/baked_outdoors/README.md`, land-shade states |

Out of scope, by the ruling: the hung hives, the seed pods and the sensor posts stay stationary monster rows with
their own hit points (lane C keeps them out of MAW's map completion and safe from map-wide spells by row data, not
engine code), and so do the decanting banks. Breaking part of a model, a decoration or terrain is not asked for:
every deck breakable in `breakables.yml` is a structure of its own.

What it serves: 61 structures on the two decks (`breakables.yml`, `built: structure`): 38 on Firstleaf, 23 on
Lastleaf. Slice 1 builds only the west third of Firstleaf, which holds the 18 glasshouse panes and the
Fall's ice block; they are added when W-9 lands.

**W-10, Studio: the `dormant` key (ruled in by K-20).** The engine has dormant actors and `evt.WakeGroup`
(`game/maps/IndoorSceneYml.cpp:2435`); Studio writes only `hidden`. One monster key that writes the scene's
`dormant`. With it the occupants of cells and stalls stand in view and wake on the event. The box trigger is out:
plates do it indoors, and W-9's trigger volumes do it on the decks.

**W-11, Studio: a breakable slab between two rooms (not needed).** Verhoffin's busts wait in a room above the
corridor. Studio refuses a platform over a floor hole and lets nothing stand on a trapdoor
(`openyamm-studio/schema/rooms.schema.json:1660`, `core/IndoorLowering.cpp:9167`). Kore's ceiling drops use a
recess and a hanging slab inside one room instead.

**W-12, a walker placed in the air (new, K-19).** The fallback form of the ceiling drop moves the room's own hidden
monsters under the breaking slab so that they fall from its height. Today `evt.SetMapActorPosition` refuses a
walker whose feet would be more than 16 units from the floor under it
(`game/indoor/IndoorWorldRuntime.cpp:15304`, `placeMapActorAt`). The allowance: an optional flag on that call that
skips the test and leaves the walker ungrounded, so the next step drops it. S: one argument, one branch, a unit
test. It is needed only if slice 0 shows that monsters standing hidden on a hanging slab do not fall cleanly.
Studio's own `above_floor` stays for flyers and swimmers only.

**No engine work found for:** swimming and diving indoors (K-13), wall bursts, cells, hatches and thaws (K-14), the
arrival map as an open-sky indoor map (K-11). Ruled out: swimming outdoors (K-18). A deck larger than 160 cells was
ruled out by K-17 and ruled in at 180 by K-33: no engine work is known for it, and slice 0's P14 proves it (Studio's
build, the bake, the load, minimap and automap, the plant ceiling, frame time) before wave 1.
