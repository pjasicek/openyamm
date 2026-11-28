# Lane KD2: dungeon builder, continued (D01-D03 revisions, D04/D06 texture share, D05 cycle)

Owner: a Claude agent of the map-1 program (MAP1_PLAN.md), continuing lane KD (lanes/KD.md: kit maps/kit.py, scripts
in output/hesper_hive/KD/). Owns the routine build-hesper rebuilds that KD had (rebuild.sh waits for other cmake runs).

## State

2026-11-25 17:50: lane done (results below); open items under Next.
2026-11-25 15:20: started. 15:42: a logout killed every background job (KD's D05 sub-agent too); 15:48 build-hesper
rebuilt (openyamm + unit tests, logs/rebuild4.log) and D05 is now this lane's. Two forks of this lane work D01+D02 and
D03 (same scripts, labels fk*/f*-d03).

## Scope

1. D01-D03: REVISION_D01_D03.md (room form, ceilings, niches, casks, one secret each) with KD's kit, plus K5's
   remaining texture-share rooms (D01 ramp, D03 breach); paint-over loop on 2-3 key rooms each.
2. D04/D06 texture share (chitin over 45 % in big rooms), flat bile/ichor pools (liquid `scale`/`crust`), D06's
   failing tour views (throat, liver, gall, tongue pool).
3. D05 cycle once KD's sub-agent is done (build, bake, tour, sheet, playtest, slice route).

Each dungeon ends with output/hesper_hive/review/calibration/kd2-<key>.jpg, its playtest passing, validator and
audit clean.

## Baseline texture share (15:20, K5/texture_share.py)

D01 1/11 over (ramp 53 % calm flesh); D02 1/16 (stair 60 %); D03 1/9 (breach 64 % fleshwl); D04 13/20; D06 12/28.

## Done

- **Kit** (maps/kit.py hive_bays, opt-in, defaults unchanged for D07 and the rest): `pier_base` (a basalt lower
  block), `split` (a bay's panel cut round the openings in it instead of dropped), `panel_alt` (every other bay).
- **D04 texture share 13/20 -> 0/20** (bake-scene export, no bake; script in my scratchpad share.sh): themes' basalt
  band 64 -> 128, basalt pier bases, split panels; the Descent's own theme (basalt to the niche sills) with calm
  panels over the end walls and above the egg niches; the two sloping runs alternate calm/busy flesh with bone ribs
  across; egg niches basalt foot, bone sides, girder lintel; nest niches basalt 96.
- **D06 texture share 12/28 -> 0/28**: themes' basalt 96 (nerve basalt + girder), membrane rooms chitin walls with
  calm/skin panels, sloping runs alternate panels; the coil (a climbing path: no bands, whole-height panels only)
  gets broad calm/bone/skin/chitin strips (few: each strip corner is also a floor/ceiling face corner, 20 max).
- **D06 lit subjects**: bile seeps down the tongue's and esophagus's walls (liquid wall panels), an ichor seep pool
  in the Liver Lobe, a bile pool in the Gall Bladder beside the black pool.
- **Liquids** (art/liquids_hesper.yml): ichor scale 0.5 -> 0.4, crust 0.3 -> 0.45; bile scale 0.35 -> 0.28, crust
  0.25 -> 0.55 (the lava shader's troughs are red whatever the colour; more scum plates keep the bile from reading as
  flat red-yellow stripes).
- D01+D02 and D03 revisions delegated to two forks of this lane (same scripts and kit).
- **K10 items**: The Swollen (10119) placed over the cathedral's north tar channel in D07 (group 75, above_floor 384,
  leash 1400); `Hesper.onHarvesterGraft` was already defined by KD's D05 agent (evt:w_graft_hook on load: each unbroken
  cradle releases two slot-2 adds, group 81); cask and black-pool events lose their own hints (`title`) in D01-D07 and
  D04/D06 place the stat cask rows (`hh_ichor_cask_<stat>`, the plain row is the drained one); D05 gains its missing
  Black Ichor Pool rim (deco:x_pool_black in the Pool Crossing, drinkFont slot 3 / group 58).

