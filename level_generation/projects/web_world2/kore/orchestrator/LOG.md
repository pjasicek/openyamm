# Orchestrator log

The orchestrator's own notes: lane stints, what was routed where, judgments. `STATUS.md` is the summary.

## 2026-12-05

- 11:29 Created `output/kore/locks/`, `output/kore/review/` and `orchestrator/heavy_slot.sh` (three heavy slots,
  PLAN rule 3 updated). Told sessions openyamm-96 and openyamm-38 that lane E will land opt-in shared changes.
- 11:31 Wave 0 started: lanes E, W, T, L, C, P, D, O launched with the section 9 start prompt and stint notes.
  E: pre-step then items 1-10. W: 0.1, 0.8, 0.6, then 0.2-0.5, 0.7. T: T0-2 first, then T0-1, T0-3 ... T0-10.
  L: L0.1-L0.5 (voice tests at most 2,000 credits; ship voice samples for G0). C: C-01 to C-03, slice 0 rows first.
  P: names and boxes, slice 0 pieces, miniature stand-in, Cradle rows, species. D: kit, then `kr_p0.blv` and P1-P8.
  O: tools and Firstleaf's land while waiting; `kr_p1.odm` and P9-P14 once P's pieces and E's binaries exist.
- 12:10 Lane L wave 0 done (868 ElevenLabs charged; G0 page `output/kore/review/L/index.html`). Read the test
  lines: tone right. Granted L's request to set the tool's list-price `budget:` caps (voice 99,000, music 24,000,
  sounds 18,000, ambience 14,400); real limits stay the charged splits in `SPENDING.md`. Routed L's seven requests to
  lane W by message. Restarted L: rounds two and three, music and bed briefs; no spend until G0.
- 12:35 Lane W stint 1 done (0.1, 0.8, 0.6, 0.2, 0.3, most of 0.7; context ran low). Checked: no Kore rows leaked
  into `assets_dev` (only Hesper's `hesper_common.lua`, new `world_common.lua`, `.package_files`, from 0.3).
  Cleared 0.4: Kreegfall and Vharakesh files clean in git; another session's uncommitted work is on Hesper d09/d10
  (never rebuild those). Routed W's notes to D (steps.yml, P5 slab), O (steps.yml), C (rows 12471/12472), L (boss
  sound ids, answers). Restarted W: L's requests 1-2, 0.5 (`kr_w0`), 0.4, W-1 key, mount switch move.
- 13:00 Lane C stint 1 done: tools, palette, copy script, C-01 breakable box, C-02 Pruner, C-03 Hung Hive; all 174
  rows have bodies (156 stand-ins). Found the package broken since 12:39: W's `kore_data.lua` uses `until` as a key.
  Sent to W as urgent (quote keywords; parse check in `build.py --check`). Told D, O, P to wait for the fix. Routed
  C's P12/P13 question to O and the tag socket note to P. Restarted C: C-02/C-03 checks, then wave 1 lines ahead.
- 13:25 Lane P stint 1 done (all wave-0 pieces; test field `kr_pfield.odm` 9397; 0 credits). Stopped its idle
  watcher (TaskStop) before restarting. Judged its sheet: panel and snow column read as f03; cypress fine; the
  broadleaf's crown shows as smooth green balls in the game (fine in Blender) — sent back as P's first task before
  P10 measures frame rate. Routed P's notes to O (tag names, origins, Fall shell, ramp), W (9397, tag hint, bed
  hints), T (nine structure pictures, tag art, snow). Restarted P: tree fix, support O's build, wave 1 ahead.
- 13:45 Lane L stint 2 done: all 217 clips settled (211 agreed, 6 cut), check_script clean; voice batch 1 (98
  Lantern lines, about 9,100 credits) and audio pilots (about 4,950) prepared, not booked. Routed L's updated
  requests to W (75 keys, 3 twins, script.yml rules, final words, 10 text changes) and the leak blast one-shot to D.
  L idles until the user has heard the voice page (ship voice pick, Lantern carry-over): then batch 1 and pilots.
