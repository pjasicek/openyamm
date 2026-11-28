# Lane PG: the Ancient gate on Kreegfall as the loading screen's portal

Brief (orchestrator, 2026-11-28): the user, with a Hesper loading screen (`lanes/PG/user_loading_portal.png`): "the
portal on kreegfall should be similar to the one in the loading screen". Remake the Gate Mesa gate ring (decoration
`hh_gate_ring`, `thing:gate_ring_model`, event 27 "The Ancient Gate") as a tall oval ring of ivory bone segments,
horn spikes, dark sinew, blue light studs round the inner rim and an animated white-blue lightning vortex; keep its
footprint, height, ST's walkable approach and the arrival; rebuild, re-bake, check, cook and install Kreegfall.
Review page: `output/hesper_hive/PG/review/index.html`.

## Log
- 2026-11-28: started; the gate is the decoration hh_gate_ring (lane M, hh_kit_claude, 760 high, blue light 1370),
  raised onto K8's mesa platform (MESA_TOP 192). Its GLB is also a bake input of the frozen hh_cinder.odm (H-45), so
  hh_cinder is re-baked too (lighting only) to keep `stale_bakes.py --check` at 0.
- 2026-11-28 08:5x: Meshy estimate 15 credits (Smart Topology 5 + 4K retexture 10 on our UVs), at most 45 with two retries; under the 100 bar, so no ask. Codex HD masters (5 views) from the loading art crop: `hh_kit_claude/meshy/hh_web_gate/references_hd`.
- 09:0x-09:3x: model `hh_web_gate` (hh_kit_claude, props.json; route as lane M's kit: Codex masters -> Meshy Smart
  Topology 15k (5) -> `scripts/web_gate_geometry.py` (platform squeezed from 0.4 to 0.12 m so it is a lip, footprint
  pulled to the old 4.9 m radius) -> prep_uv (PartUV + sparrow, atlas 73.6 %, stretch p90 1.15, spread 1.09,
  fragments 0) -> Meshy 4K retexture (10) -> finish. Meshy spent 15 (SPENDING.md, lane PG). 12,000 / 6,000 / 3,000 /
  1,440 triangles. Height 760 and binding unchanged; installed as `hh_gate_ring.glb` (`install_model.py --name`).
  The paint had no blue lights, so `scripts/web_gate_vortex_blend.py` (blend_stage export hook) adds 31 pale-blue
  emissive studs (pulse 0.25 / 2.2 s) round the inner band on both faces, and the vortex: an oval card fitted to the
  ring's opening (3.94 x 5.54 m, found by a front-on raster), 4 x 4 flipbook at 12 fps, additive and unlit
  (`scripts/web_gate_vortex.py`: rim band, re-jagged lightning arcs and forks, a turning blue haze). Collision shell
  from the export's opaque parts (`scripts/web_gate_collision.py`, collision.py's gate_ring profile): the vortex is
  not solid. Winding 0 inverted. Old source kept in `output/hesper_hive/PG/old/`.
- `hh_kit_claude/scripts/meshy_job.sh` logs `LANE` (default M); `run_prop.sh`/`finish.sh` take `PROP_CAP` (default 16).
- 09:37 Kreegfall rebuilt in `output/hesper_hive/PG/stage` (from assets_dev hard links) with PF's monster_descriptors
  (09:35) copied in: actor_sizes hh_kreegfall pass, actor_prop_overlap Kreegfall 0 (hh_cinder's 5 are as on
  assets_dev), outdoor_joins FAIL 0 (as ST's), texture_joins pass. Bakes (Kreegfall, hh_cinder) queued for memory.
- 09:5x lane EN (via the orchestrator): at D03 a party walking straight at the hatch from off the axis stops about
  550 from it (beyond the 512 reach) against the torn end beside the corridor mouth (the octagon's slanted lower side,
  about 180 over the land); ST's ramp is intact but only the floor's width (±192). `hh_landmarks_claude/models/
  derelict.py`: corridor 480 -> 320 deep (the hatch keeps its map position: K8 places the model by its door), ramp
  fanned to ±520 at its foot, 800 out (a planar trapezoid). derelict.glb re-exported (old copies in PG/old/).
  The first stage bake of Kreegfall (old Derelict) was stopped before it started; Kreegfall is rebuilt with it.
- 10:1x-: every heavy job on the PC waits for memory (MemAvailable 26-34 GB; bake needs 40, oymap 32, game 30);
  orchestrator told.
- 10:3x first D03 probe (`output/hesper_hive/PG/d03/probe.yml`, six straight walks at the hatch): from due west and
  WSW the party still stopped 644 out, at the bed's 40 edge beside the ±520 fan. Ramp widened: ±430 at the top (the
  corridor mouth's full width, so its slanted lower sides meet rubble, not the land), ±700 at its 800-out foot.
- 11:41 final stage (Kreegfall rebuilt 11:27, baked 11:40; hh_cinder baked 11:09, lighting only) checked on
  `PG/check` (assets_dev + PG's files): D03 probe from W/WSW now ends 394 from the hatch (in the corridor, inside
  the 512 reach), NW/WNW/axis at the hatch (37-184); from SSW (the hull's flank) it still stops 679 out against the
  hull, a side the road does not use. walk.yml, encounter.yml, st_stairs pass; actor_sizes hh_kreegfall 0
  mismatches; actor_prop_overlap Kreegfall 0; outdoor_joins FAIL 0; texture_joins pass; stale_bakes: only
  hh_d05 (FN's pending D05, not PG's).
- 11:44 **installed** (world_install.lock; `PG/install.sh`): hh_gate_ring.glb via install_model.py (another lane's
  desktop cook had already cooked the new source at 11:17), its collision shell, hh_kreegfall odm/scene/studio/
  lighting, hh_cinder lighting/bake.json. Then the Android cook of the model.
- 11:4x lane EN's D05 report: the stop at (415, 7397) is not the approach. entrance:d05 (512, 7168), the D05 exit's
  arrival, lies under ST's lengthened Hall stair (288-317 over the land) and an exit carries the land's height, so a
  party leaving D05 (and EN's test, which starts there) is trapped under the flight. gen.py `ARRIVAL_OUT`: d05 lands
  4.5 cells out, (512, 5632), on the causeway in front of the flight. Only hh_kreegfall.studio.yml changes (odm,
  scene, Lua byte-identical, so the bake stands); installed 11:57. **D05's Lua carries the arrival** (its exit
  MoveToMap is resolved at D05's build): it still says (512, 7168, 1408) until D05 is rebuilt (FN's pending D05).
  Every arrival checked against the BModels above it: D03 (37 under the new ramp) and D07 (144 under the jaw) start
  fine at their exit height (`PG/entrances/arrival_z.yml`); D06 4-8, the rest clear.
- New test `tests/pg_kreegfall_entrances.yml` (`output/hesper_hive/PG/entrances/gen_pg.py`, EN's generator with each
  door's real click-face normal: D03's hatch faces 145 degrees, not west, so EN's stand point looked at the
  corridor wall and clicked the hull's "The Derelict" title): all seven doors walked to, clicked, entered, on the
  check root and on assets_dev after the install.
- 11:5x Android cook of the gate model; its 4 superseded Android textures removed (exact paths); HR's verify_all:
  every verify 0 problems. stale_bakes --check: only hh_d05 (FN's pending). build.py --check: nothing of PG's.
  Review page `output/hesper_hive/PG/review/index.html` (`review/build.py`).
