# A player's pins, 2026-11-26 12:31 to 2026-11-27 00:25 (Darkside: D2–D6 and nine dungeons)

The same player as [PLAYER_FEEDBACK_20261126.md](PLAYER_FEEDBACK_20261126.md) sent a fifth archive
(`pins_inbox_yamm_4.7z`, **62 pins, all new**): D2 5, D3 12, D4 14, D5 3, D6 5, DD-01 3, DD-05 3, DD-06 1, DD-08 1,
DD-09 4, DD-12 5, DD-13 1, DD-15 1, DD-19 2, DD-21 1, DD-25 1.

**Versions.** 3.5 was tagged 2026-11-26 23:12 with the fifth round and the D-191–D-200 fixes (D-182 elemental and
robot loot, D-196 Darkside tower doors on D1–D3, D-200 octopods on D4, the D1–D6 outdoor3 rebuild). Pins up to D3 p12
(22:41) were made on 3.4 or older. D6 p2–p5 (23:58–00:25) may be on either. **Every agent first captures each pin's
pose on the current `assets_dev` build** and says which pins the current maps already fix (D4 p1 octopods, D6 p3/p4
loot and D3 p1 doors are the likely ones).

- Pins are filed in the map projects: `devdocs/xeen/briefs/<map>/L4/review/pins.yml`, ids below. Use
  `oymap pins list|claim|tour|resolve` (openyamm-studio/README.md, "Pins from the game"), binary
  `openyamm-studio/build-xeen/oymap`.
- Pictures: `output/xeen_fb/p7_20261127/original/<stamp>-<map>.png` (with the pin YAMLs), contact sheets
  `output/xeen_fb/p7_20261127/small/sheet_NN.jpg`, one line per pin in `output/xeen_fb/p7_20261127/pins.txt`, and
  `<project>/.oymap/pins/pictures/`.

**The rule (the user's, 2026-11-21):** every family is fixed at its source (generator, shared kit, engine, common Lua,
data), then on **every** site of its kind in the Xeen world, with a check that keeps it fixed. The pinned spot is only
the example. See [briefs/FEEDBACK_FIX_RULES.md](../briefs/FEEDBACK_FIX_RULES.md) (its paths to
`USER_FEEDBACK_20261121.md` mean this file for this round) and the rules below.

## The new pins, grouped into families

Poses are `position [x, y, z]`, `yaw` radians, `pitch` degrees, from the pin files. "TB" means the picture shows the
turn-based bar.

