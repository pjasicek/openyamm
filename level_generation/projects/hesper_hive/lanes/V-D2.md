# Lane V-D2: map-2 dungeons D12 The Forsaken Palace, D13 The Hive-Ship (L), D14 The Brood Throne (L)

Owner: a Claude agent of the map-2 program (MAP2_PLAN.md). Builds each dungeon from lane K3b's plan
(`maps/<key>/PLAN.md`, `plan.py`) to "playable and looks like its paintings" with KD's kit (`maps/kit.py`) and
scripts (`output/hesper_hive/KD/`: cycle.sh, capture.sh, playtest.sh, rebuild.sh). Rules: MAP1_PLAN.md, MAP2_PLAN.md,
H-72..H-76, H-79 (the finale), KD/KD2/K5 look rules (MM6 Hive pattern, no texture over ~45 % of a room's walls,
a lit subject in every view, room `ambient` is darkness, stair risers count as wall, opt-in liquid scale/crust/tint).

## State

09:45 (lane VD3): the tails of this lane (D12-D14) are finished in lanes/VD3.md (final table there).

2026-11-25 (start): plans, decisions, KD/KD2/K5, CALIBRATION read; engine check on `blink` done (below).
Order: shared setup (map rows, bake profiles, stand-in picker) -> D12 here; D13 and D14 in two forks of this lane
(same kit and scripts, labels `v13*`, `v14*`).

## Engine check: can a blink land past a closed door? (D12's duels)

No. `IndoorWorldRuntime::blinkMapActor` -> `checkMapActorSpot` (game/indoor/IndoorWorldRuntime.cpp ~14990-15150):
a candidate needs a floor within `max_height_change` of the noble's own floor, headroom, no wall contact, no
decoration/actor/party overlap, and **a combat line of sight from the noble's centre to the spot's centre**
(`hasIndoorCombatLineOfSight` -> portal trace + `indoorSegmentBlockedByCombatFace`). The face test runs on
`buildIndoorMechanismAdjustedVertices` (doors at their current position) and skips only portals, Invisible faces and
untouchable decoration colliders, so a closed door leaf (a visible, solid face) blocks every spot behind it. What a
build must respect: (1) a grille or screen that should hold a blink must be a visible solid face, never an
`Invisible`/untouchable one; (2) open doorways do let it through, so the court's Great Doors and the treasury screen
must be shut while a duel runs (the plan does that); (3) candidates are 384-768 from the noble, so only openings
within 768 of the fight matter. Built this way: the court's lava "niches" are lava wall panels in the court's own
walls (no niche sectors at all), so there is nothing behind a grille to land in.

## Done

