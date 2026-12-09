# Kore: orchestrator handoff

Written 2026-12-07 for the next orchestrator session. Together with `PLAN.md` and the lane state files, this file
is everything needed to continue Kore's production. Paths are relative to `level_generation/projects/web_world2/kore/`
unless they start at `output/` or name a repository folder (the repository is `/home/pjasicek/github/OpenYAMM`).

**Kore is paused.** On 2026-12-05 at 21:51 the user said: "pause all your work for now at safe checkpoint, I will tell
when we resume." Every lane stopped at a safe point and wrote its resume point into its state file. **Do not start
any lane, job or paid call until the user says to resume.** On 2026-12-07 at 22:0x, no Kore process was running.

## 1. Read first, in this order

1. This file.
2. `PLAN.md`, all of it. Sections 5 (rules), 8 (waves and gates), 9 (running a lane) and 11 (deciders) are the
   working rules. The previous orchestrator ran it as written, with the changes noted in section 7 below.
3. `STATUS.md` (one line per lane) and `orchestrator/LOG.md` (every stint and ruling; its last 25 lines hold what was
   deferred to the resume).
4. `DECISIONS.md`: rulings K-1 to K-37. **The next ruling is K-38.**
5. The top of each `lanes/<X>_STATE.md` (State, In flight). Each worker reads its own file in full; you only need the
   resume point, which section 4 below also gives.
6. The published page, https://claude.ai/artifact/FnyHKCkBfnbZ8TCvJgmK9Z (Version 7, "Gate G0: proofs, first
   captures, ship voice"). Its Production section is what the user last saw.
7. The repository's `AGENTS.md` and `CLAUDE.md`. In particular: never `git add`, `git commit`, `git stash`,
   `git restore --staged` or `git reset`; heavy jobs through `tools/heavy.sh`; never kill a parent or grandparent
   process, nor a PID you have not just checked with `ps -o pid,ppid,cmd -p <pid>`; no Vulkan builds.

## 2. Where Kore stands (at the pause)

**Gate G0 closed** on 2026-12-05 at 18:45. All fourteen proofs of slice 0 pass. P13 and P14's plant count pass on
their written fallbacks, neither of which changes the design. Page Version 7 shows the proofs. **Wave 1 is in
progress**, and work for waves 2, 3 and 4 started early wherever a lane was free.

| Area | State |
| --- | --- |
| Wave 1 maps | Installed with bakes: the Rind r14, D01 r7, D02 r6b, D04 r4. Firstleaf round 2b is installed at view distance 5 (K-37) with the west third, the terrace for `first_v1` and lane P's wave 1 pieces. Round 2c (real destructibles) is generated, not installed. |
| Wave 1 route | `route_slice1` passes on Firstleaf r2b: MM6 end save, the Web's chart, the Rind and its look down, D02 (the manifest and the Archivist), D01, Firstleaf (beacon, first planting), D04 (the Pale Lady), then home from a beacon lamp. |
| Wave 2 | D03, D05 and D06 r3 are installed. Firstleaf's east (Cradles 3 to 7, halts with handcars, type bed 2) is in r2b. `route_slice2` reaches the Season Lock; the Lock's click is still a Lua stand-in until lane O wires event 450 in round 2c. Lane P's wave 2 structures validate in its test field (round w2d). Lane P's wave 2 kit is partly painted, none of it installed. Lane C's wave 2 bosses are in progress: the Islandback is installed; the Comb Queen's crown layouts fail; the Wardens' body is at Smart Topology. |
| Wave 3 | Lane D's helpers installed D08 r1 and D10 r1 (r2 generated for both). Lane W's nine wave 3 actor scripts pass (`w3_scripts`). Lastleaf is not built. |
| Wave 4 | Lane W's wave 4 Lua (D13's flare, the Lamplighter, D14, Turn the Year) passes on `kr_w0` (`w4_year`). The chart's fallow state is captured. D13 and D14 are not built. |
| Engine (E) | Every wave 0 to 2 item is published; the last binary is batch 7, 2026-12-05 21:46 (`output/kore/bin/openyamm` sha256 `3c2795ec...`, `oymap` 19:48 `bee0cac5...`). A save version change made during the pause is **not built yet** (section 3, step 3). |
| Creatures (C) | 116 of 174 rows have their own bodies; 58 still use stand-ins (wave 2 bosses, waves 3 to 5). |
| Look (T) | 98 of 99 face sets, the skies, ten loading pages and the certificate are done. 58 placeholder faces remain (waves 2 to 4). |
| Audio (L) | The script is settled (217 clips: 211 agreed, 6 cut). Only test lines are recorded. Recording waits for the user to pick the ship's voice. |