| F | Family | Pin(s), map, pose, what the picture shows | Agent |
| --- | --- | --- | --- |
| F78 | **Dark rectangles on rivers and lakes** | D2 p1 "patches in the water" [-4625.6, -12760.1, 899.7] yaw 2.771 pitch -14.2, D2 p2 "here too" [-6170.3, -9142.9, 965.6] yaw 2.304, D2 p4 [-7111.0, 19171.5, 2127.2] yaw 5.541, D4 p9 [-1888.2, 13338.8, 1729.0] yaw 1.080: on a river, a darker straight-edged rectangle of water beside lighter water, its edge a hard line across the stream (a second water surface, a tile seam of deep against shallow, or a liquid-edge tile set). Check every Xeen river and lake | outdoor (A1 if it is the water shader) |
| F79 | **Missing faces, holes and gaps outdoors** | D4 p5 [4262.8, -9995.1, 1121.0] yaw 1.611, p6 [4427.9, -8994.3, 1057.0] yaw 1.598 ("Ferris Gull's ferry"), p7 [4584.6, -6561.7, 1057.0] yaw 1.488, p12 [4452.8, -3851.5, 1121.0] yaw 4.657 ("The Isle's jetty"), all "missing texture": the jetties and the ferry boat, boxes with open ends and black undersides over the water. D4 p14 "texture missing" [-9279.7, 12206.7, 2739.3] yaw 2.240: "A cave in the crag", a black triangle in the rock shell (F71's cave shells, R1, on Darkside). D4 p3 "textures are missing" [-258.8, -12427.9, 1121.0] yaw 4.324: a raised bare-earth ridge across the street beside a house. D4 p2 "make it maybe a bit thicker" [9330.5, -9258.2, 1121.0] yaw 5.541: "A boat on the shingle", its sides one plank thin. D2 p5 "why are there monster? And if this intended, maybe close the gaps" [3895.2, 13497.0, 2017.0] yaw 1.545: a palisade enclosure with a black doorway and gaps between its wall sections, monsters inside. D2 p3 "here is an invisible wall" [-11843.5, -6919.5, 993.0] yaw 3.266: a bark-textured rock slope beside open grass. D3 p4 "maybe fill that hole" [-11928.0, 20973.3, 1729.0] yaw 4.349: a street running into the town wall. D3 p7 "this looks strange" [9114.7, 21043.7, 993.0] yaw 2.314: waterfalls falling from a flat-topped earth box over a pool. D3 p8 "fill gaps, i got stuck" [9920.5, 13609.9, 3999.9] yaw 2.065 and p9 "here" [9064.1, 15009.9, 1902.9] yaw 1.540: a canal or ditch with separate straight wall pieces and gaps between them, the party stuck. D5 p2 "this looks strange" [-8486.6, 5002.6, 2297.7] yaw 2.894: a deep straight gouge in the hillside | outdoor; decider (D2 p5, D4 p2) |
| F80 | **Things in buildings, in the air or on bumps** | D3 p3 "the tree is inside the building" [-10995.4, 18961.1, 1729.0] yaw 0.821 and p11 "tree is stuck in house" [-17189.4, 14761.6, 1505.0] yaw 3.042: palm crowns out of Sandcaster's house roofs. D4 p8 "tree is out of place" [-15767.2, 17065.7, 3649.2] yaw 1.016: a leafy fruit tree on the snowfield. D3 p5/p6 "Level the ground" [-12849.9, 20440.2, 1534.5] yaw 5.066 and 1.164: earth mounds in a Sandcaster street between the town wall and houses (D4 p3 may be the same). D4 p11 "bones are floating" [5750.4, -4114.3, 1057.0] yaw 2.581: an egg on a bone pile over the grass. D6 p5 "tower is floating" [-3230.3, 12558.4, 1537.0] yaw 3.815 pitch 50.4: a green pyramid tower's base above the slope. D4 p13 "bridge is clipping" [-1368.0, 5847.4, 1233.4] yaw 3.351: "The Snow River bridge", its deck ends into the banks. D4 p4 "i got stuck here" [-538.1, -12288.4, 1121.1] yaw 3.101: Reedcutter's Cottage, the party against its porch step | outdoor |
| F81 | **Doors and openings** | D3 p1 "maybe mirror the doors in to on big door" [-8338.8, 16605.1, 1505.0] yaw 3.063: "Sandcaster's east gate", two arched single doors side by side on one wall (D-196 changed D3's tower doors after this pin). D3 p2 "maybe make the texture smaller, or use another door" [-10418.6, 21975.9, 1729.0] yaw 1.713: "The guild gate", one large ornate door picture with a stained-glass fanlight in a stone frame. D6 p1 "make the opening for ever building the same" [16201.4, -8825.5, 1665.0] yaw 0.425: a plain double door on a dark stone building (each building's opening differs). DD-01 p3 "there is a door floating" [-2200.0, 1190.2, 0.0] yaw 0.756: a tall metal door panel standing on a raised floor step | decider (Darkside door look), then outdoor; dungeon (DD-01) |
| F82 | **Clicks and prompts** | DD-09 p3 "make it clickable" [11198.4, -166.1, 640.0] yaw 1.673: two wooden wall boxes and a stand in an ivy-tile room. DD-19 p1 "make both clickable" [4651.0, 1209.9, 0.0] yaw 1.774: a "Ward lamp" plate on a wall (two of them?). D5 p1 "make it clickable" [-16760.7, -12714.6, 1889.0] yaw 1.269: a sandstone altar block between two pillars, the gods' "+15 to every statistic" text on screen. D5 p3 "make it clickable" [-14487.2, 12664.2, 2689.0] yaw 3.752 pitch 24.6: the underside of a lean-to roof, "You put your backs into it and tear the place apart" on screen. D6 p2 "make it clickable" [-14242.8, -11282.5, 1953.0] yaw 3.094 (TB): a "rock" with a small fire by tents (a campfire without D-104's event?). DD-05 p3 "why do i get this prompt here?" [1049.7, 1635.0, 640.0] yaw 3.584: "Nothing here" over a bed or bench by a door. D3 p10 "sometimes the mirror works, or is is enabled, and i really dont know what this triggers" [-15119.3, 16590.2, 1521.0] yaw 3.122: Sandcaster's "Magic Mirror" | outdoor, dungeon (their clicks); engine/data (the mirror) |
| F83 | **Dungeon faces: z-fighting, clipping, tight spaces** | DD-09 p2 "z-fighting" [8244.6, 1433.0, 640.0] yaw 0.777: a portcullis against an ivy wall. DD-09 p4 "z-fighting" [-5854.4, -1298.5, -513.8] yaw 0.411 pitch 29.6: a cave ceiling. DD-13 p1 "z-fighting" [5693.0, -1105.1, -176.0] yaw 2.044: plank walls and bark beams. DD-12 p1 "z-fighting" [-2268.3, 894.2, 0.0] yaw 1.727 pitch -46.7: a floor grate. DD-12 p4 [-645.7, 2745.6, -2560.0] yaw 3.882 and p5 [-1492.1, 2101.9, -2560.0] yaw 0.509: ivy and rock faces on the same wall. DD-01 p1 "clipping and no loot" [2182.3, -4334.8, -512.0] yaw 0.518: a "Rubble" model in the floor pattern. DD-12 p3 "is there a reason why the statues are looking at the wall" [7201.7, -423.5, -2560.0] yaw 1.341: dwarf statues on a ledge facing the wall. DD-15 p1 "maybe close this" [-2677.1, 1317.0, 768.0] yaw 1.562: a long narrow corridor. DD-21 p1 "this needs more space" [-1607.8, -1569.5, -512.0] yaw 1.554: a stair beside a wall, cramped. DD-08 p1 "how do i get there?" [2139.0, 3.0, 448.0] yaw 1.573: a stair up to an upper floor. DD-19 p2 "is the texture of the floor intended? If not this is not the only place where the texture is missing" [-2093.8, 1754.2, 640.0] yaw 5.224: a glowing white floor with a cyan grid | dungeon; decider (DD-19 floor) |
| F84 | **No loot** | DD-01 p1 and p2 "no loot" [644.7, -3523.2, -512.0] yaw 2.690: "Rubble" piles (barrels, crates, bones) give nothing. D6 p3 "Fire Elemental have no loot" [-15963.4, 5666.5, 1738.8] yaw 0.947 (D-182, in 3.5). D6 p4 "patrol has no loot, maybe it is also intended" [-18775.7, 13132.8, 1729.0] yaw 6.197 (D-182's robots, in 3.5) | engine/data; decider (DD-01 rubble) |
| F85 | **Monsters and their looks** | DD-09 p1 "monster is stuck" [2126.1, 351.8, 0.0] yaw 2.925: a monster on a cave floor behind a ledge. D4 p1 "octopod is not attacking" [9106.5, -8192.1, 1057.0] yaw 1.140 (U-19/D-200 after this pin). DD-12 p2 "isn't that a Minotaur?" [884.2, -2870.4, -1280.0] yaw 2.544 (TB): Gorgons drawn with the Minotaur model. D4 p10 "maybe use a female dwarf :D" [16158.6, -6121.6, 1092.8] yaw 3.236: "A mermaid of grey stone ... 'Mirabeth, who waited.'" drawn as a bearded dwarf | dungeon (DD-09); engine/data (D4 p1 check); decider (Gorgon look, the mermaid statue) |
| F86 | **Interface, spells and services** | DD-05 p1 "i can change the cloak but i cannot right click on it on the paperdoll" [1490.9, -1521.8, 666.8] and p2 "i can right click on it, but it has a very small window": the worn cloak on the paperdoll; its right-click popup is too small. DD-06 p1 "the reach of spirit lash is strange. Sometimes it is not reaching the monster, even it is in plain sight." [-673.6, 825.8, 1280.0] yaw 4.978 (TB). DD-25 p1 "it cost food to save here" [2101.8, -1.4, 0.0] yaw 3.125. D3 p12 "she sells chains and plates" [-2819.1, 10926.3, 1249.0] yaw 3.673: "Robes and Cloaks" sells chain and plate armour | engine/data (shared UI: MM6–MM8 too) |

Agents: **dungeon** (F81 DD-01, F82 DD-09/DD-19/DD-05, F83, F85 DD-09), **outdoor** (F78, F79, F80, F81 after the
decider, F82 D5/D6), **engine and data** (F84, F85 D4 p1, F86, F82's mirror). **Decider** first (D-201–D-206): the
mermaid statue, the Gorgons' look, the Darkside door and opening look (D3 p1, D3 p2, D6 p1), DD-19's glowing floor,
D2 p5's palisade enclosure, D4 p2's boat, DD-01's rubble loot.

## Rules for every agent of this round

- Read AGENTS.md, [AGENT_GUIDE.md](../AGENT_GUIDE.md) (§5.1 "Change a map" is the map workflow: generator → regen →
  build → private hard-link root → checks → playtests → own screenshots → install into `assets_dev` → bake straight
  after; §5.2 "Fix a fault the user reported"), [level_generation/projects/xeen/README.md](../../../level_generation/projects/xeen/README.md)
  (per-map regenerate commands), [briefs/FEEDBACK_FIX_RULES.md](../briefs/FEEDBACK_FIX_RULES.md) and this file.
- **First** capture every pin of yours on the current build at its pose (render hud off) and say which ones the
  current maps already fix; resolve those with the after picture (`oymap pins resolve`).
- **Fix at the source, then every site of its kind, with a check** (generators, kits and shared tools, never only an
  installed file; generated tables and Lua are never edited by hand: `tools/xeen/build_world.py --only <module>`).
  Add the check to `tools/xeen/regressions.sh` when it is a gate.
- Design questions that are not obvious: take the option cheaper to undo, say so, and list it under DECIDE; never ask
  the user. Pins held for a decider: work on them only after the orchestrator relays the answer.
- **Never** `git add/commit/stash/reset/restore --staged`. Never edit `world.yml`, `source/maps.yml` or DECISIONS.md
  (the orchestrator's). Never kill a PID you have not just checked with `ps -o pid,ppid,cmd -p <pid>`; never a parent.
- Locks: a map's `flock output/xeen_locks/xeen_<stem>.lock`; bakes `flock output/xeen_locks/bake.lock`; C++ builds
  `output/xeen_locks/cpp_build.lock` (only the engine agent builds C++; everyone else uses the released
  `build-xeen/game/openyamm` and `openyamm-studio/build-xeen/oymap`; Map Studio changes go to the engine agent as a
  REQUEST with an exact spec). Heavy jobs through `tools/heavy.sh <cap>` (game run or scenario 6, oymap build 8,
  bake 16, C++ build 24 with -j12). Game runs headless with `SDL_AUDIODRIVER=dummy OPENYAMM_START_MINIMIZED=1`, your
  own `--user-data` under `output/xeen_fb/p7_<you>/`. Scratch in `output/xeen_fb/p7_<you>/`, never /tmp.
- Other sessions (Hesper, MM9, MAW) share the PC and the checkout. Do not build `build/` or Vulkan. Shared files
  (`tools/xeen/regressions.sh`, `check_*.py`): small targeted edits, re-read just before editing.
- End checks before you report: `python3 tools/lighting/stale_bakes.py --check` 0 for your maps,
  `python3 tools/xeen/build_world.py --check` 0, your maps' playtests and `oymap audit --world xeen` 0 errors on them,
  the `tools/xeen/regressions.sh` gates you touched.
- Look at your own screenshots of every visible change (render hud off) before calling it done.
- Report in your own section under "Results" below (cause, fix at the source, sites found/fixed/left, the check,
  pins resolved, before/after picture paths, anything left), then reply to the orchestrator:
  DONE / STATE / SITES / REQUESTS / DECIDE / NEXT. If your context runs long, stop at a clean checkpoint (no map
  half-installed) and say exactly where.

## Results

### Round summary (orchestrator, 2026-11-27 ~04:00)

**59 of the 62 pins are resolved** with after pictures. Three are open with replies on DD-09: p1, the stuck monster,
and p4, the cave ceiling, did not reproduce; p3's boxes are clickable from close by (the player stood 900–1,300 away).
Decisions D-201 to D-207 (D-203 by a panel of three that converged in round 2) are implemented; D-208 (wall fixtures
that snag walkers, found through DD-26's hostility test) is fixed in the engine (game 04:56:01).

**Binaries.** Game 2026-11-27 04:56:01 (unit 3276/3276; 02:41:19 kept as `openyamm.prev_d208`). Changes, all shared:
- D-208: an indoor actor held by a decoration or sprite object at a wall goes round it (MM6–MM8 too; party and
  outdoors unchanged);
- indoor right-click inspect is pixel-accurate;
- indoor area spells reach monsters in unvisited rooms;
- keyboard Use skips hidden outdoor faces;
- a water reflection capture serves water near its height;
- world `house_rules` rows (comment and header rows skipped);
- MAW: Master Spirit Lash 1152 (DEVIATIONS 207), saving free on maps with nothing to clear (206).

oymap 02:38:41 (studio tests 557/557):
- door leaves 2 inside their frames;
- yes-only questions as Yes/No buttons;
- bridge kerb ends closed;
- buttress `front`;
- scatter clearance around clicked decorations.

**Rebuilt, installed and baked this round:**
- outdoor: D1–D6, X1–X5, X7;
- open-air: D7, P1–P4;
- dungeons: DD-01–DD-26 (every one), FD-01–FD-04, XD-01–XD-16, XD-18–XD-27.

**New models:** `xeen_statue_mermaid` (row 4070, free) and the bronze Gorgon tier on `xeen_m484`.

**End checks:**
- `tools/xeen/regressions.sh` 85 PASS, 0 FAIL (after D-208), with this round's new gates: check_faces --indoor ceilings
  (482 → 365), check_deco_facing, check_pale_floors, check_stairs, check_empty_prompts, check_door_leaves, heaps,
  deco_figures, door_check (all rules), town_fit_check, wall_check, check_cliff_feet, check_click_clear,
  check_wiring_rules, and the new scenarios;
- stale bakes 0, `build_world --check` 0.

Open after the round:
- Outdoor actors that touch a decoration walk through it (older than D-208, not pinned by players; a separate item).
- Map Studio: a `top: follow` wall bases itself on the land along its line, not across its thickness (X1 `wall_run_5`'s
  foot 64–154 over the meadow, also on HEAD); then rebuild X1 and add `walls.foot_gap`.
- D6's boarded mine frames on a steep crag foot (look at D6's next rebuild); `town_fit_check walls.ramp` reads fence
  rails as paving; X7 `check_reach` spawn 40 out of bounds (HEAD too); XD-12's L3 `rooms.yml` keeps the old roof
  outline; 255 dungeon face findings not re-triaged; old `textures.*` audit errors (D1 1, D3 8, D4 1, D5 9, X1 6, X2 17).
- Water reflections on a sloped river stretch are approximate (D4: the far bank mirrored as a dark arch,
  `output/xeen_fb/p7_engine/water/cmp_water.jpg`).
- Non-Xeen maps change at their next Map Studio build: Map Studio's mm6–mm8 dungeons (6d01, 6d16, 6d18, cd2, hive,
  scifi, 7d06, 7d23, d05, d20) and outdoor maps (outd3, oute3, 7out02, 7out03, out02, out06); Hesper's hive d01–d14,
  cinder, vharakesh, kreegfall.
- New English text (the mirror lines, the rubble find, the Yes/No questions) needs `tools/l10n.py` at release. MAW
  DEVIATIONS rows 206 and 207 are new (another session works on MAW).
- Lane G: `tools/xeen_site/story/side_darkside.yml` still quotes "Snuff it? Yes".

### F81 DD-01, F82 dungeons, F83, F85 DD-09, D-204, D-206 (agent xeen-fb6-dungeon with sub-agents -a and -b, 2026-11-27; for A7, A8, tools)

Scratch `output/xeen_fb/p7_dungeon/` (`runmap.sh`/`cyc.sh`/`post.sh`/`tour.sh`; before captures of every pin on the
3.5 build `before/<map>/`, side by side with the player's `before/sm/<map>_pN.jpg`; after `after/<map>/`, sub-agent -b's
`b/<map>/`). Every rebuilt map: `regen.py`, audit 0 errors, check_drops 0, monster fit 0, every playtest passing from
its stage, installed, baked, MAW pack reserve rerun. Rebuilt and installed: DD-01, DD-05, DD-08, DD-09, DD-12, DD-15,
DD-19, DD-21, FD-04. End: `stale_bakes --check` 0, `build_world --check` 0 differ, `xeen_balance --check` 82 maps,
`key_npcs --write`, `check_actor_heights` clean, every gate below exit 0. No C++ built. None of the pins was fixed by
the current maps before this round.

**F83, z-fighting (DD-09 p2, DD-12 p1/p4/p5, DD-13 p1; DD-09 p4).**
- *The check.* `tools/xeen/check_faces.py` (back-to-back and coplanar drawn faces) already ran on BLVs, but its ray
  test took cut-out faces (bars, cages, grates) as walls, so a leaf's underside on a sill or a gate's end on a cage side
  seen through the bars counted as hidden. Rays now pass through cut-outs (`see_through`, check_cutout_backing's
  list). World: 496 findings on 69 BLVs (78 new through bars), the triage by cause in `faces_triage.txt`: door leaves
  64, two rooms' walls in one plane 20, blocks and room surfaces about 400 (D-171's old pairs). Gate: `--indoor
  --counts tools/xeen/check_faces_indoor.yml --check` in `regressions.sh`, a ceiling per map that no rebuild may
  raise (`--write-counts` lowers it); 482 now.
- *Two rooms' walls in one plane* (DD-12 p4/p5, ivy and rock on one wall): the Fifth gate hall's east wall and the Soul
  Maze S's west wall lay at x -864 with no thickness; `dd12/gen.py` `gate_hall5` ends at -896. Resolved. The same kind
  left (each map's generator, at its next rebuild): DD-04 1, DD-16 10, FD-03 1, XD-12 4.
- *Cage gates through their bars* (DD-09 p2): `dd09/dress.py gate()` stands each gate 2 short of its sides and 2 over
  the floor (5 gates); DD-09 9 -> 1. Resolved.
- *Door leaves* (DD-12 p1, the lift gate's underside on its sill; the cells' bars; the gate pairs' meeting ends;
  DD-13 p1, a trapdoor's ends in the shaft walls' planes while it swings, found by -b on Graalg's ladder): the studio's
  door builder. REQUEST below; DD-12 p1 and DD-13 p1 replied, open until it lands. DD-13 not rebuilt (nothing in
  `gen.py` can change it).
- DD-09 p4 (cave ceiling, a torch): no seen pair at that pose, no flicker in a still; replied, open.

**F83, statues facing the wall (DD-12 p3).** Alamar's four statues had no `facing` (east, into the wall); now 180.
New `tools/xeen/check_deco_facing.py` (`deco.faces_wall`: a statue row with a wall within 256 ahead and twice the room
behind): 5 -> 0 (FD-04's fountain turned to its doorway too, then sta1a dropped from the list as round). Resolved,
`after/dd12/06-p3wide.png`. Gate in `regressions.sh`.

**F83, tight spaces (sub-agent -b).** DD-15 p1 "maybe close this": the long corridor was the closed tunnel under the
registry stair (open steps, side walls to the floor); all three DD-15 stairs solid, 256 of floor before each foot,
32 off the walls. DD-21 p1 "needs more space": the landing stair's foot 64 from the wall; landing, heart-culvert and
crypt stairs solid and widened, the outfall basin 48 deep (check_drops). Both resolved. New `tools/xeen/check_stairs.py`
(foot room under 160, a lane 74–202 beside a flight, a tunnel under a flight), gated with ceilings in
`check_stairs_counts.yml`: 18 left on DD-06 1, DD-08 4, DD-14 3, DD-17 2, FD-01 3, FD-02 2, FD-03 1, XD-01 2.
DD-08 p1 "how do i get there?" (sub-agent -a): the stair was reachable; a 64 slot beside a 256 flight in a 384 room
led the party under the head. Both DD-08 wall stairs fill their rooms; new `playtest_wallstairs.yml`. Resolved.

**F81, DD-01 p3 "door floating"** (-a): the sluice gate stood wedged in its channel with nothing at its ends; two posts
floor to ceiling. `check_door_leaves.py` new rule `leaf.free` (0 sites on 69 maps), gated. Resolved.

**F82 clicks.** DD-05 p3 (-a): a spared cleric's bed re-ran its spent hook, whose empty line opens a window; the bed now
says "Nothing here." on the status line. New `tools/xeen/check_empty_prompts.py` (gated): same fault fixed on DD-01's
Valio chest; left as pending with A3/A8/A5: DD-20's four cages, DD-26's bed, X2's bank chest (`else_status: true` on
the hooks). DD-19 p1 (-a): the Ward lamps already clicked but asked a typed "Snuff it?"; a click now snuffs them.
DD-09 p3: the two boxes are the chapel's dials and the stand the Book's lectern, all clickable within reach (checked by
interact: events 22, 23, 6); the pin stood 900–1,300 away. Replied.

**F85, DD-09 p1** (monster stuck behind a ledge): not reproduced (the dark band is a wall texture, monster fit 0);
replied, open.

**D-204 (DD-19 p2)** (-a): Hall of Mirages floor `d2flor3`, the font's top `7wtrtyl` water; resolved. New
`tools/xeen/check_pale_floors.py` (`floor.pale`, x4 master luma >= 175 on floors), kept list
`check_pale_floors.yml` (cloud, snow, sandstone, a trim; XD-11's `orair32` pending at A7), gated at 0.
**D-206 (DD-01 p1/p2)** (-a): `common/heaps.py` (`HEAP_LUA`, `apply`, `--check`), run by `regen.py`, gated; both
Rubble heaps give one level-2 item once, then "Nothing here." (`playtest_heaps.yml`, also after a reload); the
shingle-mound model swapped for the crate heap and moved off the curved wall (p1's "clipping"). Both resolved.

**Left:** DD-12 p1, DD-13 p1 (studio REQUEST), DD-09 p1/p4 (not reproduced), DD-12 p2 (D-202, 3D lane). The faces
ceilings (482) and stair findings (18) wait for their maps' next rebuilds; DD-21's one ledge-shot error is on HEAD's
map too; FD-04's ledge-shot error unchanged.

### F84, F85 D4 p1, F86, D-207 (agent xeen-fb6-engine with sub-agents -lash and -cloak, 2026-11-27; for A1, A2, A3, A4)

Scratch `output/xeen_fb/p7_engine/`. **Game released 01:51:15, then 02:34:31** with the outdoor agent's two requests
(`output/xeen_fb/p7_engine/release.sh`, cp + mv, `cmp` identical to the tested `openyamm.a1`; built by `build.sh` under
`cpp_build.lock`, heavy.sh 24, -j12). The oymap is not released (studio items handed over). Unit tests **3274/3274**.
`tools/xeen/regressions.sh` on the private binary: **73 PASS, 0 FAIL** (02:30). Pins resolved: DD-05 p1, p2, DD-06 p1,
DD-25 p1, D3 p10, D4 p1, D6 p3, p4, D2 p1, p2, p4, D4 p9. D3 p12 claimed, waiting on one world.yml line (REQUEST).

**DD-05 p1/p2, the worn cloak cannot be right-clicked (shared UI, every world).**
- Cause: indoors the right-click inspect tested only rectangles, topmost first
  (`IndoorGameView::updateItemInspectOverlayState` passed `requireOpaqueHitTest = false`). The cloak is the paperdoll's
  lowest layer, so the armour's, weapon's and boots' rectangles won over its drawn pixels; it answered only from a thin
  strip where nothing is drawn (p2's "very small window" is that strip). Left-click pick-up and the outdoor inspect
  always tested the picture's pixels, so swapping worked.
- Fix: indoors calls the shared `updateStandardHudItemInspectOverlayFromMouse` as outdoors (also gives indoor solo-bar
  inspect). The rect-only option is removed from `tryPopulateItemInspectOverlayFromRenderedHudItems`,
  `updateRenderedHudItemInspectOverlay`, `updateStandardHudItemInspectOverlayFromMouse` and the dead
  `GameplayStandardUiFrameConfig::requireOpaqueHudItemInspectHit`, so no view can choose it again.
- Check: the UI tour `output/xeen_fb/p7_engine/cloak/paperdoll_cloak_inspect.yml` (gameplay trace must read 909 then
  85): Xeen DD-05 and MM7 7d05.blv read `909, 85` now (`85, 85, 909` before). Picture
  `output/xeen_fb/p7_engine/cloak/after_in/p_1330_560.png` (the cloak's full popup); before: `cloak/sheet2.png`,
  MM7 `cloak/sheet4.png`. Popup size: full in every capture; only an unidentified or broken item shows the short
  state-only popup (by design).
- MM6–MM8: indoor right-click on overlapping HUD items now picks the drawn one (paperdoll layers); outdoors unchanged.

**DD-06 p1, Spirit Lash misses monsters in plain sight.** Probe (sub-agent) `output/xeen_fb/p7_engine/lash/`.
- Cause 1 (engine, every world): `IndoorWorldRuntime::collectMapActorIndicesWithinRadius` skipped every actor in a
  sector the party had never stood in (the activated-sector list lost its visible sectors in e869937646), in sight or
  not. At the pin the thieves came out of the practice room, which the party had not entered. Fix: distance and line of
  sight decide, as outdoors and as targeted spells indoors. Also reaches the other indoor area queries (Turn Undead,
  Mass Fear, Wing Buffet, splash, item blasts, monster death explosions) in rooms the party has not entered.
- Cause 2 (MAW): `MawSpellRules::spiritLashRadius` gave Master 384, half of Expert's 768 (MAW's hook raises Master's
  256 to 384, so Master is meant to reach further). Now 1152 at Master (half as much again), 768 otherwise.
  DEVIATIONS 207. A Sekhem's Spirit caps at Master: this was the player's case.
- Tests: doctest "indoor area spells reach an actor in sight in a room the party has not stood in"
  (`IndoorActorDetectionRuntimeTests.cpp`, in sight and behind a wall); `MawAuditCombatSpellTests` updated; scenario
  `tests/scenarios/xeen/dd06_spirit_lash_reach.yml` (at the pin, one Master lash kills thieves at 500, 650 and in the
  next room; fails on the old game), in `regressions.sh`. MM6 `maw_solo_talent_targets_indoor`, `mm8_party_hit_reach`
  pass.

**DD-25 p1, "it cost food to save here" (MAW Nightmare).**
- Cause: MAW charges 2 food for a save indoors (10 with enemies near) until the map is cleared; a map with no monster
  that counts (Bosco's Hall: villagers only; also DD-03, XD-07, XD-13's town halls) never completes, so it charged for
  ever. Not an event: the save flow (`GameApplication::saveFoodCost`).
- Fix: `MonsterRules::saveFoodCost(..., nothingToClear)`: a map whose kill progress counts no monster, slain or alive,
  hidden or not, stands cleared (free). DEVIATIONS 206. Dungeons still charge (`maw_save_food_refund.yml` passes).
- Tests: `MawMonsterLevelTests` (DD-25 free, the same map with monsters 2); scenario
  `tests/scenarios/xeen/dd25_save_free_in_town.yml` (food 20 stays 20; 18 on the old game), in `regressions.sh`.

**D3 p12, "Robes and Cloaks" sells chain and plate (A4/A1).**
- Cause: a shop's stock is an engine `house_rules` row; every engine armour row sells helms and gauntlets on top and
  body armour below, and no row sells only cloaks, belts, boots or amulets. gen_towns picked the first quality-4 row.
- Fix at the source: a world may add its own shop rows. Engine: `MergedHouseRuleTable::appendWorldRows` and
  `GameDataLoader::appendWorldHouseRuleRows` read world.yml's `house_rules` contribution (rows under the engine's
  section titles, keyed by an id in the world's houses range, never a taken row). gen_towns: a shop whose `kinds`
  (and an armour shop's new `bottom`) match no engine row gets its own rows keyed by its house id (Standard at its
  quality, Special one up) in `data_tables/house_rules.txt`, typeIndex = house id; it refuses while world.yml lacks the
  entry. TOWNS_FORMAT §3 documents it.
- Check: `towns.py --strict` compares every shop's name with its stock (a named kind must be sold; a shop named only
  for accessories sells nothing else). Sites: D3 4642 Robes and Cloaks, 4643 Necklaces of Note, 4644 Belts and
  Buckles, 4645 Boots for the Road, X5 4255 Furs and Fittings. **X5 fixed** (`bottom: [leather, chain, plate,
  shield]`: engine row 7, `--only gen_towns`, one house_data cell). **D3's four wait** for the world.yml line; ready:
  `output/xeen_fb/p7_engine/d3_stalls_apply.py` (kinds cloak, amulet, belt, boots) and the scenario
  `tests/scenarios/xeen/d3_stalls_sell_their_names.yml`, which passes in a private root with the line and the rows
  (`coop shop` now ends ", kinds: <equip stats>."; e.g. "stock of Robes and Cloaks: 4 things, ..., kinds: Cloak.").
  Doctest "a world's own shop rows in house_rules stock a stall by its name (D3 p12)". Until then `towns.py --strict`
  shows these 4 errors.

**D-207 / D3 p10, the Magic Mirror (for A3).** `Xeen.useMirror` (`xeen_common.lua`, hand-written) says each state
through `tr()`: the first touch (status line), the Darkside asleep with Ellinger's hint, awake and alone with
"Mirrors stand in {towns}", and "Where to? The mirrors of {towns} do not know you yet." beside the choice; the flat
line is gone; helpers `Xeen.townList`, `Xeen.mirrorTowns`. Frames: D1, D3, D4 and D6 mirrors are studio `portal`
things whose ring faces run the same event as the glass (`openyamm-studio/core/OutdoorThings.cpp`, the portal builder),
so no `also_doors` is needed. Scenario `tests/scenarios/xeen/mirror_states.yml` (asleep hint and qbit 119009, awake
list, the not-yet list, travel to Castleview's square) passes; `x5_winterkill_mirror_opens` passes; `quest_stub.py`
19/19. Picture `output/xeen_fb/p7_engine/shots/d3p10_after/asleep.png`.

**D4 p1, octopod not attacking: by design on the current D4.** Pinned on 3.4 before D-200. At the pin the party stood
3,485 from the nearest Great Octopod's home (actor 18, leash 1,500; it notices within 2,560). 1,200 closer on the
same line it targets the party, inks it within 20 s and stays over its water
(`output/xeen_fb/p7_engine/probes/d4p1_closer.yml` passes; at the pin `d4p1_pin_octopod.yml` shows no targeting).

**D6 p3/p4, no loot: fixed by D-182 (3.5).** D6's own placed rows killed leave gold: actor 0 Lesser Fire Elemental
11620, 6 Fire Elemental 11621, 26 Patrol 11610, 34 Annihilator 11611 (`probes/d6_placed_loot.yml` passes);
`elementals_leave_loot.yml` passes.

**Checks.** `build_world.py --check` 0 differ; `stale_bakes.py --check` 0 (no map touched); `quest_stub.py` 19/19;
regressions 70 PASS (with `mirror_states`, `dd25_save_free_in_town`, `maw_save_food_refund`; `dd06_spirit_lash_reach`
added after). Also passed: `coop/net_guest_shops`, `journal/teacher_ledger_jadame`, `elementals_leave_loot`.

**Dungeon agent's request 3 (for A3).** `else_status: true` on q-d22.camilla, aretha, isabella, rhett, q-d28.bed and x2.bank_chest (`source/quests/q-d22.yml`, `q-d28.yml`, `source/npcs/x2.yml`); `--only gen_quests` (six `elseStatus = true` lines in `xeen_quests.lua`), `--check` 0; `check_empty_prompts.py` 0 with its PENDING list emptied; `quests.py` 0 errors, `quest_stub.py` 19/19.

**Outdoor agent's RQ-1, water without a capture (F78: D2 p1, p2, p4, D4 p9; every world).**
- Cause (the outdoor agent's measurement, confirmed): the two planar captures served only water at exactly their
  plane's height; a river laid down the land in 32 steps has a level every 32, and every other level and all sloped
  water (one height-less surface for the whole map) drew the flat, much darker sky colour: a straight-edged dark patch
  at each seam.
- Fix: `game/render/WaterMath.h` `WaterCaptureReach` (160) and `waterCaptureServesLevel`; `WaterRenderer::prepare`'s
  `serves` gives a capture to water (not mirrors) within that reach of its plane and below the camera, sloped water
  included. `OutdoorTerrainMaterials` groups sloped water cells by their mean level in steps of 32 (each group has a
  height) instead of one surface. Doctest "a water capture serves the water levels near its plane, sloped water too,
  not far ones (F78)".
- Pictures: `output/xeen_fb/p7_engine/water/cmp_water.jpg` (left the released game, right the fix: D2 p1, p2, p4,
  D4 p9): the dark rectangles are gone; far water past the reach keeps the old fallback. MM7 7out04 and 7out02 start
  views: no change beyond animation noise (`water/cmp_7out02.jpg`); a dedicated MM6–MM8 multi-level water pose was not
  captured.

**Outdoor agent's request, keyboard Use on hidden faces (F82; every world).** `OutdoorInteractionController::
pickKeyboardInteractionInspectHit` built its face candidates from the map's static face flags, so a face an event hid
(SetFacetBit Invisible) still answered the keyboard. It reads the map's current flags (`MapDeltaData::faceAttributes`,
as the mouse pick) now; the candidate cache already refreshes on `outdoorSurfaceRevision`. Scenario
`tests/scenarios/xeen/outdoor_hidden_face_not_used.yml` (D3's south gate leaves answer Use, then, hidden, nothing;
fails on the old game), in `regressions.sh`; the scenario step `press_interact: {expect: {kind: none}}` is new
(`ScenarioRunner.cpp`).

**D3 p12 landed (02:41).** The first try with the world.yml line broke the Xeen load ("unknown section 'Index by
type'": build_world writes a `# Generated by` line first, and `appendWorldRows` skipped only row 0). It now skips `#`
comment rows and the column header wherever it is (doctest case on a file with the generated comment). Game released
**02:41:19**; the `house_rules` line is back in world.yml (temp + rename, after `house_exits`); `--only gen_towns`
(nothing left to change), `build_world --check` 0; `towns.py --strict` has no shop errors; from `assets_dev`
`d3_stalls_sell_their_names.yml`, `mirror_states.yml` and `shop_stock.yml` pass; the stalls scenario joined
`regressions.sh`; D3 p12 resolved. Unit tests 3274/3274.

**Studio items 1 and 2** (door-leaf planes, yes-form questions) moved to xeen-fb6-studio: implemented here by two
sub-agents, built privately and tested (oymap_tests 555/555), **not released**; handoff
`output/xeen_fb/p7_engine/studio_handoff.md`.

**Left.** D3 p12's four stalls (REQUEST). The cloak's UI tour stays a scratch check (no UI-tour folder in tests/).

### F78-F80, F82 outdoors, D-203, D-205 (agent xeen-fb6-outdoor with sub-agents -d3 and -d56, 2026-11-27; for A5, A6, A1, tools)

Scratch `output/xeen_fb/p7_outdoor/` (`tools/run.sh <key>`: regen + build until two builds are identical, then
`stage_check.sh` from a hard-link stage (gate, audit with no new error, door/wall/reach/props/empty-zone checks, every
playtest and the map's extras), `a6_install_baked.sh`, the installed checks, `level_pads --check`, a second regen;
`pintour.py`/`shoot.sh`/`pair.py` for HUD-off captures at the pins' poses). Before pictures on the 3.5 build:
`before/<map>/`, sheets `before/pair_<map>.jpg` (original | current); after: `after/<map>/`, `after/pair_<map>.jpg`.
**Rebuilt and installed with their bakes, every playtest and extra passing from the stage, second regen identical:**
D2 01:50, D5 01:54 (-d56), D6 01:59 (-d56), D4 02:03, D3 02:07 (-d3). `stale_bakes --check` 0, `build_world --check`
0 differ. **On the current build before work every pin of ours still showed except D4 p14** (the crag cave's black
triangle, gone since R1's shell winding; resolved with the current picture).

**F78, the dark rectangles on rivers (D2 p1, p2, p4, D4 p9): the renderer; REQUEST RQ-1.** With
`video.water_reflections=false` the same poses draw evenly (`before/cmp_refl.jpg`). D2's Glimmerbrook and D4's Snow
River have no `level`, so the studio lays them down the land in 32 steps; the materials terrain makes a plane per level
and one `sloped` surface of the rest, `WaterRenderer::prepare` captures only the two nearest planes, and every other
plane and the sloped water take the flat sky-colour fallback, much darker than the captured sky: the seam is a cell
edge or a triangle diagonal. The only two Xeen rivers without a level are these (lava runs on X7/D6 have no
reflection). Pins left open for RQ-1.

**F79.**
- D4 p5, p6, p7, p12 (jetties, the ferry, the skiff: "missing texture"): `raiseBridge` gives a bridge's kerbs no end
  faces (the walkway has them): every kerbed bridge shows hollow kerb ends, 21 in the world (list in RQ-2). REQUEST
  RQ-2; pins open until it lands and D4 is rebuilt (the other maps at their next rebuild).
- D4 p2 (the beached boat): its hull a closed shell, sides 40 thick (a level `ruin` of no gaps). Resolved.
- D4 p3, p4 (the ridge across the street; stuck at Reedcutter's porch): one cause, the guild's back stair, a 384
  `wedge` hatch in the lane whose shell hung 131 over the street and left a 0.1-cell slot by the porch. Now a 256 pit
  flush against the guild's wall. New check `check_faces.py shell.rim_gap` (a hatch's open edge over 32 over the land):
  other sites X1 `shaft_head` (192) and D1 `dd01_hatch` (72), kept in `check_faces.yml` until their next rebuild.
  Resolved.
- D2 p3 ("an invisible wall" by the great tree): measured with a walk probe (`d2/probe_p3.yml`: the party stops dead
  after 231 at headings 187 and 210 degrees). The studio slopes every buttress's top at exactly 45 degrees (normal z
  0.7071, under the game's WalkableNormalZ 0.70767) and refuses a front under the floor, so the tree's roots are slide
  faces the party sticks on beside the trunk; no data fix exists. REQUEST RQ-3 (a buttress `front`); check
  `town_fit_check houses.buttress_step` listed with `--list` (8 sites on D1, D2) until it lands. Open.
- D2 p5 (D-205): palisade ends 16 inside each gate's frame (both forts; 400 high, so the tops no longer meet in one
  plane), groups 1/2 on the gates' aprons 985-1,625 from the arrivals (`check_d85 --kept-group 1 --kept-group 2`: 16
  kept lines, 0 errors). New `door_check.py doors.wall_gap` (0 on all 13 maps). Resolved.
- D3 p4 (-d3, with p5/p6): the wizard quarter's step lay one cell in front of its retaining wall, so the street climbed
  168 to the wall's foot; the step now lies behind the wall under a paved walk. New `town_fit_check walls.ramp` /
  `walls.trench`; other sites X1 `terrace_wall_4`, `terrace_wall_5`, X2 `south_wall_5` in `town_fit_pending.yml`.
- D3 p7 (-d3): the spring's fall was laid along the gorge head and poured east out of a flat earth block; it pours
  south out of the head's gap with crags. D3 p8, p9 (-d3): the gorge's rock faces filled only part of their cells
  (128 slots, a trough behind them); they fill their cells and overlap at the joints. New `wall_check walls.slot`
  (other site X1 `wall_run_5`/`terrace_wall_5`, a 152 slot). Resolved.
- D5 p2 (-d56): a cliff line with no fall in the land function made a one-node trench 700 deep; removed (the east half
  ends at x 90, Bosco's crag's `down` side fixed). Same kind on D6 (the Sardaj line), removed. New
  `check_cliff_feet.py cliffs.trench`; left: D1 cliff 8, D2 cliff 1, D3 cliff 3, D4 cliffs 2-4. Resolved.
- Extra site (orchestrator, D6 (13900, -10496)): not a fault; the camera stood inside the Temple of the Dead.

**F80.**
- D3 p3, p11 (-d3): two placed palms inside house 7 and the Appraiser's Tower, moved. New `town_fit_check
  decorations.in_building`. Resolved.
- D3 p5, p6: see D3 p4. Resolved.
- D4 p8: Magic Mountain's stand mixed the leafy tree25 into the snowfield; above the snow line it holds pines and snow
  trees. New `town_fit_check decorations.on_snow` (installed maps, from the terrain weights): 3 sites on D4, 0 elsewhere.
  Resolved.
- D4 p11: MM7's egg-on-bones lies 12 into the land (D4's two sites, `BONES_BED`). Resolved.
- D4 p13: the Snow River bridge sat on the lip where the river drops 96-160 to the lake, its ends under beach corners
  the studio holds at the upper water's level; the crossing and its junction moved 1.5 cells upstream (row 51.5).
  Resolved (picture `after/d4/*-snow_bridge_w.png`).
- D6 p5 (-d56): Alamar's NE tower's walls stopped 256 over the cliff foot; new `common/wild.py building_feet` (every
  outdoor map: a building with a `floor` gets a foundation reaching the lowest land beside its walls; D1's mill takes
  192 at D1's next regen) and `town_fit_check houses.foot_gap`. Resolved.

**F82 (-d56).** D5 p1 (altar), D5 p3 (lean-to) and D6's archers' camp: every face already carried the click; the
player met a typed "(Yes/No)" `AskQuestion`. Each is one click with the line on the status bar; the torn lean-to and
burned tents hide on load. `check_wiring_rules.py ask.free` reads typed Yes/No; new test
`tests/scenarios/xeen/d5_d6_pin_clicks.yml`. D6 p2 (the fire): a scattered rock 83 from it took the crosshair; the
camp's terrace is cut out of the cinder scatter; new `check_click_clear.py click.crowded` (left: X7's Sablewing fire and
its cauldron, 71). Resolved.

**D-203 (D3 p1, D3 p2, D6 p1).** `common/classic_kit.py`/`.yml` `town_door` (-d56): D4 13 and D6 5 doors are single
128 x 256 leaves (D4's guild lost `door_height` 288 and its arch); D1's 33 wait for D1's rebuild (32 + the Castleview
Strongroom, which the rule as written converts: DECIDE). D3 (-d3): the east gate's pairs take left/right from their
outward normal, class rows `t30a03b1`/`b2` (wing, hand) and `hclgdr`, `hcsmdr`, `t07a03a`, `t07c03b` (single), the
wizard towers' 128 leaf. `door_check.py`: `doors.wings_swapped` (pairs across models; a pair's face looking at
another door's leaves within 128 is not judged: the gap between Sandcaster's gate pairs, never seen), `doors.town_leaf`
(TOWN_LEAF_LATER: X1 armour shop, X2 Barok's hut, X4 Carlawna's hut, X5 Glom's burrows as warnings),
`doors.unclassed` (listed, not failed, until rows exist for c1d1, t09a03c, xkportc, tavsmdr, jailc08oq3, a2c, 7trimda,
tentwal1). door_check: 0 errors on all 13 outdoor maps except D1 (33 town_leaf until its rebuild). Pins resolved.

**Checks into regressions.sh: none yet.** door_check (D1 until rebuilt), town_fit_check (X1/X2 `walls.ramp/trench`,
D3/X1 pending lines), check_cliff_feet and check_click_clear still have findings on maps not rebuilt this round; each
joins when its count is 0.

**REQUESTS (to xeen-fb6-engine; full text `output/xeen_fb/p7_outdoor/requests.md`):** RQ-1 water without a capture
(serve planes within reach of a capture and split the sloped water by level, or a sky fallback that matches the
capture); RQ-2 kerb end faces in `raiseBridge`; RQ-3 a buttress `front` (walkable roots); from -d56: keyboard
interact on hidden faces uses the static flags (`OutdoorInteractionController.cpp` ~4532, MM6-MM8 too) and the
studio's scatter clearance round a clicked decoration (`OutdoorPlaces.cpp clearOfPlaced`, x0.6).

**Left open:** D2 p1, p2, p4, D4 p9 (RQ-1); D4 p5, p6, p7, p12 (RQ-2 + a D4 rebuild); D2 p3 (RQ-3 + D1/D2 rebuilds);
D4 p10 (D-201's mermaid statue, waiting for the model). D1 needs one rebuild for D-203 (and picks up `building_feet`,
`shell.rim_gap`'s hatch); X1, X2, X4, X5 their outlier doors and wall ramps at their next rebuilds.

### D-202 (DD-12 p2) and D-201 (D4 p10): the Gorgon's skin and Mirabeth's mermaid statue (agent xeen-fb6-models, 2026-11-27; for lane S and A6)

Scratch `output/xeen_fb/p7_models/` (review sheet `review_sheet.jpg`: offline A/B/C, DD-12 before/after, D4 from four
sides). No Meshy, no paid service; no C++ built.

**D-202, DD-12 p2 "isn't that a Minotaur?"** *Cause:* by the source (dark.mon gives both picture 37), but MM8's
`m484_b` differed from the Minotaur only in its kilt. *Fix:* `worlds/xeen/models/xeen_m484.glb`, the Xeen copy of
`mm8_m484` (D-44), with a new skin `xmin_gorgon` through the tier system: three new mask channels (eyes, horns, hide)
on the shared texture, ramps per skin (A and C keep their look through fitted ramps), the hide dark bronze with
verdigris in the darkest (occluded) stops, blackened-iron horns, dull green glowing eyes (emission on the Gorgon's
material only), metallic 0.6 on hide and horns for this skin only (the shared metallic channel was empty; the other
skins' factor stays 0); kilt and axe unchanged. Xeen Minotaur A/B/C bind the copy (`m484_a`, `xmin_gorgon`, `m484_c`);
`monsters.yml`'s family note names it, `build_world.py --only gen_monsters` (0 table changes), `--check` 0 differ;
`--headless-validate-actor-models` 342 descriptors on 87 models, 0 refused; `model_dependencies.py` 0 broken. Tools:
`xeen_tiers_claude/add_region.py` (`bounds`, `shadow_until`/`highlight_from`), new `metal_skin.py`,
`build_minotaurs.sh` (README "D-202"). *Sites:* the Gorgon is the only Minotaur-family row; no other family needed a
change. **p2 resolved** (`gorgon/ingame2/01-p2.png`, `03-abc_close.png`; before
`../p7_dungeon/before/dd12/02-p2.png`).

**D-201, D4 p10 "maybe use a female dwarf :D".** *Fix:* `xeen_statue_mermaid` (row 4070, sprite 27070, outdoor binding
height 230, `yaw: facing`, `yaw_offset` -90), built from dec94's recipe in
`level_generation/decorations/xeen_mermaid_claude/` (README there): MPFB2 CC0 woman, no wings, seated sideways on a rough
rock, fish tail with carved scales over its front and round its side, fluke over the edge, long hair down her back,
grey stone at dec94's outdoor gain, plinth 160 x 160 x 40 with a plain plaque on the side opposite her face; LOD 4,695 /
2,210 / 721 / 396; `check_winding` 0; installed with `tools/install_model.py --world xeen`. *D4:* `d4/gen.py`
`thing:mirabeth` uses it with `turn: toward_lake(...)` = -173 (she looks west over the open water; the plaque faces the
land); text unchanged. Outdoor decorations take `turn` (clockwise from east in cell axes), not `facing`. D4's L3/L4
sketches are regenerated (`regen.py d4`: only those two lines differ); a scratch build installed into a hard-link root
showed it placed (`mermaid/placed2/`). **D4 is not installed or baked** (orchestrator: the follow-up D4 rebuild takes it
with the bridge-kerb fix); p10 has a reply, not resolved.

**The check:** `tools/xeen/deco_figures.py` (+ `deco_figures.yml`: the figure decorations and the words each supports,
the decision's lexicon, a `kept` list). It reads every installed map's L4 placements of a figure decoration with their
player-visible title and click text (sketch effects and events, objects.yml with wiring.yml; notes and quest hooks not
read). `figure.mismatch` on 68 placements: 0 (X8's two rhymes naming the Clerics of Yak kept with a reason; King
Burlock and Alamar's verses pass); on the pre-fix D4 sketch exactly Mirabeth; `--self-test` passes. Ready for
`regressions.sh` (`python3 tools/xeen/deco_figures.py`, exit 1 on an error).

**Left / for others:** D4 install, bake and p10's resolve (follow-up D4 agent; captures from the shore and the lake).
`tools/xeen/check_deco_facing.py` reads the Xeen decoration rows from `worlds/xeen/data_tables/decoration_data.txt`, but
they live in `worlds/xeen/models/decoration_data.txt` (world.yml's contribution path), so Xeen statues never get a name
there (its owner's to fix; it scans BLVs only, the mermaid is outdoors).

### Map Studio: door leaves (F83), Yes-form questions, RQ-2 kerb ends, RQ-3 buttress `front`, scatter round clicks (agent xeen-fb6-studio, 2026-11-27; for A1)

Scratch `output/xeen_fb/p7_studio/`. **oymap released 02:38:41** (`output/xeen_fb/p7_studio/release.sh`, cp + mv,
`cmp` identical to the tested `oymap/oymap_work`; built by `oymap/build_oymap.sh tests` under `cpp_build.lock`,
heavy.sh 24, -j12). **oymap_tests 557/557.** The game stays the engine agent's. Items 1 and 5 were written by
xeen-fb6-engine's sub-agents (`output/xeen_fb/p7_engine/studio_handoff.md`) and tested, built and released here; items
2-4 are mine. Every studio map was built from a copy of its project with the old (2026-11-26 16:34) and the new
oymap (`maps/all.sh`, `all_hesper.sh`, `cmp.py`; summary `maps/cmp.txt`). No Xeen map rebuilt or installed.

**1. Door leaves flush with their frame (F83: DD-12 p1, DD-13 p1).** `core/IndoorLowering.cpp` `LeafInset = 2`: a
leaf's closing faces (upright ends, top, underside; a trapdoor's four sides) are drawn 2 inside the leaf for hinged
pairs and singles, sideways, folding, rising/sinking and passing leaves; a trapdoor turns about a line 2 inside its
hole. Fronts and backs keep the doorway's size; travel and passage unchanged. `IndoorBuild.cpp`: a folding leaf's free
edge takes its inset end along. Doctest "F83: no face of a door leaf lies in the plane of its doorway, its shaft or
the other leaf, shut or open" (shut, open and swung the other way; three trapdoors in a 128 floor). Scratch
`check_faces.py` on the new builds: **DD-12 7 -> 0** (the cells' bars, the gate pairs, gate_top), DD-09 1 -> 0,
DD-15 4 -> 2 (the two left are the dais platform, not doors), DD-13 0 -> 0 shut (its fault was in the swing, which
the doctest covers). For the dungeon agent: DD-13's trapdoor `swing: 95` in a 128 floor still cuts about 8 into the
hole's hinge side (not coplanar; `swing: 90` clears it). README "Leaf ends inside the leaf".

**5. Yes-form questions as Yes and No buttons** (dungeon request 2; D5/D6/D7 typed "(Yes/No)"). `isYesAnswer` (yes,
y, ok, okay, aye, yea, yeah, yep, sure; any case) and `questionCall`: a `question` whose answers are all yes-forms
compiles to `evt.AskChoiceWithAnswerSteps` (Yes the right step, No the wrong step with `wrong_text`/`wrong_effects`,
Escape nothing), indoors and outdoors; any other answer stays typed. `oymap audit` asks no clue for them. 41
questions on 16 maps (built: D7 17, DD-09 6, DD-16 3, XD-04 3, DD-13 2, DD-03, DD-18, DD-20, FD-04, P1-P4, XD-13,
XD-19 1 each). Left: DD-09's 4 hand-written `evt.AskQuestion` in `lua:` blocks (the dungeon agent's). A scenario
answering "Y" by `answer_input` would now take No (no playtest does).

**2. RQ-2 bridge kerb ends (D4 p5, p6, p7, p12).** `core/OutdoorThings.cpp raiseBridge`: each kerb gets an end face at
both ends of the bridge (over the deck's end, facing out along the line), and a `railing: rope` bar its end caps; an
end post (`towers`) covering a kerb's or bar's end leaves it out (it would lie back to back with the post's side).
Doctest "RQ-2: a bridge's kerbs and rope bars are closed at both ends ..." (humped, bent with rope, with posts).
Scratch D4: every kerbed bridge 8 open edges fewer (ferry_jetty 30 -> 22, ferry_boat 14 -> 6, ...). Game pictures at
the pins, before | after (D4's new build in a private stage): `shots/pair_01-d4_p5.jpg`, `pair_02-d4_p6.jpg`,
`pair_03-d4_p7.jpg`, `pair_04-d4_p12.jpg`: the hollow kerb boxes are closed.

**3. RQ-3 buttress `front` (D2 p3).** `core/OutdoorBuildings.cpp`: `buttresses.front`, the front's height over the
floor, -256 to `height` (left out: `height - depth`, unchanged); with it `height` may be under `depth`. A front at or
under the ground's foot ends the pier where its top meets the foot (two side triangles and the top, no front face).
`{depth: 360, height: 192, front: -32}` gives a top of normal z 0.85 (walkable; 0.7071 before). Schema, README,
doctest in "O-D: a battered part ...". No sketch uses it yet: no map changes until the outdoor lane sets the roots.

**4. Scatter clearance round clicked decorations (D6 p2).** `core/OutdoorPlaces.cpp`: a placed decoration with a click
event or a number events change it by keeps the scatter off the larger of its drawn reach and table radius, plus the
scattered one's table radius, plus `ClickGap` 48 (`check_click_clear.py`'s rule); others as before (radii x 0.6).
Doctest "P7: scatter keeps a clicked decoration's whole radius ...". Scratch: D5 4 plants and X3 21 trees moved;
`check_click_clear` 0 on all 13 outdoor maps old and new except X7's one (the Sablewing fire's placed cauldron, a
generator matter, unchanged).

**Maps that change at their next build.**
- Xeen, item 1 (BLV): DD-02-DD-17, DD-19-DD-22, DD-24-DD-26 (DD-10a-c, DD-11a-c), FD-01-FD-04, P1, XD-01-XD-16,
  XD-18-XD-27 (58 maps; not DD-01, DD-18, DD-23, P2-P5, X8, X9, XD-17, D7). Pins: DD-12 p1, DD-13 p1.
- Xeen, item 5 (Lua): D7, DD-03, DD-09, DD-13, DD-16, DD-18, DD-20, FD-04, P1-P4, XD-04, XD-13, XD-19.
- Xeen, item 2 (ODM): D1 (jetty_pier, east_bridge), D2 (footbridge, log_bridge, rope_walk_1-3), D3 (wrath_bridge),
  D4 (ferry_jetty, ferry_boat, isle_jetty, isle_skiff, snow_bridge), X1, X2 (ogre_bridge; great_bridge's kerb ends stand inside its end posts: unchanged), X3 (causeway,
  fen_bridge), X4, X5, X7. Pins: D4 p5, p6, p7, p12 (D4 rebuild).
- Xeen, item 4 (scatter): D5, X3. Item 3: none until a sketch says `front` (D2 p3: D2 and D1's roots).
- X6 and D6 build identical.
- Other worlds: Map Studio's mm6_6d01, 6d16, 6d18, cd2 (also its 3 questions), hive, scifi, mm7_7d06, 7d23, mm8_d05,
  d20 (leaves); mm6_outd3, oute3, mm7_7out02, 7out03, mm8_out02, out06 (kerb ends; oute3 and out06 one scattered
  decoration each). Hesper: hive d01-d14 (leaves), cinder (rib_bridge, scatter), vharakesh (6 bridges, 5 scattered
  decorations), kreegfall (5 kerbed bridges, 161 clicked decorations; not built in scratch: its GLB paths are
  relative to the project folder), starport_terminal and starport_reach identical. LoMM maps are not studio-built.

**Left.** No map rebuilt (the map lanes'). DD-13's `swing: 95` and DD-09's four Lua `AskQuestion`s (dungeon agent).

### The studio's door leaves and Yes/No questions on every dungeon, DD-12 p1, DD-13 p1 (agent xeen-fb6-dungeon2 with sub-agents -a and -b, 2026-11-27; for A7, A8, tools)

Scratch `output/xeen_fb/p7_dungeon2/` (`queue.sh` two maps in flight, each through `runmap.sh` under its own lock:
`cyc.sh` builds the committed L4 with oymap 02:38:41 (`a8_rebuild.sh`, no regen unless the generator changed), audits
the stage, check_drops, monster fit, check_faces on the stage, every playtest from assets_dev + the stage; `post.sh`
installs, bakes under bake.lock straight after, MAW pack reserve, open sky, arrivals, ledge shots, exits; one line per
map in `results.txt`). **All 59 maps of the studio's lists rebuilt, installed and baked** (item 1: DD-02 to DD-17 with
DD-10a-c and DD-11a-c, DD-19 to DD-22, DD-24 to DD-26, FD-01 to FD-04, P1, XD-01 to XD-16, XD-18 to XD-27; item 5 adds
DD-18), 02:46-03:13; P1 has no bake (open air). Every map: every playtest passing, audit 0 errors, MAW reserve rerun.
No C++ built.

- **DD-13 p1 (resolved).** `dd13/gen.py` `TRAP_SWING` 95 -> 90 (the studio turns a trapdoor about a line 2 inside its
  hole; at 95 the open leaf cut ~8 into the hinge side). Pictures at the pin's pose shut, during the swing and open,
  and from the cellar while it closes: `after/dd13/` (sheet `after/dd13/sheet.jpg`). check_faces 0.
- **DD-12 p1 (resolved).** Rebuilt on the new leaves: check_faces 7 -> 0 (the lift gate on its sill, the gate pairs,
  the cells' bars). `after/dd12/01-p1.png`.
- **DD-09's four hand-written questions.** `dd09/dress.py choice()` emits `evt.AskChoiceWithAnswerSteps` with Yes and
  No buttons (Yes step 2, No step 1, Escape nothing), the studio's compiled form: the three chapel dials and the kettle;
  no typed `evt.AskQuestion` left in `xeen_dd09.lua`. Playtests (answering "Yes"/"No") pass.
- **Playtests that failed on the installed maps too, fixed in the playtest (hand-written):** DD-03 `playtest.yml` (the
  Kalindra mirror's line is D-207's "The mirror knows you ..."), DD-20 `playtest.yml` and DD-26 `playtest.yml` (a spent
  cage or bed says "Nothing here." on the status line since the engine agent's `else_status`), DD-22 `playtest_in.yml`
  (D6's hatch moves with entrance window 5057: the test answers it with OK).
- **Installed with a failure the installed map has too:** DD-26 `playtest_hostility.yml` step 18 (the spawned Water
  Elemental stops 1,522 from the party, wants 900 within 50 s; the same on HEAD's map with the current game: REQUEST).
  XD-10 and XD-15: check_drops' one pocket each is the NOTES' kept one (the plug's pool, the sun disc's shaft).
- **Folded in (sub-agent -a, stairs):** DD-06 roof stair's foot 256 back; DD-08 every flight solid (`geo.py flight()`,
  the wall-stair fix kept); DD-14 back and lower stairs' feet 256 back (`FOOT_D`), stair_hall3 solid; DD-17 the flight
  32 off the north wall and solid; FD-01 the flight 544 wide (cheeks 32 off the walls) and solid; FD-02 breast and name
  stairs' feet back (256, 192); XD-01 (L4 is the source) the loft stair solid, the crate at its foot 40 west (lane 208).
  **check_stairs 18 -> 0** (`check_stairs_counts.yml` now `{}`).
- **Folded in (sub-agent -b, two rooms in one plane):** DD-04 the burrow 32 off the Hall of pranks (faces 3 -> 2); DD-16
  the crawlway's ceiling 32 under the gun deck's floor (11 -> 0); FD-03 slab3 off L1's stairwell, and its roof stair's
  foot (4 -> 0, stairs 1 -> 0); XD-12 roof_e notched off the sky stair, the guardroom ceiling 32 under the smelter pit
  (23 -> 5). XD-12's L3 rooms.yml still has the old roof_e outline (regen writes L4 only).
- **DD-16's doors (DECIDE, cheaper to undo):** xeen-fb6-outdoor2 classed MM7's a2c `door: single` (D6's pod hatch) at
  03:01, and the audit then refused DD-16's four 256-wide folding a2c doors (doors.tiled). a2c is now `door: tile` in
  `tools/xeen/texture_classes_overrides.yml` and the engine `texture_classes.yml` (as c1d1): DD-16 audit 0, D6 audit 0
  and door_check 0. Undo: the one override line, then DD-16's doors need one picture per leaf.
- **XD-11 orair32 (D-204, ended).** Already at 6d15's density (1 texel per unit, measured on 6d15's 240 faces); only the
  cold still's tank top (384 x 256, 128 high) uses it, and it reads as blue ice, no glow (`after/xd11/`). Kept line's
  reason updated in `check_pale_floors.yml`; no change to the map.
- **Faces (check_faces --indoor --write-counts): 482 -> 365** (D7's 110 unchanged; the dungeons 372 -> 255; 35 maps
  lower, none higher; 0 on DD-05, DD-08, DD-09, DD-11a/c, DD-12, DD-16, DD-17, DD-19, DD-24, DD-26, FD-03, XD-07,
  XD-08, XD-10, XD-14, XD-15, XD-18).
- **Checks:** `stale_bakes --check` 0; `build_world --check` 0 differ (no house_rules error now); `xeen_balance --check`
  82 maps; `key_npcs --write` (unchanged), `check_actor_heights` 0; check_exits 82 projects 0 errors; the dungeon gates of
  `regressions.sh` all exit 0 (quests, key_npcs, actor heights, beam ends, cutout backing, fountains, clipping, monster
  fit, wild, campfires, heaps, empty prompts, door leaves, faces with the new ceilings, deco facing, pale floors, stairs,
  deco_figures). `towns.py --strict` shows X2's `walls.trench` pending line (outdoor, not mine).
- **Left:** P1's "Accept the test of Fire?" is now Yes/No buttons; `check_wiring_rules.py` keeps it in OUTDOOR_OPEN (a
  fight follows: the plane's owner decides). The faces left (255 in dungeons) were not triaged again (the first
  triage: blocks and room surfaces, D-171's old pairs; DD-15's two are its dais).

### DD-26 `playtest_hostility.yml` step 18 (agent xeen-fb6-dd26, 2026-11-27; for A8, A1, A7, the orchestrator)

- **Cause (map data, exposed by an earlier engine fix).** The spawned Water Elemental orbits the party (ranged,
  `RangedOrbit`) round the cistern's north walkway and stood at (1292, 2948) for 45 s, 90.3 from sconce_12
  (1216, 2996, 192): a scon100 is a solid round collider (radius 30, height 40, flags 0) 12 off its wall, the
  elemental's body (202 high, radius 60 indoors) reaches over its foot, so it was wedged between the bracket and the
  wall. Bisected on binaries with today's assets_dev: `build-mx` (11-23) and `hesper_hive/K1/baseline` (11-25 09:13)
  pass; `KI/bin_before` (11-25 13:51), K10, KI2 and `build-xeen` fail the same way. Between them is the F63 cylinder
  slide fix (`sweepIndoorSphereAgainstCylinderWithNormalizedDirection`, commit 4a5dcfd26b,
  PLAYER_FEEDBACK_20261125.md). On the old binary the body passed **through** the sconce's cylinder (57 from its
  axis at 15 s, `output/xeen_fb/p7_dd26/r3/`), so the old pass was the fault; the engine now stops bodies on round
  colliders as it should. Not this round's engine changes, not the leash or `kind` (the test's expectation stands:
  it passes as before, the elemental ends at (-533, 2728), 790 from the party).
- **Fix (generator).** `level_generation/projects/xeen/dd26/dress.py`: `SCONCE_HEIGHT = 240` (DD-08's height) for all
  20 sconces (were 192). Regenerated (only the 20 heights change in `objects.yml`), built, installed 03:37, baked
  03:38 under the map and bake locks. Pictures: `output/xeen_fb/p7_dd26/shots/sconce/` (the sconces sit on the dark band).
- **Checks.** Audit 0/0, check_faces 0, check_drops 0, check_monster_fit 0, check_exits 0, parapet gaps 0; all six
  playtests 4 of 4 from the stage (`output/xeen_fb/p7_dd26/stage1/summary.txt`), hostility and playtest again from
  assets_dev; stale_bakes 0, key_npcs and the MAW pack reserve unchanged, xeen_balance --check 82 maps.
- **REQUEST (world-wide, for a decider then A7/A1).** The same snag can happen wherever a solid wall decoration hangs
  lower than a walker's head: by L4 heights vs the tallest placed monster, 22 dungeons have wall fixtures under it
  (e.g. DD-14 49 under 244, DD-19 39 under 215, XD-15 50 under 215, XD-07/XD-19 under 487, FD-02/FD-04 under 450-500;
  fliers and fixtures off walking lines not excluded). Options: a `tools/xeen` check (a solid wall decoration within
  leash of a walker whose body reaches it) with per-map raises, or giving wall-mounted fixtures (`mount: wall`) no
  body collision in the Xeen rows. Raising DD-26's sconces is cheap to undo either way.

### D-208: actors held at a wall fixture (agent xeen-fb6-engine2, 2026-11-27; for A1, the orchestrator)

Scratch `output/xeen_fb/p7_engine2/`. **Game released 04:56:01** (`release.sh`: the 02:41 game kept as
`build-xeen/game/openyamm.prev_d208` for bisecting, then the tested `openyamm.d208` copied in and renamed, `cmp`
identical; built by `build.sh` under `cpp_build.lock`, heavy.sh 24, -j12). No data or map changes. The oymap is unchanged.

- **Cause (indoor sweep, every world).** When an actor met a round collider (decoration or sprite object) standing at
  a wall, its slide along the collider led into the wall (the side the step leaned to), the slide along the wall led
  back into the collider, and the next step started again: a walk in place a few units wide. The AI steers back in
  every step, so the actor never got round. Measured on the decider's probes: DD-12's sconce, XD-12's torch and the
  shipped MM6 6d06 torch (positions `runs/dbg_dd12/run.log`, before the debug lines were removed).
- **What was tried first, per the decision.** (1) The rest of the step straight away from the collider's axis, once,
  in the corner: the doctest moves 17 / 1.3 / 0.7 / 0.7 / 2.8 at 35 / 45 / 60 / 75 / 85 degrees into the wall (32
  needed); the AI pulled the actor back on the next step. (2) The collider's tangent away from the wall, once, in the
  corner: 5.8-14 at 45-85 degrees; DD-12 still held (it oscillated 3 units). So the response must hold on every step
  while the way leads into the corner, not only the step where both contacts happen.
- **Fix.** `game/indoor/IndoorMovementController.cpp`, `roundColliderDetour` in the swept response: for an actor
  (`ignoredActorIndex` set; the party never) whose hit is a decoration or sprite object, the ordinary slide along it is
  swept ahead (4 combined radii) against the faces. If it meets a wall, **and** the actor's way leads into that wall
  and along it toward the collider's axis, **and** the collider stands closer to the wall than the body's diameter
  (the body cannot pass between), the rest of the step goes round the collider's other side, away from the wall
  (the tangent, at the slide's damping). Otherwise nothing changes. The face sweep the loop used is the shared lambda
  `sweepResponseFaces` now (no change in behaviour). It is the decision's tangent option, and MM6-MM8's "turn away from
  the decoration" in effect: the actor goes round the fixture and on along the wall.
- **Outdoors: no such corner.** `OutdoorMovementController::resolveOutdoorActorMove` does not stop a body again once it
  overlaps a decoration slightly (`sphereStartsInsideCylinderOverlap` skips it), so a walker passes the fixture; the
  same probe outdoors gets as far with the fixture as without it (219 / 189 / 133 / 69 at 35-75 degrees; at 85 degrees
  the wall alone stops it, 0.5 both ways). No outdoor code changed (a tried copy of the rule is in `outdoor_try.patch`).
  That outdoor actors walk through decorations they touch is older and outside D-208 (not reported by players).
- **Tests.** Doctest "an actor pressed into the corner of a wall and a wall fixture walks out of it"
  (`tests/IndoorMovementRecoveryTests.cpp`: body 60, sconce r 30 at 12 off the wall, five angles, 32 within ten 0.1 s
  steps; fails before: 0.53 / 0.36 / 2.9 / 4.5 at 45-85 degrees). Doctest "an outdoor actor walking into the corner of
  a wall and a wall fixture gets as far as without the fixture" (`tests/OutdoorPathfindingBuilderTests.cpp`, a guard).
  Scenarios `tests/scenarios/xeen/fixture_corner_dd12_sconce.yml`, `tests/scenarios/xeen/fixture_corner_xd12_torch.yml`,
  `tests/scenarios/mm6/fixture_corner_6d06_torch.yml` (generator `output/xeen_fb/p7_engine2/gen_scenarios.py`): the AI
  picks its orbit side at random (the 6d06 probe alone held about one run in three on the old game), so each spawns the
  walker 4 / 6 / 10 times and asserts the decision's distances (106, 83, 84) at 10, 20 and 30 s after each spawn.
  Old game (02:41): **9 of 9 runs fail** (3 each); new game: **12 of 12 pass**. All three joined `regressions.sh`.
- **Checks.** Unit tests **3276/3276**. `tools/xeen/regressions.sh` on the private binary: **85 PASS, 0 FAIL**. F63's
  slide doctests pass; `xd14_kennel_pit_monsters_leave.yml` 3 of 3. DD-26's six playtests from assets_dev 2 of 2 each
  (exit, walk, hostility, in, password, tribble). MM6/MM7/MM8 shards (release list, `mm6/`, `mm7/`, `mm8/`, top-level
  `mm6_`/`mm7_`/`mm8_` files, 92 scenarios, `shard.sh`, `runs/shard_old`, `runs/shard_new`): old game 77 pass / 15
  fail, new game 80 / 12. The 12 fail on both (MM6 `probe*` and story drafts, `mm7/celeste_fall_to_bracada`); the two
  others that changed are random on both games (`abandoned_temple_cage_trap` 3/3 on each on a rerun,
  `goblins_mixed_close_in` 1 of 3 on each); the third is the new 6d06 scenario.
- **MM6-MM9 behaviour change (merge point).** Only for actors that meet a decoration or sprite object at a wall while
  their way leads past it: they go round it instead of walking in place. Shipped MM6 maps have this layout at 92 % of
  their 4,273 wall fixtures (the decider's count), MM7/MM8 at about half. Flying actors' horizontal steps take the
  same rule (`resolveFlyingActorMove` resolves them through `resolveMove`). The party, free-standing colliders, actors
  whose way leads back along the wall and outdoor movement are unchanged.

### The studio fixes on every outdoor map: D1-D6, X1-X5, X7, D7, P2-P4; roots, kerb ends, D-201, D-203 classes, the outdoor gates (agent xeen-fb6-outdoor2 with sub-agent -x, 2026-11-27; for A5, A6, tools)

Scratch `output/xeen_fb/p7_outdoor2/` (`tools/run.sh <key>`: xeen-fb6-outdoor's regen + build until two builds are
identical, a hard-link stage with the gate, audit (no error the installed map lacks), door/wall/reach/props/empty-zone
checks, every playtest and the map's extras, then `a6_install_baked.sh`, the installed checks, `level_pads --check`, a
second regen; `tools/dg_runmap.sh` is xeen-fb6-dungeon2's pipeline for the open-air BLVs; X maps by sub-agent -x in
`xsub/`). Each map rebuilt **once** on oymap 02:38:41, installed with its bake straight after, every playtest and extra
passing from its stage, second regen identical: D4 03:09, D2 03:15, D1 03:20, D5 03:28, D6 03:34, D3 03:35; X1 03:15,
X2 03:21, X3 03:26, X4 03:32, X5 03:38, X7 03:43 (-x); D7 03:28, P2 03:28, P3 03:30, P4 03:31 (no bakes: D7 11/11,
P2 9/9, P3 7/7, P4 8/8 playtests; their typed "Accept the test of ...?" are Yes/No buttons now, `check_wiring_rules`
lists no open ask.free). X6 builds identical (not rebuilt).

**Roots (RQ-3, D2 p3).** `d2/gen.py root_buttresses` (every treehouse's roots and the great tree's) and D1's great
tree: `front: -32`, the height `0.62 x depth - 32` (D2's great tree 192 over 360, D1's 168 over 320): tops about 32
degrees (normal z 0.85, walked over). `town_fit_check houses.buttress_step` is an error now (`BUTTRESS_PENDING =
False`; 0 sites). Test `tests/scenarios/xeen/d2_great_tree_roots_walk.yml`: from the pin at headings 187 and 210 the
party walks on about 2,200 (stopped after 231 before). **D2 p3 resolved** (`after/pair_d2b.jpg`: the pin, and the roots
running into the grass).

**Kerb ends and D-201 (D4).** **D4 p5, p6, p7, p12 resolved** (`after/pair_d4.jpg`, original | after: every jetty,
the ferry and the skiff closed). **D4 p10 resolved**: Mirabeth the stone mermaid at the pin, from the lake and close
(`after/d4/04-d4_p10.png`, `06-d4_p10_lake.png`, `07-d4_p10_close.png`). Kerb ends on D1-D3, X1-X5, X7 by their rebuilds.

**F79 cliffs.trench (check_cliff_feet, left by xeen-fb6-outdoor).** Each face's drop now matches the fall its land
function gives (the studio digs the foot node of a face falling less than three quarters of its drop): D4's crag split
into west 448 / 640 / 900 (none across the gatehouse's pass, y 49-54), east 800 / 448, north 384; D2's spur face ends
at y 53 at 384; D1's Kalindra face ends at x 44; D3's shelf under the crest's middle knob removed (its knobs fall both
ways: either `down` dug a gouge; crag_12 sinks 96, `places.py SINK`). 0 on all 13 maps.

**D1.** D-203's 33 town doors are single 128 x 256 leaves (32 + the Castleview Strongroom: the rule as written,
DECIDE below), the mill's foundation (`building_feet`), the DD-01 hatch a pit flush with the street (frame 48,
256 square; its `shell.rim_gap` line in `check_faces.yml` removed), Castle Kalindra's gate a 384 x 448 portcullis
(D-180 rule a: DD-03's way out 384 x 384; seen once `xkportc` got its door class). Pictures `after/sheet_d1.jpg`
(hatch, gate, great tree roots, the mill on its foundation, three street views).

**D-203 item 6, door classes (doors.unclassed now an error).** `tools/xeen/texture_classes_overrides.yml` rows
(`texture_classes.py --only`): `t09a03c`, `tavsmdr` single; `c1d1`, `xkportc` tile; `a2c` (single from me, `tile` from
xeen-fb6-dungeon2 for DD-16's tiled doors: kept as tile, D6's pod hatch passes door_check with it). Sheet
`classes/sheet.png`. Tried and dropped: `7trimda` and `tentwal1` as door surfaces made every plank deck, stall and tent
a "door" (44 false `houses.buried_door` on D4, 23 on D6). Instead: D5's DD-18 grate takes MM7's `c1d1` (MM9's
`jailc08oq3` has no class: the tool reads MM6-MM8 and Xeen), D6's two boarded mines `hhm1d` 128 wide (`after/d6/`),
D6's tents say `door: none` and `door_check` now skips such buildings. `door_check.py`: `doors.town_leaf` only on
D-203's kit towns (`TOWN_LEAF_MAPS`: D2's treehouses and D5 are not among them, tavsmdr's class would otherwise fail
D2's round trunk doors); `DOOR_KEPT` (map, thing, rule -> reason, listed with --list): D2's great tree door into DD-09
148 wide against DD-09's 256 (DECIDE), Kalindra's portcullis one leaf not a wing pair (both variants), the out-of-phase
and restored gatehouses in one place. door_check 0 errors on all 13 outdoor maps.

**X maps (sub-agent -x).** X1: the armour shop's door 128 x 256 (`TOWN_LEAF_BAYS`); `terrace_wall_5` ramp (the NE
well's level pad ran past the wall: well to (60.7, 40.3)); `terrace_wall_4` a false hit (the north garden's fence
rail along the wall's back; fence moved; `walls.ramp` reads fence rails as paving: a tool note); the 152 slot closed
(`RETAIN_EAST` 62.45); tower 4's foundation 320; the shaft head stays a wedge: its "rim gap" was a false hit, the
arch crown's edges covered by its reveal faces within 0.35 (`check_faces.py open_edges` + `_covered`). X2: round huts
over 144 a facet list wall, 128 door, wall (Barok 129 x 256); `south_wall_5` trench from Nystor's pier pad (rows 58-59
held at 1024). X3: plain rebuild (scatter clearance, 21 trees). X4: Carlawna 128 x 256. X5: Glom's burrows keep 256
walls, doors 132 x 256; the pagoda's `hkm2d` fitted once over its 160 leaf (XD-22's way out is 160). X7: Sablewing's
cauldron 138 off the fire. `TOWN_LEAF_LATER`, `town_fit_pending.yml` empty; X1's `shaft_head` line out of
`check_faces.yml`. Pictures `xsub/<map>/` (before/after sheets, `x1/hatch_sheet.jpg`).

**The outdoor gates in `tools/xeen/regressions.sh`** (one loop, logs `outdoor_<check>.log`), each at 0 on D1-D6, X1-X7:
`door_check.py` (every rule, doors.unclassed an error), `town_fit_check.py` (houses.buttress_step, foot_gap,
walls.ramp/trench, decorations.in_building/on_snow ...), `check_faces.py --check` (shell.rim_gap included; 12
findings all kept), `wall_check.py` (walls.slot), `check_cliff_feet.py`, `check_click_clear.py`, `check_wiring_rules.py`
(82 projects).

**`tools/xeen/regressions.sh` (whole set, released game 02:41:19): 81 PASS, 0 FAIL** (unit and runtime tests, every
scenario, the dungeon gates and the seven outdoor gates); `d2_great_tree_roots_walk.yml` added to its list after.

**Checks.** `stale_bakes --check` 0, `build_world --check` 0 differ (no gen_towns house_rules error), `towns.py
--strict` 0 (-x), d85 0 errors on every rebuilt map. `oymap audit`: no new error on any map; the old ones stay (D1 1,
D3 8, D4 1 `textures.feature_repeated` of the kit windows xvswin/xvwin, D5 9 `textures.trim_tiled` of the pod hull
xahull, X1 6, X2 17: the same counts as before this round).

**Left.**
- X1 `wall_run_5` (the follow-the-land run, NE tower to the east gate): its outer battered foot stands 64-154 over the
  meadow at rows 39-42 (`xsub/x1/after/05-tower4_east.png`); the same on HEAD's map (measured). Cause in the studio:
  a `top: follow` wall's base follows the land along its line less 64 (`OutdoorThings.cpp` ~1909), not the lowest land
  across its thickness; the only such site on the 13 maps (`tools/wallfeet_all.py`). REQUEST below, then one X1 rebuild.
- D6's boarded mines stand on the crag's steep foot with their frames' tops over the slope behind them (unchanged
  placement; `after/d6/01-d6_mine1_close.png`): a look at D6's next rebuild.
- X7 `check_reach` one error (spawn 40 past the map's bounds), on HEAD's map too.

## Follow-up round: the open items (orchestrator, 2026-11-27)

The user asked for every open item to be addressed. Who does what (each agent appends its own section below):

| Item | Who |
|---|---|
| Studio `top: follow` wall base across the wall's thickness; check `walls.foot_gap` on every outdoor map | xeen-fb7-studio (A1) |
| X1 rebuild with the new studio (after the studio's release), X1/X2/D1/D3/D4/D5 `textures.*` audit errors, D6's mine frames, `town_fit_check walls.ramp` on fence rails, X7 `check_reach` spawn 40 | xeen-fb7-outdoor (A5/A6) |
| 255 dungeon face findings (and D7's 110), XD-12's L3 `rooms.yml`, lane G's "Snuff it? Yes" | xeen-fb7-dungeon (A7/A8, G) |
| D-209 outdoor actors through decorations, D-210 sloped water reflections | decider ([brief](DECIDER_BRIEF_20261127b.md)) |

Not work items now: l10n runs at release; MAW DEVIATIONS 206/207 belong to the MAW session; non-Xeen maps take the
studio changes at their next build. The rules of this round's first part ("Rules for every agent of this round") apply.

### Studio wall base, walls.foot_gap (agent xeen-fb7-studio, 2026-11-27; for A1)

**State: BLOCKED at the build.** The check is in. The studio fix and its doctest are written but not applied, so the
checkout stays green. No oymap released, no `OYMAP_RELEASED`. From 07:05 to 08:49 `tools/heavy.sh 24` (under
`cpp_build.lock`) never started the build: the machine had 28-35 GB available against the 48 it needs (Chrome about
78 GB RSS, swap 45 of 127 GB used). I stopped my waiting build at 08:49 and the lock is free. Scratch:
`output/xeen_fb/p8_studio/`.

**Cause** (`openyamm-studio/core/OutdoorThings.cpp raiseWall`). A wall's foot is taken from the land along its line
only. A `top: follow` wall's chunk base is `min(ground(a), ground(b)) - 64` on the centre line. A level wall's `foot`
is `lowest - 64`, with `lowest` sampled on the line. Across a thick wall on a slope, the land under each face is lower
than under the line. A battered face's plane also runs on down and out past its side, so its foot lies further out
still, over even lower land.

**Fix (ready, `output/xeen_fb/p8_studio/apply_fix.py fix`).** `lowestUnder(stretch, from, to, base)` samples the land
every 64 along and across the whole footprint, between both faces' feet with the batter drawn out at `base`.
`settled()` lowers the base to 64 under that land and repeats, at most 8 rounds, because a lower foot flares a
battered face further out. Both the follow chunks and the level wall's `foot` use it. `lowest` still feeds
`wallEndCovered`, the top, the batter shape and the gates, which are all unchanged. Every world's walls are affected;
the feet only reach deeper under the land.

**Doctest (ready, `apply_fix.py test`, text in `test_foot_gap.cpp.txt`).** "walls.foot_gap: a wall on a slope
across it stands on the lowest land under its whole footprint". It uses X1's numbers (384 thick, batter 128 over 320,
height 512) on land falling 512 a cell south, once with `top: follow` and once level. Every long-face foot vertex must
lie at or under the land. Order: `test` -> build `oymap_tests` (should fail) -> `fix` -> `build_oymap.sh tests`
(private `oymap_work`) -> all tests -> scratch X1 -> release by cp + mv, keeping `oymap.prev_fb7`. The old oymap is
saved as `oymap/oymap_old`.

**Check `walls.foot_gap`** (`tools/xeen/wall_check.py --foot-gap`, any outdoor map with `--odm/--sketch`; Hesper's
160 terrains handled). On the built ODM, it samples every 16 along the bottom edge of each upright face of a sketch
wall: long faces, ends and battered feet. It fails where the edge stands more than 8 over the land (plus a positive
`raise`). It skips gate spans, and edges resting on another face of the same wall (parapets on the top, a passage's
sides on its floor, a batter's knee over its foot). It also skips leaning tops that follow the land. There is one
line per wall, at its worst point. It is **not in the default `wall_check.py` run** (the regressions gate), so the
gate stays green until the release and the rebuilds.
- Xeen, installed (13 maps, 87 walls): **3**. X1 `wall_run_5` 159 (62.69, 39.69), X1 `wall_run_4` 31 (57.02, 37.99;
  a level battered wall, the same cross-slope fault), X6 `yard_wall` 10 (83.59, 98.14; follow).
- Other studio outdoor maps (not rebuilt): outd3, oute3, 7out02, 7out03, out02, out06 **0** each (latest builds,
  `output/hesper_hive/K1S/parity/base_s2`, 2026-11-25; 33 walls). Hesper cinder 0 (5 walls); kreegfall, vharakesh,
  starport_reach 0 (no walls).

### A1: studio wall base release, D-209, D-210 (agent xeen-fb7-engine, 2026-11-27)

Scratch `output/xeen_fb/p8_engine/`. The builds waited for memory from 08:52 until about 10:00, then ran
(`pipeline1.sh`, under `cpp_build.lock`, `heavy.sh 24`, -j12). **oymap released 10:05:18**, **game released
10:49:48** (both cp + mv; the previous ones kept as `openyamm-studio/build-xeen/oymap.prev_fb7` and
`build-xeen/game/openyamm.prev_fb7`). `output/xeen_fb/p8_studio/OYMAP_RELEASED` written at 10:05.

- **Studio wall base (xeen-fb7-studio's fix, unchanged).** The foot_gap doctest failed before `apply_fix.py fix`
  and every studio test passed after (558/558). X1 built with the new studio into scratch (never installed):
  `wall_check.py xeen_x1 --foot-gap --odm ... --sketch ...` **0 errors** (installed X1: 2, `wall_run_4` 31 and
  `wall_run_5` 159), the default wall checks 0. Note for anyone using `--odm`: give the stem too
  (`wall_check.py xeen_x1 --odm ...`); without one it checks the given ODM under all 13 outdoor stems.
- **D-209** (`game/outdoor/OutdoorMovementController.cpp`), as decided: the `sphereStartsInsideCylinderOverlap`
  skips and the function deleted; `collideSphereWithCylinder` answers touching/inside itself (`c <= 0`: no hit
  when `b >= -CollisionEpsilon * combinedRadius`, else a hit at 0; actors, decorations, sprite objects); the early
  `return`s in `collideOutdoorWithDecorations` are `continue`; `outdoor_try.patch`'s `slideIntoFixtureCorner`
  without its debug lines. **Step 5 was needed**, and found by D-208's own guard doctest: with the fixture now
  blocking, the walker's slide round the sconce drifted to the point where its way points at the sconce's axis and
  stopped there (escape 5 / 22 / 1 / 1 at 35-75 degrees, 31 needed). Two things held it: the slide's projected
  speed falls to nothing near head-on, and at a 1/128 s step a slide under 64/s is below the sweep's 0.5 minimum
  move, so even the 1/8 floor never moved it. What went in: an actor's slide along a decoration or sprite object
  keeps its own (damped) horizontal speed, the projection giving only the way (MM8, OpenEnroth's reference, turns
  the actor away from a decoration at full speed); when the projection is slower than max(1/8 of the speed, the
  minimum move), the way is the tangent on the side of the actor's way the body stands, and within 1/8 of the contact
  radius of that line (where the AI's re-aiming flipped the side every step on the oute3 probe: a walk in place) the
  actor index's parity decides; the detour, when the slide leads into a wall corner, goes round the far side at the
  same speed. Without keeping the speed, MM6's goblins crawled round a 6tree for 2-3 s at a fifth of their speed
  (the AI aims at a point behind the trunk). The party's response is unchanged except for the two collision fixes.
  - Doctests (`tests/OutdoorPathfindingBuilderTests.cpp`): "an outdoor actor walking at a decoration stops at it and
    goes round it" (at the oute3 probe's coordinates: at the origin the rounding never put the body inside, so it
    did not fail before), "a body inside a decoration may leave it but not go deeper" (actor and party), "a
    decoration behind another in the sweep box still stops the body" (actor and party): **3 of 3 fail on the HEAD
    movement code, pass after**. D-208's guard keeps its assertion and now passes through the detour (116 / 118 /
    117 / 122 at 35-75 degrees; 85: the wall alone stops it, as before).
  - Scenarios (generator `gen_scenarios.py`): `tests/scenarios/mm6/outdoor_actor_tree_oute3.yml` and
    `tests/scenarios/xeen/outdoor_actor_d2_mushrooms.yml`, both now in `tools/xeen/regressions.sh`. Every walking
    outdoor actor collides with radius 40 (`OeNonFlyingActorRadius`), not its descriptor's, so the limits are 96 + 40
    − 2 = 134 at the trunk, 90 at the mushrooms, 54 at the tree61a. The decision's "within 300 of the party by 20 s"
    does not hold on either game: the Bandit stops about 354 from the party on the old game as on the new (probe
    `probes/oute3_reach.yml`), so both scenarios check "within 400, past the collider". **Old game: both fail** (the
    Bandit 30 from the trunk's axis, the Orc 64 from the mushroom's); **new game: both pass**. D-208's three
    `fixture_corner_*`, `xd14_kennel_pit_monsters_leave.yml` pass. `goblins_mixed_close_in.yml` is random on both
    games (8 runs each: old 4 fail, new 2 fail; its first goblin's strike time depends on its bow roll and approach).
- **D-210**, as decided: `WaterMath.h` `waterCaptureShare` (+ doctest), `u_waterReflectionPlane` set in
  `WaterRenderer::submitSurface` and `renderBillboard`, the share in `water_surface.sh`'s `waterReflection`, and
  `fs_water.sc`'s fallback with reflections on under the Enhanced sky = the sky gradient in the mirrored direction.
  Choices beyond its text: a mirror's surface gets y 0 (its plane is not level, it is never faded); the Enhanced test
  is `u_skyFog[2].w > 0` (`u_skyFog[1].w`, the fog's sky share, is 0 under some authored fog); with y 0 the shader is
  exactly the old one, so the released game kept its look when the new shaders landed in the shared runtime folder.
  Indoor water takes the fade with its own plane (since F78 indoor captures also serve water within 160 of their
  plane). Captures (HUD off) `water/before_*`, `water/after_*`, sheets `water/cmp_a.jpg`, `cmp_b.jpg`, `cmp_c.jpg`:
  D4 p9's brown arch is gone (the climbing stretch shows sky tones), D4 p9 with reflections off unchanged (582
  pixels, wave noise), D2 p1/p2/p4 and X4's rapid lighter only on the stepped far water, 7out04's lake and out01's
  1632 lake unchanged, out01's 64 lake slightly lighter, outa3's and outb3's off-level pools no longer mirror (outa3's
  pillar: a pool 96 over the sea's capture about 700 away is far past the 0.05 angle). FPS at D4 p9 (`--visible`,
  vsync off, 5 runs each, alternating; the machine was not quiet, load 7-16): median **old 511.4, new 510.6
  (−0.2 %)**; single runs swing about ±7 %.
- **Checks before the release.** Unit tests **3280/3280**. `tools/xeen/regressions.sh` on the private binary
  **89 PASS, 0 FAIL**. MM6-MM8 shard (`shard.sh`, 93 scenarios, baseline xeen-fb6-engine2's 04:47 run on the game
  released at 04:56): **81 pass / 12 fail** against 80 / 12 of 92; no new failure: the same eleven (MM6 `probe*`
  and story drafts) plus `goblins_mixed_close_in` (random, above); `mm7/celeste_fall_to_bracada` now passes.
- **MM6-MM9 behaviour change (merge notes).** Outdoor actors no longer walk through decorations or sprite objects:
  they stop at them and go round at walking speed (head-on too), and round a wall fixture at a BModel wall; the
  party is stopped by a decoration behind another in a dense stand (D2, MM8 out03). Water reflections: off-plane
  water fades to the sky (Enhanced) instead of showing the mirrored banks; on-plane water unchanged.

### Dungeon faces, XD-12 L3, lane G text (agent xeen-fb7-dungeon, 2026-11-27; for A7, A8, G)

Scratch `output/xeen_fb/p7_fb7_dungeon/` (tools `tools/pair.py`, `shotpose.py`, `tour.sh`; the pipeline `runmap.sh`/
`cyc.sh`/`post.sh`, now refusing an install whose stage has more open face findings than the installed map); sub-agents
-a (cut-outs), -b (planes and sky), -c (XD read-only triage). No C++ built.

**1. Indoor faces: 365 open findings -> 0** (`check_faces_indoor.yml` is `maps: {}`: any new finding fails the gate).
- *The checker* (`tools/xeen/check_faces.py`), three causes of false findings. (a) The six probe rays decided a tie
  between a solid's face and the room face it lies on by list order: a pair is now dropped indoors when both sides
  measure as the inside of a solid (`Rays.open_share` < 0.3 on 26 rays, faces met together counted as backs; every
  spawn point of the 69 BLVs measures 0.8-1): 99 findings (beams on posts, stair heads against end walls, slab ends).
  The six-ray test still decides first, so this never adds a finding; outdoor results are unchanged. (b) Concave faces
  (the slabs round a stairwell, a cornice ring) were cut as fans and covered ground outside them: ear clipping for
  concave faces only (convex as before): XD-12 3, DD-22 2. (c) Kept lines can name an indoor finding by `at` and
  `textures` (face numbers do not last a rebuild). A tie rule alone dropped a real one (XD-25's quartz on the cage lid),
  so it was not used.
- *Fixed at the source* (-a, -b; each map: audit 0 errors, every playtest, installed, baked where it has a profile, MAW
  reserve): cut-out bars and fields on floors and sides, 2 over the floor and 2 short of each side (DD-09's `gate()`):
  XD-04 16 -> 0 (L4 `objects.yml` cages), DD-20 12 -> 0 (`dress.py gate()`), XD-25 6 -> 0 (`gen.py` gates; the
  transformer off its plinth and crown: `a/xd25/before|after/02-plinthp.png`, stripes gone), FD-01 8 -> 0 (`dress.py`
  `mover:field`). Dressing blocks lying on each other, sunk 4: P5 13 -> 0 (`boards()`), P4 31 -> 12, P3 6 -> 5,
  P2 4 -> 0, P1 2 -> 1, X9 5 -> 1 (well water into its curb), D7 89 -> 4 (`facade_parts()`): same kind of fault, done.
- *Hidden as built, kept with a reason* (79 lines in `check_faces.yml` for 92 findings, sub-agents' ray tests of 4000 rays, captures):
  step joints of P3/P4's stairs (blocks without bottoms), D7/P1/X9 corner joints, levels' edges on their own walls and
  side by side (DD-25, FD-02), throne platforms on daises (DD-04, DD-15, DD-25), ladder rail feet and storey slab ends
  (DD-14, XD-11, XD-12, XD-19, DD-07), props on sealed lofts and daises (XD-01, XD-03, XD-06, XD-09, FD-04), stair
  tops (XD-03, XD-05, XD-09, XD-13, XD-27, DD-06), XD-02's rockfall parts, XD-17's door leaf bottoms (opaque, outside
  the map below). FD-02's striped capture (`gt/fd02/05-a20m.png`) was taken from inside the closed hollow under a level;
  from where the party stands there are none (`a/fd02/legal/`).
- Rebuilt and installed: XD-04, DD-20, XD-25, FD-01 (baked), P1-P5, X9, D7 (no bake profiles). NOTES.md of each.

**2. XD-12 L3 (done).** `regen.py` now runs `emit.py L3` and `emit.py L4` (both from `shell.py`); L3 regenerated (roof_e
notch, the sky stair's openings and posts, the cistern's eyes): L3 and L4 outlines identical, `regen.py --check xd12`
identical, `oymap validate` clean, `oymap record`. README row updated.

**3. Lane G (done).** DD-19's Ward lamps: a click snuffs each ("You snuff the lamp. The ward thins, but holds." /
"...flickers and goes out."). Stale prompts fixed: typed or answered Yes now "choose Yes" on the studio's Yes/No
buttons (DD-12 gates, DD-03 mirror button, P1-P4 tests, D7 bucket, DD-16 console, DD-17 Soul Box, XD-19 throne, DD-09
dials, DD-13 forts); clicks with no question (XD-19 generators and guard machines, FD-04's Lord Xeen Machine and roof
hatch, the four Reflectors, X3's sundials D-159); D1's letter chests (named per letter, wrong letter resets). Rubble finds
and mirror lines: no stale quote on the site. `build_site.py` read no `tr()` text (X3's sundials vanished and the build
failed): TEXT_RE takes `tr(`. Site builds clean (6381 points), not deployed.

**Checks.** `stale_bakes --check` 0; `build_world --check` 0 differ; `xeen_balance --check` 82 maps; `key_npcs --write`;
`check_actor_heights` 0; oymap audit 0 errors on the 11 rebuilt maps; the data and dungeon gates of `regressions.sh`
run directly: all PASS (faces with the new ceilings); the outdoor faces gate 0 not kept.

**REQUEST (A1, optional, cleanliness only).** oymap emits faces nothing can see: a level's edge on its room's own wall,
two side-by-side levels' shared edge down to the floor, a flight's head face on the level it climbs to, a platform's
underside standing on a level or platform top (as the room floor already skips under platforms). Dropping them would end
most kept lines. Aside (-a): FD-02's two door leaves at the head of the breast steps draw black
(`a/fd02/legal/01-breast_foot.png`), not looked at.

### Outdoor open items (agent xeen-fb7-outdoor, 2026-11-27; for A5, A6)

Scratch `output/xeen_fb/p8_outdoor/` (`tools/run.sh <key>`: xeen-fb6-outdoor2's pipeline with my paths: regen + build
until two builds are identical, a hard-link stage with the gate, audit (no new error), door/wall/reach/props/empty-zone
checks, every playtest and the map's extras, then `a6_install_baked.sh`, the installed checks, `level_pads --check`, a
second regen). Rebuilt once each and installed with their bakes straight after, every playtest and extra passing from
the stage, two builds identical, second regen identical: D5 10:03, X7 10:05, D6 10:07 (oymap 02:38:41; built
07:22-07:46, the bakes held by heavy.sh for want of memory until 10:03), X6 10:11, X1 10:14 (the studio's oymap of
10:05:18).

**1. `town_fit_check walls.ramp` read fence rails as paving (DONE).** Cause: `_surface_tops` took every upward solid
face within 288 over the land as ground, a fence's rail (8-16 wide) and a parapet's top included; X1's garden fence
along `terrace_wall_4`'s back read as a 111 step (the fence was moved last round to dodge it). Fix in the tool: a top
narrower than `FOOTING` 48 is no ground (`_narrowest`, the convex outline's least width; measured on X1, D1, D3: stair
treads 54 and more, fence rails 8-16, wall and parapet tops 30-33). Proof on the maps that had the findings, HEAD's
copies: X1 (`p7_outdoor2/x1h`) keeps `terrace_wall_5` ramp 440 (the real one, fixed last round) and loses
`terrace_wall_4`'s false 111; HEAD's D3 (`p8_outdoor/d3h`) keeps all three real ones (`quarter_wall_1` ramp 158 and
trench 181, `quarter_wall_2` ramp 158). On the installed maps: 0 `walls.ramp`/`walls.trench` on all 13 (X1's one
`terrace_wall_4` trench line of 64 along stays under RAMP_RUN 128, listed only); `town_fit_pending.yml` has no such
line. The gate is `town_fit_check.py` in regressions.sh's outdoor loop, as before.

**2. X7 `check_reach` spawn 40 past the bounds (DONE, X7 rebuilt).** Cause: generator data. `places.SOUTH_MOVES` moved
`pop:red_river` marker 2 by hand to [82, 112] (xeen-fb5-outdoor2, for `empty_zones`); the party is held inside +-23,106
(row 109.1), the spawn landed at (8736, -24512). The search (`p8_outdoor/tools/x7_spot.py`) shows no circle inside the
bounds that keeps `spot_ok` and D-142 covers that strip: it is the ring D-142 keeps clear of shooting slots round the
XD-05 gate's arrival (87, 100) and the X1 road's (69, 107), 5,888. Fix: `SOUTH_MOVES` empty (the marker stays where
D-142 puts it, (99, 106) in its own area); `gen.py` `in_bounds()` in `spot_ok` and a refusal of any circle past the
bounds after D-142's moves; `tools/xeen/empty_zones.yml` takes the two D-142 rings as quiet (as Sablewing's D-85 ring),
so that strip is no longer counted (X7's largest zone 267 tiles, deepest 10,884; was 328 / 9,258 with the
marker out of bounds). Sketch diff: that one circle. check_reach 0 on all 13 maps.

**3. D6's boarded mine frames (DONE, D6 rebuilt; D5 rebuilt for the second site).** Cause: the crag's foot rises 896
over two cells at the mouths (2,688 at row 96, 3,584 at 98), and a doorway 128 deep stood with its top 183 over the
slope behind it. Fix: `d6/gen.py` `MINE_DEPTH` 448: the frame reaches back to row 97.8 where the land stands over its
top. New rule `town_fit_check doorways.proud`: a `doorway` on a slope (the land 24 behind its back more than 128 over
the land as far before its front) whose frame top stands more than 96 over the land behind it, with no model face within
96 behind (a gate in a castle wall, a tower's door). Over the 22 doorways of the 13 maps it found the mines and one
more: **D5's Giants' Hall doors** (DD-24), whose 640-high frame (top 3,456) stood 426 over a hillside whose crest was
3,392. `d5/gen.py`: the hillside's rows 41/40 at 3,488/3,520 (were 3,264/3,392, and the land control points behind it
+100) and the frame 768 deep (`HALL_HILL`, `GIANTS_DEPTH`): 23 over now. Calibration: X7's XD-05 gate 70 (kept), X4's
castle gate (rise 100: level), X1's culvert 42; the other 15 stand on level land (free-standing ways in, not judged).
Captures (`output/xeen_fb/p8_outdoor/shots/`): `doorways_sheet.jpg`, `doorways2_sheet.jpg` (before, the 22 doorways'
calibration), `after_doorways.jpg` (the mines from last round's pose, front and side: the frame now runs back into the
slope; the Giants' Hall front and side).

**4. `textures.*` audit errors.**
- D5's 9 `textures.trim_tiled` of xahull (DONE, no rebuild needed): the landmark kit's hull plating is a tile by its
  registry (`source/textures.yml` kind: tile); the tool read a band from its top and bottom rows (seam down 10.3: the
  panel lines end at the edge). Tiled 2 x 2 it reads as staggered plating (`xahull_2x2.png`): override row `xahull:
  {class: tile}` in `texture_classes_overrides.yml`, `texture_classes.py --only xahull`. D5 audit 0 errors; 9
  `textures.tile_seams` warnings stay (the true measure: the edges do not meet up and down). `--only` also rewrote
  xkportc's row from the current picture and its D-203 override (`door: tile`), which the file had lacked; D1's audit
  and door_check are unchanged by it.
- The kit windows (`textures.feature_repeated` of xvwin/xvswin/xvtwin): **a design question, not done** (DECIDE 1). The
  orchestrator's list (D1 1, D3 8, D4 1, X1 6, X2 17) misses X3 6, X4 6, X5 3, X6 4 of the same kind. Cause: Map Studio
  lays a ground-floor door with a window bay each side (`defaultBays`) and, in the rows above, a window over the door
  (`OutdoorBuildings.cpp` ~2981): three of the kit's window bays side by side up a house, two storeys of them
  (`shots/before_win.jpg`: Sandcaster's alchemist and house 14). The rest are `windows: all` set by the generators
  (X1's Witch Tower, X2's Darzog tower and Tito's chapel, X3's High Magic top, X4's Burlock chapel: five and seven
  windows in a row). Each bay carries its own timber or stone frame, and on the pictures the row reads as an ordinary
  upper floor; the audit (and the user's example in TEXTURE_FIT.md, MM6's window rows along whole walls) calls it a
  picture repeated. A ready patch (`p8_outdoor/window_rule.diff` against `common/classic_kit.py`: `_over_door` writes
  `upper_walls` with the plain wall over the door where a bay beside it is a kit window, and `windows: all` on a kit
  window becomes `alternate`) touches 41 door walls and 5 window rows on D1, D3, D4, X1-X6 and needs those nine maps
  rebuilt; I withdrew it rather than rebuild nine maps on a guess.

**5. X1 and X6 on the studio's wall base (DONE).** `OYMAP_RELEASED` 10:05:18 (xeen-fb7-engine). Each rebuilt once with
no generator change of mine (my window patch withdrawn, see 4), installed with its bake: X6 10:11:28 (`yard_wall`'s foot
10 over the land), X1 10:14:18 (`wall_run_5` 159, `wall_run_4` 31). `wall_check.py --foot-gap` 0 on all 13 maps. Picture
`shots/pair_x1_tower4.jpg` (tower 4 east: last round's after | now): the battered foot reaches the meadow.

**Checks.** `stale_bakes --check` 0; `build_world --check` 0 differ; `towns.py --strict` exit 0. The outdoor gates of
regressions.sh run directly on the 13 maps: door_check, town_fit_check (doorways.proud included), check_faces --check,
wall_check, check_cliff_feet, check_click_clear, check_wiring_rules all PASS; also `check_reach` and `wall_check
--foot-gap` PASS. `oymap audit` on the 13: 52 errors left, all `textures.feature_repeated` of the kit windows (D1 1, D3
8, D4 1, X1 6, X2 17, X3 6, X4 6, X5 3, X6 4; DECIDE 1); D5 0 (was 9), D2, D6, X7 0. Not new, not mine: `empty_zones
--check` fails on X1 (deepest 12,548, past 12,000) and X6 (largest zone 536 tiles, over 520), the same on the maps as
installed before this round.

**DECIDE.**
1. The classic kit's window bays side by side (52 audit errors on D1, D3, D4, X1-X6). Options: (a) the plain wall over a
   ground-floor door where its neighbours are windows, and `windows: all` on kit windows made `alternate` (the ready
   patch; nine map rebuilds; the audit clears); (b) keep the rows: the kit bays are framed modules, so a class row
   `storey_stack: module` plus a new "module across" class would let the audit pass rows of them (a studio change:
   TextureAudit has no such class; A1); (c) (a) for the over-door case only and keep the generators' `windows: all`
   towers and chapels (a design choice of their authors), kept as audit exceptions in their NOTES. Evidence:
   `shots/before_win.jpg`, the audit lists `p8_outdoor/audit/*.txt`. My lean: (a), cheapest to judge from a picture of
   one rebuilt street.
2. The D-142 rings as `empty_zones.yml` exemptions (X7): quiet land by a decision, as the D-85 giver rings already are;
   the alternative is a marker past the bounds whose orcs never reach the party.

**New gate line (for regressions.sh, not added by me):** `check_reach.py` over the 13 outdoor maps (0 errors now), e.g.
`"check_reach.py $outdoor"` in the outdoor loop.

### Face checker review, FD-02 black doors (agent xeen-fb7-review, 2026-11-27)

Scratch `output/xeen_fb/p8_review/` (`faces/` the review, `pipe/` the FD-02 rebuild, `exits/` and `fd02_after/` the
exit captures). No C++ built.

**1. Review of the indoor face gate (365 -> 0).** Verdict: **no visible flicker is hidden** by the checker changes or
the kept lines in what I sampled. One looseness in the kept lines is fixed (below).
- *Old against new, on today's installed BLVs* (HEAD's `check_faces.py` and the new one, both without kept lines):
  old 211 raw findings (209 back to back, 2 coplanar), new 92, all 92 kept. Most of 365 -> 211 is the maps' own
  rebuilds; the checker drops 119: 114 by `Rays.open_share` (both sides under 0.3), 5 by ear clipping (XD-12 3,
  DD-22's 2 coplanar; a 2-unit raster of each pair's polygons gives 0 overlap, so the old fan was wrong), 0 by the
  cut-out (see-through) change on today's maps. No finding is new.
- *Weak point, named:* 70 of the 114 drops hold only because rays that meet a front and a back together count as
  back; counted as front they would pass 0.3. Inside touching solids that is right; in open space beside doubled
  surfaces it would hide a pair. Every sampled pair of that kind (DD-06, DD-07, DD-25, FD-02, FD-04, P3, P4, X9, XD-13)
  is closed as built. Probes outside the map read noisy shares (few rays meet anything), and interpenetrating
  dressing reads as open space inside a solid (D7's temple, P4's sea-bed blocks): both only keep findings, never drop.
- *Samples* (party poses in open space, sight line meeting a face within 96-160 of the pair, HUD off; under
  `faces/shots/` unless `shots2/`), visible flicker **no** in every one:
  dropped: D7 plinth joint `xeen_d7/01-S01_d7_flr.png`, D7 parapet joint `02-S02_d7_wall.png` (roof pose), DD-06
  roof hatch frame `xeen_dd06/01-S03_dd06_roof.png`, DD-07 stair head `xeen_dd07/01-S05_dd07_big.png`, DD-25 trim
  `xeen_dd25/01-S06_dd25_trim.png`, FD-02 head wall 360k `xeen_fd02/01-S07_fd02_big.png`, FD-04 basin rim (a doubled
  wall, wholly under the opaque water and inside the rim) `xeen_fd04/01-S08_fd04_mach.png`, P4 step
  `xeen_p4/01-S09_p4_step.png`, XD-03 `xeen_xd03/01-S12_xd03_trim.png`, XD-05 loft crate
  `xeen_xd05/01-S13_xd05_crate.png`, XD-13 ramp `xeen_xd13/01-S14_xd13_ramp.png`, XD-19 slab end
  `xeen_xd19/01-S15_xd19_slab.png`, XD-26 rail posts `xeen_xd26/01-S16_xd26_bed.png`, X9 lintel
  `xeen_x9/01-S10_x9_lintel.png` (far), P3 step joint `xeen_p3/01-S17_p3_step.png` (close; the overlap lies wholly
  inside two closed steps); ear clipping: XD-12 stairwell slab `xeen_xd12/01-S18_xd12_ear.png`;
  kept: D7 architrave on the temple front (share 0.88) `xeen_d7/03-K01_d7_arch.png`, XD-17 pyramid leaf
  `xeen_xd17/01-K02_xd17_leaf.png`, DD-14 rail feet `xeen_dd14/01-K03_dd14_rail.png`, DD-04 throne
  `xeen_dd04/01-K05_dd04_throne.png`, XD-06 altar `shots2/xeen_xd06/01-K06b_xd06_altar.png`, XD-01 crates
  `shots2/xeen_xd01/01-K07b_xd01_crates.png`, P4 ramp joint `xeen_p4/02-K08_p4_step.png`, DD-15 throne
  `xeen_dd15/01-K09_dd15_throne.png`, FD-04 machine `shots2/xeen_fd04/01-K10b_fd04_mach.png`, DD-25 dais
  `xeen_dd25/02-K12_dd25_dais.png`. FD-02's flight against the gallery level (kept, share 0.87) has no pose that sees
  it: it lies inside the level block. Kept lines with a high share are all blocks without a bottom face over a floor.
- *Fixed (`check_faces.py` `kept`, `check_faces.yml`):* an indoor kept line's `at` is the middle of the finding's
  first face, so a line on a big wall or floor also kept **any new pair** on that face with the same textures (seven
  crates on XD-01's loft, or a new block on FD-02's crypt wall, would pass). Each of the 79 lines now carries
  `areas` (the overlap of each finding it keeps, within 1 %; one finding per entry; a line without `areas` keeps
  nothing). Checked: a seventh 400 crate on the XD-01 loft and a 1,600 pair there now show. Gate: still **0 maps over
  their ceiling** (92 findings, all kept); outdoor faces 0 not kept; `--self-test` ok.

**2. FD-02's black leaves.** Cause: not a missing texture, class, bake or mover. The leaves are FD-02's two exit faces,
`7solid01` by F12's rule (the user's black MM6-MM8 exits; `check_exits.py`). Every other two-leaf exit meets in the
middle as one dark doorway (XD-15 `exits/shots/xeen_xd15/`, XD-19, XD-14, DD-12). FD-02's stood at y +-120, 224 wide:
16 of wall between two black slabs, which read as two dark door leaves, not a way out. Fix (`fd02/gen.py`): the leaves
at y +-112, one opening 448 wide. Other sites: a scan of every 7solid01 face of the 69 BLVs (`exits/exit_faces.txt`)
finds no other split pair. New check: `check_exits.py` `exits.split` (two black faces of one way out, same `to`, one
plane and height, 0.5-64 apart): FD-02 only before, 0 after. Rebuilt under the map's lock (regen, `oymap record`,
audit 0 errors, drops, monster fit, faces 0 open, playtests 5/5), installed, baked under `bake.lock`, MAW reserve,
`check_exits` 0. Before `output/xeen_fb/p7_fb7_dungeon/a/fd02/legal/01-breast_foot.png`, after
`fd02_after/shots/01-breast_foot.png` and `03-breast_top.png`.

**Checks.** `stale_bakes --check` 0; indoor face gate 0 maps over (exit 0); outdoor faces 0 not kept;
`check_exits.py` 82 projects 0 errors; `xeen_balance --check` 82 maps; `key_npcs --write`; `check_actor_heights` ok.

**REQUESTS.** (tools) Add `check_exits.py` to `regressions.sh` (not done by me): it now catches split exits and was
in no gate. (A1, optional) the studio's flush faces under blocks (the earlier REQUEST) would remove most kept lines;
until then, a rebuild that changes an overlap's size ends its kept line, as before.

### D-211 and D-212 (agent xeen-fb7-outdoor2, 2026-11-27; for A5, A6)

Scratch `output/xeen_fb/p9_outdoor2/` (`tools/run.sh <key>`: xeen-fb7-outdoor's pipeline with my paths, and one more
stage gate, `oymap audit` textures errors 0; `tools/lane.sh` ran two maps at a time). Decision:
[D211_D212_DECISION.md](D211_D212_DECISION.md).

**D-211: the kit windows one per bay (DONE).**
- `level_generation/projects/xeen/common/classic_kit.py`: the over-door half of
  `output/xeen_fb/p8_outdoor/window_rule.diff` as written (`KIT_WINDOWS`, `BAY`, `_default_bays`, `_over_door`, the
  `over` count in the summary line). The diff's silent `windows: all` -> `alternate` rewrite is left out. In its place
  `apply()` raises `ValueError` ("<building>, part <id>: classic kit windows are one per bay: use windows: alternate
  (D-211)") when a part with a kit window has `windows: all`. Tried on a sketch: it raises; with `alternate` the door
  wall gets `upper_walls {s: [post_left, window, wall, window, post_right]}`. One sentence in the module docstring.
- The generators: `x1/gen.py` 1424 (Witch Tower `mid`) `alternate` and 1427 (`top`) `none`; `x2/gen.py` 569 (the
  `chapel` plot kind, Tito's Chapel) and 1431 (Darzog's tower `top`), `x3/gen.py` 800 (Tower of High Magic `top`) and
  `x4/places.py` 152 (`_chapel`, Chapel of the Crown) `alternate`. No other `windows: all` remains in the Xeen
  generators.
- `devdocs/xeen/formats/TEXTURE_FIT.md`, under the shipped findings: the decision's sentence.
- Rebuilt, installed and baked once each (install before bake, `a6_install_baked.sh`). Every map: two builds
  identical, stage gate passed, every playtest and extra passed from the stage, second regen identical. Install times:
  X2 10:52:47, D3 10:54:48, X4 10:59:27, X1 11:02:31, X6 11:05:08, X3 11:08:04, D4 11:10:13, X5 11:13:46, D1 11:20:43.
  Each regenerated sketch differs from the one before only by the new `upper_walls` rows and the `windows` values
  (`tools/sketch_only_windows.py`). The kit wrote 41 over-door walls (D1 1, D3 13, D4 1, X1 4, X2 10, X3 2, X4 3,
  X5 3, X6 4) and the generators changed 6 window rows.
- **Audit:** `oymap audit <map> --world xeen --assets assets_dev` (the released oymap of 10:05:18) on the 13 outdoor
  maps. Before: 52 `error textures.feature_repeated` (D1 1, D3 8, D4 1, X1 6, X2 17, X3 6, X4 6, X5 3, X6 4). After:
  **0 errors of any kind on all 13**, and the warnings are the same lines as before on every map (`audit_before/`,
  `audit_after/`).
- **Captures** (HUD off, the decision's poses; `shots/before/`, `shots/after/`; one sheet
  `shots/d211_before_after.jpg`, before left, after right):
  - D3's alchemist and house 14 (`tours/d3_*.yml`, from `p8_outdoor/tours/win_d3.yml`): the plain wall over the door
    gives the front a middle.
  - Tito's Chapel (X2): the 5 x 2 grid of arched windows is now window, plain, window.
  - The Chapel of the Crown from the east (X4 `x4_chapel_east`): one window every second bay.
  - Darzog's tower (X2): the top storey has a slit in every second bay.
  - The Witch Tower (X1): the `mid` storey has a slit in every second bay, and the top looks the same.

**D-212: X1's and X6's empty zones, the anchors (DONE, no rebuild needed).**
- `tools/xeen/empty_zones.yml`: the decision's `xeen_x1` (Elder Druid, `npc 4048`) and `xeen_x6` (Saul, `npc 4602`)
  entries, and an `anchor:` on every D-85/D-142 entry (X7: Sablewing `npc 4720`, the XD-05 gate
  `entrance:xd05_gate`, the X1 road `entrance:south_road`; D1: Luna `npc 4952`, Kalindra's forecourt
  `entrance:kalindra_gate`). The D-40 watch and D5's barrier entries have no anchor and are not checked.
- `tools/xeen/empty_zones.py`:
  - `named_arrivals` reads the studio file beside the scene, or a build folder's `build.json` `named_arrivals`.
  - `anchor_faults` resolves `npc <id>` (a placed actor's `npc_id`) or `entrance:<id>`. It reports an anchor that is
    gone, an anchor more than `ANCHOR_REACH` 512 from its `at`, or a D-85/D-142 entry (by its `why`) with no anchor.
  - `--check` fails the map on any of these, as it does on a zone that is too large.
  - Tried: before the anchors were added, `--check` failed D1 and X7 for the missing anchors, and X1 and X6 on their
    zones. Synthetic entries (an anchor moved 1,385 away, an `npc` id or entrance that is gone) are reported.
  - Offsets today: Sablewing 360, Luna 434, the rest 0.
- `empty_zones.py --check` exits 0 on all 13 maps. X1: largest radius 11,019, largest zone 476 tiles (was 12,548).
  X6: 297 tiles, deepest 9,359 (was 536 tiles). These are the decider's figures. Rerun after the X1 and X6 rebuilds:
  the same.

**Checks** (on the installed maps):
- The outdoor gates of `regressions.sh`, run directly on the 13 maps, all PASS: door_check, town_fit_check,
  check_faces `--maps --check`, wall_check, check_cliff_feet, check_click_clear, check_wiring_rules (82 projects),
  check_reach, wall_check `--foot-gap`. `empty_zones.py --check` also passes.
- `stale_bakes --check` 0; `build_world --check` 0 differ; `towns.py --strict` exit 0.
- On each rebuilt map after its install: `level_pads --check` 0, `common/d85.py` exit 0 with 0 FF lines (D4 keeps the
  same 4 FFW warnings and 3 FAIL distance lines as last round's `p7_outdoor2/d4`; no monster moved),
  `check_actor_heights` 0.
- `gen_walk` rewrote the walk playtests' poses in the L4s, as the pipeline does on every rebuild.

**Gate lines for regressions.sh (not added by me; tested in context by `tools/gate_lines_test.sh`, both PASS):**
1. In the outdoor loop's list: `"empty_zones.py --check"` (logged as `outdoor_empty_zones_check`).
2. After the outdoor loop:
   ```bash
   # D-211 (2026-11-27): no picture-fit error on the outdoor maps (oymap audit's textures.* errors: the kit windows one
   # per bay, no picture meant once repeated or cut); the released studio, the installed maps.
   audit_failed=""
   for stem in $outdoor; do
       rc=0
       "$root/openyamm-studio/build-xeen/oymap" audit "$root/assets_dev/worlds/xeen/maps/$stem.odm" --world xeen \
           --assets "$root/assets_dev" > "$logs/outdoor_audit_$stem.log" 2>&1 || rc=$?
       if [ "$rc" -gt 1 ] || grep -q '^error textures\.' "$logs/outdoor_audit_$stem.log"; then
           audit_failed="$audit_failed $stem"
       fi
   done
   if [ -z "$audit_failed" ]; then
       echo "PASS outdoor oymap_audit_textures"
   else
       echo "FAIL outdoor oymap_audit_textures:$audit_failed ($logs/outdoor_audit_<map>.log)"
       failed=1
   fi
   ```
   `oymap audit` exits 1 on any error, so the exit code alone is not the gate. An exit above 1 means the audit did not
   run (a crash).

**Left:** the orchestrator's `DECISIONS.md` rows D-211 and D-212, the two gate lines, and a look at
`shots/d211_before_after.jpg`. D2, D5, D6 and X7 were not rebuilt, as decided.

### D-213: the studio drops covered contact faces (agent xeen-fb7-studio2, 2026-11-27; for A1)

**State: DONE, oymap released 11:45:42** (`output/xeen_fb/p8_studio2/release.sh`, cp + mv, `cmp` identical to the
tested `oymap/oymap_new`; previous kept as `openyamm-studio/build-xeen/oymap.prev_d213`; `OYMAP_RELEASED` written).
Built with `oymap/build_oymap.sh tests` under `cpp_build.lock`, heavy.sh 24, -j12. No map installed or rebuilt in
`assets_dev`: each map takes the change at its next rebuild. Scratch `output/xeen_fb/p8_studio2/`.

**Code, as decided.** `core/GlbWriter.h` `GlbFace.solidContact`. `core/IndoorLowering.cpp`, box loop: the side loop's
`addWallRectangle` and raking `addFace` faces and the `hasBottom` underside are tagged; not the leaning banks, tops,
chests of a kind, or a box that is `unseen`, `passable`, `startsHidden`, a `plate`, has `cog > 0` or is `MECH_`.
`core/ContactFaces.{h,cpp}` `dropCoveredContactFaces` runs at the end of `lowerIndoorProject`: a tagged face goes when
opposite faces of its plane (Coplanar.h's tolerances, now exported as `CoplanarPlaneDistance`/`CoplanarNormalAgreement`;
`projectedOverlapArea`; new `projectedPolygonConvex`, a pair of two bent polygons is not counted) cover its area less
max(1, 0.001 x area). Not covers: portals, `invisible`/`untouchable` nodes, mechanism source nodes and `MECH_`, faces
with a cog, translucent faces, liquid faces (attribute bits, `water`/`lava` surfaces, the world's liquids.yml
textures), see-through textures (`LoweringOptions::seeThroughTextures`, plus every texture whose cooked
`textures_x4/<name>.oytex` in the mount or asset root has alpha, or, without one, whose `textures_x2` PNG has an alpha
channel or tRNS: Xeen's 7 cut-outs, MM8's 12 lv2*). Judged against the faces before the pass; a node keeps its faces
if every one would go. Build report: `contact faces not built: N (A sq units)` before the summary line; `--json`
`contact_faces_not_built`, `contact_face_area`. `tools/xeen/check_faces.py --check` prints a `note:` for each indoor
kept line (or its unmatched `areas`) that matched nothing on the BLVs checked (no effect on the exit code). README
entry "Covered block faces are not built".

**Tests.** `openyamm-studio/tests/ContactFacesTests.cpp`, 7 cases: (1) level on its room's wall, (2) side-by-side
levels uneven and even, (3) flight head on a level, (4) platform on a level and on a platform; kept: half-covered
side, `visible: false` platform, platform hidden at load, cover with a cog (and without it it goes), block on a cut-out
grate (and on an opaque one it goes); the pass directly: movers (a door leaf's bottom on its sill, as a `MECH_` node;
the studio builds no leaf underside on a sill), moving/portal/invisible/untouchable/water/lava/cog/translucent/liquid/
see-through covers, partial and two-half covers, the 1-unit plane band, a pair covering each other, a node's last
face. Before the change: 13 of 42 checks failed in 5 of 6 cases (`tests_before.log`); after: **565/565** studio tests
(WalkTests and the coplanar tests unchanged), the build's coplanar check empty on every fixture.

**Proof** (each map from a fresh copy of its project with the old 10:05:18 and the new oymap, installed only into
private hard-link roots; audit with the new binary for both; check_faces raw, no kept lines):

| Map | Faces old -> new | Not built (sq units) | check_faces old -> new (new ones) | Audit errors | Playtests (new) | Captures |
|---|---|---|---|---|---|---|
| FD-02 | 997 -> 849 | 148 (18.8 M) | 6 -> 2 (0) | 0 / 0 | 5/5 | 8 poses: same |
| DD-25 | 633 -> 617 | 16 (0.48 M) | 8 -> 0 (0) | 0 / 0 | 3/3 | 8 poses: same |
| FD-04 | 1,744 -> 1,613 | 131 (13.3 M) | 6 -> 1 (0) | 0 / 0 | 9/9 | 10 poses: same |
| XD-05 | 2,907 -> 2,845 | 62 (7.1 M) | 3 -> 0 (0) | 0 / 0 | 4/4 | 7 poses: same |
| Hesper hh_d05 | 22,887 -> 22,177 | 710 (8.5 M) | 18 -> 2 (0) | 0 / 0 | 1/1 | - |
| MM6 Darkmoor (calib) | 4,659 -> 4,615 | 44 (2.8 M) | 45 -> 45 (0) | 0 / 0 | 1/1 | - |

- Every face left is byte-for-byte the old one (vertices, texture, attributes, cogs); sectors, portals, doors, Lua
  unchanged; scene files differ only by renumbered door face and vertex lists of the same lengths. Audits identical
  but for face numbers.
- Captures: the fb7-review poses (`p8_review/faces/tours*`) plus six poses per map at the largest left-out faces, from
  the cover's side, HUD off, both roots with the baked lighting moved aside (stale for both). Every difference is an
  animated monster, flame or water (`proof/cmp_shots.out`, sheets in `sheets/`); no geometry changed.
- Ten MM6-MM8 calibration dungeons, `oymap compare` old -> new: **every score unchanged** (6d01 99.2, 6d16 99.7, 6d18
  99.7, cd2 99.2, hive 97.7, sci-fi 99.4, 7d06 97.5, 7d23 97.4, d05 97.2, d20 99.9 %); faces 2-11 % fewer. Investigated
  the two sub-measures that moved (7d23 `mean_distance_error_of_others` 559 -> 562, d05 662 -> 663: one ray in 50 at
  five floor points): captures of those five points in 8 directions, old and new, differ only by monsters' poses.
- Outdoor: X3 built old and new, every file byte-identical.
- Every Xeen BLV (69) built with the new oymap into scratch: 3,998 faces not built. Raw check_faces against today's
  installed maps: **92 -> 33; 74 end** (the decision expected 80), 18 stay, and **15 appear** on maps outside the
  proof: DD-06 1, DD-07 1, P4 1, XD-02 8, XD-03 3, XD-13 1 (old-oymap builds of those six show none of them). They are
  pairs that were there before, now counted because `Rays.open_share` reads a solid's inside as open where one of its
  faces is gone: a ray from inside meets the cover's front (XD-02's crossbeam underside on its posts' tops, the posts'
  sides now gone against the wall). The player sees no more than before: a left-out face lay wholly within a unit of
  an opaque cover. 68 kept lines/areas would print the new note.

**For Hesper's integrator.** The Hesper maps take D-213 at their next build with a studio binary built from this
source (`openyamm-studio/build-xeen/oymap` from 11:45:42, or `build-hesper` rebuilt). hh_d05 measured: 710 faces (3 %)
not built, raw face findings 18 -> 2, playtest passes, Lua unchanged. Face numbers change, so the map's saved state
resets at the next entry (SAVED_MAP_STATE_IDENTITY.md), and its `.lighting` must be re-baked after the rebuild.

**REQUESTS.**
- (orchestrator, decider) The 15 findings above reach the check_faces gate when DD-06, DD-07, P4, XD-02, XD-03 or
  XD-13 is next rebuilt (`check_faces_indoor.yml` ceilings are 0). Either the rebuilding lane keeps them with a line
  each, or `Rays.open_share` is changed to read a solid's inside as closed (D-213's step 6 re-measure, brought forward).
- (every lane rebuilding a BLV) delete the kept lines `check_faces.py --check` now names in a `note:`.

### check_faces after D-213 (agent xeen-fb7-faces, 2026-11-27)

Scratch `output/xeen_fb/p8_faces/` (`stage/`: a hard-link root of `assets_dev` with the 69 BLVs and scene files the
studio2 agent built with the new oymap, `p8_studio2/all/<key>/build/`, reused because no L4 changed since; `before/`
and `after/`: the gate's output and raw `--json` lists; `probe.py`, `lostdbg.py`, `why.py`, `plant.py`, `run_orig.py`).
No C++ built, nothing installed, no kept line deleted.

**The rule (`tools/xeen/check_faces.py`, class Rays).** A side of an indoor back-to-back pair now also counts as a
solid's inside (`Rays.inside`) when a face whose back is on that side belongs to a solid that lost faces only to
covers (`Rays.lost_face`): the face shares an edge with another face of its solid (not in its plane and running the
edge the other way, as two faces of one closed surface do; or, without one, that side's rays meet backs in at least
a quarter of them), and every edge no such face shares lies in the plane of a cover (an opaque face that reaches
behind it there, with the face on the cover's front side) or runs behind an opaque face outside the rooms. The face
judged is the pair's own face on that side, or a face that side's rays meet from behind, the latter only when a
quarter of the rays meet backs and only on that side of the pair's plane. Cut-out faces are never judged so and never
count as covers. The six-ray test and `open_share` are unchanged and decide first, so the rule only ever drops a
finding; outdoors nothing changes. A first try that re-read every front met from inside as a back when the space in
front of it was shut in along its plane was dropped: it ended 153 of HEAD's findings, D7's and P5's dressing among them.

**Proof 1, the new oymap (all 69 BLVs, `--indoor --quiet --counts check_faces_indoor.yml --check` on `stage/`):**
**0 maps over their ceiling, exit 0**. Raw findings 33 -> 10: the 15 (DD-06 1, DD-07 1, P4 1, XD-02 8, XD-03 3,
XD-13 1) are gone, and 8 kept ones with them; the 10 left are all kept (D7 2, DD-14 2, FD-04 1, P1 1, X9 1, XD-02's
fall 2, XD-09 1). 71 kept lines printed the note before the prune below.

**Proof 2, the installed maps (old oymap):** not identical, and no rule that ends the 15 can be. P4's new finding is
the same shape as its 12 kept ones on the installed map (a step block from the sea bed without a bottom, its riser on
the next step's back): a block whose face lies on an opposite cover looks the same whether the studio left the face
out or never built it. What holds instead: raw findings 92 -> 47, **no new finding, no open one changed**, and every
one of the 45 that go was a kept finding with a sub-agent's reason (sealed or "inside both solids", ray tests and the
fb7-review's captures): P4 11, FD-02 6, DD-25 5, P3 5, XD-03 4, FD-04 3, XD-01 3, XD-05 3, XD-02 2, DD-06 1, XD-09 1,
XD-27 1 (`after/installed_gone.txt`, each with its kept reason). The gate: 0 maps over, exit 0.

**Proof 3, safety.**
- *XD-25's real flicker:* its L4 from before the fb7-dungeon fix (`p7_fb7_dungeon/a/xd25/snap`: transformer rise 288,
  base 32; gates from the floor) built with the **new** oymap under the map's lock (`xd25_fault/`, 724 faces, 15 not
  built): the new checker finds all 5 faults the old one finds, the quartz on the cage lid (`xwiron`/`xnquartz`,
  36,864) and the four cage bars on the floor (`gkp2flr`/`xwcage`). HEAD's XD-25 (old oymap): 8 of 8 as before.
- *HEAD (69 BLVs from `git show HEAD`, before the fb7 fixes):* old checker 324, new 278, none new. The 46 that go are
  the families above plus P4's wisp on its pool tile (both sides inside blocks) and an XD-01 crate on the sealed loft;
  every cut-out finding the fb7-dungeon fixed at the source (XD-04, DD-20, XD-25, FD-01) stays.
- *Planted doubled surfaces in open space* (a two-faced sheet standing on the floor and a two-faced shelf at eye
  height, by each map's start arrival, in every new-oymap export, `plant.py`): old and new checker give the same
  answer on all 69; both plants found on 62 (on the other 7 a plant lands in other geometry or out of the rooms).
- *Tests:* new `tools/xeen/test_check_faces.py` (runnable alone): a landing without its three wall sides and bottom
  under a wall block is no finding (and is one with `lost_face` off, so the case tests the rule); a doubled sheet in
  open space, a doubled partition from wall to wall (all its edges on covers), and a crystal on an opaque cage lid
  with cut-out bars (XD-25) are each found. `--self-test` ok.

**Kept lines.** The orchestrator accepted the 45 (identity not required). The 40 lines that matched nothing on the
installed maps either are deleted from `tools/xeen/check_faces.yml` (86 -> 46 lines; temp + rename; the old file in
`p8_faces/check_faces.yml.before_prune`). Rerun (`p8_faces/pruned/`): installed maps gate **0 maps over, exit 0**, 47
findings all kept, **0 notes**; new-oymap stage gate **0 maps over, exit 0**, 10 findings all kept, **31 notes**,
exactly the lines that wait for each map's rebuild (each lane deletes its own; `p8_faces/prune_list.txt`):
- D7 (2): `[-1152,4264,2662]` gtempw1/gtempw1; `[-7168,4648,2758]` gtempw1/gtempw1
- DD04 (2): `[0,5560,32]` t09b10a/t09b10a; `[0,5716,32]` t09b10a/t09b10a
- DD07 (1): `[-2752,704,1232]` gston1wl/gston1wl
- DD14 (2): `[-1280,-192,678]` wall/wall; `[1408,-2158,1262]` wall/twb2
- DD15 (2): `[-384,1728,2352]` egyflora/xngold5; `[-384,1936,2352]` xngold5/egyflora
- DD25 (2): `[-3360,0,224]` 7tfb1/7trimda; `[-3584,384,581]` cwb/cwb
- FD04 (2): `[-224,3808,-1184]` gnecwal3/gnecwal3; `[-224,8224,-1952]` gnecwal3/gnecwal3
- P4 (1): `[1544,-3320,-510]` gtempw1/gtempw1
- XD01 (1): `[768,2701,256]` straw/t66abc10a
- XD03 (4): `[2880,6216,-320]` vlcwl3a/ctflor1; `[3200,6216,-320]` vlcwl3a/ctflor1; `[3520,6216,-320]` vlcwl3a/ctflor1;
  `[4912,3640,-128]` vlcwl3a/vlcflore
- XD06 (1): `[0,5376,32]` t4s1fl/t6s1fl
- XD11 (2): `[1408,-1216,1941]` hwm2wall/hwm2wall; `[1408,-681,613]` hwm2wall/hwm2wall
- XD12 (1): `[1920,-192,1495]` cwb1/cwb1
- XD13 (1): `[608,3328,416]` ch1b1/ch1b1
- XD17 (4): `[-4064,-1312,256]` 7tws1f/7hhr1d; `[-5056,704,384]` 7tws1f/hhm3d; `[608,3872,256]` 7tws1f/7hhr1d;
  `[608,3872,256]` 7tws1f/xdpyrdor
- XD19 (3): `[3360,-3840,448]` gnecwal1/gnecwal1; `[4320,-3800,1109]` gnecwal1/gnecwal1; `[-640,-3763,1766]`
  gnecwal1/gnecwal1

**REQUESTS.**
- (every lane rebuilding one of the 16 maps above) delete that map's lines from `check_faces.yml` after the rebuild.
- (A1, D-213 step 6) the `open_share` re-measure after about 40 rebuilt BLVs still stands; `lost_face` does not
  replace it.
