# Work from the second-look deciders, 2026-12-01 (D-225 to D-240)

The user sent the calls the 2026-11-30 round left for their look to three deciders
([DECIDER_BRIEF_20261201.md](DECIDER_BRIEF_20261201.md)). The answers are in `D225_D229_DECISION.md`,
`D230_D233_DECISION.md`, `D234_D240_DECISION.md` (rows in DECISIONS.md). The user: "go ahead if deciders decided".
Each decision's DECISION paragraph is the spec; read it in full before you start, and do not re-decide it.

## Rules for every agent

The "Rules for every agent of this round" in [PLAYER_FEEDBACK_20261130.md](PLAYER_FEEDBACK_20261130.md) apply, with
these changes:
- Binaries: release 4, `build-xeen/game/openyamm` and `openyamm-studio/build-xeen/oymap` (both 2026-11-30 16:18:59).
  Nothing waits for a release. Only agent W1 builds C++, and only if RQ-4 needs it (under `cpp_build.lock`,
  `tools/heavy.sh 24`, `-j16`, private link and test before a copy-and-rename, as `output/xeen_fb/p10_engine/release2.sh`).
- Scratch `output/xeen_fb/p11_<you>/`; game user data there too. At most one game run at a time per agent.
- Memory is tight on this PC (other sessions, a browser): `tools/heavy.sh` waits at its gate; wait, do not lower caps.
- Results go into your own section below, then reply to the orchestrator: DONE / STATE / SITES / REQUESTS / NEXT.

## The agents

**W1, bake and D6 (lanes A1, A6): D-238, D-227, D-225's housekeeping.**
1. D-238 / RQ-4: in the outdoor bake (`tools/lighting/bake_outdoor.py` and what it drives), faces and models an event
   hides cast no shade on the land, as changing decorations already do. Shared tool: test on MM8's `out02` before and
   after (pictures and numbers; MM6-MM8 must not change except where an event hides a face), its unit tests, and
   whether `stale_bakes.py` will now list every outdoor map (if so, say so and do not re-bake non-Xeen maps: report).
2. D-227: the derived texture `xahulldk` (`common/hull_tone.py --check`, family "ancient; ...") on Alamar's parts as
   the decision lists; D6 rebuild; then D6's bake with the RQ-4 tool (one bake for both); the contrast target at
   the p6 pose (sky minus tower >= 35 mean luma on a clear day, else value 0.45 and again).
3. Re-bake D2, D5, X3, X5, X7 with the RQ-4 tool; delete the 13 `staged.shade` kept lines that it ends (the ones on
   D6 too); `check_faces` passes.
4. D-225: the four `xcd*` rows in `source/textures.yml` take family "ancient; ..."; `texture_budget.py` counts them.

