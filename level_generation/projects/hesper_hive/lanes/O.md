# Lane O: Cinder Reach (`hh_cinder.odm`, map row 9201)

## Owns
- `maps/cinder/`: `gen.py` is the source of `project.yml`, `plan.yml`, `sketch.yml`, `atmosphere.yml` (never edit
  those by hand); `tools/heights.py`, `tools/gen_playtests.py`, `tools/scratch_root.sh`; `NOTES.md`.
- Scratch: `output/hesper_hive/O/` (scratch root `O/root`, `sketch.png`). Lock: `output/hesper_hive/locks/hh_cinder.lock`.

## Round 1 calibration, 2026-11-24

The notch north of Gate Mesa opens the view from beside the ring. Seven named molten branches have an open line of sight from the painting camera at (13950, 260, 2048). Broken basalt shelves fall through charcoal grit to lava at elevation 416. Glassfall’s fissure and the broken hull have their own warm light sources. The ordinary west and north routes still use the rock arch and rib bridge. [Painting comparisons](../../../../output/hesper_hive/review/calibration/r1-outdoor.jpg) · [Arrival sight lines](../../../../output/hesper_hive/review/calibration/work/terrain/sightlines-final.log)

The walk entered and returned through all four dungeon doors. The cache test opened the chest, took an item, smashed the nearby vent and revisited its spent shell after leaving and loading the map. The encounter test completed the picket reward, pod, swarm, meteor and Ashjaw sequence. [130-step walk](../../../../output/hesper_hive/review/calibration/work/terrain/walk-final/game.log) · [52-step cache and vent](../../../../output/hesper_hive/review/calibration/work/terrain/cache-final/game.log) · [52-step outdoor encounter](../../../../output/hesper_hive/review/calibration/work/terrain/combat-final/game.log)

## Grounding and exterior fit checkpoint, 2026-11-24

Cinder now builds and installs through `build.py --maps cinder`. The mesa and dungeon arrivals are measured in
[maps/cinder/NOTES.md](../maps/cinder/NOTES.md). Its ten pods, six smashable vents, meteor squads and night hunter
use distinct encounter groups. The [130-step walk](../../../../output/hesper_hive/O/grounding/final-walk.log) crosses both
bridges, enters and returns from each dungeon and reads both region boundary messages. The interaction key hits
the Brimstone fire bowl's 3D geometry. The [52-step encounter test](../../../../output/hesper_hive/O/grounding/final-encounter.log)
checks the mesa reward, live pod hatching, a permanent kill, a vent swarm, a meteor squad and the night hunter.
The strict native map audit counted 13 BModels, 719 faces, 33 placed actors, 303 decorations, 46 spawn markers and eight chests. It found zero overlapping coplanar faces.
The installed ODM supplies the 1,024-pixel minimap and the five ground-weight layers. Its material configuration adds a cliff layer and an ash-basalt variant. The final outdoor bake has four atlas pages, 61,407 probes and 96 verified dependencies.
The bake uses 296 fixed model placements for shadows and leaves out the six vents that change shape in play.
The grounding pass checked all 302 decoration placements at four LODs, six alternate spent vents, ten stationary actors in their live and burst forms, and the twelve structural foundations. Previously 265 decorations had a bearing surface more than eight native units above the terrain. On the final map the largest measured clearance is 0.38 units on a distant palisade mesh. The fixed map, matching lighting and minimap have identifiers `8fc9fa8c4b3c`, `8c8f727deb8d` and `f97bacbc96df6256`. The 52-step keyboard interaction run also opened the field cache, smashed its live vent, returned through a real door and reloaded its spent shell. [Grounding audit](../../../../output/hesper_hive/O/grounding/audit.json) · [Twenty paired native views](../../../../output/hesper_hive/O/grounding/twenty-views.jpg) · [Cache and vent run](../../../../output/hesper_hive/O/grounding/final-cache.log)

The [landmark gallery](../../../../output/hesper_hive/O/cinder-reach.jpg) covers eleven landmarks. The [forty-camera exterior tour](../maps/cinder/fit_tour.yml) inspects the four doors from the front and both sides, the Hall stair, the kiln, the hull joints, two bridges and the terrain transitions. All 138 measured wall joins agree within one logical texel. The largest hull gap in texture coordinates is 0.66 texels on the aft section. The Hall’s eight horn standards clear the door and stair on all 324 sight lines. [Door photographs](../../../../output/hesper_hive/O/fit_review/exterior-doors.jpg) · [Structural joins](../../../../output/hesper_hive/O/fit_review/exterior-joins.jpg) · [Terrain photographs](../../../../output/hesper_hive/O/fit_review/terrain-joins.jpg)

## Previous checkpoint (2026-11-23)

- **Layout written and validated, never built.** `gen.py` → project files, `oymap validate` clean against the scratch
  root (revision 3ad1473e, recorded as agent:lane-O). Plan picture: `output/hesper_hive/O/sketch.png`. Layout table in
  `maps/cinder/NOTES.md`: Gate Mesa (79..94, 58..74, top 2016, ramp west), Fallen Pod crater (58, 63), kennel
  compound under the horn palisade (31..49, 51..64) with the crucible (D01) and the kennel hall (D02), Derelict Ridge
  with the broken hull (D03), Hall of Sins ziggurat (64.5, 26.5; D05; red beam hidden on load once QBit 120005 is
  set), Glassfall (SW), Strike Field (SE), lava from the Brimstone Gap forking into the crucible crack and the south
  crack, natural rock arch and Kreegan rib bridge, creep wall closing the Creepmire pass, lava lake closing the gap.
