# hh_bile_bloat_claude: the Bile Bloat (Hesper map 1, lane K7b)

Owner: K7b-bloat (sub-agent of lane K7b, `level_generation/projects/hesper_hive/lanes/K7b.md`; brief
`lanes/K7b_brief.md`). Identity `hesper:hh_bile_bloat`, Meshy workspace budget 150 credits.
Lease token `56880bd16b3c4a74a1ab889f04d473f1` (released 2026-11-25; claim again to resume).
Scratch: `output/hesper_hive/K7b/bloat/`.

## Scope

| Model | Route | Descriptors |
| --- | --- | --- |
| `hh_bile_bloat.glb` | NEW body (no old model exists; H-47): Codex HD masters -> Meshy Smart Topology -> own floating rig + procedural clips | `HH Bile Bloat A/B/C` (monsters.yml family `bloats`, block 10110, KD rows), boss skin for "The Swollen" (x2.5) |

Design: concept `concept/art/raw/s01_creatures.png` (crop `source/bloat_concept_crop.png`); plans `maps/d06/PLAN.md`,
`maps/d07/PLAN.md` (levels 55/65/75; drifts at the party, bursts into a poison cloud on death, Body damage in 384).

## State

2026-11-25: **installed, bound and captured.** `export/hh_bile_bloat.glb` (skins `hh_bloat_a/b/c`,
`hh_bloat_swollen`) installed into `output/hesper_hive/root` (source `assets_source/worlds/hesper/models/
hh_bile_bloat.glb`); `binding.yml` binds `HH Bile Bloat A/B/C` (rows 10110-10112) and `HH The Swollen` (no row yet:
`proposal_monsters.yml`). KD's Bile Bloat stand-ins removed from `hh_standins_kd/make_binding.py`; `build.py` merged
the rows. Meshy 15 credits of 150 (Smart Topology 5, 4K paint 10). Lease released at the end of the session.

## Steps (all scripts in `scripts/`; Blender ones through `scripts/bl.sh <script> args`, a 16 GB Hesper slot)

1. **HD masters** (Codex, `references_hd/`, brief `CODEX_BRIEF.md`, 1024 x 1536, sha256 in the progress JSON):
   inputs the concept crop `source/bloat_concept_crop.png` (from `s01_creatures.png`) and the line-up. The primary
   came back with eight tentacles instead of the brief's six (kept: the concept shows seven or eight); 01-04 follow it.
   Gate: same cap / sac / core / tentacles in all five, 03 front left, 04 front right, the back without the core.
2. **Smart Topology** `requests/bloat_st_v1.json` (meshy-t2, 8k): 8,548 tris, main body (sac + tentacles) + 18
   loose chitin plates and spikes on the cap.
3. **Analysis** `analyse.py`: size 1.90 m (claw tips z 0 to spike tips), front -Y, sac sphere fit (centre 1.106 m,
   R 0.597 m), eight tentacles traced from hand-picked claw tips by geodesic paths (the automatic tip finder also
   picked the knuckle rings), `work/analyse.json`.
4. **Rig and clips** `bloat_build.py` (numbers in its docstring), 63 bones: Root > Hover (bob, lean, drift) > Body
   (breathing) > Husk (the bowl and tentacle roots), Shard_1..8 (upper sac in eight sectors), Plate_1..18 (each loose
   plate/spike), Socket_Spit; eight 4-bone tentacle chains under Hover whose roots follow the Body/Husk surface each
   frame (no chain inherits a non-uniform scale, so the glTF TRS export is exact). **Burst split**: faces above
   C.z - 0.4 R not on a tentacle belong to the shards; edges between groups are split, custom normals keep the smooth
   shading. Clips (30 fps): Standing 3.0, Walking 2.0, Running 1.2 (drift lean, trailing tentacles), **Lash** 1.2
   (melee: the two forward tentacles T2/T3 wind up and lash, impact 0.55), **Squirt** 1.1 (ranged: the sac clenches,
   release 0.50 from Socket_Spit; the row has a Body missile attack2), Hit 0.6, Fidget 2.4, **Death** 1.6 (swells to
   x1.28 by 0.30 s, bursts: shards and plates fly out and up, spin, land and shrink to 1 mm by 0.85/1.05 s; the husk
   drops to the floor and flattens to 0.5; tentacles go limp on the floor), Dead 1.0 (the flattened husk with limp
   tentacles; no glow: the emission mask lives only on the shards). Floor rule per tentacle joint every frame.