Spending at the pause, from `SPENDING.md`:

- Meshy: 445 of 5,000. Lane C has spent 215 of its 2,300 and lane P 230 of its 1,900; the 800 reserve is untouched.
- ElevenLabs: 868 of 90,000, all lane L's.
- Codex: unlimited, through `level_generation/creatures/claude_shared/codex_slot.sh`.

`STATUS.md`'s spending line was brought up to date with this handoff.

## 3. Resume procedure (only after the user says "resume")

1. **Check the machine.** Run `ps -eo pid,ppid,etime,cmd | grep -i -E "kore|heavy_slot|quiet_window"`: it should
   show nothing. In `free -g`, swap should be below half. If Chrome or another session holds most of the memory,
   `tools/heavy.sh` admits nothing and queued jobs hold the three slots while they wait. That stalled every lane on
   2026-12-05; ask the user to free memory.
2. **Do your own held edits first** (section 5, items 1 to 3): D06 view 5's camera, `STATUS.md`, and the page
   link.
3. **Start lane E first.** During the pause, release 3.11 committed save version 208 (the MAW sync) without Kore's
   event box heading. So the orchestrator changed four uncommitted files:
   - `game/maps/SaveGame.cpp`: `SaveVersionEventBoxHeading = 209` and `SaveVersion = 209`, so 3.11's 208 saves
     read correctly.
   - `tests/MawSync37601b87SpellstrikeTests.cpp` and `tests/MawSync37601b87RepairIdentifyTests.cpp`:
     `CHECK_EQ(version, 208u)` became `CHECK_GE(version, 208u)`.
   - `tests/EventScriptingTests.cpp`: the heading test's comment says 209.

   Lane E builds `build-kore`, runs the unit suite, then its full proof, and publishes a new binary. The next save
   field takes version 210.
4. **Start the other lanes** with the start prompt of `PLAN.md` section 9, filling in "this stint" from section 4
   below. The previous orchestrator started all eight lanes at once. `orchestrator/heavy_slot.sh` keeps Kore at
   three heavy jobs at a time, so lanes that start heavy jobs (E, W, P, C, O, D) may all run; T and L run beside
   them. Start lane O before lane W: W's first item waits on O's round 2c.
5. **Ask the user for the ship's voice** if it is still unpicked (section 6). Lane L stays idle until then.
6. Append each start to `orchestrator/LOG.md`, with its time taken from `date`.

## 4. The eight lanes: resume points and this stint's tasks

Requests between lanes go through you: put them in the start prompt of the lane that must act, or send them to a
running worker. Each item below is already recorded in the named state file; the stint text only orders the work.

### E, engine and Map Studio (`lanes/E_STATE.md`)

