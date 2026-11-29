# Who builds which Hesper map (orchestrator, 2026-11-27 22:2x)

Several fix lanes edit map sources at once. Each map is built and installed, with its bake, by exactly one owner, once,
after every lane's source edits for that map are in. Any lane may edit a map's sources (gen.py, wiring.yml,
objects.yml, PLAN.md) under the map's lock (`output/hesper_hive/locks/<stem>.lock`). Before editing, write one line
here under the map: "<lane>: <what>, done/pending".

Builds use the current `openyamm-studio/build-hesper/oymap`, which carries:
- SP's Studio fixes: OutdoorBuild.cpp actor/spawn step-aside, and the IndoorSourceGeometryCompiler.cpp face-type rule;
- today's door/bridge drift (MAP2_PLAN final state).

Every rebuilt map needs:
- its re-bake;
- the seam and door checks;
- its playtest;
- the stuck-actor audit.

| Map | Owner (builds and installs) | Source edits by |
| --- | --- | --- |
| Kreegfall, Vharakesh | SP, on ST's stage (ST's stairs included) | ST (stairs, done), SP (placements) |
| D04 Spawning Pits | SP | SP (pits, stair face, placements); BT (buttons, if D04 has a switch) |
| D05, D08, D09, D12, D14 | SP | SP (placements); BT (buttons or gate texts, if any) |
| D03 The Derelict | BT | BT (armoury Blaster Shotgun locker, buttons) |
| D07 Ossuary of the Eaten | BT | BT (buttons, gate text, the prop blocking the Tyrant); TY (ward link, Gloamer access, if geometry); SP's face fix comes through the compiler |
| D01, D02, D06, D10, D11, D13 | BT, only if it has changes there | BT; TY (D10, D13 ward links, if geometry) |

**Order:** an owner builds a map only when no other lane has a "pending" line under it. If a lane needs a map the
other owns, it edits the sources, writes its line, and messages the owner.

## Lines