5. **UVs** `uv.py` (uv_atlas defaults) on the rest mesh, AO reach 0.08 m: atlas 78.6 %, density spread 1.15,
   fragments 0.1 %, stretch p90 1.2 (`uv_gate.py`). NB uv_atlas welds coincident vertices, which re-joined the burst
   seams; `export.py` splits them again from the face attribute `grp` and re-weights (744 mixed triangles -> 0).
6. **Paint** `requests/bloat_paint_v1.json` (meshy-7 4K on our UVs, masters 01/03/02/04) -> `compose.py`: 4K -> 2K
   once, gentle grade, normal/ORM 1K, region mask (R flesh 80 %, G chitin 16 %, B bone 2 %; the core and ember seams
   in no region), emission mask = the painted core blob (hue 28-52, s ~1) plus a weak warm halo, only on shard
   triangles (1.2 % of the atlas); ramps per skin (A the paint darkened; B bruised maroon / plum chitin; C sickly
   olive / green-black chitin; The Swollen crimson / violet-black, ivory bone).
7. **Runtime** `finish.sh` (export.py + runtime.sh): prepare -> LODs 8,548 / 4,273 -> skins -> emission per skin
   (A [.78,.95,.12], B [.42,1,.10], C [.62,1,.38], Swollen [1,.68,.08], pulse .25 / 1.4 s) -> lod_repair far LODs
   (accepted r25_12: LOD2 2,137 tris outline 4.0 % colour 15.0, LOD3 1,061 tris 7.0 % / 12.0). Winding 0 inverted.
8. **Gates**: floor (glb_pose, scale 100): lowest living point -1.8 units (Fidget; tolerance 2.5), Walking/Running
   0.0, corpse -0.4; stretch (`stretch_gate.py`, living clips) p99 1.10-1.26, worst single edge 6.1x (a tentacle root
   in Fidget), burst seams closed in every living clip (0.00 mm); `lod_burst_check.py`: no edge over 0.5 m in
   Death/Dead at any LOD or shadow LOD; viewer `check_viewer.mjs` 36 skin/clip combinations, no console errors.
9. **In-game**: `capture.py bloat --subdir ingame/tiers` (`actor spawn` of rows 10110-10112 by
   `evt.SummonMonstersById`, New Sorpigal and Agar's lab): `review/ingame/tiers_sheet.jpg`; `ingame.py` (model spawn,
   poses scrubbed: Lash, Squirt, the Death swell / burst with `openyamm:fx/impact/toxic_cloud` x3 / fall, Dead;
   screenshot tours pause the world, so the death is scrubbed): `review/ingame/poses_out2_sheet.jpg`,
   `poses_in2_sheet.jpg` (`poses_out/` was shot with the wrong facing and the welded seams, superseded). A live
   desktop input tour (`review/ingame/live_burst/tour.yml`, `debug.menu_input_tour_path`; `model play` loops, so its
   frames land at random clip times) shows the toxic cloud: dark green-grey puffs rising, modest in daylight
   (`review/ingame/live_burst_sheet.jpg`). A greener, wider "bile cloud" would be a new effect id (FX follow-up).
10. **Crawler sheet v2** (extra task for K7b-rework): `capture.py crawler --subdir ingame/v2` stood the acid
    crawlers 430-520 units out (was 165-215) with pitch -0.20..-0.18: bodies clear of the HUD portrait;
    `hh_crawler_claude/review/ingame/sheet_v2.jpg` (shots in `review/ingame/v2/`).

## Resume

Rebuild from the paint: `scripts/bl.sh chain.py bloat_build.py <meshy st glb> work/analyse.json ::: uv.py ...` only
if the rig changes (a new UV run needs a new paint: never re-run an uploaded layout), then `compose.py
bloat_paint_v1`, `slot.sh 16 scripts/finish.sh`, copy the accepted `lod_repair_claude/work/k7b_hh_bile_bloat/
hh_bile_bloat/<chosen>.glb` to `export/hh_bile_bloat.glb`, `lod_burst_check.py`, winding, install, `viewer.py`.

## Requests (for K10)