- **Resume point:** State's orchestrator note (save version 209), then In flight, "Stint 6".
- **This stint:**
  1. Build, run the unit suite and the full proof for the save version 209 change, then publish.
  2. Headless pick-up of a ground item: run the diagnostic `output/kore/E/ground_pick/diag1.yml` first (its command
     is in In flight), then fix the shared pick path or `pickUpWorldItem`'s aim, with a test.
  3. A script getter for a spinning mover's angle (`RuntimeMechanismState::spinDegrees`, for example
     `evt.GetMoverSpin(door)`).
  4. A sketch structure's `chest` takes `refill: false` (for lane O).
  5. Lane D's three: the decoration sprite keys (check `D_STATE.md` first: lane D's lifted cogs may already work
     round it), P7's Sunray after the held hour's release, and `bake_indoor.py` merging coplanar faces of two
     emitters.
  6. Two items added at the pause:
     - peaceful summons still report themselves hostile on `kr_rind` (lane C);
     - Studio's `IndoorLowering.cpp` keeps collision triangles that collapse when rounded, so one degenerate face
       stops a whole build (lane D, `D_STATE.md` Requests, 20:15).
  7. Wave 3's first real uses (W-7 in D09, W-6 in D08 and D12, E-3 with Old Share, S-10 and W-9 on Lastleaf), and
     E-6 on the Seven-Crowned.
  8. CO-228, if no co-op session holds it.
- **Before shared code lands:** tell the other sessions (`ListAgents`, `SendMessage`).

### W, world data and scripts (`lanes/W_STATE.md`)

- **Resume point:** In flight, "Stint 10" (paused about 21:55). The root is still the one rebuilt at 21:00.
- **This stint:**
  1. W-9's row retirement once lane O's round 2c installs: `maps/firstleaf/built.json` lists `destructibles`, and
     rows 12580 and 12572 have no breakable left. Then rebuild the root, write `tests/w2_structures.yml`, and rerun
     `route_slice1`, `route_slice2` and `w2_structures`.
  2. Wave 5 balance tooling: half done and consistent. Finish the listed steps: `Guide:directiveExperience`, the
     `guide_stub` checks, `derive.py`, and `baseline/combat/tools/balance.py`.
  3. Reword `progression.md` section 8 (agreed): W-9 destructibles stay broken over a refill.
  4. MAW's horizontal mode cannot be told apart in Lua: leave it until wave 5, then decide with your balance
     numbers whether to ask lane E for a per-mode key.
- **Requests from lane D:** D10's veils in `dungeons.yml`, D10's three ambush groups, the sporeSac timing, and the
  deck clock in dungeons.
- **Request from lane O:** the D03 door.

### T, the look (`lanes/T_STATE.md`)

- **Resume point:** idle since 19:25. Next lists the work.
- **This stint**, when lane O's Firstleaf round 2c or a later round has captures:
  1. `art/look/LOOK.md` section 6 to K-37 (view distance 5).
  2. Re-shoot `first_v1` with the corrected tours (a shot's position is the party's feet).
  3. Set `clouds: 0` on `kr_petals` and `kr_leaves` in `art/weather/flakes.yml` (lane E's flake `clouds` key,
     published 20:02) and judge the light again. If the walls still read grey, raise `kr_hullpn`'s tone.
  4. Lastleaf's after-ending snow through weather.yml's `snow_look` (published 21:46).
  5. The streaks in the snow picture as seen from below (lane P).
  6. The pale stem face (lane D).
  7. The G1 sheets of lane D's newest rounds.

### P, models (`lanes/P_STATE.md`)

- **Resume point:** State, "PAUSED 21:20".
- **This stint:**
  1. Run round w2e: the balustrade at 100, the test field build and capture, the sheet, and the overlap checks of
     Firstleaf and kr_p1. Its script was in the old session's temporary scratchpad and has been copied to
     `output/kore/P/resume/round_w2e.sh`; the commands are also written out in State.
  2. Then ask lane O, through you, to rebuild both decks (the rail) and Firstleaf (wave 2).
  3. Sub-worker P-M resumes from `level_generation/props/kr_kit_claude/work/WAVE2_STATE.md`, In flight. Nothing
     is installed yet; `kr_honey_tap` and `kr_comb_chest` are ready to install.