- 14:10 Lane O stint 1 done: deck tools, `kr_p1.odm` installed twice (P's structures in), P14 mostly proven (180
  builds, walks 39/39, bake no dearer; boundary at the map row's 34,048), plant count failed (1.6 M cards with MM7
  meadow; fallback: thin to 115,000 a deck), shallow water as a liquid over a carved bed, baseline change O1 (land
  32 under the wall's top). Blocked: T's terrain world.yml names `kr_clover` with no cooked layer, so the game
  refuses the map. Edited `views/decks.yml` for O1 (text only, three views; no repaint: the land is never seen) and
  rebuilt the views README.
- 14:20 Accepted lane T's `art/look/LOOK.md` (look lock, T0-3). Sent the terrain blocker to T and W (W: check
  fails on a missing layer; kr_p1 sky, weather, held hour; kill hooks p12/p13; do not move the package to
  assets_dev until the other sessions' binaries hold the switch). Rail overlaps to P. Decider spawned on
  Firstleaf's frost grass (plan 10.12). Restarted O: P14 recount, P10-P13, far crown; P9 last in a quiet slot.
- Lane E (from its state file): unedited binaries 11:4x; W-1 12:41; W-1 + mount switch 12:48 (`hold_time`,
  `mount: on_request`, `--mount-world kore`); proofs pass (unit 3292, runtime 140, release scenarios, Xeen 53/53).
- 14:30 Decider ruled on frost grass: K-35 (spare tile `dirt2` as Firstleaf's frost ground; tufts as fallback).
  Recorded in DECISIONS.md (next ruling K-36); sent to T and O.
- (Note: the times on the entries from 12:10 to 14:30 above were my estimates and run ahead of the clock; from here
  each entry takes its time from `date`.)
- 13:09 Lane D stint 1 done: kit, kr_p0 passes P1-P6 and P8 (P4 turn-based with a finding), P7 waits on the held hour.
  Blocked: T's see-through liquid (terrain+face) stops every indoor bake. Stopped D's idle watcher. Routed: liquid to
  T (blocking), two turn-based findings and the bake tool KeyError to E (before its next item), brokeIn faction,
  kr_p0 weather and start map to W. Removed a stray empty `level_generation/output/kore/locks/` (early build.py
  path). Restarted D: close P7, P4/P5 turn-based, rebake; then rind, d01, d02, d04 ahead.
- 13:09 Lane T stint 1 done: all ten wave-0 tasks delivered (terrain fix proven on a scratch root; 100 x4 masters in
  assets_source; skies, plants, tag, icons). Routed: root rebuild with three new delivery rows to W; land-behind-walls
  mask to O; rail face rename, tag re-export, snow picture to P. Corrected D04 view 3's gate picture (kr_ghgate) in
  views/dungeons_a.yml. T was resumed by my liquid message and is working on it.
- 13:10 Lane T fixed the liquid split (kr_water faces-only see-through for pools; kr_dwater opaque shallow for decks;
  bake bitmaps; 104 masters). Root rebuild made W's top task. Told D and O which liquid is theirs. Restarted T:
  wave 0 map checks as maps appear, wave 1 materials, box pictures, loading pages, paint-overs ahead.
- 13:21 Lane W stint 2 done: reserved-word fix with a Lua parse check in build.py; root guard (no write may resolve
  into assets_dev); root rebuilt 13:20 with T's deliveries (I checked: the split liquids are in); kr_p1 loads and
  holds its hour; L's 75 keys, 3 twins and script.yml reading; 0.5 kr_w0 with five scenarios passing. Other
  sessions' binaries lack the mount switch: package stays in output/kore/root. Told D, O, P the root is rebuilt.
  Restarted W: 0.4, tag hint, Fleet Foot picture, then wave 1 data ahead.
- 13:33 Lane P stint 2 done: my broadleaf flag was wrong (the balls were the Cradle rows' first trees; now real trees);
  rail overlaps fixed with an overlap check tool; T's three changes done; 37 wave-1 rows and 6 structures as
  true-size boxes; 47 icons bound; first wave-1 pieces finished. Routed P's requests to W (number rows, SetSprite
  pairs, items binding, canister row), O (rebuild kr_p1, land under new wall top, overlap check), D (sizes).
  Restarted P: wave 1 pieces in map order; Meshy spending starts.
- 13:34 Lane E stint 1 done: published W-1, mount switch, S-5, S-13, W-12, S-1, S-2, S-11, W-10 (oymap), the turn-based
  fixes and the droppable voice line; each with the full proof. S-3 reverted (eight rows overflow the panel). Not
  started: S-4, E-1, S-10, M-2, shields. Told the other sessions what landed; routed keys to W, hung-row flyers to C,
  W, O; P4/P5 rerun to D. Restarted E: rest of wave 0, then wave 1 (W-9 first).
- 13:36 Lane C stint 2 done: C-02/C-03 audits, viewers, sheets (on kr_p0), tag socket upright, hive copies for P; C-07
  G1 passed; C-05, C-06 installed; C-04 fails detached-parts. My package-lock note to C caused a 7-minute deadlock
  with O (build.py takes the lock itself): corrected. Routed PlayActorClip 'hold' finding to E, hive copies to P,
  no-new-flags to W. Restarted C: kr_p1 sheets, C-04 fix, wave 1 bodies in route order.
- 13:59 Lane T stint 2 done: T0-6/7/8 pass in the game (kr_p1 97,202 plant cards); P11 found grey haze (MM8 fog
  days through a seven-step sky ladder, T's own haze settings, rib fade); five paint-overs accepted; six wave-1
  grounds, eleven box pictures, four loading pages. Incident: T's hard-link scratch root wrote through into W's
  root file and O's stage copy (mended). PLAN rule 10 extended to hard-linked roots. Judged T's sky sheet: haze fixed
  but ribs read as broad pale columns, not the views' thin arcs: sent back. Routed: one-entry sky ladder, kr_p1
  weather, loading pages, rebuild to W; bake light, Rind sky and ambient to D; P9 at two view distances to O.
  Restarted T: ribs, D01 and Rind paint-overs, wave 1 sheets.
- Open for a decider after P9: view distance (2.4 fades the far wall that the deck views show from the terrace).
- 14:06 Lane O stint 2 done: kr_p1 P11, P12, P13 (stand-in panel drawn, not solid), far crown, P14 (all but frame
  numbers) pass; P10's release needs W's until_qbit chain. Decided: "drawn, not solid" accepted for stand-in
  breakables until W-9 (K-15 unchanged); K-35's stand-in is no frost tiles until E's Studio `tile:` key (no
  post-processing of built maps). Wrote `orchestrator/quiet_window.sh` (holds all three slots for one measurement)
  and authorized O to start it for P9 once W's rebuild lands. Routed: weather chain, sky switch, tmp skip to W;
  tile key to E; haze, sparse plants, clover band to T; dashed hedge tops to P. Restarted O: P9, P10 rerun, Firstleaf.
- 14:32 Lane C stint 3 (interim; waiting on its queued reduction): kr_p1 sheets for five bodies; C-04 Weaver fixed;
  C-04, C-05, C-06 done; C-07 and C-08 rigged with clips, not yet textured (10 Meshy credits, lane total 30).
  heavy_slot.sh now queues waiting jobs in order (C's job had waited an hour) and its body is one brace group;
  installed by rename (running copies of the old script were safe: their job runs inside a parsed loop). Answered C:
  the Hatch Warden gets its own death. Routed: KillMapActor outdoors and hostile=false summons to E; D01 rail
  height to D. C reported one accidental read-only `git show`.
- 14:35 Lane C stint 3 done: Hatch Warden's own 1.3 s death (floor and detached gates pass); Arborist reduced to 7,934 and rerigged. Restarted C (stint 4): C-07, C-08 texture and install, then C-09 to C-20.
- 14:47 Lane W stint 3 done: 0.4 on Kreegfall only (gate ring and Creep beacon; kw_home passes; Vharakesh cannot be
  baked under the land-shade limit of engine commit 4440664c76, 2026-12-02, so W restored it exactly); tag hover
  confirmed both ways; Fleet Foot picture on kr_p1; E's keys in use; P, D, O, T requests in the root (rebuilt 14:06,
  the P9 rebuild); wave 1 Lua: beacons, leaks, seed drops, sweeps, hand-offs, snap pod, mister (fails its heal test).
  Ruled: fault tag hints empty. Routed: sweep sites and twin question to D; tag hint to P; scenario choice drop and
  voice-drop return value to E; two Hesper clips to L (next stint). Restarted W: campaign result, mister, five actor
  scripts, sweeps, route scenario.
- Open (mine): Vharakesh's Crown beacon is not a way home until Vharakesh can be rebaked under the land-shade limit
  (a Hesper change beyond K-22's wiring; Kreegfall carries K-22 meanwhile).
- 14:51 Lane D stint 2 (interim, relight chain running): kr_p0 r7 rebaked (bake mean 48.8 -> 108.2 at the sources),
  P7 hold passes, Gardeners' free seconds work; turn-based falls take 4.5 s (back to E). Rind r2 and D01 r1 installed.
  My sheet review sent to D: the Rind reads as tall boxes under a starfield ceiling (needs low ridges and sky faces,
  the Limb's falling horizon); look-down and D01's window show grey (use P's real stand-in miniature); D01's
  Pressure hall has pillars the view lacks and tiny icicles; stray "C" pictures in the outer hatch. Routed: Rind sky
  theme, D01 hold, hand-off plate, kr_p0 until_qbit to W; dish feet, fin door, tank, big icicles, mini stand-ins to
  P; fall speed to E; Lock arrival name to O. Machine load ~10-14; p0's install took 22 minutes.
- 14:54 D answered my review (Rind r4: ridges 384 with sky above, P's mini stand-in in the well; D01 r2: tanks lowered,
  icicles on the rail, mini at the window). Decided: D01's four pressure tanks stay as the painting's low domed tanks
  (256 across, 256 high; P makes them); slab fault tags 1.5x instead of 2x (D's breakables.yml, logged as a K-25
  size change; 2x only if 1.5x does not read). Sent P the tank and big icicle sizes.
- 15:35 Lane T stint 3 done: ribs redone as thin vault hoops (I read p1_ribs_r3.jpg: accepted); O's look notes taken
  (first_v1, first_v2 pass the lock on T's overlay); five paint-overs accepted (d01_v1, d01_v2, rind_v4, v6, v7);
  first G1 sheets. Routed: root rebuild (sky, terrain, plants, hedges) to W; materials rerun, meadow edge ring, grain
  stripe to O; hedge re-export to P; Rind pieces and tag glare to D. Restarted T: G1 sheets as captures land; wave 2
  sets (Heartwood, Comb, honey, coolant), Lastleaf materials ahead.
- 16:15 Lane O stint 3 done: P9 measured in a quiet window 15:06-15:31 (frame 418-656 us at 2.4, 498-769 at 4, budget
  1,200; trees are the whole vegetation cost; memory equal); P14 passes in full (180 stays). P10 passes in the
  package but the after-ending sky shows no night (kr_first_summer pins the sun). Firstleaf generator written; its
  install blocked on P's hook naming missing glass files. Decider spawned on the view distance with P9's numbers.
  quiet_window.sh now takes the heavy queue first, then any slot as it frees. Routed: hooks, groups, well, canister
  to W; glasshouse files and faces to P (first task); after-ending night to T. Restarted O: Firstleaf install.
- 16:16 Decider ruled K-36: decks at view_distance 4 (126 cells), re-measured on each built deck with a step-down order.
  Recorded in DECISIONS.md (next K-37); updated views/decks.yml and SPEC.md (text only); sent to O (outdoor.yml, builds,
  re-measures) and T (LOOK.md section 6, far-wall check).
- 16:22 Lane C stint 4 (context low; background layouts running): seven copy bodies installed (koi, griffin, mantis,
  snap pod, snapdragon, pollinator, damselfly; 0 refused); boss deaths for the Pale Lady, the Thawed, the First
  Griffin; Arborist motion finished; C-07 and C-08 at UV layout (45 Meshy credits total). Memory stall: MemAvailable
  about 35 GB (Chrome renderers about 40 GB, swap exactly at half), so heavy.sh admits no Blender (needs 40) or C++
  build (48); jobs hold slots while waiting. Told C to record results and stop; Bloomstag: own rig per the quadruped
  playbook. Boss death clip names to W. Pending for L's next stint: C's event times (chop 0.77 s, disc 0.3 s of Throw,
  Warden fires 1.017 s of Charge), Hesper's two way-home clips, check_script reading the new baseline sections.
- 16:37 Lane T stint 4 done: tag plate toned (the glare); paint-overs renamed to full ids; after-ending presets unpinned
  (the engine moves the sun when no lamp is fixed; proof inconclusive); K-36 in LOOK.md; Rind r3 G1 sheet (v4, v6, v7
  pass; Dock floor near white); Heartwood and Comb faces, coolant, honey, sap, kr_last_afternoon, Lastleaf grounds,
  petal storm, two loading pages; Granary started (91 Codex calls). Routed: rebuild and loading screens to W; Dock
  floor and wave 2 liquids to D; tag re-export and petal storm to P. Restarted T (stint 5).
- 16:53 All Kore heavy work is stalled by memory: Chrome holds 76 GB, swap just over half used, MemAvailable 31 GB, so
  tools/heavy.sh starts nothing; three queued jobs hold the three slots while they wait. Asked the user to free
  memory. Restarted C (stint 5) on non-heavy work (masters, clip choice, remote Meshy) beside its queued layouts.
- 17:09 Lane D stint 2 done: D01 r2 installed (game means 126-134 against paintings 133-142; tanks low; slab tags 1.5x
  read; stand-in valley in the window); Rind r4 installing. D01's install took 91 minutes (memory). Judged d01_r2:
  slab tags still big wall plates (to be the views' small hung plaques), walls a quilted grid (calm wall for large
  areas), window sky grey (W's hold), miniature short of the far wall. Restarted D (stint 3): Rind r4, D01 r3, D02,
  D04, then wave 2 ahead.
- 17:15 Lane W stint 4 done: Hesper's campaign 2,135/2,135 with the beacon step (0.4 closed); the Mister's failure was
  range, not engine; five actor scripts; the Thawed teaches Implants; S-3 eight rows and S-2 pins taken up;
  route_slice1 plays MM6 end save -> Rind -> Look Down -> D01 -> home; root rebuilt 17:14 with T's deliveries, D's sky
  theme and D01 hold. Ruled: D14 stays held for ever (no sun, black space, like the Rind); D13 releases with the decks.
  Mister to heal within its range or move to the wounded. Routed: IsQBitSet, icicles, Hail, canisters, site names,
  hidden Pale Lady to D; orchid bank sway to P; h_terrace, h_glass to O. Restarted W (stint 5).
- 17:24 Lane T stint 5 done: Granary and Rot sets finished and seen in the game (85 of 99 faces; Sunworks left);
  Heartwood, Comb, honey, sap accepted; after-ending night proven (theme switches; a tour shows it only after reload);
  D01 r2 G1 sheet (brightness matches). 52 Codex calls. Routed: rebuild and loading screens to W; D01 notes and wave 3
  faces to D. Restarted T (stint 6): G1 sheets, Sunworks, loading pages, certificate, Lastleaf checks, icons pass 2.
- 17:31 Lane C stint 5 (context low; Sower masters running): C-08 Hatch Warden installed (0 refused); C-07 and C-17
  painted after a new `sample_small` layout option (accepted: tiny chips take the surface's colour, listed); C-13
  masters and topology; C-14 rig; C-10 and C-20 claimed. 85 of 2,300 Meshy. Archivist placement to D.
- 17:32 Lane E stint 2 done: published S-3 (eight rows), Studio tile: (K-35), and batches 2-3 (held clip, S-4 with save
  version 207, S-10, E-1 outdoors, second-world shields without a decider, S-8, E-5, turn-based fall, KillMapActor
  outdoors, peaceful summons, scenario choice). Open: E-1 indoors, S-4 sheet. Routed keys to W, C, O, D. Told the
  other sessions about save version 207. Restarted E (stint 3): M-2 first (G1 route), E-1 indoors, W-9, voice busy, E-4.
- 17:33 Lane C stint 5 done (Sower masters gated). Restarted C (stint 6): C-08 checks, C-07 and C-17 installs, lineup reruns, C-14, C-13, C-10, C-20, then C-11 and wave 2 ahead.
- 17:51 Lane W stint 5 done: D13/D14 rulings in maps.yml (D03 and D14 held for ever; D13 released); Mister flies to the
  wounded (indoor proof passes; outdoors waits on SetMapActorHp outdoors); ambush "after" lines automatic; T's wave 3
  in the root; E's 17:30 items taken up (Kore carries Hesper's shield rules); five wave-2 actor scripts, Kore.gate,
  bank completions, honey tap. Routed: SetMapActorHp outdoors to E; tall drawers and hand-offs to D; Firstleaf
  hand-off items to O. Restarted W (stint 6): D02 leg, Firstleaf leg, w2_scripts, chart after M-2, wave 2 data.
- 18:02 Lane D stint 3 done: all four wave-1 maps installed with bakes and sheets (Rind r5, D01 r4, D02 r2, D04 r1);
  P4/P5 turn-based pass; slab tags are hung plaques (D2 under K-25); D01 views 1-2 pass. Judged rind_r5: floors a flat
  tile grid (T's ground layers), ridges gone (cliffs to the dish's height), v4-v6 too dark, Dock sides still boxy,
  gate ring light too hard. Ruled: glass faces do not count toward the 45 % texture share; the glass opacity is set
  on T's face. Routed: chest refill key to E; gate ring light, D04 plants, basket sway, boxes, dish, fins, canisters,
  Firstleaf miniature to P; glass opacity to T; D02 rail to C. Restarted D (stint 4): wave-1 rounds, playtests, wave 2.
- 18:21 Lane T stint 6 done: Rind sky redone (own star map and aurora ring; v4, v7 pass); Sunworks set (98 of 99 faces);
  turned-year night; all ten loading pages; certificate; relic icons pass 2; five G1 sheets; eight paint-overs;
  drawer and dado faces redone; glass opacity set on the face; 56 Codex calls. Routed: rebuild (missing kr_night_ice
  texture, Sunworks screens, completion block) to W; G1 notes to D; tubes, fins, relic models to P. Optional engine
  key (hold the Skylight moon full) noted for E later. T idle until lane O's Firstleaf tour exists.
- 18:45 GATE G0 CLOSED. All 14 proofs pass (P13 and P14's plant count on their written fallbacks; no design change).
  Wrote orchestrator/gates.yml and a Production section in build_page.py (proofs table, decisions, ship-voice
  players with 20 audio files, gallery of sheets, wave 1 progress). Published page Version 7. Asked the user to pick
  the ship's voice. Lane O stint 4 done (Firstleaf r1 installed, walk 42/42, west checks pass; built at view distance
  3 because Studio caps it). Judged first_v1: shelf edge too far, valley hidden; monorail piers thick. Routed:
  Studio cap to E; rail, monorail, saplings, snow column to P; walls, haze, fringe to T; rain/snow flags to W.
  Restarted O (stint 5): Firstleaf r2, slice-1 measure in a quiet window, route, wave 2 ahead.
- 18:53 Lane C stint 6 done: C-08 and C-14 finished; C-07, C-17, C-13 installed with checks open; C-10 and C-20 built.
  Hatch Warden never fires in turn-based mode (K-24, G1 item): sent to E (likely the turn engine's one-second charge
  limit; remedy then data). Hooks to W. Pending for L: event times and death lengths of Sower, Mister, Bloomstag, plus
  earlier ones. Restarted C (stint 7). Meshy: C 105.
- 19:13 Lane W stint 7 done: root HUD fault fixed (PhysFS lists only real folders; root now real folders of hard
  links); deck weather flags; VoiceQueueBusy in the shared library; canister refill:false proven on a real canister;
  61 deck structures' destructibles hand-off ready (waits on Studio part 3); route_slice2's D05 leg passes; Old Share
  script. Told every lane the root's two rules; PLAN rule 10 updated. Routed canister flags to D; Firstleaf data and
  structures to O. Restarted W (stint 8): wave 3 scripts, route_slice2 legs, W-9 retirement.
- 19:19 Lane T stint 7 done: Firstleaf G1 sheet; the flat grey light is the petals' cloud cover 0.74 (sun cut to 0.48)
  plus fog days from the one-entry sky list (T's earlier advice); K-36's far wall is lost in the distance fog at 4
  (5 pale band, 5.5 clear). Four Firstleaf paint-overs, hull walls v2 (cream), grounds, D's sheets (D02 passes).
  Decider spawned on the far haze. Routed: three-entry sky list to W; no-clouds flake key to E; tints, rebake,
  fringe, measures at 5/5.5 to O; Rind ground keys, girder, plates to D. T idle until Firstleaf r2.
- 19:23 Decider ruled K-37 (amends K-36): decks at view_distance 5 (158 cells); the far wall's centre a pale band.
  Recorded (next K-38); views text updated; sent to O (baseline, build at 5, measure at 5) and E (cap at least 6).
  For T's next stint: LOOK.md section 6 to K-37 and the first_v1 re-shoot after W's sky list and E's clouds key.
- 19:24 Lane P stint 3 done: wave 1's pieces all installed (Rind set pieces, D01/D02/D04 props, Firstleaf structures,
  slender monorail, balustrade, Cradle, 30 items, the Firstleaf miniature from O's land); LOD-check tool after an
  incident (a bad broken-urn model refused all Kore decorations 18:50-18:59). Meshy P 145 of 1,900. Routed placements
  and the miniature to D, rebuild items to O, binding merge and item check to W. Restarted P (stint 4): wave 2.
  Pending for T: snow picture streaks seen from below.
- 19:44 Lane D stint 4: wave 2's D03, D05, D06 installed (two rounds each); D06 r2 passes views 1, 2, 4, 5. Decided: D06
  view 5 must show the valley (raise room 10's miniature or lower the parapet; D logs the room change; use P's
  Firstleaf miniature). Routed D06's arrival to O and its props to P. D resumed with the queued wave-1 reruns.
- 19:49 Lane C stint 7 (context low; layouts running): 116 of 174 rows own bodies, 58 stand-ins; C-07, C-17, C-11 done;
  C-10, C-20 installed; Bloomstag antlers on; four wave-2 copies installed; K-24 closed by E (Wardens do fire in
  turn-based mode; C's first check ran with the Immortal cheat). Meshy C 175. Routed the Warden timing entry and hooks
  to W. Pending for L: Archivist and bank event times. C to record and stop.
- 19:53 Lane D stint 4 done: D06's miniature raised to z 6,000 (room 10 change logged), r3 queued. Restarted D (stint 5): queued rounds, G1 items on wave-1 maps (P's pieces, miniature, canisters, ground keys), playtests, then wave 3 (D10 first).
- 19:56 Lane W stint 8 done: three-entry sky list (fog threshold explained); P's bindings merged (headless pick-up broken
  even for MM6: to E); nine wave-3 actor scripts pass (w3_scripts); route_slice2 plays D05, D06, D03, the Season Lock.
  Ruled: turret timing by a per-actor key from E (world-wide clip timing waits for C's check); build.py bakes from a
  staging copy and installs map and bake together. Routed: timing key, pick-up, mover angle to E; Lastleaf built.json
  to O; wave-3 calls to D. Restarted W (stint 9): build.py staging, route legs, W-9 retirement, wave 4 data.
- 20:02 Lane C stint 7 closed (C-22 abdomen and C-27 canister layouts pass; crown and meadow fail). Ruled: meadow_v2 with small cards sampled from the turf (no 31.9 % fragments accepted). Restarted C (stint 8): Next list, wave 2 bosses, wave 3 ahead.
- 20:52 Lane E stint 4 (context nearly out; batch 7 proof running): published view_distance cap 6, W-9 parts 3-4 (Studio
  destructibles, trigger volumes, the bake's per-breakable shade states), batch 6 (W-7, W-6, E-3 onChargeEnd, flake
  clouds key, moon_phase); E-4 passes with no code; K-24 proven (Warden fires in turn-based mode). Batch 7 (per-actor
  attack_timing: clip, snow_look) in proof: told E to publish on proof=0 and stop. Routed keys to C, O, W, D.
  Next E stint: ground pick-up, spinner angle, Sunray after release, indoor bake emitter merge, CO-228, wave 3 uses.
- 21:24 Lane W stint 9 (interim, two runs queued): build.py --maps stages in a copy and installs map and bake together;
  route_slice2 passes Firstleaf's east; wave 4 Lua (D13 flare, Lamplighter, D14, Turn the Year) and w4_year passes
  (night, dawn, after-Year save). Routed: staging note to O and D; Season Lock handler and wave-4 sites to O;
  Moonflower to P; hatch and cast clips to C. Pending for L: sun_rail_shut stays text (it carries a count).
- 21:39 MY BUG, fixed: views/tours gave each view's eye height as the tour's position, but a tour position is the
  party's feet (GameApplication::applyScreenshotTourShotPose), so every capture so far stood 176 too high (found by
  lane O). make_views.py now writes eye - 176; all tours rewritten; D and O told to recopy and retake; W told; T at
  its next stint. Decided first_v1's rail: P lowers the balustrade to about 100, O keeps it about 350 in front.
  Lane O stint 5 (interim): Firstleaf r2b at view distance 5 with O4 (shelf 4.5 cells, rail close), P's pieces,
  east sites; route_slice1 passes on it; station T passes at 5; r2c (real destructibles) installing. Updated
  views/decks.yml for O4. Routed: spire door, Lock faces, validation note to P; chest refill on structures to E (next
  stint); D05/D06 exits to D; D03 door to W.
- 21:41 Lane W stint 9 closed: w3_scripts passes with E-3; Kore's certificate shows from the after-Year save; the chart's fallow state not captured yet. Restarted W (stint 10): chart capture, W-9 retirement on Firstleaf r2c, routes rerun, wave 4 data, wave 5 balance tooling.
- 21:42 Lane O stint 5 (interim, r2c installing): r2b installed and passing (route_slice1 26 asserts); O4 amended (shelf
  3.5 cells, rail 0.7 cell before the arrival); station T passes at 5 (vegetation 153 us); station L spoilt by another
  session's two -j16 MAW builds. Raised first_v9 and first_v12's cameras to the built land (eye 176 over it; same cell
  and direction) and rewrote the tours. Petals clouds:0 is T's and W's.
- 21:47 Lane E batch 7 published (21:46: per-actor attack_timing, snow_look; proof passes). Warden timing to C. Restarted E (stint 5): ground pick-up, spinner angle, chest refill on structures, D's three, wave 3 uses, E-6, CO-228. snow_look to T and O at their next stints.
- 2026-12-05 21:51 PAUSED at the user's request: pause message sent to E, W, P, C, O, D (safe checkpoint; installs may finish; queued jobs cancelled; resume points in state files). Swap watcher stopped.
- 21:52 Paused: E (nothing changed; resume in E_STATE In flight), W (fallow chart captured; MAW factor half done, files
  consistent; resume in W_STATE "Stint 10 PAUSED"). For resume: agree W rewords progression.md section 8 (destructibles
  stay broken over a refill); MAW horizontal mode cannot be seen from Lua: a per-mode factor would be an E request at
  wave 5 (decide then with W's balance numbers).
- 21:53 Paused: C (queued chains cancelled; Islandback installed; Warden attack_timing clip passes real time and
  turn-based; Meshy C 215; resume at the top of C_STATE). Answers for C's resume: the Islandback wades (no outdoor
  swimming on Kore, the second panel's ruling); if crown_v6 fails, the crown may pass at 55 % or more (a small part
  with far higher texel density than the body), recorded as an exception. To E at resume: peaceful summons still
  report hostile on kr_rind.
- 21:53 Paused: O (root holds Firstleaf r2b, loads and passes; r2c generated, not installed; resume at the top of O_STATE).
- 21:53 Paused: P and its sub-worker P-M (one free UV layout step allowed to finish; nothing paid pending; Meshy P 230; resume at the top of P_STATE and kr_kit_claude/work/WAVE2_STATE.md).
- 21:58 Paused: D and its helpers (nothing running; H08's D08 install finished; resume under "PAUSED" in D_STATE and
  maps/d10/NOTES.md, maps/d08/NOTES.md). ALL SIX LANES PAUSED; T and L idle.
  Held for resume, my rulings for D: (1) d06_v5: the view's own camera stands 4,350 behind the parapet that its
  painting draws close, a placement error of mine: move the camera forward to about 400 behind the parapet, same
  direction, and rewrite the tours (no repaint); (2) rind_v3: raise the well's miniature about 600 so it fills the
  frame as painted; a strip of it showing from the rim walk is accepted (A3 described a geometry limit, not a rule).
  D's requests to route at resume: P (console collision proxy, miniature trees and light, gate ring apron, coupling
  size, impeller, tube glow, D10 and D08 props), E (Studio decoration collision skipping collapsed triangles, spinner
  angle), W (D10 veils in dungeons.yml, D10's three ambush groups, sporeSac timing, deck clock in dungeons), T (pale
  stem face), O (Lastleaf arrivals for D08, D10), C (the D08 sweep shoves the Miller).
- 2026-12-06 16:46 Session openyamm-38 (preparing release 3.11) asked for Kore's files: replied with the four groups (Kore-only untracked; lane E's shared changes per E_STATE; Hesper K-22 changes with the shared/planet_build.py dependency; ignored output), that nothing is staged and committing is the user's call, and not to build into build-kore.
- 2026-12-06 17:19 openyamm-38 said 3.11 excludes Kore's shared changes and committed SaveVersion 208 (MAW) without Kore's heading fields. Fixed in the working tree: SaveVersionEventBoxHeading and SaveVersion to 209; two MAW tests' CHECK_EQ(208) to CHECK_GE(208); not built (paused). Noted in E_STATE's State for E's resume (build and unit suite first). Replied to openyamm-38.
- 2026-12-07 22:09 At the user's request, wrote `orchestrator/HANDOFF.md` (the full handoff for the next orchestrator:
  resume procedure, each lane's resume point and stint tasks, held rulings, user decisions, machinery, shared code,
  traps). Still paused. Also: copied lane P's `round_w2e.sh` out of the old session's scratchpad to
  `output/kore/P/resume/`; PLAN rule 9 now names the game's root flag `--asset-root` (was `--assets`); PLAN section 2
  points to the handoff; STATUS spending line updated (Meshy 445). Checked: no Kore process runs; `build/game/openyamm`
  (rebuilt 2026-12-07 21:52 from the working tree) now holds the mount switch, `build-hesper` and `build-xeen` do not.
- 2026-12-07 08:26 The Cradle mock-up artifact (ErKzNnLLbzeWtP2Ewz8CjM, linked from build_page.py MOCKUP_URL) no longer exists for this account: at the next page publish, drop or replace that link. The main page's live watch dropped (connection); read the page again before the next republish.