- **D05 (from KD's agent)**: its last playtest (t14, 15:55) passes as built. Texture share 30/69 -> 3/69 over
  (altar steps 46 %; the Bone Stair and the Way only by their stair risers, which the tool counts as wall): basalt
  pier bases, dressed bands 128 -> 176 in the tall themes (galleries stay 128, they are 320 high), calm edges on the
  rib vaults (their upright sides took the chitin wall), split panels, narrow-pier stair panels, crypt panels that
  actually appear (the default 96 pier width ate 160 bays), the core stairs' skin ribs, the entry's pilasters.
  Black Ichor Pool rim added (deco:x_pool_black). Pyre Bridge view: ichor seeps on both landings' far walls (the
  pilaster on the bridge's line) with lights, bone parapets.
- **Room `ambient` is darkness**: higher is darker (the sector's minimum light level; K5 raised it 10 -> 16 to darken
  corners). Chapels 24, apse 10, cloister walks 13, D04 Bone Bridge 12, D06 Liver Lobe 12.
- **D03** (fork): done, sheet kd2-d03.jpg, 8/12 tour views (four new cameras borderline), 0/11 rooms over, playtest
  passes; the slice route fails upstream at step 35 on Kreegfall (pod actors moved from 197-208 to 226-237 in K9's
  16:11 build).

## Results (2026-11-25, 17:50, final)

| Dungeon | Sheet (review/calibration/) | Tour (indoor targets) | Rooms over 45 % | Playtest (rebuilt binaries) |
| --- | --- | --- | --- | --- |
| D01 | kd2-d01.jpg | 18/19 (new flue look-up) | 0/20 | passes (kd2r-d01) |
| D02 | kd2-d02.jpg | 14/14 | 0/17 | passes (kd2r-d02) |
| D03 | kd2-d03.jpg | 8/12 (4 new cameras borderline) | 0/11 | passes, exit lands in Kreegfall (kd2s-d03) |
| D04 | kd2-d04.jpg (g5) | 11/12 (crawler den sat 0.49) | 0/20 (was 13) | passes, exit lands at its Kreegfall door (kd2s-d04) |
| D05 | kd2-d05.jpg (h8) | 24/26 | 3/69 (was 30) | passes (kd2s-d05); H-55 jump test passes (jump/kd2j1) |
| D06 | kd2-d06.jpg (g10) | 12/12 (was 9) | 0/28 (was 12) | passes, exit lands at its Kreegfall door (kd2s-d06) |
| D07 | KD's kd-d07.jpg | 12/12 (g8) | - | passes, exit lands at its Kreegfall door (kd2s-d07) |

- D05's two misses: the live Ward Heart (48.5, mean over 46: the glowing heart is the subject; the camera now stands
  back on the Twelve Steps, the cage no longer fills the frame) and the trophy hall's pool deviation (6.7 vs 7).
- Slice route passes, 180 steps (route/kd2e, 17:50, rebuilt binary): its pods are found by monster row now
  (`damage_actor: {all: true, monster_ids: [...]}`), not by actor index. A run that crosses one of K9's Kreegfall
  rebuilds fails on "outdoor lighting cooked for different geometry" (route/kd2c, kd2d): not a map fault.
- Audit: D01-D03 clean; D04, D05 (three gallery doorway clearances), D06, D07 only warnings from before KD2.

## Engine and tools changes (2026-11-25, opt-in)

- **Lava `tint`** (liquids.yml, indoor lava faces): the lava ramp's troughs and hottest veins in shades of the
  liquid's own colour (fs_indoor_water.sc `lavaTintedColor`, liquid_surface.sh). Plumbing: LiquidTable `lavaTinted`
  (refused on non-lava or terrain liquids), MapAssetLoader texture, IndoorRenderer batch; tinted faces carry water
  vertex liquid value 4 (3 is the mirror): `liquidFromShaderValue(4)` = Lava, vs_water raises 4 like lava. Unset: the
  same value 2 and the same shader expressions as before. Unit test "lava pattern scale, crust and tint are opt-in..."
  (and the liquid/mirror cases: 777 assertions pass). Not pixel-compared against the old binary (it was rebuilt).
  Hesper's bile sets it (art/liquids_hesper.yml): the Gullet's pools read green now.
- **Scenario runner**: `damage_actor` with `all: true` takes `monster_ids: [...]` and/or `name` to hit only those
  actors (ScenarioRunner.cpp runDamageActor, ScenarioYamlLoader keys); the route uses it for the twelve pods.
- **Hesper.FONTS.hall_fount** (hesper_common.lua): the Brood Court fount is an Ember Font with its own day counter;
  D05's `evt:x_fount` has no hint of its own.
- D05: ichor runnels along the Pyre Bridge's parapet feet (not solid) with two low lights; chitin parapets again.
- D04/D06/D07 playtests now end by walking out of the exit and landing at the dungeon's Kreegfall door. Left on
  hh_cinder: only names (D01, D02, D03, D05's neighbour id `exit:cinder`, which already leads to Kreegfall) and
  world.yml's ambience/loading rows for the frozen hh_cinder.odm (K9's).

## Next

1. D04 crawler den saturation 0.49; D01 flue look-up; D03's four borderline cameras and the red wash on its alloy.
2. D05's Bone Stair, the Way and the altar steps: over 45 % only by stair risers counted as wall.

## Requests

## From V-W

- **From V-W (2026-11-25), map hooks:** `Hesper.on*` functions defined in a map's load event are NOT reached by the
  world's Lua (separate Lua states; a scenario's own Lua resets the map's state too). Instead define each hook as an
  ordinary map event with `title: "hook:<name>"` and `trigger: call` in wiring (the body is its `lua` effect; no
  function definition). The world's Lua runs it with `Hesper.callMapHook(name, arg)` (engine `evt.CallMapHook`): right
  after the calling event, in the map's own program. The argument is the named map variable `hh_hook_<name>`. Have
  the hook set a named map variable a playtest can assert. Hook names: `harvester_graft` (D05; moved by V-W: `maps/d05/wings.py` and `wiring.yml`, D05 rebuilt). Example (D05):
  `{id: evt:w_graft_hook, preset: script, trigger: call, title: "hook:harvester_graft", effects: [{lua: "..."}]}`.