- **Shared:** bake profiles d12-d14 (`INDOOR_PROFILES.update`, after V-D1's); V-D2 stand-ins in `maps/map2_rows.py`;
  `level_generation/creatures/hh_standins_map2/make_binding.py` (every map-2 descriptor gets a map-1 body until
  V-C1/V-C2 install theirs; STATUS.md); `maps/tiling.py` (MAP2_PLAN "Tiling and seams": each wall, panel and band gets
  its own whole-tile scale, framed panels no count fits get one stretched picture; `fit_rooms(data, clear=...)`,
  `report(data)`). Provisional map rows 9222-9224 were replaced by V-W's.
- **D12** `maps/d12/{gen.py, project.yml, tour.yml, playtest.yml, atmosphere.yml}`: 24 rooms, about 10.4k faces.
  Rounds: v12-1 (8/13 tour views), paint-overs output/hesper_hive/KD/paint/d12/ (court, bridge, pit; Codex),
  v12-3 (10/13: court, dais, treasury, petitions pass); v12-4 running with the paint-over changes (dark chitin
  triangle floors instead of the orange obsidian, red-backed taller horn thrones with throne lights, calm membrane
  bays with red banners only between the lava arches, an ash pit floor with a bone rail on tusk posts, darker court
  and bridge corners, the bridge's fire bowls moved off the bridge). Texture share (v12-3): 6/24 rooms over 45 %
  (bridge, pit, oubliette, Xith, two stairs), fixed in v12-4's gen (chasm bands, chitin pit walls, stair strips).
  Playtest p12-4 passed steps 1-76 of 109 (bridge, both wings, levers 1 of 2 / 2 of 2 opening the Great Doors,
  the venom closet and gunroom secrets, the undercroft, Mraal's beasts, the den, the oubliette); step 77 was a
  timing check (the 512-high Great Doors still "closing" 2 s after the challenge), fixed.
- Seams (tests/seams_blv.py, v12-2 with my old tiling pass): 1037 FAIL phase/special, 1803 partial run ends, 1980
  mid-pattern joins. tiling.fit_rooms is no longer used (rescaled faces read as phase failures); D12 is rebuilt on
  lane KT's kit fix when lanes/KT.md says it is in.

## Results

### D12 The Forsaken Palace (lead): done (v12-13 on KT's 02:08 kit, 2026-11-26)

- Sheet `output/hesper_hive/review/calibration/vd2-d12.jpg` (paintings d12_a/b/c and the court's paint-over beside
  their cameras, then all 13 tour views). Tour v12-13: **13/13 views pass** the indoor targets. Texture share **0/24 rooms over 45 %**. Paint-overs output/hesper_hive/KD/paint/d12/.
- Seams (tests/seams_blv.py on KT's kit of 00:18): **FAIL 0**, part-tile ends 0 (+76 allowed in
  maps/d12/seams_allow.yml: thrones, desks, hipped vault sides, n-gon oculus sides, stair risers, the vault leaf's
  lintel), mid-pattern joins 0. `oymap audit`: no in_doorway (the stair fire bowls moved off the doorways). Close-ups
  of all 15 doors/leaves and the exit: output/hesper_hive/VD2/closeups/v12-6/d12/ (jaw doors whole, courses continue).
- Playtest `maps/d12/playtest.yml` (112 steps) **passes** (p12-10 and again on the final build p12-11, output/hesper_hive/KD/playtest/p12-11/d12/run.log):
  bridge and its Pit Lords, both wings, levers "1 of 2"/"2 of 2" opening the Great Doors, the three secrets and 15
  chests, the undercroft, Mraal's beasts, den, oubliette, the three duels in turn (doors shut and the next lord
  revealed on each challenge, reopened on each death, the treasury screen sinking after Xith), treasury and Crown
  Vault, the exit landing on Vharakesh's entrance:d12.
- Look gaps left: the thrones read as narrow red cushions on dark backs (horns lost in shadow); the dais face is a
  large gilt band from the floor camera; the lava-lit floor is busier than the painting's mirror.
- Stand-ins: Lady Ssekh, Lord Mraal, Lord Xith (V-C2 in progress); Nobles, Lancers, Harrowers are V-C2's real models.

## Stand-ins (also in STATUS.md)

## Open items

- Blocker seen 21:50 (fixed by V-AU/orchestrator 21:27-22:10): the root's world.yml ambience form did not parse with
  the old build-hesper binary; every bake and game run failed.

## Requests

- **V-W:** map rows 9222-9224 were added by V-D2 to `world/source/maps.yml` with stand-in slot families (marked
  `V-D2`): replace the slot families with your map-2 rows when they land. D14 `refill_days: 0` (H-79: never refills).
  Monster rows the maps place (MAP2_CREATURES.md ids): Noble A-C, Ssekh/Mraal/Xith, Lancer A-C, Harrower A-C,
  Bulwark C, Throne Conduit B, Hierarch, Egg Cluster B, Hive Queen, map-2 tiers of Pit Lord/Brood/Gloamer/Bloat.
  Until a row exists in the root the generators place a map-1 stand-in (maps/map2_rows.py `row()`, V-D1's helper, logs which).
- **V-W (D14, H-79):** `world/behaviors/hive_queen.lua` for 10239: `suspendShield()` on load (phase 1, no shield),
  at 0.7 `restoreShield()` (the Ward-grade shield linked to the four sacs, groups 110-113 / row 10101, all-or-nothing)
  and call `Hesper.onQueenPhase(2)`; at 0.35 haste (`setSpeed`), reach 700, and `Hesper.onQueenPhase(3)`.
  `Hesper.queenDead()` (D14's `evt:queen_done` calls it when defined, after the cinematic; it should complete End the
  Brood, pay the Queen's Eye, and kill only the throne room's hive monsters). The map sets 120060 and 120044 itself.
- **V-AU (D14):** placeholders in `cinematic:queen_dies` cues: the Queen's death scream (hh_pyregog_death),
  cracking roots (hh_pod_death x2), rumble (hh_amb_crucible), finale sting (hh_lantern_ward1).
- **V-O (H-79), current (V-O's numbers, 2026-11-25):** D14's `exit:vharakesh` (the lift cage, and the Ascent Root
  after the Queen) names `entrance:d14` of hh_vharakesh.odm: cell (114, 44), (17408, 18432, 1472), facing west (the
  one-time crater shot is V-O's); the cage at (116, 44) is sealed from outside until Kill the Ship (V-O's hook).
  D13 `entrance:d13` (104, 57), (12288, 11776, 1536), south; D12 `entrance:d12` (112, 32), (16384, 24576, 2560), west.
- (superseded) **V-O (H-79):** the Ascent Root (D14 `exit:crater`, after the Queen) and D14's lift cage both land at the Descent
  shaft in the caldera's north-east, cell (120, 44): named arrival `entrance:d14` in hh_vharakesh's Studio project,
  at the shaft's west lip facing **west** (toward the dead Hive-Ship in the crater, cell (104, 46)). The one-time 8 s
  crater shot plays there on the first load with QBit 120060 set (your map-local bit). D13's door: `entrance:d13`
  at the bow tear, cell (104, 53), facing north into the crater is the party's back to the ship (arrival faces
  south, away from the door). D12's door: `entrance:d12` at the palace portico, cell (114, 32), facing west.
- **From V-W (2026-11-25), map hooks:** `Hesper.on*` functions defined in a map's load event are NOT reached by the
  world's Lua (separate Lua states; a scenario's own Lua resets the map's state too). Instead define each hook as an
  ordinary map event with `title: "hook:<name>"` and `trigger: call` in wiring (the body is its `lua` effect; no
  function definition). The world's Lua runs it with `Hesper.callMapHook(name, arg)` (engine `evt.CallMapHook`): right
  after the calling event, in the map's own program. The argument is the named map variable `hh_hook_<name>`. Have
  the hook set a named map variable a playtest can assert. Hook names: `hierarch_falter` (D13), `queen_phase` (D14; `hh_hook_queen_phase` = 2 or 3). Example (D05):
  `{id: evt:w_graft_hook, preset: script, trigger: call, title: "hook:harvester_graft", effects: [{lua: "..."}]}`.

- **From V-W (2026-11-26), D14 Queen phases:** the chain did fire (behaviour -> Hesper.queenPhase -> the hook); the hook wrote the *named* variable `evt.SetMapVar("queen_phase")`, which is not the wiring-declared `queen_phase` (MapVar 6) the map's events and the test read. Fixed in gen.py `PHASE_LUA` and wiring.yml with `MapVar("queen_phase")` (the build numbers declared names in Lua); D14 rebuilt; `tests/vw_d14_queen.yml` passes (phase 2 at 68 %, 3 at 33 %). The same mix-up stands in D14's `in_tar`, `in_lava`, `sacs`, `wave` Lua (evt.Get/SetMapVar by name next to `map_var:` conditions on the declared ones): use `MapVar("name")` for declared variables, `evt.Get/SetMapVar` only for Lua-only names. Lua-only named map vars (hh_hook_*) are saved with the map (EventRuntimeState namedMapVars), so they need no id. `oymap` in openyamm-studio/build-hesper rebuilt: evt.CallMapHook and evt.GetMapActorHp are known to its audit (the list comes from EventRuntime.cpp, no Studio source change).

## Work split and contracts (2026-11-25)

- D12: the lane lead. D13: fork "vd2-d13". D14: fork "vd2-d14". Each keeps its own section below (targeted edits only).
- Labels: cycle/capture `v12-<n>`, `v13-<n>`, `v14-<n>`; playtests `p12-<n>` etc.; sheets
  `output/hesper_hive/review/calibration/vd2-<key>.jpg`; paint-overs `output/hesper_hive/VD2/paint/<key>/`.
- Monster rows: `maps/map2_rows.py` `row(...)` (V-D1's; V-D2 stand-ins added to STANDINS).
- Neighbours: D12 `exit:vharakesh` -> hh_vharakesh.odm arrival `entrance:d12`; D13 `exit:vharakesh` -> `entrance:d13`,
  D13 `exit:d14` (Descent Mouth) -> hh_d14.blv arrival `entrance:from_d13` (Reactor Breach, (0, -6100, 0), north);
  D14 `exit:d13` (the Breach funnel) -> hh_d13.blv arrival `entrance:from_d14` (Descent Mouth, facing west),
  D14 `exit:vharakesh` (lift cage, and the Ascent Root after the Queen) -> `entrance:d14`.
- build-hesper: never rebuild without writing it here first; wait `while pgrep -x cmake >/dev/null; do sleep 5; done`.

## D13 (fork vd2-d13)

- 2026-11-25: started; reading plan.py, D05 (nave galleries, movers, cinematics) and D04 (egg hatch) for patterns.
- gen.py written (imports plan.py's rooms and links), `oymap validate` clean; plan.yml lists the rooms as spaces so
  the arrival `entrance:from_d14` (Descent Mouth, facing west) can exist. Studio finding: a raised `level` (the dais)
  with blocks on it beside sunken levels (the pits) failed "the region cannot be cut"; the dais is a platform now.
  First build: 7365 outlines > the BLV's 7000 (corridor ribs and causeway tusks trimmed); built 65 rooms,
  19,962 faces, 83 portals, installed 20:57. tiling.fit_rooms tried and removed again (the lead: KT fixes tiling in
  the kit; rebuild on it when lanes/KT.md says so). playtest_gen.py writes playtest.yml (226 steps) from ids.lock. Cycle script
  output/hesper_hive/VD2/cycle.sh (KD's with V-D1's bake wrapper). Running v13-4 (build, bake, tour capture).
  Arrival from D13 into D14 uses D14's `start` until D14's plan.yml lists `entrance:from_d13`.
- v13-4 (21:42): built, baked, 18 tour views, 9/18 pass the indoor targets (contact sheet
  output/hesper_hive/VD2/v13-4-d13.jpg); seams_blv.py: FAIL 1265, part-tile ends 3560, mid joins 2731 (pre-KT kit);
  texture share 6/65 over 45 % (crack, descent, three stairs, lift: fixed in gen.py since). Fixes queued for v13-5:
  the Crack's ichor fall and pool, the Descent's glowing seams, keel/nursery/incubator lights, cameras. Codex
  paint-overs running for the corridor, Bio-forge and Crack (output/hesper_hive/KD/paint/d13/).
- Playtest: p13-1..p13-4 fixed step by step (bow plate fires; close_dialogs on walks; door clicks only when shut;
  the exit to Vharakesh lands on V-O's entrance:d13 only after a rebuild resolves the arrival).
- Paint-overs done (KD/paint/d13: corridor, Bio-forge, Crack); built toward them: the Crack's sky tear widened over
  most of its roof, an ichor fall and a lava line along the north wall's foot.
- v13-5/v13-6: regenerated on lane KT's kit (seam pass in common.dump); atrium infill in girder frames, keel piers
  chitin only. tests/seams_blv.py hh_d13.blv: FAIL 0, part-tile ends 71 (+206 allowed), mid-pattern joins 80
  (+11 allowed); maps/d13/seams_allow.yml lists the geometry-driven ones (octagon atrium, pool/vat rims, dais and
  bulb sides, raking ribs and ramp strips) with reasons; the rest are the kit's (KT). A root-wide load failure
  (implant 11405) stopped the v13-5 bake; KI fixed it. v13-6 bake + capture: 12/18 tour views pass (v13-6-d13.jpg); sheet output/hesper_hive/review/calibration/vd2-d13.jpg (four
  paintings and three paint-overs against their cameras).
- V-W's hooks used: the falter is wiring event `hook:hierarch_falter` (sets map var falter); the Noble summons are the
  Hierarch's own behaviour (hierarch.lua, cap 4), the map's 15 s summon timer is gone. Playtest p13-7 reached step 137
  of 228 (deck 1 and deck 2 incl. conduits I-II and four secrets); the sphincter step is now deterministic.
- Bio-forge built toward its paint-over: a lava ring round the anvil, sinew cables, a crescent hammer (two horn tips).
- v13-8/v13-9: on KT's framed kit. v13-9: 16/18 tour views pass the indoor targets (VD2/v13-9-d13.jpg); seams FAIL 0,
  ends 50 (+149 allowed), joins 26 (+11 allowed); 74 close-ups of every door and special piece
  (output/hesper_hive/VD2/closeups/v13-9/d13/): irises whole and centred, frames on the grid. Playtest p13-9 reached
  step 186 of 233: all four conduits count "n of 4", both throne irises open on the fourth, the drop and the Sinew
  Lift work; it stopped at the reactor-immunity console check (now expect_refusal).
- Audit (oymap audit): fixed the doorway chest (Lancer Barracks), the lift's top stop (a second lever beside the
  barracks iris; both levers toggle) and a never-set map var. Left: V-W's global events 641xx unbound (as on map 1),
  and `evt.CallMapHook is not a function of the game` in the audit's script check (V-W's new engine call is unknown to
  oymap's checker: request to V-W/KT).
- v13-10, v13-11 (final, 01:15): sheet output/hesper_hive/review/calibration/vd2-d13.jpg (paintings d13_a/c/d/e and
  the three paint-overs against their cameras, then all tour views); 17/18 tour views pass the indoor targets
  (galleries mean 25.7 vs 26); texture share 5/65 rooms over 45 % (the three stairs 58 % dressed basalt, counted by
  their risers; the Sinew Lift 53 % skin; the Descent 45 %); seams_blv FAIL 0, ends 57 (+171 allowed), joins 40
  (+12 allowed); audit 0 in_doorway, 0 errors (14 warnings: V-W's global 641xx events, iris squash info);
  75 close-ups (VD2/closeups/v13-11/d13). Exit scenario (playtest_exit.yml) passes: lands on V-O's entrance:d13.
  Playtest p13-11 passed 202 steps (all conduits, irises, drop, lift, 7 Duellists summoned by hierarch.lua, falter
  hook, Hierarch's death, Regalia) and stopped on the cage check 5 s after his death (the 1040 sink takes 6.5 s);
  p13-12 reruns it with a longer wait.
- Atrium answer: one sector works. The 2816-tall octagon carries balconies at 0 and -768 and the deck-3 irises on the
  same four walls (three openings stacked per side, as D05's nave); 65 rooms fit the BLV at under 7000 outlines after
  trimming corridor ribs and causeway tusks (7365 at first). Studio limit found: a raised `level` (the dais) with
  blocks on it beside sunken pit levels fails "the region cannot be cut"; the dais is a platform.
- gen.py has two edits not yet built (no new rounds): the map's ship_fount/shipKilled fallbacks removed now that V-W
  defines them (hesper_crown.lua); behaviour unchanged.

## D14 (fork vd2-d14)

- 2026-11-25: started. `maps/d14/gen.py` imports plan.py (every outline, floor, ceiling, link), builds 55 rooms;
  validates clean; first install (build log output/hesper_hive/VD2/logs/v14-1-build.log).
- Choices (cheapest to undo): every liquid is 32 deep (a party that falls into the throne's lava, the Fens' tar or a
  lava channel walks out; the plan's 128-deep lava ring had no way back onto the platform); burning is a 1 s Lua
  ticker on the party's height over each pool (no step plates, which a room-wide floor cannot carry); the arena's
  walk is one raised level (platform, causeway, root mass, a rib bridge south to the Hoard) plus four niche levels;
  the Root Hearts are destructible flesh blocks until K6's `hh_root_heart`.
- v14-1 (built, baked, toured): sheet output/hesper_hive/KD/v14-1-d14.jpg; 4/21 tour views pass (most too dark);
  texture share 6/55 over (all stairs or the gate room). Paint-overs output/hesper_hive/KD/paint/d14/ (throne,
  nexus, fens, seam): flesh root trunks, a flesh root gate, bone tusks on the Fens' bridges, chitin-and-flesh bays.
- Playtests: p14-3 passes steps 1-91 of 118 (crust, the Sinkhole drop, black pool, both Root Hearts "n of 2" and the
  gate, four secrets with their chests, the Den, the descent, the Court, the causeway's throne entry, phase-1 waves);
  the phase steps run in p14-4. Log output/hesper_hive/KD/playtest/p14-3/d14/run.log.
- v14-2 (running): round 2 light (ambient 10-14, 18 more sources, hanging glow sacs as the roots' light sources),
  crust bays chitin/dressed, stair strips of three surfaces, the paint-over changes. Tiling: `tiling.fit_rooms` is
  not used (the lead's call); lane KT's kit fix is picked up on the next rebuild.
- v14-2: tour 7/21 pass; sheet output/hesper_hive/review/calibration/vd2-d14.jpg; texture share 9/55 over (bone
  and basalt walls in small rooms, the breach's hull iron, the shaft's dressed basalt); seams_blv FAIL 578, part-tile
  ends 1574, mid-pattern joins 120 (v14-1: 1291 / 1688 / 425). p14-4 passes steps 1-93: the phase-2 step failed
  (the Queen's health set by Lua to 68 % did not raise queen_phase): p14-5 moves the party into her reach first and
  logs the status line. v14-3 (running): lava falls in each throne bay (painting d14_a's flame niches), seeps every
  256 in the crust, Root Hearts' light 1300, flesh/tar ambient 11, the small rooms' panel mix.
- v14-3: tour 11/21 pass (nexus, fens, court paintings pass; throne dark share 48 % < 55; seam saturation 0.44);
  texture share 9/55 over. v14-4 on KT's kit (no tiling.fit_rooms): seams_blv FAIL 4 (slag terraces, fixed in
  v14-5), part-tile ends 412, joins 78; the intentional rest listed in maps/d14/seams_allow.yml (stairs' raking
  strips, horn ribs/tusks/root pillars, the 12-gon Bore and pool rim, the dig theme's bay joins; a few chitin ends
  marked open for KT). v14-5 (running): theme mix for the small rooms (breach, shaft, marrow, taproot, throne wall).
- The root broke at 22:29 (implant 11405 effects, KI's; fixed by KI); `maps/d14/queen_test.yml` is a short
  scenario from the Queen's Stair (phases, sacs, death, cinematic, End the Brood, Hoard, the Ascent Root to
  hh_vharakesh.odm entrance:d14).
- v14-5/6 on KT's kit and framing: seams_blv FAIL 0, part-tile ends 1 -> 0 (+412 allowed), mid-pattern joins 0
  (+78 allowed) with maps/d14/seams_allow.yml (39 entries: stair strips on raking walls, horn ribs/tusks/root
  pillars, the 12-gon Bore and pool rim, the dig theme's bay joins; 8 chitin ends marked open for KT). Close-ups
  (tools/seam_closeups.py, 20 views): output/hesper_hive/review/calibration/vd2-d14-closeups.jpg (doors and irises
  whole). Tour v14-6 10/21; sheet vd2-d14.jpg pairs each painting and its paint-over with the camera.
- The Queen's phases: the map side is V-W's hook (`evt:queen_phase_hook`, title `hook:queen_phase`, reads
  hh_hook_queen_phase, sets queen_phase 2/3). Finding: `evt.SetMapActorHp` to 68 % does NOT fire the behaviour's
  `onHealthBelow` (it fires on a loss it sees); the playtests now set her health and then hit her for 1. The
  playtest's `clear_hostiles` killed the Queen herself in p14-7 (removed in the throne). Console Lua runs without the
  world's common Lua (`Hesper` is nil there), so the hook cannot be tested from the console.
- V-C1's Queen (about 1500 tall) fits: the dome is about 2290 over the platform at her place; the cinematic's
  shots reframed (chest to horns); her belly light sits at her sac (444 over her feet), the egg sacs glow the same
  ember. Travel into hh_vharakesh.odm fails until V-O says so (lanes/V-O.md): the Ascent Root's landing step waits.
- Round 7 (running, one gated chain, output/hesper_hive/VD2/chain14.sh 7): all of the above, build, bake, tour,
  queen test, full playtest, close-ups.
- Round 8 (01:00): tour 12/22 pass (all four painting cameras pass but the Seam Hall's saturation 0.44; the
  Queen's view 22 is new); texture share 1/55 over (the Bore, chitin 48 %); seams_blv FAIL 0, ends 0 (+403 allowed),
  joins 0 (+27 allowed; ore store added to seams_allow.yml); audit: no errors, in_doorway 0, 14 unbound-event
  warnings (the world's hook events and hook:queen_phase, by design), 2 coplanar. Queen test (q14-r8): phases 2 and 3
  (after V-W's MapVar fix), the sacs, her death, the cinematic, End the Brood (120060, 120044, 120028), the Heartroot
  and Hoard open, the Hoard looted; it stuck at the Heartroot door, which the Queen's flesh-wall block covered.
  Fixed in round 9 (the flesh wall in two pieces either side of the door; the step block removed); all D14 Lua now
  reads and writes declared MapVar(...)s (in_tar, in_lava, wave, sacs, hearts).
- Round 9 (running): build, bake, tour, queen test, full playtest (with the Ascent Root landing in hh_vharakesh.odm
  at entrance:d14), close-ups.
- **Round 9 (01:50), D14 result:** full playtest `maps/d14/playtest.yml` PASSES all 128 steps
  (output/hesper_hive/KD/playtest/p14-r9/d14/run.log): the crust, the Sinkhole drop, the black pool, both Root
  Hearts "n of 2" and the gate, four secrets with chests, the Den, the descent, the Court, the throne entry and vent
  waves, phases 2 (68 %) and 3 (33 %) through V-W's hook, the four sacs, her death, `queen_dies`, End the Brood
  (120060, 120044, 120028), the Heartroot and Hoard open, the Hoard looted, the Ascent Root landing in
  hh_vharakesh.odm. Tour 12/22 pass (sheet review/calibration/vd2-d14.jpg: paintings and paint-overs paired with
  their cameras; tour vd2-d14-tour.jpg; close-ups vd2-d14-closeups.jpg). Texture share 1/55 over (the Bore 48 %).
  seams_blv FAIL 0, ends 0 (+399 allowed), joins 0 (+27 allowed). Audit: no errors, in_doorway 0.
- Open: the Bore's chitin 48 %; tour misses are saturation in the crust rooms (0.37-0.48), the Marrow Pits and the
  Heartroot door close-up too bright, the Shard Gallery's dark share; the Root Hearts are flesh blocks until K6's
  `hh_root_heart`; V-AU's finale sounds (placeholders); 8 seams_allow entries marked open for KT (dig bays).
- Phase 3 (the lead's ruling on "reach 700"): dropped, no engine work. Phase 3 reads by what exists: V-W's haste 1.4
  and her row's Acid Burst / Meteor Shower spells, the map's waves from all four vents every 15 s (phase 2: one
  per vent every 30 s; phase 1: two vents every 20 s), a shake every 10 s, and V-W's "tears at her roots" line.
- V-W's hooks are in and used: `Hesper.queenPhase` -> the map's `Hesper.onQueenPhase(phase)` (sets queen_phase:
  vent waves 20 s / 30 s / 15 s by phase), `Hesper.broodEnded()` in `evt:queen_done` (End the Brood: 120028, 120060,
  120044, the Queen's Eye), `Hesper.queenDead({-740, 2680, 2790, 6220})` (the throne room only),
  `Hesper.blackIchorPool(cog, 1, 109)`.
- Queen hooks (V-W): `Hesper.onQueenPhase(phase)` is defined by the map on load (phase 2: the egg-sac shield, waves
  every 30 s; phase 3: enraged, a Stalker per vent every 15 s, shake every 10 s). Request below.

### D14 round 10 (lead, on KT's 02:08 kit, 2026-11-26)

- v14-10: seams_blv FAIL 0, part-tile ends 1 (+344 allowed), joins 2 (+26 allowed); texture share **0/55 rooms over
  45 %**; `oymap audit` 0 in_doorway; tour 12/22 views pass (crust saturation, Marrow Pits brightness as in round 9).
- Playtests on the final build: queen_test **passes** (output/hesper_hive/KD/playtest/q14-r10/d14/run.log), full
  playtest **passes** all 128 steps (output/hesper_hive/KD/playtest/p14-r10/d14/run.log): descent, Sinkhole, both Root
  Hearts and the gate, four secrets, the Queen's three phases, her death, `queen_dies`, End the Brood (120060,
  120044, 120028), Heartroot and Hoard, the Ascent Root landing on entrance:d14 in Vharakesh.

### D13 final (fork vd2-d13, v13-12 on KT's 02:08 kit, collected by the lead)

- Sheet output/hesper_hive/review/calibration/vd2-d13.jpg; tour 16/18 (Bow Hall saturation 0.50, the galleries
  painting camera mean 25.8); texture share 5/65 rooms over 45 %; seams_blv FAIL 0, part-tile ends 95 (+172 allowed),
  joins 30 (+12 allowed); audit 0 in_doorway; full playtest and the exit scenario **pass** (VD2/logs/chain13-12.log,
  p13-12.log). Atrium: one sector, balconies at 0 and -768 and the deck-3 irises stacked on its walls.