- **Requests from lane D:**
  - a collision proxy for `kr_index_console` (D02 r6 failed to build on its degenerate faces);
  - the miniature's trees and light;
  - the gate ring's apron;
  - the coupling's size;
  - the impeller;
  - the tube glow;
  - D10's and D08's props.
- **Requests from lane O:** the spire door, the Lock faces, and the validation note.
- **Request from lane W:** the Moonflower.

### C, creatures (`lanes/C_STATE.md`)

- **Resume point:** "PAUSED 2026-12-05 22:1x" and its three numbered steps: the line-ups, then `tiller_v1.sh`, then
  the blossom layout, the Bloomstag v3 chain and the crown layout. Then Next from item 1.
- **Answers:**
  - The Islandback wades: there is no outdoor swimming on Kore.
  - If `crown_v6` fails its layout gate, the Comb Queen's crown may pass at 55 % atlas or more, recorded as an
    exception: it is a small part with far higher texel density than the body.
  - `archivist_v3` drops the tube's swing (its wrist keys in `build_archivist.py`).
- **Request from lane D:** D08's sweep shoves the Miller.
- **Request from lane W:** the hatch and cast clips.

### O, outdoor maps (`lanes/O_STATE.md`)

- **Resume point:** State, 21:55, "To resume" steps 1 to 6:
  1. Run round 2c's cycle.
  2. Run the seven checks and the route.
  3. Capture the tour and make the sheet.
  4. Run `stale_bakes.py`.
  5. Measure station L at view distance 5 in a quiet window (`orchestrator/quiet_window.sh`, with no other
     session's `-j16` build running: one spoilt the last attempt).
  6. Go on to wave 2.
- **Added:** Lastleaf's after-ending snow through `snow_look`; Lastleaf's arrivals for D08 and D10 (lane D); the
  rebuild of both decks when lane P's balustrade lands; then Lastleaf (wave 3).

### D, indoor maps (`lanes/D_STATE.md`)

- **Resume point:** State, "PAUSED 2026-12-05 21:55", "To resume" 1 to 4:
  1. The `cogs_s5.sh` queue, after appending the "plays_s5 done" line.
  2. D02's scenarios, `r6bp`.
  3. A sheet after each capture.
  4. The helpers H10 (D10, then D12) and H08 (D08, then D09), from `maps/d10/NOTES.md` and `maps/d08/NOTES.md`.
- **The orchestrator's rulings, held for the resume:**
  1. `d06_v5`: its camera moves forward to about 400 behind the east parapet (section 5, item 1). Recopy D06's tour
     once the orchestrator has rewritten it; there is no repaint.
  2. `rind_v3`: raise the well's miniature about 600 (its top about 100 under the glass) so it fills the frame as
     painted. A strip of it showing from the rim walk is accepted: `SLICE_0.md` P1's "only its glow shows" described
     a geometry limit, not a rule.
- **Open fault:** in D02's `d02_1`, a walker of slab C lands on the stand-in console desk. Move the console, or the
  slab's walkers, off each other's footprint.

### L, the Lantern and audio (`lanes/L_STATE.md`)

- **Resume point:** idle; Next 1 to 6.
- **This stint**, once the user has picked the ship's voice:
  1. Write the chosen `voice_id` into `lanes/L/script.yml`.
  2. Rerun `apply_rulings.py` and `check_script.py`.
  3. Check the facts of batch 1 against each map's `built.json`.
  4. Record voice batch 1 (98 Lantern lines, about 9,100 charged) and audio 1 (music, beds and loops, about 4,950
     charged). These are inside the splits, so your word is enough.
  5. Record Hesper's three clips (`hh_lantern_wake`, `hh_lantern_beacon_home`, `hh_lantern_gate_home`).
- **Lane C's timings, for cutting attack and death sounds** (the values are in `C_STATE.md` and `LOG.md`):
  - the Arborist's chop at 0.77 s;
  - the disc at 0.3 s of Throw;
  - the Warden's shot at 1.017 s of its Charge;
  - the Sower's, the Mister's and the Bloomstag's event times and death lengths;
  - the Archivist's and the Decanting Bank's event times.
- **Script notes:**
  - `sun_rail_shut` stays text, because it carries a count.
  - `check_script.py` should read the baseline's new sections.

## 5. The orchestrator's own held work

1. **D06 view 5** (`views/dungeons_a.yml`, `d06_v5_crown`, camera `at: [8192, 0, 6320]`, yaw 0): the view's own
   camera stands about 4,350 behind the east parapet, which its painting draws about 1,000 ahead. That placement
   was the previous orchestrator's error. Move the camera forward along its yaw until it stands about 400 behind the
   parapet; check against `views/plans/` that it stays inside room 9. Rerun `python3 views/make_views.py` to
   rewrite the tours only (no repaint), then log it in `STATUS.md` and `LOG.md`.
2. **`STATUS.md`:** at resume, replace the PAUSED block with the date of the resume, and keep each lane's line
   current from then on.
3. **The page.**
   - `build_page.py` line 153's `MOCKUP_URL` (`ErKzNnLLbzeWtP2Ewz8CjM`) points to an artifact that no longer exists
     for this account: drop the link (line 835) or point it at a new mock-up page.
   - Before any republish, read the live page (Artifact `read` on its URL): the previous session's watch on it
     dropped.
   - To republish:
     1. `python3 build_page.py`, which writes `site/index.html`, converts gate images to `site/art/g_*.webp` and
        copies audio to `site/audio/`.
     2. Publish `site/index.html` to the same URL, with the new files under `site/art/` and `site/audio/` mapped at
        their `art/...` and `audio/...` paths. A republish keeps files it does not name.
   - What the Production section shows comes from `orchestrator/gates.yml`: add a `g1` entry at G1.

## 6. What waits on the user, and nothing else does

- **The ship's voice: A (Daniel), B (Alice) or C (Bill)**, on the page's Production section. The section also asks
  whether the Lantern's Kore lines carry over in her Hesper voice. Still unanswered at the pause; ask again at the
  resume.
- **At G1:** may Kore be mounted by default, and may it ship in a release?
- **Spending beyond the caps:** a lane about to pass its split.
- Everything else goes to deciders (`PLAN.md` section 11). The user wants open questions to converge there, not
  come back to them.

## 7. Machinery and conventions the previous orchestrator set up

- **`orchestrator/heavy_slot.sh <cap GB> <command...>`.** It holds one of Kore's three heavy slots
  (`output/kore/locks/heavy_slot_{1,2,3}.lock`, with a `.who` file each) for the job's life, and runs the job
  through `tools/heavy.sh` inside the slot.
  - Waiting jobs queue in order on `heavy_queue.lock`.
  - Replace the script only by writing a new file and renaming it over the old one: running copies read it as they
    go.
- **`orchestrator/quiet_window.sh`.** For frame-rate measurements: it takes the queue, then each slot as it frees,
  writes `output/kore/locks/QUIET`, and ends on `QUIET.done` or its timeout. It cannot stop other sessions' builds:
  check `ps` for foreign `-j16` builds before trusting a number.
- **Locks** in `output/kore/locks/`:
  - `build.lock` (lane E's builds);
  - `package.lock`: `build.py` takes it itself, so never tell a lane to hold it (that deadlocked lanes C and O for
    seven minutes);
  - `spending.lock` (the ledger);
  - `kr_<map>.lock` (map installs);
  - `laneD_install.lock` and `laneD_play.lock` (lane D's own).
- **Binaries:**
  - Lanes run only `output/kore/bin/` (`openyamm`, `oymap`, `openyamm_model_texture_cook`).
  - The game's root flag is **`--asset-root output/kore/root`**. Python tools such as `stale_bakes.py` and
    `terrain_materials.py` take `--assets`.
  - Models install with `tools/install_model.py <glb> --world kore --root output/kore/root --cooker
    output/kore/bin/openyamm_model_texture_cook`.
- **The private root `output/kore/root/`.**
  - Every folder is real, because PhysFS does not list symlinked folders. Every file outside `worlds/kore` is a hard
    link of its `assets_dev` file.
  - Writing in place into the root's `engine/`, or into another world's folder, changes `assets_dev` itself.
  - Only lane W's `build.py` and `install_model.py` write Kore's files, and `build.py --maps` stages each map in a
    copy, then installs the map and its bake together.
- **Views** (`views/`):
  - A tour shot's position is the party's **feet**; the eye is 176 higher (`GameApplication::
    applyScreenshotTourShotPose`). `make_views.py` writes `eye - 176`. Every capture before 2026-12-05 21:39 stood
    176 too high.
  - Never move a camera to make a capture match. When a camera was placed wrong, fix the list, rerun
    `make_views.py`, and log it.
- **Agents:**
  - Each lane worker ran as a background `general-purpose` Agent with the `PLAN.md` section 9 prompt plus a stint
    note. One worker per lane; lanes C and D sometimes ran helpers that claim rows in their state file.
  - When a worker's context ran low, it recorded its state and stopped; a fresh worker was started from the state
    file.
  - Some workers left idle watcher tasks: stop them (`TaskStop`) before restarting that lane.
  - No agent from the previous session is still running; every lane starts fresh.
- **Deciders** (`PLAN.md` section 11):
  - One decider for a clear call, three or five for a vague one; they only read.
  - Record the ruling in `DECISIONS.md` with the vote and send it to the owners.
  - K-35 (frost grass on the spare `dirt2` tile), K-36 (view distance 4) and K-37 (view distance 5, amending K-36)
    were made this way during wave 0.
- **The log:** every stint, routing and ruling goes in `orchestrator/LOG.md`, with times from `date` (early entries
  carried estimated times and were corrected).
- **Gates:** `orchestrator/gates.yml` feeds the page's Production section (proofs, decisions, a gallery of sheets,
  the voice block).

## 8. Shared code, other sessions and the release

- **Lane E's shared changes are uncommitted** in the working tree, all opt-in by data. The full list is in
  `E_STATE.md`, "Shared sources lane E changed". Release 3.11 (tag `v3.11`) left them out at the user's decision,
  together with the ActorModelManifest `attack_timing` change and ScriptedMapRegressionTests' `attack_timing` case.
  Committing is the user's call.
- **Mount switch check**, 2026-12-07 22:0x (`<binary> --help 2>&1 | grep -c -- --mount-world`):

  | Binary | Built | Holds the switch |
  | --- | --- | --- |
  | `build/game/openyamm` | 2026-12-07 21:52, from the working tree (so with Kore's uncommitted changes and save version 209) | yes (1) |
  | `build-hesper/` | 2026-11-30 | no (0) |
  | `build-xeen/` | 2026-12-01 | no (0) |
  | `output/kore/bin/openyamm` | 2026-12-05 21:46 | yes (1) |

  So Kore stays in `output/kore/root` (rule 9). It moves to `assets_dev/worlds/kore` only when every running binary
  holds the switch and you say so: lane W then sets `build.py`'s `TARGET = "assets_dev"`.
- **Hesper (K-22):**
  - Kreegfall carries the way home, through the gate ring and the Creep beacon (`kw_home` passes).
  - Vharakesh's Crown beacon is not yet a way home. Vharakesh cannot be rebaked under the land-shade limit of engine
    commit `4440664c76`, so lane W restored it exactly. It needs a Hesper change beyond K-22: an open item of yours.
  - Another session has uncommitted work on Hesper's d09 and d10: never rebuild those maps.
- **Sessions met so far:** openyamm-38 (release 3.11; it asked for Kore's file list and was told nothing is staged)
  and openyamm-96. Session names change: use `ListAgents`.

## 9. Standing judgments not recorded as K rulings

The orchestrator made these calls; each is in `LOG.md` with its reason.

### Map content

- Stand-in breakables were "drawn, not solid" until W-9. W-9 is now published, so retire the rows as built.json
  files list the destructibles; G2 does not close with any stand-in left (K-15).
- D01's four pressure tanks stay as the painting's low domed tanks.
- Slab fault tags are the views' small hung plaques: lane D's change D2, under K-25.
- Glass faces do not count toward the 45 % texture share. Glass opacity is set on lane T's face.
- D14 and D03 stay at their hour for ever; D13 gets its night back with the decks.
- Fault tag hints stay empty.
- The Mister heals within its range, or flies to the wounded.

### Creatures

- The Hatch Warden has its own death. Turret timing is set per actor with the `attack_timing` key.
- Islandback's meadow cards under 24 triangles take the turf's paint (`meadow_v2`).
- The Bloomstag gets its own rig, by the quadruped playbook.

### Views and builds

- `first_v1`: the balustrade is about 100 high and the rail stands 0.7 cell before the arrival (O4, amended: the
  shelf is 3.5 cells deep).
- `first_v9` and `first_v12`: their cameras sit on the built land.
- D06 room 10's miniature was raised to z 6,000.
- `build.py --maps` bakes in a staging copy and installs a map and its bake together.

## 10. G1: what closing it needs (`PLAN.md` section 8)

1. **The route from a finished MM6 save plays**, through these steps:
   - the Web of Worlds;
   - Kore;
   - breaking the first ice shelf;
   - the look down;
   - the Lock's ceiling drop;
   - reading the manifest;
   - planting a seed and eating a fruit;
   - killing the Pale Lady;
   - going home by the gate.

   `route_slice1` already plays most of it. After lane O's round 2c and lane W's W-9 retirement, rerun it on the
   current maps.
2. **The Lantern speaks in her voice.** This needs lane L's batch 1, which waits on the ship's voice pick (section
   6).
3. **Maps close to their views.** Read the side-by-side sheet of every intended view of the wave's maps yourself.
   At the pause, the previous orchestrator's own notes on the latest sheets were:
   - the Rind's floors read as a flat tile grid;
   - D01's walls read as a quilted grid;
   - window skies went grey before lane W's hold;
   - Firstleaf's walls drew flat grey (the lamp versus the decoration probe; lane T's notes).

   Each was sent to its lane: check the newest sheets in `output/kore/review/<lane>/`.
4. **The user's four tastes, checked by you:**
   - rooms that feel spacious;
   - an ambush that surprises;
   - a Cradle understood in one click;
   - a Lantern line that is dry and not cringe.
5. **Every stand-in listed** (each lane's Stand-ins section).
6. **A review page** (republish with a `g1` entry), then ask the user the two G1 questions (section 6).

## 11. Traps already met (do not repeat them)

- **A tour position is the party's feet**, not its eye (section 7).
- **Writing through hard links:** a lane's scratch root changed lane W's root and lane O's stage copy. Tools that
  write point at private output folders, never at a linked root.
- **Memory:**
  - Chrome alone held about 76 GB on 2026-12-05, and every heavy job stalled.
  - Never run a C++ build beside a large map conversion.
  - Other sessions' `-j16` builds spoil frame-rate measurements.
- **Lua reserved words as keys** (`until`) broke the whole package once. `build.py --check` now parses the Lua.
- **A model with a bad LOD** (a broken urn) made the game refuse every Kore decoration for nine minutes. Lane P's
  LOD check now runs before each install.
- **A "bug" can come from the test itself:** the Warden "never firing" in turn-based mode was a check run with the
  Immortal cheat on. Read a lane's evidence before routing a fault to lane E.
- **The scratchpad is not durable.** Lane P's round scripts lived there; `round_w2e.sh` is copied to
  `output/kore/P/resume/`. The old rounds w2a to w2d are history only.
- **Lanes run no git commands at all**, not even read-only ones (one accidental `git show` was reported). Other
  sessions share this checkout.