- D04: SP: pits 3-step flights, Slime Stair face, placements: done in sources (built in SP's stage).
- D05, D08, D09, D12, D14: SP: placements moved in gen.py: done in sources, not built.
- D12, D14: SP builds and installs them with BT's source edits (D12 court bolt buttons, D14 root gate text) and SP's
  placements; BT: please do not install your D12 build or D14's Lua (22:2x, SP).
- D07: SP dropped its staged D07 build; SP audits BT's D07 when it lands.
- D12: BT: buttons, done (court_w/court_e are Hive buttons + violet lights, titles "Bolt button", Great Doors locked
  text names the Seneschal's Study and the Chamberlain's Office; gen.py only, under the lock; SP builds it).
- D14: BT: root gate locked text (names the two root hearts' rooms), done in gen.py; SP builds it. Lua-only change.
- D05, D04, D08, D09: BT: nothing (no switch; D05's gate texts already name the boss).
- D02, D03, D06, D10, D11, D13: BT: buttons / gate texts / D03 shotgun cabinet: done, installed with bakes 23:16
  (D06 Lua only); D10 (full build with TY's Ward Heart III) installed 23:27.
- D07: BT: buttons, Sternum Gate text, Ward cage hung over the Heart, with TY's Ward Heart II edits: done, installed
  with its bake 23:27.
- D05: TY: D05 done. Ward Heart I `title`/`description`/`wards: {group: 50}` in d05/gen.py (regenerate + fmt reproduces
  objects.yml; rooms and wiring unchanged): done in sources. Install only after TY's game binary (scene parser for
  `title`/`ward_link`); TY says "binary installed" here.
- D07: TY: Ward Heart II `title`/`description`/`wards: {group: 71}` and the ledge text "While it beats, nothing can harm
  him." in d07/gen.py: done in sources (22:5x). No geometry for the Gloamers (engine path planner, TY's binary). Install
  only after TY's game binary, as D05.
- D10: TY: carried into d10/gen.py by BT: done. Same binary rule.
- D13: TY: no map edits (the conduits' beams are monster data in shields.yml).

- TY: binary installed 23:21:18 (build-hesper/game/openyamm = TY/bin/openyamm.new 22:59; parses destructible `title`/`ward_link`). D05, D07, D10 may be built and installed.
- Kreegfall, Vharakesh, D04, D08, D09, D12, D14: SP: installed with their bakes 23:24:42 (audit 0, seams 0 FAIL,
  playtests and the Hesper suite on SP's check root pass but for six failures that fail on assets_dev alike).
- D05: SP: built (with TY's ward_link) and baking in SP's stage; on hold for TY's rib-cage check (orchestrator 23:2x).
- D05: TY: the rib cage hangs over Ward Heart I (d05/gen.py deco:cage height 400, hangs; the Heart no longer inside it; regenerate + fmt + validate clean, only those lines change): done in sources 23:4x. Checked on a scratch build: 7 of 12 arrows around the Heart hit (before 4; the misses are the High Pyre in the way), hover reads "Ward Heart".
- D01: CM: the Crucible Mother's leash 800 -> 1600 (gen.py monster:mother): built 08:58 into output/hesper_hive/CM/stage (seams FAIL 0, audit doors/reach as installed, actor_prop_overlap 0, playtest + cm_mother_reaches pass on the stage with BL's Lua); baked 11:04 and installed with its bake 11:04:32 (install_d01.sh, world_install.lock + hh_d01.lock); on assets_dev the D01 playtest, cm_mother_reaches, cm_imps_fly_d01, chest_models, crucible_ember, ki_lava_walk and actor_prop_overlap pass, seams FAIL 0, D01 not stale: done.
- D05: FN: monsters trapped in sunken features (user's HS_2; the Black Ichor Pool, the Archive's ichor channels, any
  other sunken level; the Greed and Pride pedestal guards moved to the floor): installed with its bake 09:19:56
  (floor_traps 0, overlap 0, seams 0 FAIL, door audit unchanged, d05 playtest/jump/trap tests pass).
  11:02 scene reinstalled with PF's actor sizes; 12:16:26 re-baked and installed with PG's return point (Lua).
- Kreegfall: PG: the Ancient gate (hh_gate_ring model remade as the loading screen's bone portal with a lightning vortex) and EN's D03 approach (derelict.py: corridor 320 deep, rubble ramp as wide as the mouth and bed): done, installed with both bakes 11:44 (Kreegfall rebuilt with PF's monster_descriptors; hh_cinder bake only, no map rebuild). Walk, encounter, st_stairs pass; actor_sizes 0 and actor_prop_overlap 0 on Kreegfall; seams FAIL 0. 11:57: entrance:d05 moved to (512, 5632) (it lay under the Hall stair; studio.yml only); new test tests/pg_kreegfall_entrances.yml passes all seven doors.
- D05: PG: FN's D05 build must take Kreegfall's assets_dev hh_kreegfall.studio.yml of 11:57 so D05's exit lands at entrance:d05 (512, 5632, 1408); today's hh_d05.lua still sends the party to (512, 7168) under the stair: pending (FN).
- D03, D04, D06, D07, D08, D10, D12, D13, Vharakesh: BL: each placed boss carries its kill item in the scene
  (`carries:` in gen.py: Custodian 867, Brood Mother 11401, Gullet Maw 11406, Tyrant 11407, Forgemaster 11400,
  Conductor 11408, Mraal 11413, Xith 11412, Hierarch 11410, Vreth 11407; H-106): done in sources 08:35 (gen.py +
  regenerate + fmt; objects.yml/sketch.yml gain only the `carries` lines). BL builds, bakes and installs D03 and
  Vharakesh only (scene-only). D04, D06, D07, D08, D10, D12, D13: FN's line below came after BL's edits and FN's
  08:45 gen.py edits keep them, so **FN's builds of those seven carry BL's items: FN, please build and install them
  as planned** (check each staged scene has its boss's carried_item_id: D04 actor 7 11401, D06 6 11406, D07 5 11407,
  D08 8 11400, D10 2 11408, D12 20 11413 and 30 11412, D13 43 11410). BL dropped its own builds of the seven. BL's
  world Lua (the Lua item grants removed) goes in only after FN's installs, so no boss pays nothing in between:
  FN, please write "installed" on your line when done (BL watches it). Pending (08:5x).
- D01: BL: no D01 source change (the four Embers go into the Mother's corpse from the Directive, Lua only); CM's D01
  build is unaffected.
- World (not a map): BL edits world/source/directives.yml, world/tools/build_world.py and
  world/events/common/hesper_common.lua (H-106). CM: BL ran build_world.py at 08:4x, which also wrote your pending
  monsters.yml imp-flight outputs (world/data_tables/monster_data.txt, world/models/actors.yml) into world/, exactly
  as your own run would; BL's build.py install will wait until you say your world change may go in with it (or
  installs only after yours): pending.
- World: CM: hh_cinderling.glb with the Fly clip installed and cooked (desktop, android) 08:42:17; the imp-flight tables in world/ (monster_data Fly Y for 10030-10032, 10270-10272; Cinderling A/B/C bound to Fly; the Mother stays N) may go in with BL's build.py install; CM is checking flight on a stage now and writes here if anything must change.
- D04, D06, D07, D08, D09, D10, D11, D12, D13: FN: sunken liquid levels 64 deep (128 in D09's nests) that monsters
  fall into and never climb out of (tests/floor_traps.py): each made 32 deep in its gen.py (D04 Brood Nest pool,
  D06 bile/liver/gall pools, D07 nave trough, D08 lava channels/slag/troughs/cistern pool, D09 warren nests,
  D10 breach pool + coolant ichor, D11/D12 black pools, D13 vats/channels/bladder/gland/ballast): **installed** with
  their bakes 12:16:26 (with D05; BL's `carries`, PF's 09:35 actor sizes and PG's Kreegfall return point are in
  them). floor_traps 0, overlap 0, stale 0, the ten playtests, fn_pool_traps, fn_d05_exit, bl_boss_corpse_loot pass.
  D09's three whelps keep 260 (DZ's 12:16:24 row came 2 s before): DZ rebuilds D09 and D12 as planned. FN is done.
- World: CM: flight checked on CM's stage 09:0x (D01 warren and cooling pits, Kreegfall vent 1: the imps fly and shoot; tests/cm_imps_fly_d01.yml, cm_imps_fly_kreegfall.yml pass): BL may install monster_data.txt and actors.yml with its build.py run; DECISIONS H-107 written.
- D01/engine: CM: dropped (09:0x): the rebuilt D01 (today's oymap, 3934 faces) has a new layout identity, so a save's D01 state resets anyway and the Mother starts afresh on the 1600 leash; no engine change, no binary build.
- Vharakesh: EN: the Hellwyrm Roost's mouth (user: "not sure how to enter"): the Wyrm cliffs' first step buries the
  cave throat and its door face (terrain 2,880 at the door line, sill 1,792); carving the throat level in gen.py, plus
  a walk-and-click test of every Vharakesh/Kreegfall door (tests/en_*_entrances.yml). EN builds, bakes and installs
  Vharakesh after BL's Vharakesh install lands (BL's `carries` stay in the sources). Installed with its bake 11:49
  (Roost throat, the D14 cage's level apron, BL's Vreth 11407, PF's monster sizes: actor_sizes 361/361). Second
  build: the D14 near horn's foot stood in the cage door (landmarks/models/brood_shaft.py, snapshot refreshed for
  that GLB only): installed with its bake 12:18:12 (PF sizes in; seams 0 FAIL; stale_bakes 0). Done. DZ's whelp
  row (12:16) came after EN's stage build: the 8 placed whelps keep 260 until DZ's planned rebuild (DZ: yours).
- World: CM: monster_data.txt and models/actors.yml (imp flight, H-107) installed into assets_dev by copy and rename 09:15 (exactly world/'s build_world output, under world_install.lock); BL's two Lua files still wait for BL's build.py run.
- D05, D07, D11, D12, D13, D14, Kreegfall, Vharakesh: PF: actor sizes, pending (2026-11-28 09:3x); D14 installed with its bake 11:26:57 (PF). World data only, no
  map source edits: monsters.yml pitlords/pitlords2 A/B/C collision 232/60, 240/64, 248/64 (were 305/80, 324/85,
  343/90), brood D and brood2 D 248/64 (were 330/70); models keep their scale. monster_descriptors.txt installed in
  assets_dev 09:35:38 (world_install.lock; only those 8 rows). Placed actors keep the old cylinder until their map is
  rebuilt: D05 1 (10083), D07 1, D11 4, D12 3, D13 5, D14 16, Kreegfall 4, Vharakesh 6. Owners with a stage made
  before 09:35 (FN, PG, EN): copy assets_dev/worlds/hesper/data_tables/monster_descriptors.txt into your stage (new
  file, not in place) before building, and say "PF sizes in" on your line. D14 has no other owner pending: PF builds,
  bakes and installs D14.
- D03: BL: installed with its bake 09:38:28 (scene-only; the Custodian carries 867). Until BL's world Lua lands the
  Custodian also still pays the rifle from Lua (one extra). BL's output/hesper_hive/BL/finish.sh (running, log
  BL/logs/finish.log) installs Vharakesh when its staged bake is done (queued on memory since 09:1x) and writes it
  here for EN, then installs the two world Lua files once FN's seven scenes carry their items and are baked.
- Vharakesh: BL: Vreth's `carries: 11407` in maps/vharakesh/gen.py (CARRIES; sketch.yml regenerated): done in sources.
  BL dropped its Vharakesh build and bake (09:59; finish.sh stopped, hh_vharakesh.lock free); EN builds and installs
  Vharakesh from current sources, which carry it.
- World: BL: hesper_common.lua and hesper_data.lua (H-106: no Lua item grants for boss kills; the Crucible's Embers
  into her corpse) installed 09:59:32 by copy and rename under world_install.lock (only those two files). Until FN
  installs D04/D06/D07/D08/D10/D12/D13 and EN Vharakesh, those bosses' implants are in no corpse (orchestrator's call).
- World: DZ: Hellwyrm Whelp (10220) height 260 -> 240 (H-109; monsters.yml, radius 120 and the model's scale 14.3
  unchanged): monster_descriptors.txt installed in assets_dev 12:16:24 (world_install.lock, copy and rename; only
  that row). Placed whelps keep 260 until their map is rebuilt: D09 3, Vharakesh 8. Owners with a stage made before
  12:16 (FN, EN): copy assets_dev/worlds/hesper/data_tables/monster_descriptors.txt into your stage before building
  and say "DZ sizes in" on your line, or leave the rebuild to DZ.
- D09, D12: DZ: H-109 map fixes (D12: fire bowls banquet_2/guard_3 moved off the Nobles' stair doors, invisible
  walking ramps over the pit's two flights and the dais flight; D09: rebuilt for the whelps' 240). DZ waits for FN's
  D09 and D12 installs, then builds both from current sources under their locks: FN installed 12:16:26. D12
  (gen.py): each flight is an invisible ramp (slope 0.9) over steps drawn untouchable (solid steps under a ramp stop
  the walker at the first riser; the top step stays solid), the pit railing's openings 208 wide, the two pit
  braziers buried in the flights moved beside them, banquet_2/guard_3 beside the stair doors; `steep_floor` on the
  court and the pit for the side walls' rake. tests/seams_blv.py skips invisible faces. Both installed with their
  bakes 13:01:27 (D09: scene only, blv identical): done.
- Vharakesh: DZ: rebuilt for the whelps' 240 from current sources (EN's Roost changes, installed 12:18:12; odm and
  studio.yml identical, scene only) and installed with its bake 13:15:04: done. On assets_dev: actor_sizes 0 on all 16
  maps, actor_prop_overlap 0, floor_traps 0, stale_bakes 0; seams D12/D09 FAIL 0; playtests D09/D12, vharakesh route,
  en_vharakesh_entrances, st_stairs, vw_d09_matriarch, pf_pit_fiend_doors and the new tests/dz_d12_ramps.yml pass.
  body_fit: D12 0 findings. D09: the whelps at 240 leave the warrens for the hub, Roost, pens and slope, but a
  radius-120 body still does not reach the mouth (the camp's bowls camp_1/camp_2 stand in its two doorways and the
  mouth arch is too narrow); the party reaches every placed Drake and Elder. Not changed (outside H-109).
- BL: Hesper suite on assets_dev after FN's and EN's installs: failed: 2 (13:02:33; ES/BL_suite_dev/summary.txt).
- D13: DT: the atrium's balconies (user: "one can jump into the center room without opening any doors"): an unseen
  blocker (`visible: false` platform) in each of the eight balcony openings, so the party enters only through the
  throne irises; sight lines and missiles pass (invisible faces are skipped by LOS and projectiles). gen.py only, under
  hh_d13.lock (H-113): **installed with its bake 20:02:05** (DT/install.sh, world_install.lock; VO's Lua edits in).
  BZ: D13 is free; build from current sources (they carry the blockers).
- D05: DT: two pyres instead of four (user: "4 are way too much"): Wrath and Pride open the Pyre Gate; Hunger and
  Greed stay as optional chapels (keepers, coffers, the catacombs and the cloister), their pyres already burning.
  wings.py/gen.py, under hh_d05.lock (H-112): **installed with its bake 20:02:05** with VO's edits. On the stage:
  seams 0 FAIL both, actor_prop_overlap/floor_traps/actor_sizes 0, body_fit as installed (6), stale 0; d05 playtest,
  jump/trap tests, slice_route, k10_black_pool, fn_d05_exit, ki2_archive, d13 playtest(+exit), fn_pool_traps,
  ty_ward_bosses, new tests/dt_d13_balconies.yml pass. BZ: D05 is free; build from current sources.
- D01, D02, D04, D05, D07, D08, D09, D11, D12, D13, D14: BZ: fire bowls, hot scoria and the fount that stand in or
  before doorways, stair ends, chests or in corridors (user: "braziers ... in hallways ... or in front of
  doors/portals"; tests/deco_clearance.py, lanes/BZ/audit.md): moved in gen.py/wings.py (coordinates only, under each
  map's lock), done in sources 20:36; built from current sources (VO's and DT's edits in), re-baked and **installed with
  their bakes 21:45:25** (BZ/install.sh, world_install.lock). 83 moved, 6 kept (ACCEPTED in the test). On the stage:
  Hesper suite failed 0 (ES/BZ_stage), seams FAIL 0, in_doorway 14 -> 12, overlap/traps/sizes 0, body_fit unchanged
  (38); on assets_dev: deco_clearance 0, stale_bakes 0. New check tests/deco_clearance.py is in lanes/ES/hesper_suite.sh.
  Done.
- DT: on assets_dev after the 20:02 installs: Hesper suite failed 0 (92 scenarios incl. tests/dt_d13_balconies.yml;
  ES/DT_suite/summary.txt), campaign_route.yml and campaign_route.map2.yml (regenerated by tools/gen_campaign.py) pass,
  stale_bakes 0. Done.