**W2, D7 (lane A5): D-228, D-234's parapet, D-229's NOTES, D-240's notes.**
1. D-228: `level_generation/projects/xeen/common/letter_boards.py` from P5's scratch `output/studio_cal/p5/tex/letter.py`
   (P5's eleven faces reproduced, `--check`); D7's ten faces as the decision lists (words, colours, registered
   "map D7; ..."); `d7/gen.py` fronts by text (raises on a missing one). D7 rebuild (no bake unless the tools say it is
   stale), playtests, checks, MAW pack reserve; P1-P4 `regen.py --check` only.
2. D-234: in the same D7 rebuild, close the parapet slot (the weakest kept line of `check_slots.yml`) and drop its line.
3. D-229: D7's L4 NOTES "CAP_FLOAT -8" line rewritten to the built 64 foot.
4. D-240: P1 and P3 NOTES (the feet are the standing rule; P1's scree tops noted unflagged with the reason),
   `check_slopes.py` docstring; RQ-5 noted as an MM6-MM8 survey only wherever RQ-5 is listed in the Xeen docs.

**W3, gates (lanes A5, A7): D-235, D-239, D-226's docstring, D-236's wording.**
1. D-235: the warning `doorway.pinched` in the doorway gate as the decision defines it; the 6 sites listed for each
   map's next rebuild (in the map's L4 NOTES "next rebuild" list or the gate's yml, whichever the gate uses).
2. D-239: `check_arrivals_outdoor.yml` with the 22 offsets; the gate fails on a new one or a move over 16; the shared
   helper from `dd02/gen.py` into `level_generation/projects/xeen/common/` with DD-02 using it (DD-02 regen `--check`
   unchanged, no rebuild); the other dungeons switch at their next rebuild (listed).
3. D-226: `check_chest_kinds.py` docstring "a2*/a3*" to "a1*-a3*".
4. D-236: D-100's "90" read as "at most 90" in `devdocs/INDOOR_BAKED_LIGHTING.md` or wherever the Xeen bake profiles'
   rule is written (not DECISIONS.md).
5. All touched gates in `tools/xeen/regressions.sh` pass.

**W4, the second land-shade state (lanes A1, A6, A5): D-241** (added after W1; spec `D241_DECISION.md`, item 2,
whole). The bake writes the base land shade as before RQ-4 plus per-hide-group terrain and probe patches in a sidecar
(modelled on `.lamps`); the game composes the terrain lightmap pages when a group's faces are hidden (at load and on
the surface revision; no per-frame cost); the Xeen maps that carry `event_hidden_land_shadows` are re-baked with it and
the key is retired as the decision says; `check_faces` follows. Engine and tool work are shared: MM6-MM8 and Hesper
must load and draw exactly as today until their next bake (show it: out02 and one MM6 and one MM7 outdoor map, before
and after pictures and numbers). C++ under `cpp_build.lock`, `tools/heavy.sh 24`, `-j16`; private link and the unit
and runtime tests before release 5 of the Xeen game (copy `output/xeen_fb/p10_engine/release2.sh`'s steps, keep
release 4 as `openyamm.prev_p11r5`, rewrite `GAME_RELEASED`). Then the whole `tools/xeen/regressions.sh` on release 5.
Doctest for the composition; a scenario that hides a group and reads the shade. Docs: `tools/lighting/baked_outdoors/
README.md`, `devdocs/INDOOR_BAKED_LIGHTING.md` or the outdoor lighting doc, wherever `.lamps` is described.

## Results

### W3, gates (agent xeen-sl-gates, 2026-12-01): D-235, D-239, D-226, D-236

No map rebuilt, baked or installed; no game run. Scratch `output/xeen_fb/p11_w3/`.

- **D-235.** `tools/xeen/check_doorway_clear.py` prints the warning `doorway.pinched` in its normal output (exit
  unchanged): a blocking floor decoration of radius `PINCH_RADIUS` 24 or more, centre within its radius + 128 of the
  opening's plane inside its span, under 128 free on one side (a site under 128 on both is still `doorway.blocked`).
  The gate has no yml, so the six sites waiting for their map's next rebuild are its `PINCHED_LATER` list (as
  `door_check.py`'s `MOUTHS_LATER`), each printed with what to do: XD-01 `shaft_trash`, XD-02 `foot_drift_37`,
  XD-03 `stalagmite_3`, XD-27 `ledge_skull` (clutter: move); XD-02 `blue_grotto_108` (Memory Crystal: move or a KEPT
  line, the lane's call); XD-03 `flambeau_far_2` (torch: a KEPT line). A site not in the list prints
  `[new: not in PINCHED_LATER]`; a list line that no longer pinches is named for deletion. Run today: 69 maps,
  0 blocked, **6 pinched (exactly the decision's six), all listed**, 22 beside a jamb; rc 0.
- **D-239.** `tools/xeen/check_arrivals_outdoor.yml` (new) records the 22 returns, `{map, dungeon, name, offset:
  [dx, dy, dz], reason}`, offsets measured today (XD-24's `[-256, -1280, -16]`, "F45: 0.75 cell south of the
  coffin"). `arrival.off_name` is an error now: a move off its name with no line, or an offset that differs from its
  line by more than 16 in any axis; a checked map's line that matches no move fails as `arrival.off_name_stale`
  (delete it: the move lands on its name now, or drifted past 1,536, where a drift would otherwise pass silently).
  The recorded ones print only with `--list`; the summary counts them per map. Negative test (a copy of the yml with
  XD-08's line removed, XD-11's offset +40, a made-up line): new, moved and stale each reported, rc 1. Run today on
  the 13 outdoor maps: 0 errors, 22 recorded, rc 0.
  The helper is `level_generation/projects/xeen/common/outdoor_arrival.py` `named_arrival(stem, name, offset=(0,0,0))`
  (position + offset, the name's facing); `dd02/gen.py` uses it (its own `d1_named_arrival` is gone);
  `regen.py --check dd02` identical before and after. The yml's lines are the list of dungeons that switch at their
  next rebuild (DD-01, DD-18, XD-06, XD-07, XD-08, XD-09, XD-10 (2), XD-11, XD-12, XD-13, XD-14, XD-15, XD-21,
  XD-24, XD-25, XD-26, XD-27; XD-01 (2), XD-03 and XD-04 have no generator, their L4 is the source). Noted in
  `level_generation/projects/xeen/README.md` and DD-02's NOTES.
- **D-226.** `check_chest_kinds.py` docstring: `a1*`-`a3*`, DD-16 walled in `a1b`, `a2b`, `a3b`, `a3bs` (checked in its
  L4). Gate rc 0 (69 maps, 265 chests, 0 errors).
- **D-236.** `devdocs/INDOOR_BAKED_LIGHTING.md` "Rendered limit": every Xeen profile carries a `mean` of at most 90
  (D-100's world cap); under 90 only when `check_bake_glare.py` or a pin shows a room on the ceiling and the lights
  are sized first (today FD-02 and XD-15 at 80, as their profiles are). Same wording in `check_bake_glare.py`'s
  docstring. DECISIONS.md's D-100 row is the orchestrator's (not touched).
- `tools/xeen/regressions.sh`: two comment lines (D-235 in the dungeon gates' block, D-239 in the outdoor block);
  `bash -n` ok. Touched gates as the script runs them: `check_doorway_clear.py` rc 0, `check_chest_kinds.py` rc 0,
  `check_arrivals_outdoor.py $outdoor` rc 0, `check_bake_glare.py --check` rc 0 (60 maps, 0 rooms over 15 %).

### W2, D7 (agent xeen-sl-d7, 2026-12-01): D-228, D-234, D-229, D-240

One map rebuilt and installed: **D7, 08:34:20** (open air, no bake: `stale_bakes.py --check` 0). Scratch
`output/xeen_fb/p11_w2/` (pipeline `tools/runmap.sh`, `cyc.sh`, `post.sh`: last round's open-air pipeline with one
game at a time; captures `tools/shoot.sh`, tours in `tours/`).

- **D-228, the script.** `level_generation/projects/xeen/common/letter_boards.py` from P5's `letter.py`: same font,
  method and numbers, one table per map (`p5`, `d7`; the words written out in the table with their source lines in
  a comment, so the script does not read `reference/`); the panel's flood fill is `ndimage.label`, the same region.
  `letter_boards.py <map>` writes the x4 master (`assets_source/worlds/xeen/textures_x4/`) and x2
  (`assets_dev/worlds/xeen/textures_x2/`) by temp file + rename and leaves a file whose pixels already match;
  `--check [maps]` exits 1 on a missing or differing file; `--sheet <png>`. **P5's eleven faces reproduce pixel for
  pixel** (x4 and x2, `--check p5`: 0 differ); nothing of P5 was rewritten. The Rest Stop blank `xp5rblank` (not a
  face texture, so not in `textures_x4`, where the cook would ship it) is kept at
  `assets_source/worlds/xeen/letter_blanks/xp5rblank.png` (copied from P5's scratch). P5's eleven `maker` lines in
  `source/textures.yml` name the new script.
- **D-228, D7's ten faces** as the decision's table (words, lines, ground and letter colours): `xd7sky`, `xd7joe`,
  `xd7spd2`, `xd7spd3`, `xd7dngr`, `xd7lake`, `xd7zfir`, `xd7zair`, `xd7zear`, `xd7zwat`; registered after `xp5rest`
  (`family: "map D7; xp5brd with its panel recoloured and lettered"`, `kind: sign`, 256 x 128), cooked (BC7;
  `cook_surface_textures.py --verify` 0 problems). One difference from the source to note, not re-decided: the
  zone boards' source lines are one line each ("Fire Zone", aaze0089:0); the table's two lines ("Fire / Zone") were
  followed. `d7/gen.py`: `BOARD_FACES` (the words to the face) and `board_front()`, which stops the generator on a
  board whose words have no face; backs (`xp5brd`), legs, places and hover titles unchanged. D7 faces 51 -> 61 (no
  class cap); world new textures 216 -> 226 from this (227 with W1's `xahulldk`).
- **D-234.** `d7/gen.py temple_parts()`: the pediment runs back to `door[1] - 16`, 8 short of the parapet's outer
  face (it stopped 56 short, at the portico cornice's back). The pediment rather than the parapet moved: one number,
  the gap closed to 8 as the rule asks, the parapet's corners with the side parapets untouched; the extra 48 of
  pediment sits on the house cornice behind the pediment's face, unseen (`09-d7_temple_front` before | after
  identical). `check_slots.py` on the stage: 0 slots on D7; D7's kept line deleted from `check_slots.yml`; world run
  69 maps, 4 slots, 0 open, 4 kept.
- **D-229.** D7's L4 NOTES "The capstone" line rewritten to the built foot (from 8 in the cloud to `CAP_FOOT` 64,
  `platform:capstone_foot`, the capstone on it).
- **D-240.** P1's and P3's NOTES: one line each, the feet are the standing rule (foot >= 56 or a walkable slope,
  `slope.low_lip`), not a stopgap; P1's walkable scree tops noted as kept unflagged with the decision's reason (only
  reached by a jump from burning lava over the foot, end at most half-way up the rim walls, lead nowhere, the
  Sleeper's Hall stays shut, `reach.rim` a walking rule). `check_slopes.py` docstring: one sentence (D-240's rule).
  RQ-5 marked "an MM6-MM8 survey only" where it is listed as open: `STATUS.md` (the round's open list, also "P1
  scree tops (D-240: kept, noted)") and `PLAYER_FEEDBACK_20261130.md` (the round summary's list and the REQUESTS
  entry). `ORCHESTRATOR_SESSION4.md` and DECISIONS.md left to the orchestrator.
- **Checks (D7 from the stage, then installed).** `regen.py --check d7` identical before the change and after the
  install; audit 0 errors (1 warning, the old `geometry.coplanar` at (-27,912, -11,295)), installed audit the same;
  `check_faces` 2 kept, 0 not kept; drops as installed; monster fit 0; `check_open_air.py` 0 errors, 5 kept;
  `check_slopes.py` 0; **playtests 12 of 12** (corner, doors, six falls, flyers, hostility, megadragon, walk), flyers
  judge 0 of 1,680 samples outside D-217's band; MAW reserve 59 of 59; `check_open_sky`, `check_arrivals` (0
  errors), `check_exits`, `xeen_balance --check` 82 maps; `key_npcs --write`, `check_actor_heights`; `build_world
  --check` 0 differ; `stale_bakes --check` 0; `letter_boards.py --check` 21 faces 0 differ. **P1-P4 `regen.py
  --check` identical** after D7's install (their returns read D7's studio file; no point moved). Not run: the whole
  `regressions.sh`, the story segments through D7 (the boards and the pediment touch no walk or event).
- **Pictures.** `output/xeen_fb/p11_w2/shots/d7_sheet.jpg` (before on the installed map | after on the stage: the
  Skyroad board, Joe's at the rope, Speeding???, DANGER!, the Sky Lake board twice (the decider's pose too), the Fire
  Zone, the temple's parapet walk, the temple front); `shots/d7_installed_sheet.jpg` (from `assets_dev` after the
  install: XEEN Skyroad, Speeding??, Water Zone); the faces alone `output/xeen_fb/p11_w2/d7_letters_sheet.png`.
- **For the user's commit.** New files: `common/letter_boards.py`; the ten `xd7*` x2 PNGs and `.oytex` in
  `assets_dev/worlds/xeen/textures_x2|textures_x4`; x4 masters and `letter_blanks/xp5rblank.png` in
  `assets_source/worlds/xeen/` (locally excluded, as the world's other masters).


### W1, bake and D6 (agent xeen-sl-bake, 2026-12-01): D-238 / RQ-4, D-227, the re-bakes, D-225

Installed: **D6 rebuilt with its bake 08:43, baked again 08:47** (the 45 % hull); **re-baked, no rebuild: D2 08:41,
D5 08:44, X3 08:45, X5 08:46, X7 08:48**. No C++ built. Scratch `output/xeen_fb/p11_w1/` (re-bake `rebake.sh`, captures
`shoot.sh` + `make_tours.py`, measures `cmp_bakes.py`, `interior_diff.py`, `terrain_diff.py`, `contrast.py`; the old
`.lighting`/`.bake.json` of the six maps kept there as `old_xeen_<map>.*` for a rollback).

- **RQ-4 in the bake (shared tool).** `tools/lighting/bake_outdoor.py`: with the profile key
  `"event_hidden_land_shadows": false`, the faces of every cog that some event of the map's script hides
  (`evt.SetFacetBit(<cog>, FacetBits|FaceAttribute.Invisible, 1|true)` in `<map>.lua` and `<map>_mmmerge.lua`; the
  reader `event_hidden_cogs()` in `bake_assets.py`) go into an object of their own per building page, baked with that
  page and left out of the scene while the terrain page bakes: they are charted and lit as before, still shade the
  buildings and the probes, and cast nothing on the land. Faces hidden at load were never charted and still never
  cast. The recipe records the cogs (`event_hidden_cogs`); `check_faces.py` `staged.shade` no longer counts a cog the
  map's bake recorded (`baked_hidden_cogs()`, recipe beside a build first, else the installed one), so a map baked
  before RQ-4, or a script that hides a new cog, still fails. All 13 Xeen `bake_profile.json` carry the key.
- **Why a profile key, not the default (DECIDE 1).** On out02 the rule's change is real and visible: Escaton's
  Crystal stands all game and is hidden only after the end, and with the rule it loses its shadow and its dark base
  for the whole game (the moored boat too, a toggle). The orchestrator's instruction was "out02 unchanged", the
  decision's "MM6-MM8 must not change by surprise"; so without the key a profile bakes exactly as before, and MM6-MM8
  (and Hesper) keep the shadows of what their events hide. Cheaper to undo than the other way; to make it every
  world's rule, flip the default and re-bake (out02, 7out02, 7out03, out01, out08, out13, outc3, outd3 and Hesper's
  three hide cogs).
- **out02, the proof.** Fresh bakes of `mm8_out02.yml` (64 samples): the old producer vs the new one: **all 16 raw
  passes bit for bit identical** (terrain, 3 building pages, probes; sun, sky, direct), the `.lighting` differs in 8
  bytes, the recorded hash of the recipe (its `producer_sha256`). With the key on (a scratch run, not installed): the
  direct-sun terrain changes only within 983 of the hidden faces (1,830 texels: the crystal's and the boat's
  shadows); the sun and sky terms change by 0.03-0.08 mean further out (their sky occlusion and bounce gone; 99 % of
  the changes over 0.01 within 7,800); building pages identical inside every chart (texel centres in each face's
  polygon), only the 3-texel bake margin round the hidden faces' charts differs; probes identical. Pictures:
  `output/xeen_fb/p11_w1/shots/out02_sheet.jpg` (before | with the key: the crystal from the north-east and north,
  the boat). Installed out02 untouched. Unit tests: `python3 -m unittest discover -s tools/lighting -p 'test_bake*.py'`
  41 OK (new: `event_hidden_cogs` reads the script and its supplement, skips a shown cog, 0 and variable cogs);
  `tools/xeen/test_check_faces.py` ok (new: `baked_hidden_cogs` cases).
- **stale_bakes.** It does not list every outdoor map: a bake's dependencies are its sources and its installed
  recipe, not the producer's hash, so a tool change stales nothing (`stale_bakes.py --check`: 0 before and after the
  change). The map scripts stay out of the dependencies (removed 2026-10-08), so a script that later hides a new cog
  needs a re-bake by hand; on Xeen `check_faces` catches it. Noted in `tools/lighting/baked_outdoors/README.md`
  ("Faces an event hides").
- **Re-bakes and the 13 lines.** D2 (cogs 1, 2, 4, 5; 808 faces), D5 (1; 25), D6 (14 cogs; 747), X3 (1-10; 27), X5
  (1, 2; 22), X7 (1-3; 33): each bake from `assets_dev` with its project profile under `bake.lock`, tile table
  `terrain_tile_data_2.txt`, floors-on-terrain 0 black, installed by new file + rename under the map lock. The 13
  `staged.shade` lines deleted from `check_faces.yml` (its F88 comment says why). `check_faces.py --check`: 82 maps,
  70 findings, **0 not kept, 0 staged.shade** (two notes are W2's D7 lines). Pictures, before | after, the site at
  load and after its event (qbit set, event run), oblique and from above:
  `output/xeen_fb/p11_w1/shots/xeen_{d2,d5,d6,x3,x5,x7}_sheet.jpg`; the four smaller camps after the event in one
  sheet `shots/rebake_after_events.jpg`. Every black square is gone (D2's burned forts no longer leave two black
  pits). **DECIDE 2, the cost on the maps the rule touches while the model stands:** D2's blockhouses and palisades
  and D6's whole Castle Alamar (and gates, fields) are hidden by an event, so at load they cast no shadow on the land
  now: the blockhouse's shade in the fort yard is gone (`xeen_d2_sheet.jpg` rows 2 and 4), Alamar stands on an unshaded
  mesa (`xeen_d6_sheet3.jpg`, `d6_castle_nw`). D1 (Castle Kalindra's stage pieces, the gates), D3 and X6 (gates)
  and X4 (pedestals) carry the key too and change the same way at their next bake (not re-baked: not stale, not
  asked). If the user wants the standing castle's shade back, a profile list of cogs that keep casting is a small
  change; I did not add one.
- **D-227.** `level_generation/projects/xeen/common/hull_tone.py` (`--check` 0 differ): `xahulldk` = `xahull` x4 master
  and x2 at `VALUE` of their value (a uniform RGB scale: hue and saturation kept); registered in `source/textures.yml`
  (`family: "ancient; xahull darkened for Castle Alamar's whole walls, D-227"`, kind edit, D6), cooked (`.oytex`).
  `d6/gen.py` `ALAMAR_HULL` on `ALAMAR_TEX` wall/posts/gable, the towers' and keep's crowns, the gatehouse crown and
  the curtain wall (regen: only those texture names in L3/L4 `sketch.yml`). **Measure at the p6 pose, `weather
  clear`** (my crop, `contrast.py`: tower x 335-475 y 150-330, sky x 520-800 y 90-240; it reads decider R's 25.1 as
  23.2): sky minus tower **23.2 before, 30.3 at 0.55, 31.9 at 0.45**. 0.55 missed 35, so 0.45 as the decision says,
  **and 0.45 misses too: stopped there** (DECIDE 3). The haze lifts the plates to grey at 8,500: a 44 % darker wall
  (x2 mean luma 80 -> 36) gains 8.7 of the 12 the decision predicted. Near (`d6_castle_south`) the hull is a dark
  teal, the lit `xaenergy` panels read clearly; at 2,500 (`d6_castle_mid`) the castle is a darker grey block, still
  hazy. What is left is D6's fog (D-227's own note: a fog question, D-49's). Pictures:
  `output/xeen_fb/p11_w1/shots/xeen_d6_sheet3.jpg` (before | 0.55 | 0.45: p6, signature, castle south, mid, north-west,
  the camp at load and after the burn).
  D6 checks: stage `check_faces` (staged lines only), `door_check` 0, `wall_check` 0, playtest (walk), daily,
  hostility pass (`output/xeen_fb/p11_w1/logs/d6_*.log`); installed: `oymap audit` 0 errors, `door_check`,
  `town_fit_check`, `wall_check`, `--foot-gap`, `check_reach`, `check_arrivals_outdoor`, `check_cliff_feet`,
  `check_click_clear`, `empty_zones --check` pass; terrain weights swapped (0 bad texels); `build_world --check`
  0 differ; `xeen_balance --check` 82 maps (D6 has no MAW reserve: indoor maps only); `stale_bakes --check` **0**.
  D6's L4 NOTES has the section.
- **D-225.** The four `xcd*` rows: `family: "ancient; the <el> core panel ..."`. `texture_budget.py`: no orphan line,
  `kit ancient` 9 of 30 (4 + 4 + `xahulldk`), world 227 of 450, D6 54 of 120 faces (its exit 1 is XD-01, XD-03, XD-04,
  as before).
- **For the user's commit.** New: `common/hull_tone.py`, `assets_dev/worlds/xeen/textures_x2/xahulldk.png`,
  `textures_x4/xahulldk.oytex` (x4 master in `assets_source`). Changed: `bake_outdoor.py`, `bake_assets.py`,
  `test_bake_assets.py`, the outdoor README, `check_faces.py` (docstring and `baked_hidden_cogs`), `check_faces.yml`,
  `test_check_faces.py`, 13 `bake_profile.json`, `d6/gen.py`, D6's L3/L4, `source/textures.yml`, the six maps'
  `.lighting`/`.bake.json`, D6's `.odm`/`.scene.yml`/`.studio.yml`/`.lua`.

### W4, the second land-shade state (agent xeen-sl-shade, 2026-12-01): D-241 item 2

**Release 5 of the Xeen game, 09:46:33** (`output/xeen_fb/p11_w4/release5.sh`; release 4 kept as
`build-xeen/game/openyamm.prev_p11r5`; `GAME_RELEASED` rewritten; oymap unchanged). Installed: **re-bakes with
land-shade states of D1, D2, D3, D5, D6, X3, X4, X5, X6, X7** (lighting, recipe and the new `<map>.landshade`, new file
+ rename under each map's lock; the previous files kept as `output/xeen_fb/p11_w4/bake_xeen_<map>/old_*`). No map file
changed. Scratch `output/xeen_fb/p11_w4/` (build `build.sh`, bakes `bake.sh` + `install.sh`, captures `shoot.sh`,
`sheet.py`, tours in `tours/`; hand-off `HANDOFF.md`).

- **Bake (shared tool).** `tools/lighting/land_shade.py` (new; no Blender) and `bake_outdoor.py`. The base pages and
  probes bake as before RQ-4, every face that stands at load casting (W1's key code is gone). A **hide group** is the
  standing cogs that one straight run of the map's script statements hides together (the script without comments and
  strings, cut at every control-flow word; cogs hidden in exactly the same runs form one group, so D1's Kalindra stage
  pieces are 10+11, 14, 16, 18 and their restored twins, hidden at load, are none). Per group the terrain page (sun,
  sky, direct sun) and the probes bake again with the group's faces left out (pages holding them swap for copies
  without them). **Patch**: the rectangle round the texels whose light moves by more than 0.01 on average over 3 x 3
  texels (a lone noisy texel is no shade), within 8,192 units of the group's faces, plus 1 texel; probes over it that
  move by more than 1e-5 are swapped. Measured on D2: outside the patch a state differs from the base by noise, under
  0.003 at the patch's edge. **Overlaps:** groups whose patches overlap form a cluster and every combination of 2+ of
  them bakes as its own state (at most 4 groups per cluster, else the bake stops naming them: X4's first try with a
  4-texel margin chained all 8 pedestals and stopped, `bake_xeen_x4_failed/blender.log`; with 1 texel they do not
  touch). A combined state's patch takes in land only the groups together shaded, cut back short of another
  cluster's patches (D1's first try stopped on that, now `keep_clear`). The bake checks the game's rule before
  writing: two overlapping states need the state of both. The recipe records `land_shade_groups`; `report.json` the
  rectangles. File format: `FORMAT.md` "Land-shade states (`<map>.landshade`)" (geometry hash + FNV-1a of the whole
  `.lighting`, groups as cogs and flattened face indices, states as rectangles with three RLE patches and probes).
- **Key retired (item 1).** `event_hidden_land_shadows` removed from the 13 Xeen profiles; a profile that still has it
  stops the bake with the reason. README "Faces an event hides: land-shade states" rewritten; `bake_all_outdoors.py
  --install` and Hesper's `maps/bake.py` install the `.landshade` with the bake (and drop an old one);
  `stale_bakes.py` lists a `.landshade` lying over other lighting bytes (`--check`: **0 stale** after the installs).
- **Runtime (shared, every world).** `OutdoorLightingDataLoader::loadLandShade` (beside `loadLamps`; validates
  everything, refuses a file of other lighting with a log line and the base stays), `OutdoorLightingData::
  selectLandShade` (of the states whose groups' faces are all hidden, those no other such state contains; swaps the
  probes and re-indexes them) and `composeLandShadePages` (base sun/sky kept at load, direct page decoded, patches laid
  over). `OutdoorWorldRuntime::updateLandShade` picks the states when the map delta's surface revision changes: at map
  load, in `updateWorld`, and from the renderer (`OutdoorRenderer::syncLandShadePages`), because a screenshot tour or
  the console holds the world still while face flags change (found on the first D2 tour: pits back after the event).
  The renderer re-creates the terrain sun, sky and direct-sun textures once per change and drops the probe samples
  cached by models, bushes, sprites and the eye. No per-frame cost beyond one revision compare; a map without the file
  takes none of it. Saves: the face bits already persist. Map Studio shows the base.
- **Tests.** Doctests "D-241: land-shade states lie over the base while their groups are hidden, overlapping ones as
  one" and "... load only over the bake they were made for" (both failed first on a decoder that appends: fixed);
  unit **3316/3316**, runtime tests pass (`logs/build3.out`). Python: `test_land_shade.py` 9 OK, the bake tests OK,
  `test_check_faces.py` ok. **Scenario `tests/scenarios/xeen/d2_land_shade_states.yml`** (in `regressions.sh`): at
  load both fort yards have direct sun 0 (shaded), the west fort's event lights its yard (0.46, 1 state) and leaves
  the east one shaded, the east fort's lights its own (2 states), the west fort shown again takes its shade back.
  **The whole `tools/xeen/regressions.sh` on release 5 (after the ten installs): 123 PASS, 0 FAIL, rc 0**
  (`output/xeen_fb/p11_w4/logs/regressions.txt`; the D2 scenario included).
- **MM6-MM8 and Hesper unchanged until their next bake.** out02 with the new producer (scratch): the `.lighting`
  differs from the old producer's in 8 bytes only (the recipe's hash), every page and probe identical; its sidecar would
  hold the crystal [10] and boat [30] states. No MM6-MM8/Hesper bake installed or re-baked. Pictures: release 4 twice and
  release 5 on out02 (3 views), 7out02 (2) and oute3 (2) from the installed assets: the terrain and buildings are pixel
  for pixel the same; the pixels that differ (`shots/mm_diff_masks.jpg`: red where release 5 differs from both
  release-4 runs that agree, blue where the two release-4 runs differ) are clouds, water, wind-moved foliage, walking
  creatures and a moving light, as between two release-4 runs (identical share r4/r4b vs r4/r5: out02 0.963/0.943,
  0.926/0.901, 0.797/0.731; 7out02 0.916/0.914, 0.916/0.923; oute3 0.993/0.979, 0.943/0.904). Shots
  `output/xeen_fb/p11_w4/shots/mm*_r4`, `_r4b`, `_r5`.
- **Xeen re-bakes** (states, file bytes): D1 18 (6.2 MB: 7 groups, the four Kalindra pieces a cluster of 15 states),
  D2 2 (258 KB), D3 2, D5 1, D6 3 (1.4 MB: Alamar, the gate, the camp), X3 1 (group 7 changes nothing), X4 8 (the 8
  odd pedestal cogs; the even ones change nothing), X5 1, X6 1, X7 1. D1's bake took about 25 minutes, the others 2-8.
  `check_faces.py --check`: 82 maps, 70 findings, **0 not kept, 0 staged.shade** (4 notes of other lanes' kept lines);
  `build_world --check` 0 differ.
- **Pictures** (before | after): `output/xeen_fb/p11_w4/shots/xeen_d2_sheet.jpg` (W1's installed bake on release 4 |
  the D-241 bake on release 5: rows 1-4 at load, the blockhouse's shade in each yard and the palisade's band are back;
  rows 5-8 after each burn, no pit, as W1's), `xeen_d2_after_events.jpg`, `xeen_d6_sheet.jpg` (Alamar's shade on the
  mesa at load and the tents' at load; after M33's event 113 and the camp's 135 the ruin and the camp are lit as W1's).
  out02 with a scratch sidecar at load: `shots/mm8_out02_states/01-crystal_ne.png` (the crystal keeps its dark plate);
  its after-state could not be shot: the end's QBit brings up the completion certificate.
- **DECIDE (taken, the cheaper to undo).** (1) Groups by straight runs of statements, not by whole event bodies: a body
  that hides one set in one branch and another in the other (D1's Kalindra swaps) gives two groups, and cogs hidden at
  load drop out. (2) A cluster of more than 4 overlapping groups stops the bake (15 states at most per cluster; D1 has
  exactly 4). (3) Threshold 0.01 on a 3 x 3 average, reach 8,192, margin 1: D1-D6 and X3 were baked with a 4-texel margin
  (both are valid; the next bake takes 1). (4) The renderer as well as the world update chooses the states, so paused
  worlds (tours, console) follow. (5) Hesper's wrapper edited (one block) so its next outdoor bake installs the states.
- **NEXT / not done.** MM6-MM8 and Hesper adopt at their next bake (out02, 7out02, 7out03, out01, out08, out13, Hesper's
  hh_cinder, hh_kreegfall, hh_vharakesh; outc3 and outd3 hide only cogs hidden at load, so get no states;
  hh_vharakesh's four groups overlap in one cluster: 15 states). Faces hidden at load are still never charted, so a
  face an event shows later (D1's restored Kalindra, D2's ruins) has no lightmap of its own and casts nothing: a
  separate, older limit, not D-241's. D1's Kalindra stages were not captured (no console command sets
  `Xeen.stageOf`); the scenario covers D2.
- **For the user's commit.** New: `tools/lighting/land_shade.py`, `test_land_shade.py`,
  `tests/scenarios/xeen/d2_land_shade_states.yml`, ten `assets_dev/worlds/xeen/maps/xeen_*.landshade`. Changed:
  `bake_outdoor.py`, `bake_assets.py`, `test_bake_assets.py`, `bake_all_outdoors.py`, `stale_bakes.py`, the outdoor
  README and FORMAT.md, `check_faces.py`, `test_check_faces.py`, `tools/xeen/regressions.sh` (one scenario line), 13
  Xeen `bake_profile.json`, Hesper `maps/bake.py`, D6's L4 NOTES; engine `game/outdoor/OutdoorLightingData.{h,cpp}`,
  `OutdoorWorldRuntime.{h,cpp}`, `OutdoorRenderer.{h,cpp}`, `OutdoorGameView.h`, `game/maps/MapAssetLoader.cpp`,
  `game/scenario/ScenarioRunner.cpp`, `ScenarioRuntimeDriver.{h,cpp}`, `ScenarioYamlLoader.cpp`,
  `tests/OutdoorLightingDataTests.cpp`; the ten maps' `.lighting`/`.bake.json`.

### Final story runs (agent xeen-sl-final, 2026-12-01): every set on release 5 and the installed maps

**Final story runs.** Game release 5 (`build-xeen/game/openyamm`, 09:46:33); the maps as installed after W1-W4 (D6, D7,
the ten re-bakes with their `.landshade`). Each runner went through `tools/heavy.sh 6`, headless and minimized
(`SDL_AUDIODRIVER=dummy OPENYAMM_START_MINIMIZED=1`), with at most two games at once: two lanes,
`output/xeen_fb/p11_final/laneA.sh` (main normal, then promotions `--start` from its checkpoints) and `laneB.sh` (side
quests, then main `--reload`). Every set passed on its first run, so nothing was rerun:

| Set | Normal | `--reload` |
| --- | --- | --- |
| Main story (from a new game) | 52 of 52 (11:30-11:42) | 52 of 52 (11:40-12:19; 4,409 reloads, 513 skipped, 1 dismissed an arrival) |
| Promotions (`--start` from the 11:30-11:42 checkpoints) | 41 of 41 (11:42-11:45) | not asked |
| Side quests | 71 of 71 (11:30-11:40) | not asked |

No STALE, ISSUE or BLOCKER line in any report. The CONVENTION lines are the same as last round's: 83's four stat gates;
promotions 25's and 51's D-75 prerequisites (both proven) and 67's tax gems; the side quests' gem fees, q-c1's age and
the q-d19/q-d6 prerequisites. The PARTY lines show only lesser conditions (Weak, DiseaseMedium, Fear, PoisonWeak;
q-c26 ended with one member PoisonSevere, which varies with the fight). As last round, q-d27_genie_lamps_d7 ends with
one member Petrified; the side-quest runner logs this and does not fail it. Segments 45 and 85 passed `--reload`
unchanged. They failed there last round before their step edits. **No test step changed; no fault found.** No map,
table, Lua, generator or C++ was touched. The runners write to their fixed folders
(`output/playthrough/xeen/`, `output/scenarios/xeen/side_quests/`). Copies of their output and reports are in
`output/xeen_fb/p11_final/`: `*.txt` (with `rc`) and `*_report.md`. The game's user data stayed the repository root,
as in last round's runs. The runners run each segment with the repository as its working directory and with relative
checkpoint paths, so `--user-data` would move the working directory and break those paths.