- **Encounters written** (W's contract): 38 spawn markers in 16 named areas (slot 1 Kreegan 21, slot 2 Hounds 12,
  slot 3 Cinderlings 5: about 150 expected actors), mesa picket in monster group 1 (Beachhead, 8 Kreegan), pods as rows
  10070-10079 (pod N = 10069 + N, groups 21-30), 3 Cerberus pack alphas, 3 Ashkite flocks (group 40), Ashjaw hidden in
  group 31 (shown 21:00 and on a night load, hidden 05:00), 4 item areas (level 6). Events: beam hide, meteor drop
  (timer 150 s while `not Hesper.podsBurned()`, nearest of 10 sites 1400-5000 from the party: Fireball from the sky,
  CameraShake, slot-1 squad of 3), 6 imp vents (proximity swarm of 6 Cinderlings, set_sprite to `hh_imp_vent_dead`,
  smash by click), 8 pod chests (level 6). Density measured against all MM6-MM8 outdoor maps (NOTES.md).
- **Left out until the root has them** (gen.py prints it; no stand-ins): lane M's decorations hh_gate_ring,
  hh_crucible_chimney, hh_crashed_pod, hh_glass_spire/shards, hh_horn_spire, hh_bone_kennel, hh_rib_arch,
  hh_membrane_banner, hh_horn_fire_bowl, hh_imp_vent(+_dead), hh_beast_skull, hh_pod_chest. Until the ring and the
  chimney exist, gen.py builds the gate as a `portal` form and the crucible as a round chitin building; the vent
  events, chests and Glassfall forest appear only once their decorations do.
- Face textures named are lane T's (`hh_basalt_*`, `hh_chitin_*`, `hh_bone`, `hh_horn`, `hh_alloy_*`, `hh_flesh_wall`,
  `hh_membrane`, `hh_door_jaw/iris`, `hh_ember_grate`, `hh_lava_crust`); W's root does not have them yet, so validation
  passes only against the scratch root (`tools/scratch_root.sh`: W's world mirrored + interim MM6 copies under T's
  names, pictures only).
- Grounds: dirt (T's ash), volcanic (T's basalt) on the mesa, the Hall's rise, the ridge and every steep face, lava
  (lavtyl) in the cracks; roads as classic road tiles (T maps drsr* to rubble/ash). Sky: interim `sky_theme: volcanic`.
- Studio binary `openyamm-studio/build-xeen/oymap` (build/oymap of 11-16 refuses textured parts in a kit-less world).

## Work in flight
- None. The first build (`oymap build` in a cap-8 slot) was queued behind the slots and was stopped before it
  started; no external job, Meshy or Codex run belongs to this lane. Spending: 0.

## Next (ordered)
1. Build (`flock .../hh_cinder.lock tools/slot.sh 8 oymap build maps/cinder --assets output/hesper_hive/O/root --out
   output/hesper_hive/O/build`), `tools/heights.py <built odm>`, `gen.py` again (meteor and vent z from the land),
   rebuild; `oymap render` the built map and look: crack depth and lava, mesa cliffs and ramp, crater, the rock arch
   and rib bridge over the lava, the ziggurat steps and stair, the hull forms, the palisade gate.
2. Read the built doors (`oymap things`): fix `DERELICT_DOOR` in gen.py; publish the arrival points (Interfaces
   below) for D's exits and W's death map.
3. When T's textures and M's props are in W's root: `gen.py` (they appear by themselves), check the scatter counts
   (Glassfall 0.10-0.13 a cell, R 1.4-1.8), swap `sky_theme` to T's `hh_cinder` preset (T asks for scene
   `sky_texture: hh_cinder`) and E's ash fall when `lanes/E.md` publishes it.
4. `tools/gen_playtests.py` → `playtest.yml` (walk, every door) and `playtest_combat.yml` (Beachhead, pod QBit 120101,
   vent swarm, meteor squad); install (`build.py --maps cinder`, which takes the map lock itself: do not hold it), run
   both from the root (2 of 2), `oymap audit --reach --solve`.
5. Outdoor bake (`tools/lighting/bake_outdoor.py --assets output/hesper_hive/root`, supported for staged worlds),
   terrain weights, minimap, a capture tour of every landmark; look at every capture, fix, write NOTES.md.

## Interfaces (for D and W)
- Gate Mesa arrival (map start, Town Portal anchor, death map): cell (87, 65) = map (11776, -512, 2016), facing west
  (180 degrees). z is the mesa top as designed; confirm after the first build.
- Door fronts (cells, before the first build; map x = (cx-64)*512, y = (64-cy)*512): D01 crucible mouth (43, 55),
  D02 kennel hall (36.5, 58.2), D03 hull breach about (32.3, 31.8), D05 Hall south door (68, 34.6); each faces south.
  Dungeon exits should land the party there facing south.

## Requests
- **W**: continent 8 death map = the Gate Mesa arrival above; music track for 9201 when AU has one; merge M's
  bindings and install T's textures into the root (until then the map validates only on O's scratch root).
- **T**: an emissive red beam texture for Ward I's beam (`thing:hall_beam` uses `hh_lava_crust` now); the `hh_cinder`
  sky preset name in `art/sky/INDEX.md` (read; to be applied at Next 3).
- **M**: `hh_imp_vent_dead` as a decoration row (the vents' set_sprite target); confirm `hh_horn_palisade` is meant as
  a placed panel (O uses a chitin wall + horn spires along it for now).
- **E**: the meteor fall effect id for `evt.SpawnWorldEffect` (the meteor uses a Fireball from the sky until then);
  ash fall format.

## Log
- 2026-11-23: lane started; gen.py layout, encounters and events; validated; stopped before the first build by the
  orchestrator's stop request.