1. **Poison-cloud burst on death** (plans: "bursts into a poison cloud on death (Body damage in 384)"). Engine facts:
   `actors.yml death_effect` knows only `disintegration`, `explosion` (always the Fireball impact) and `burn`
   (`game/fx/WorldFxSystem.cpp:841-852`, 2132-2139), so the binding keeps no `death_effect`; the model's own Death
   clip bursts. The cloud and the damage need a behaviour plus a map event (the Sin-Harvester precedent: behaviour
   `runEvent` -> `RegisterEvent` in `hesper_common.lua`); no engine change. Effect: the engine library's
   `openyamm:fx/impact/toxic_cloud` (engine package, so it loads on Hesper; green glow + smoke puffs + dust,
   2.8 s; at scale 3 its puffs spread about the 384 reach). Damage: `evt.DamagePlayer(5, 8, n)` (all members, Body;
   `EventRuntime.cpp` luaDamagePlayer, resistances applied by `environmentDamage`).
   - `world/source/directives.yml` `events:` add `bloat_burst: [64131, 64132, 64133, 64134]   # A, B, C, The Swollen`
   - `world/behaviors/bile_bloat.lua` (new):
     ```lua
     -- The Bile Bloats (D06, D07, the Hall; K7b-bloat proposal): the sac bursts into a poison cloud on death.
     -- The model bursts at 0.30 s of its Death clip; the cloud starts with dying. Within 384 the party takes Body
     -- damage through map event 64131.. (hesper_common.lua Hesper.bloatBurst).
     local REACH = 384
     local EVENTS = {[10110] = 64131, [10111] = 64132, [10112] = 64133, [10119] = 64134}
     return Behavior.define{
         version = 1,
         onDeath = function(self, s)
             self:effect('openyamm:fx/impact/toxic_cloud', 3.0, 0.45)
             if self:distanceToParty() <= REACH then
                 self:runEvent(EVENTS[self:monsterId()] or 64131)
             end
         end,
     }
     ```
   - `world/behaviors.yml`: `hesper/bile_bloat: worlds/hesper/behaviors/bile_bloat.lua` and monsters `10110`,
     `10111`, `10112` (and `10119` if The Swollen row lands) -> `hesper/bile_bloat`.
   - `world/events/common/hesper_common.lua`, in `Hesper.registerHooks()`:
     ```lua
     for tier, id in ipairs(events.bloat_burst) do
         RegisterEvent(id, "A Bile Bloat bursts", function()
             Hesper.bloatBurst(tier)
         end)
     end
     ```
     and beside it:
     ```lua
     -- Body damage of a Bile Bloat's burst (A, B, C, The Swollen): about one of its hits (damage curve at L55/65/75,
     -- the boss more); MAW scales it with the same factor as the meteors (H-43).
     Hesper.BLOAT_BURST = {{30, 45}, {36, 54}, {42, 62}, {60, 90}}
     function Hesper.bloatBurst(tier)
         local range = Hesper.BLOAT_BURST[tier] or Hesper.BLOAT_BURST[1]
         local damage = evt.RandomBetween(range[1], range[2])
         if evt.RulesetInfo().id == "maw" then
             damage = math.floor(damage * data().maw.meteor_damage_factor + 0.5)
         end
         evt.DamagePlayer(5, 8, damage)
         evt.StatusText("The Bile Bloat bursts. Choking bile splashes over you!")
     end
     ```
   `onDeath` runs on the frame the actor's HP reaches 0 (`ActorBehaviorRuntime.cpp:1549`: `dead = isDead || hp <= 0`),
   so the cloud starts with the Death clip and covers its burst at 0.30 s.
2. **The Swollen** (boss skin `hh_bloat_swollen`, scale 250, descriptor `HH The Swollen`, already in `binding.yml`):
   a boss row proposal in `proposal_monsters.yml` (id 10119 in the bloats block); the plans place no Swollen yet.
3. KD stand-ins for `HH Bile Bloat A/B/C` are removed from `hh_standins_kd/make_binding.py` by this lane (done when
   the model is installed; see Log).

## Log

- 2026-11-25: masters (Codex, two runs), Smart Topology (5 cr), rig/clips, UVs, 4K paint (10 cr), compose, runtime,
  install, binding, viewer, in-game. First install had welded burst seams (the Death clip stretched sheets between
  shards and husk); fixed in export.py and reinstalled. monsters.yml `bloats`: model note and height/radius edited
  (190/70, B 213/78, C 238/88). KD stand-ins removed from make_binding.py; make_binding.py and build.py re-run.
- 2026-11-25: project created, lease claimed (budget 150). `monsters.yml` already has the `bloats` family (block
  10110, `HH Bile Bloat A/B/C`, KD stand-in `hh_spawn_pod_actor` in `hh_standins_kd/make_binding.py`).

## Tier colours since 2026-11-25 (lane KC, DECISIONS H-77)

The ramps and glow colours of the skins the Hesper game binds are set after export by
`level_generation/projects/hesper_hive/tools/kc_apply.py` (SKINS), which also renormalises the shared HSD body mask
and gives the Pit Lord armour its pl_a/pl_b/pl_c variants. After re-exporting a model listed there, run
`kc_apply.py build <model>` and `kc_apply.py install <model>` instead of installing the export directly, or the
installed tiers fall back to the old red ramps.
