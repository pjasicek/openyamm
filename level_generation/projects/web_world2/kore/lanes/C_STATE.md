# Lane C state (Creatures)

Kept by the lane C worker (PLAN.md rule 20, C.md section 9). A new worker can take over from this file alone.

## State

Wave 0, stint 1 (2026-12-05, session openyamm-37, worker C1). Done: the lane's tools, slice 0's five rows bound and
validated, C-01 (unseen box), C-02 (Pruner) and C-03 (Hung Hive) installed in `output/kore/root` and bound through
lane W's `build.py`. Left on C-02 and C-03: the review viewer, the floor and detached-parts audits and the in-game
sheet beside the painting (C.md section 7). C-07 (Arborist) started ahead: masters accepted, clip shortlist written.
Spent: 20 Meshy credits of 2,300. The last actor validation (12:40) could not run: lane W's generated
`kore_data.lua` does not parse (Requests); the one before it (12:3x, after the Pruner) passed with 0 refused.

Stint 3 (2026-12-05 13:35 to 14:45, worker C1): the kr_p1 in-game sheets for C-02, C-03, C-05, C-06 and C-04 done; C-04's inherited detached parts fixed (audit 0); **C-04, C-05, C-06 done** and their leases released. C-07 Arborist: Smart Topology (5 credits), the separate-piece rig with all G1 clips retargeted and a floor pass, the pole saw built; its per-piece reduction (7,934 triangles) ran at 14:31 and the rig was rebuilt on it. C-08 Hatch Warden: claimed, masters gated, Smart Topology (5 credits), rigged on Hesper's turret skeleton with the mast, and given a boss death of its own (torn from its mast, the orchestrator's answer). Spent this stint: 10 Meshy credits (lane total 30 of 2,300). Nothing installed this stint except the fixed `kr_weaver.glb`.

Stint 2 (2026-12-05 from 12:45, worker C1): C-02 and C-03 closed (audits, viewers, in-game sheets on `kr_p0`,
validation 0 refused, the hive's static copies for lane P); the kr_p1 recapture waits for that map to load. Wave 1 started: C-07
passed gate G1; C-04, C-05 and C-06 built from copies, installed and bound (C-04 has an inherited detached-parts
fault to fix). No credits spent this stint (lane total 20 of 2,300).

Stint 4 (2026-12-05 from 14:40, worker C1): C-07 Arborist: the saw on `Socket_Saw` (the set's own right-hand grip, read
from its curled fingers in the glTF hand frame), `Socket_Palm_Left`, `Socket_Grip_Left`, `Socket_Eye`; finger rows that
close on the pole (three bones per hand, `scripts/fingers.py`; the right always closed, the left closes on the haft in
the chop); the chop starts and ends in the carry and the left hand holds the haft by two-bone IK (`rig.py`); the fall
keeps the saw over the floor and out of the body (`scripts/saw_pass.py`); numbers by `scripts/saw_probe.py`. UV layout
`layout_v1` (15:5x) failed the gate (spread 1.45, fragments 10.3 %: 188 closed 8-20-triangle pieces cut open); `layout_v2`
(merge_below 24, one density) queued. Also this stint: the seven copies C-09, C-11 (stage 1), C-12, C-15, C-16, C-18,
C-19 installed 15:4x, validation 174 descriptors on 34 models, 0 refused, floor audits ok, viewers checked; the Rind
line-up (yeti, weaver, rime walker, the Thawed) queued; C-17's masters and Smart Topology done; C-11's tail fan and
crest masters and Smart Topology done. Spent this stint: 15 credits (lane total 45 of 2,300). From 15:50 the machine's
swap was over half used, so `tools/heavy.sh` held every Blender job (the C-08 layout held a slot from 15:12, waiting
for memory); the stint stopped at 16:1x with these jobs queued (they finish on their own; see In flight).

Stint 5 (2026-12-05 from 16:55, worker C1, second session): the three queued jobs still wait on memory (swap just
over half used, so `tools/heavy.sh` admits nothing; the two layouts hold slots 1 and 2, lane D's d01 bake slot 3); a
watcher holding no slot follows each. Meanwhile: C-13 Bloomstag's HD masters (body without antlers, and the blossom
antlers as a rigid part) running in Codex; C-10, C-14, C-20 claimed (projects, leases, concept crops); palette:
Bloomstag regions fur/ruff/moss, antlers their own family (`bloomstag_antlers`; none on the hind and the fawn). By 17:30: memory freed at 17:01 and both queued layouts ran; **C-08 painted, built and installed** (validation 174 descriptors on 35 models, 0 refused); **C-07 layout_v3 passed and painted**; **C-17 rigged (numpy), layout passed, painted**; C-13's body and antler Smart Topology done; **C-14 built** (sower_v2) and its paint-over masters running in Codex; the Rind line-ups read (weaver and thawed to rerun, groups adjusted). New shared tools: `rigid_layout.py` `sample_small`, `pose_sheet.py`. Spent this stint: 40 credits (Smart Topology 5 + 5, paints 10 + 10 + 10); lane total 85 of 2,300.

Stint 6 (2026-12-05 17:33 to 18:55, worker C1, session openyamm-37): memory freed (54 GB available, swap 39 %), so
Blender ran again, though the three Kore slots were often all taken by other lanes. **C-08 done** (audits, viewer,
two line-ups, the turn-based check: the Warden's clips hold in turn-based mode, but it never fires there: Requests).
**C-07 installed** (body and saw; two winding faults and the chips fixed; floor, viewer, line-up done; the last
detached audit still running). **C-17 installed** (floor, viewer, line-up done; detached audit: 5 tiny moss chips
left). **C-14 done** (sower_v3: the gait lengthened for the row's speed; all checks). **C-13 installed** (own rig,
layout, paint, tiers; floor, viewer done; antlers, detached audit and line-up still to do). **C-10** built
(`archivist_v1`) and its paint-over masters running in Codex; **C-20** built (`bank_v2`, lids hinged at the foot as
p04's hatch). New shared tools: `kr_shared/winding.py`, `chips.py`, `apply_layout.py`, `review_viewer.py
--focus-skip`; `lineup.py` uses `peaceful = true` and the held clip over motion, groups `mister`, `sower`,
`warden_near`. Spent this stint: 20 Meshy credits (the Sower's and the Bloomstag's paints); lane total 105 of 2,300.

Stint 7 (2026-12-05 18:54 to 20:1x, worker C1 (stopped at the orchestrator's word once the C-22 and C-27 layouts were recorded), session openyamm-37): **C-07 and C-17 done** (audits read; the
Mister's last moss chips collapsed by the audit's own points); **C-11 done** (tail plume and crest painted, installed,
bound as attachments, line-up); **C-10 Archivist and C-20 Decanting Bank installed** (masters, layouts, paints, compose,
runtime; validation 174 descriptors on 39 models, 0 refused; their audits and in-game sheets still to do); **C-13's
antlers installed** (its cards' detached lifts still to fix). K-24 closed by lane E (the Wardens fire in turn-based mode;
lane C's check was wrong). Wave 2 started: C-21 (the Wardens' body masters gated), C-22 and C-27 (part masters gated,
Smart Topology done, layouts queued), a helper (C2) on the copies C-23 to C-26. New shared tools: `codex_masters.sh`,
`part_layout.py`, `part_export.py`, `chips.py points`, `rigid_layout.py sample_from_under`, `compose_paint.py dst`,
`palette.yml carrier`, `lineup.py clear_radius`. Spent this stint: 70 Meshy credits (paints 10 x 5, Smart Topology
5 x 4); lane total 175 of 2,300.

Stint 8 (2026-12-05 from 20:00, worker C1, session openyamm-37): started on the Next list. Paints of the C-22 abdomen
(`kr_comb_queen_abdomen_retex_v1`) and the C-27 canister (`kr_islandback_canister_retex_v1`) submitted, 10 + 10
(`output/kore/C/s8/paint_*.log`); layouts C-27 `meadow_v2` (the orchestrator's ruling: cards under 24 triangles take the
turf's paint, new `rigid_layout.py` option `sample_from_over`) and C-22 `crown_v2` (crown_v3 on xatlas charts if it
fails) running (`output/kore/C/s8/parts3_layout.log`).
By 21:0x: **meadow_v2 PASS** (atlas 66.0 %, spread 1.10, 8 islands, fragments 1.5 %, stretch 1.11 over the 272 laid-out
turf and trunk triangles; 264 cards, 2,375 triangles, sample the turf) and painted (`kr_islandback_meadow_retex_v2`, 10);
crown_v2 FAILED (atlas 46.8 %), crown_v3 running. **C-27 built and installed** (body skin from turtle_b's materials:
turtle_a has no region mask; meadow and canister composed, exported, winding 0, installed with lane E's cooker; binding
by hand `--scale 1363.6445`, new `copy_binding.py --scale`). **C-22 body built** (own skin, Death_Boss, the `honey`
socket at the royal sting's tip) and its abdomen composed and exported; waits for the crown. Viewers of C-23 to C-26
checked and read (`review/shots/sheet.png` in each project); their kr_p1 line-ups done (`output/kore/review/C/
lineup_{treant,unicorn,couatl,seedlight}.png`). Found and fixed: the Pollinator's binding carried MM8's sword and shield
(`worlds/mm8/models/mm8_m556_*.glb`): left off (`attachments: []`; b02's Pollinator is a bumblebee); the line-up's
summons turned hostile despite `peaceful = true` because they joined group 0, which the console's `actor kill` had
provoked: they now summon in group 7701. C-10's and C-20's floor audits ok, detached audits read (bank 0; Archivist:
the designed tear in Death, and arm 0's throw parted the elbow 16 mm and lifted the tube 39 mm: `archivist_v2` softens
the throw, chain queued). C-13 `rig_v2` (per-vertex card weights) queued.

**PAUSED 2026-12-05 22:1x at the orchestrator's word (the user paused all Kore work). Do not resume until the
orchestrator says so.** Where stint 8 stopped: cancelled (killed, own PIDs checked) before they started anything:
`output/kore/C/s8/blossom_layout.sh`, `tiller_v1.sh`, `crown_layout3.sh`, `bloomstag_v3_chain.sh`, and the line-up
driver `lineup_s8c.sh` (its rind_weaver and rind_thawed runs were captured; its islandback run was mid-capture and
ends on its own; archivist and bank were never run; no sheets were made from this batch). Left to finish on its own:
`archivist_v2_chain.sh`'s last step, the read-only detached audit of the reinstalled Archivist
(`output/kore/C/audits/kr_archivist_detached_v2.md`; archivist_v2's clips were built, swapped into layout_v1,
exported and installed 22:0x). It finished: 5 visible -> 3 (two are the designed tear in Death); arm 0's tube still
lifts 52.6 mm off its wrist at Attack 0.47 s (4 of 311 poses) and the elbow gap is now out of sight: the tube's
swing has to drop further in archivist_v3 (the wrist's pendulum keys in `scripts/build_archivist.py` attack()). No Meshy, Codex or Blender job of lane C runs. Spent this stint 40 credits (lane total
215 of 2,300).

To resume (each script waits on the one before it through `*_DONE` lines; start them in this order, `nohup ... &`,
from the repository root; they keep lane C at two heavy jobs at once):
1. `python3 level_generation/creatures/kr_shared/lineup.py run rind_thawed islandback archivist bank` then `... sheet
   rind_weaver rind_thawed islandback archivist bank` (rind_weaver's captures are already in `output/kore/C/lineup/`);
   then append `LINEUP_S8C_DONE` to `output/kore/C/s8/lineup_s8c.log` (or rerun `lineup_s8c.sh`, which waits on
   `CROWN2_DONE`, already present).
2. `output/kore/C/s8/tiller_v1.sh` (waits on `LINEUP_S8C_DONE`).
3. If `ARCHIVIST_V2_DONE` is in `archivist_v2_chain.log`: `output/kore/C/s8/blossom_layout.sh`, then
   `bloomstag_v3_chain.sh` (waits on `BLOSSOM_LAYOUT_DONE`), then `crown_layout3.sh` (waits on `CROWN2_DONE` and
   `BLOOMSTAG_V3_DONE`; it lays out crown_v6 only because v1-v5 all failed: v5 reached 63.4 %).
Then the Next list below, from item 1.

## Done

| Line | File | Links | Credits |
| --- | --- | --- | --- |
| tools | `level_generation/creatures/kr_standins/make_binding.py` (stand-ins, 6.4), `kr_shared/palette.yml` + `palette.py` (6.2; `check` passes: 48 families, 119 skins, every tier a value step), `kr_shared/copy_body.py` (6.3: copies a source body, records sha256, date, rework-ledger rows, clips, nodes; fails on a missing expected clip or node), `kr_shared/glb_info.py` (the engine's bind-pose height and clip lengths) | swatch `output/kore/review/C/palette_swatch.png` | 0 |
| slice 0 rows (validated) | `output/kore/bin/openyamm --asset-root output/kore/root --world kore --headless-validate-actor-models` 2026-12-05 12:4x: 174 descriptors on 27 models, **0 refused** (`output/kore/C/validate_actors_1.log`). Stand-ins for 12320 Rime Walker (Crystal Walker A), 12010 Pruner (Wasp Warrior A, until C-02), 12280 Koi Serpent (Sea Monster A), 12560 Hung Hive (Gargoyle A, until C-03) in `kr_standins/binding.yml`; 12570 Thin Hedge Panel on C-01 | `kr_standins/STANDINS.md` | 0 |
| C-01 | `kr_breakable_actor.glb`, installed in `output/kore/root` 2026-12-05 11:44; binding for the 11 rows | `level_generation/creatures/kr_breakable_actor_claude/README.md` | 0 |
| C-02 (installed, bound; viewer and in-game sheet still to do) | `kr_pruner.glb` installed 2026-12-05 12:3x (`assets_source/worlds/kore/models/kr_pruner.glb`, cooked into the root); 2,062 triangles, LODs 1,030/514/250; skins `kr_pruner_a/_b/_c` from the palette; binding for 12010-12012 and 12070-12072 merged by `build.py` (C tiers x 1.1); winding 0; atlas 73.8 %, spread 1.19, fragments 0 %, stretch 1.11 | `level_generation/creatures/kr_pruner_claude/README.md`, masters `references_hd/selected_views_review.png`, clip frames `work/pruner_v1/sheet.png` | 10 |
| C-03 (installed, bound; viewer and in-game sheet still to do) | `kr_hung_hive_actor.glb` installed 2026-12-05 12:39; 1,462 triangles, LODs 731/364/167; skin `kr_hung_hive`; amber comb glow (emission.py); lane P's `kr_fault_tag_hung` bound on `Socket_Tag` (node scale 0.01, 1.92 m under the tip); Death drops 512 units, tips over and splits; layout_v2 atlas 77.9 %, spread 1.18, fragments 0 %; winding 0 | `level_generation/creatures/kr_hung_hive_actor_claude/README.md`, masters `references_hd/selected_views_review.png`, death frames `work/hive_v1/death.png` | 10 |
| C-02 checks (stint 2) | detached-parts audit 0 after `kr_pruner_claude/scripts/seat_eyelet.py` (the belly eyelet was 8.5 mm off the hull; moved 1.5 cm in the frozen layout's blend, paint untouched), runtime chain written as `scripts/runtime.sh`, reinstalled 12:48 into `output/kore/root`; floor audit ok (`kr_shared/floor_audit.py`, new); viewer `kr_pruner_claude/review/viewer/` (`kr_shared/review_viewer.py`, new) check ok, shots `review/shots/sheet.png` read | README "Checks"; `output/kore/C/audits/` | 0 |
| C-03 checks and static copies (stint 2) | floor ok (hanging rule); detached: the stalk stays on the bough in Death (accepted, by design); viewer `kr_hung_hive_actor_claude/review/viewer/` check ok, shots read; **`export/kr_hung_hive.glb`** (rest, 1,462 tris, 160 tall, origin at the tip) and **`export/kr_hung_hive_fallen.glb`** (Dead pose, no stalk, 1,290 tris, origin on the floor) for lane P, winding 0, `scripts/static_copies.py` | README "Checks", "Static copies for lane P"; renders `work/static/sheet.png` | 0 |
| C-02, C-03 in game (stint 2) | `level_generation/creatures/kr_shared/lineup.py` (new; real-time menu tour: summons a family in a line, captures with the HUD off, kills, catches live attacks; sheet = painting crop left, game right). Sheets `output/kore/review/C/lineup_pruner_p0.png` and `lineup_hive_p0.png` on `kr_p0.blv` (`kr_p1` does not load yet). Found in game and fixed: the hive's `Socket_Tag` was in the bone's frame, so the fault tag lay on its side (`kr_hung_hive_actor_claude/scripts/fix_socket.py`; `kr_shared/rigid.add_socket` now keeps sockets upright for every later body); hive reinstalled, tag now hangs 64 under the tip, plate to the front. C-03 actor validation 12:55: 174 descriptors on 30 models, 0 refused (`output/kore/C/validate_actors_4.log`). **C-02 and C-03 done** (C.md section 7), with one follow-up: the same two sheets on `kr_p1` under its sky (groups `pruner`, `hive`) once lane T's terrain layers reach the root | READMEs "Checks" | 0 |
| copy tools (stint 2) | `level_generation/creatures/kr_shared/reskin.py` (palette ramps on a copied body's own mask; values normalised to the key, multi-channel regions, `--contrast` for wide paints) and `kr_shared/copy_binding.py` (a copy's binding from its source descriptor); `kr_shared/review_viewer.py`, `floor_audit.py`, `lineup.py` (above) | | 0 |
| kr_p1 sheets (stint 3) | `output/kore/review/C/lineup_pruner.png`, `lineup_hive.png`, `lineup_rime.png`, `lineup_yeti.png` on `kr_p1.odm` (Firstleaf's sky and held snow; station B at the Russetwood ride's west end, looking east; `kr_shared/lineup.py` groups `pruner`, `hive`, `rime`, `yeti`): every tier standing, walking, attacking, hit, dead. The hive summoned 512 up (the placed P12 hive stands on the ground until lane O lifts it with W-10). The Rime Walker has no painting: its panel is the viewer's skin A; the Yeti's is the Drift thaw view `v_rind_v5`. Found: `evt.KillMapActor` is indoor-only (outdoors it returns false), so outdoor kills use the console's `actor kill <radius>`; summoned `hostile=false` walkers still throw and cast at the party (their live ranged attacks show in the walking and attack tiles). C-02, C-03, C-05 and C-06 in-game sheets done | C.md section 7 | 0 |
| C-04 (done, stint 3) | `kr_weaver.glb` (MM7 spider copy, frost skins A, B, C); detached parts fixed by `kr_weaver_claude/scripts/fix_parts.py` (audit 0 in every clip), floor ok, winding 0, validation 0 refused, viewer read, in-game sheet `output/kore/review/C/lineup_weaver.png` (kr_p1, every tier standing, walking, attacking, hit, dead); lease released | `kr_weaver_claude/README.md` | 0 |
| C-05 (done, stint 3) | `kr_rime_walker.glb` (MM8 Crystal Walker copy, rime skins); in-game sheet `output/kore/review/C/lineup_rime.png` (kr_p1); lease released | `kr_rime_walker_claude/README.md` | 0 |
| C-06 (done, stint 3) | `kr_yeti.glb` (MM9 Bigfoot copy, yeti skins); in-game sheet `output/kore/review/C/lineup_yeti.png` (kr_p1, panel: the Drift thaw view); lease released | `kr_yeti_claude/README.md` | 0 |
| lane W's Cull correction (orchestrator note) | rows 12471, 12472 now on `kr_cull_wyrm.glb` x 0.45: stand-ins regenerated (DragonLand A, `mm6_wyrm.glb`, x 0.45; the build applies the Great Cull's 1.2 once) | `kr_standins/STANDINS.md` | 0 |
| C-12 (installed) | `kr_mantis.glb` (Xeen mantis copy, orchid skins A, B, C, `kr_pale_lady`; the Pale Lady's own Death_Boss) | `kr_mantis_claude/README.md`, viewer shots `review/shots/` | 0 |
| C-09 (installed) | `kr_koi.glb` (MM7 Sea Monster copy, procedural kohaku patterns by `kr_shared/pattern_region.py`; koi skins A, B, C, `kr_the_thawed`; the Thawed's own Death_Boss) | `kr_koi_claude/README.md`, viewer shots | 0 |
| C-11 stage 1 (installed) | `kr_griffin.glb` (MM7 griffin copy, pheasant skins, head split by place; the First Griffin's Death_Boss); tail fan and crest still to make | `kr_griffin_claude/README.md` | 0 |
| C-15, C-16, C-18, C-19 (installed) | `kr_snap_pod.glb`, `kr_snapdragon.glb`, `kr_pollinator.glb`, `kr_damselfly.glb` (reskins; `add_region.py` where the source mask missed a surface) | each project's README | 0 |
| checks for the seven | install 15:4x, validation 174 / 34 models / 0 refused (`output/kore/C/validate_actors_s4_1.log`), floor audit ok on every binding, viewers load every skin and clip; left: their in-game sheets | | |
| tools (stint 4) | `kr_shared/extend_region.py`, `pattern_region.py`, `boss_death.py`, `compose_paint.py`, `glb_layout.py`; `copy_binding.py --boss-death`; `lineup.py` groups `rind_*`, `warden`, `arborist`, `mantis`, `griffin`, `flowers`, `insects`; palette family `snap_pods`, kohaku white brighter | | 0 |
| C-08 (done, stint 6) | `kr_rail_turret.glb`: floor ok, detached = the designed tear only (Death/Dead), viewer (`--focus-skip Turret_Mast`) and shots read, line-ups `output/kore/review/C/lineup_warden.png` (view d01_v2) and `lineup_warden_near.png` (standing, charge glow, a live shot, dying, the satchel), turn-based check (sheet `output/kore/review/C/tb_warden.png`: clips play in TB, Death runs to its end in the party's phase; the Warden never fired in 5 TB turns: Requests); lease released | `kr_rail_turret_claude/README.md` | 10 + 5 |
| C-07 (done, stint 7) | `kr_arborist.glb` + `kr_arborist_saw.glb`: chain `output/kore/C/arborist_chain.sh` (chips only, reinstall 18:53), detached audit read (`output/kore/C/audits/kr_arborist_detached.md`: two 44-triangle arm plates float 17-20 mm in a few frames, tufts 5-12 mm; accepted for a humanoid whose gates G1-G7 and the arm and hand gate held), README "Checks"; lease released | `kr_arborist_claude/README.md`, line-up `output/kore/review/C/lineup_arborist.png` | 5 + 10 |
| C-17 (done, stint 7) | `kr_mister.glb`: the audit's five moss chips collapsed by their own centres (`kr_shared/chips.py points`, `scripts/rig.py AUDIT_CHIPS`), rebuilt and reinstalled by `output/kore/C/mister_chain.sh`; detached audit **0 visible, 0 hidden** (`output/kore/C/audits/kr_mister_detached.md`); floor, viewer, line-up from stint 6; lease released | `kr_mister_claude/README.md`, line-up `output/kore/review/C/lineup_mister.png` | 5 + 10 |
| C-11 (done, stint 7) | `kr_griffin.glb` + `kr_griffin_tail.glb` (Tail5) + `kr_griffin_crest.glb` (Head): parts by `kr_shared/part_layout.py` and `part_export.py`, skins named as the body's (`carrier: griffins`), winding 0, installed, bound as `attachments` by `scripts/build.sh`; validation 0 refused; line-up `output/kore/review/C/lineup_griffin.png` (four tiers fly, attack, die with crest and plume); lease released | `kr_griffin_claude/README.md` "Stage 2" | 5 + 5 + 10 + 10 |
| C-23 to C-26 (installed, stint 7, helper C2) | `kr_treant.glb` (blossom = the outer crown branches by place, `new_mask.py`; Treant II rows x 1.15 in the binding since the build applies `size` but not `scale_x`), `kr_unicorn.glb` (ribbon bands cut texel by texel, `scripts/ribbon_bands.py`; Cast kept), `kr_couatl.glb` (scales 0+2, plumes 1+3; its source is on the rework list: rerun `build.sh` after it is reinstalled), `kr_seedlight.glb` (one region, `--no-normalise`, sparks glow by the palette's `glow`); winding 0, installed with lane E's cooker, leases released; `build.py` (116 rows on their own bodies, 58 stand-ins), validation 174 / 0 refused (`output/kore/C/validate_actors_s7_3.log`), floor audit 105 Kore bindings, 0 problems; detached audits in `output/kore/C/audits/` (treant 6 and couatl 6 inherited from their sources, unicorn 2 breath cards, seedlight 4 effect cards). Left: viewers and in-game sheets; the treant's "blossom" is coloured branches (a rigid blossom crown would cost credits), couatl tier B reads brighter than A, seedlight A and B differ only by gain | each project's README; skins previews `work/skins.png` | 0 |
| C-14 (done, stint 6) | `kr_sower.glb`: layout_v1 PASS, paint `kr_sower_retex_v1`, sower_v3 clips (Walking 0.583 s / 0.51, Running 0.458 s / 0.60) swapped into the layout's blend, installed, six bindings, validation 0 refused, floor ok, detached = the designed bowl spill and an interpenetrating part's vertex gap, viewer, line-up `output/kore/review/C/lineup_sower.png`; lease released | `kr_sower_claude/README.md` | 10 |

## In flight

| Line | Owner | Since | Step |
| --- | --- | --- | --- |
| Rind line-up | C1 | 2026-12-05 15:50 | Stint 7: the first rerun (19:08) showed only the party-defeated screen (the Rind's placed monsters paralysed the party although `debug.immortal`); `kr_shared/lineup.py` now clears the map's monsters near the camera first (`clear_radius` 4000, console `actor kill`). Second rerun (19:35): **rind_weaver's standing pose is right** (the three tiers at the Antenna Field under the dish, view rind_v4), but its attack pose is black and its dead pose the defeat screen again: something still paralyses the party a few seconds in (the summoned weavers despite `peaceful = true`, or a weaver beyond 4,000). rind_thawed rerunning (read `output/kore/C/lineup/rind_thawed/` when `LINEUP_S7_DONE` is in `output/kore/C/lineup_s7.log`). Next: find who paralyses (game.log around the defeat; a `party`/condition console command, or `evt` to cure paralysis between poses) and rerun. |
| C-13 `kr_bloomstag.glb` | C1 | 2026-12-05 15:16 | Installed 18:5x (stint 6). Stint 7: **the antlers done and installed** by the new part route (`scripts/part_layout.py`, `scripts/antlers.py compose|export`: regions wood/blossom with the leaves kept, on `Socket_Antlers`, 0.70 across, each beam swept back 35 degrees so they read from the side, tines leaning back 20): layouts antlers_v1 (cut_closed) and v2 (merge_below 24) gave fragments 28 % and stretch p90 1.55, v3 (xatlas) worse (atlas 61 %); **antlers_v2 chosen** (atlas 73.8 %, spread 1.17; the fragments are the 189 closed blossoms, a mesh property); paint `kr_bloomstag_antlers_retex_v1` (10); composed wood 44 %, blossom 56 %; `export/kr_bloomstag_antlers.glb` (2,542 triangles, skins kr_antlers_pink/royal/hart, winding 0) installed with lane E's cooker; `write_binding.py` rebound the five rows (antlers on B, C, the Hart); `build.py`, validation 174 / 38 models / 0 refused. **Detached audit read** (`output/kore/C/audits/kr_bloomstag_detached.md`): 43 ruff and moss cards (8-12 triangles) lift 5-28 mm at their base (up to 5.6 game units) in Walking, Standing, Fidget and Death: each card rides, whole, the weights of the one core vertex nearest it, so its base lifts where the coat bends. Next: `rig_anim.py` gives each card vertex the weights of its own nearest core vertex, as `rig_v2` (never overwrite rig_v1), then `scripts/runtime.sh rig_v2 layout_v1` (the paid layout's face order stays), reinstall, audit again; line-up (`lineup.py` group `bloomstag`, run in stint 7: read its sheet), README, lease. **Stint 8**: `rig_v2` (per-vertex card weights, `scripts/rig_anim.py`) built and installed 20:4x: detached audit 43 -> 22 visibly detached (`output/kore/C/audits/kr_bloomstag_detached_v2.md`), several cards already floating at bind (15-27 mm), which weights cannot seat; `scripts/collapse_cards.py` (new) collapsed those 22 cards unseen in the rig GLB (faces kept for the paid layout) as `rig_v3`; `output/kore/C/s8/bloomstag_v3_chain.sh` queued (runtime, reinstall, audit v3). The line-up group is now 650 away. |
| C-20 `kr_decanting_bank_actor.glb` | C1 | 2026-12-05 16:58 | Stint 7: bank_v3 (the eye proud of the shelf); masters gated; layout_v1 PASS (atlas 79.7 %, spread 1.11, stretch 1.30); paint `kr_bank_retex_v1` (10); compose rule fixed after the first install (the window ceramic had gone to the fittings) and **rebuilt and reinstalled** (`output/kore/C/bank_runtime2.log`); 22 bindings; stand-ins gone; `build.py`; validation 174 / 39 / 0 refused; viewer check ok (2 skins, 5 clips); README. Next: read viewer shots at full size, floor and detached audits, the fault tag's size and facing and an in-game sheet on kr_p1 (West Lawns banks 12350 and 12359: `built.json` of firstleaf) or summoned, lease. |
| C-10 `kr_archivist.glb` | C1 | 2026-12-05 16:58 | Stint 7: masters rerun and gated; layout_v1 PASS (atlas 69.4 %, spread 1.15, fragments 0 %, stretch 1.20); paint `kr_archivist_retex_v1` (10); composed (shell 11 %, fittings 56 %, glass, seeds and moss kept); **built and installed** (`output/kore/C/archivist_chain.sh`: LODs 6,140 / 3,070 / 1,534 / 710, winding 0, lane E's cooker); stand-in gone; `build.py`; validation 174 / 38 models / 0 refused (`output/kore/C/validate_actors_s7_1.log`); viewer `review/viewer/` check ok (1 skin, 7 clips); README written. Next: viewer shots read at full size, floor and detached audits, a `lineup.py` group on kr_d02 at view d02_v4 (11392, -1792, yaw 5.4454) with the placed Archivist, lease. |
| C-22 `kr_comb_queen.glb` | C1 | 2026-12-05 19:17 | Claimed (lease, budget 45); `copy_body.py` copied MM8 `mm8_m556.glb` (Wasp Warrior; Abdomen1-4, Head; clips Attack, Dead, Death, Fidget, Fly, FlyFast, Hit); concept crop from her arena view `views/raw/d05_v4_royal_cell.png` (gold spiked crown, huge banded gold abdomen); Masters gated; Smart Topology `kr_comb_queen_crown_st_v1` (2,218 triangles) and `kr_comb_queen_abdomen_st_v1` (2,086), 5 + 5; layouts abdomen_v1 PASS, crown_v1 FAILED on atlas (Next item 2). Next: crown_v2, paints 10 + 10, her own skin (`palette.yml` needs a `comb_queen` family), attachments on Head and Abdomen1, a `KRHoney` socket, Death_Boss. **Stint 8**: abdomen painted (`kr_comb_queen_abdomen_retex_v1`, 10), composed (gold 70 %) and exported (`export/kr_comb_queen_abdomen.glb`, 2,086 triangles, on Abdomen1, 0.6 of the paint frame, winding 0); palette families `comb_queen`, `comb_queen_abdomen`, `comb_queen_crown` (carrier); `scripts/build.sh` (copy, the Pollinator's regions, reskin, Death_Boss 1.4 s on Thorax, binding: no MM8 sword or shield, `honey` socket at the sting's tip, attack_ranged release 0.875 s) and `scripts/parts.py` written and run; crown_v2 FAILED (atlas 46.8 %), crown_v3 (xatlas charts) running. Next: crown paint, compose, export, rerun build.sh (attachments), install the three, line-up. |
| C-27 `kr_islandback.glb` | C1 | 2026-12-05 19:19 | Claimed (lease, budget 45); MM8 `mm8_m580.glb` copied (Dragon Turtle; Shell bone; clips Bite, Dead, Death, Fidget, Hit, Swim, SwimIdle); concept crop from `views/raw/first_v9_lilymere.png`; Masters gated; Smart Topology `kr_islandback_meadow_st_v1` (2,674 triangles) and `kr_islandback_canister_st_v1` (3,022), 5 + 5; layouts canister_v1 PASS, meadow_v1 FAILED on fragments (Next item 2). Next: the meadow's layout decision, paints 10 + 10, its own skin, attachments on Shell, Death_Boss. (The orchestrator's brief called it C-23; the work list's C-23 is the Seedlight.) **Stint 8**: canister painted (`kr_islandback_canister_retex_v1`, 10), meadow_v2 laid out (PASS) and painted (`kr_islandback_meadow_retex_v2`, 10); palette `islandback` shell now cap_umber (stone-brown plates), skin wolf_grey, parts `islandback_meadow`, `islandback_canister`; `scripts/build.sh` (skin from turtle_b: turtle_a has no mask; Death_Boss on Neck1; scale by hand 1363.6445) and `scripts/parts.py` (meadow on Shell 0.55, canister 0.13 tall beside the oak, its eye glowing by `emission.py`); **installed** 21:0x (body, meadow, canister). Next: build.py, validation, viewer, floor and detached audits, an in-game sheet (on the Lilymere if Firstleaf loads, else kr_p1), lease. |
| C-21 `kr_warden.glb` | C1 | 2026-12-05 19:3x | Claimed (lease, budget 150); crops of the four Wardens from b04 (`source/crop_*.png`, `references_hd/wardens_sheet.png`); Codex masters of the shared body (no dressing, no weapon, A-pose, 1024x1536) **gated** (`references_hd/selected_views_review.png`: tall, crescent head, cyan eyes, robe of leaf panels open at the front, five fingers). Next: the humanoid playbook's G1 clip choice (polearm sets) before the Smart Topology; then the dressings and polearms as parts. |
| C-25 `kr_treant.glb` (blossom part) | C1 | 2026-12-05 20:44 | Stint 8 (lease re-claimed from C2's release, budget 15): the in-game sheet (`output/kore/review/C/lineup_treant.png`) shows the "blossom" as pink and white antler-like bare branches, not b02's white blossom crown; and tiers B and C read alike (bark 0.75 vs 0.5 barely shows). Route: one rigid blossom cluster (Codex master from `references_hd/concept_crop.png`, Smart Topology 5, layout, paint 10) attached on the six branch bones Limb0-5 _2 and _3 (12 attachments of one model), skins named as the body's (`carrier: treants`, `treants2`). Codex masters running (`references_hd/CODEX_BRIEF.md`, `output/kore/C/s8/treant_masters.log`). |
| C-21 G1 | C1 | 2026-12-05 20:35 | **Passed (stint 8, 21:1x)**: `kr_warden_claude/CLIP_CHOICE.md` (previews `scripts/weapon_preview.py`, sheets `work/g1/`). Winter 2HandSpearAttack3 (spin then thrust), cast 2HandSpearBoost1, `dock` authored kneel, stun 2HandSpearStunned; Spring (the shears held the other way: a spear) 2HandSpearAttack1, charge 2HandSpearRunForwardAttack1; Harvest 2HandAxeAttack3 (the reap); the Lamplighter StaffAttack1, KRSunbeam from StaffCastLAttack3 (about 0.27 s, a lamp socket); upright carries authored, the walk StaffWalkSlowWithStaff; deaths from the sets' Death1 clips. Smart Topology `kr_warden_st_v1` (5) submitted 21:1x. |
| C-28 `kr_tiller.glb` | C1 | 2026-12-05 21:00 | Stint 8 (started ahead, wave 3): project, lease (budget 20), concept crop (`kr_shared/gardeners/tiller_crop.png`); `scripts/build_tiller.py` written (rigid route: Hull, Hull_Rear, Prow, Track_L/R, Wheel_L1-5/R1-5; clips Standing, Fidget, Walking 1.0 s, Running 0.75 s, Attack 1.33 s impact 0.75 s, Hit, Death, Dead, and Old Share's Death_Boss/Dead_Boss: the rear shell slides off); first build `tiller_v1` queued (`output/kore/C/s8/tiller_v1.sh`, after the line-up batch). Next: read the clay renders and clip frames, then paint-over masters (Codex) of the clay, layout, paint 10, compose, runtime, install, bindings (12050-12052, 12059 with Death_Boss and skin kr_old_share; `script_clips` not needed: old_share.lua performs `hit`). Size: 1.72 m long at 0.965 m high, so 392 long at the row's 220 (radius 150). |

## Next

Stint 8's queue (2026-12-05 21:1x; jobs in `output/kore/C/s8/`, each script ends with a `*_DONE` line in its log;
the Kore heavy queue is FIFO and was full most of the evening):

1. C-22 crown: `crown_layout2.sh` (v4 xatlas 0.6 FAILED 46.5 %, v5 PartUV 1.05 FAILED 63.4 %; v1-v3 failed 46.8-54.8 %: the band
   unwraps as an annulus whose hole is wasted); `crown_layout3.sh` then lays out crown_v6 with the band cut into four
   sectors (new `kr_shared/part_layout.py` option `split_azimuth`) if v5 fails too. On a PASS:
   `requests/retexture_crown_<v>.json` (as the abdomen's), `kr_shared/meshy_job.py ... kr_comb_queen_crown_retex_v1
   retexture ... 10`, `scripts/parts.py compose crown <layout> <job>`, `export crown <layout>`, `scripts/build.sh`
   (adds both attachments), install body + two parts (`--cooker output/kore/bin/openyamm_model_texture_cook`),
   `build.py`, stand-ins, validation, viewer, floor and detached audits, `lineup.py run queen` (kr_d05, actor 7). If
   v4 and v5 fail too: ask the orchestrator whether a part of 0.17 model units (about 75 game units) may pass at
   about 55 % (its texel density is many times the body's).
2. `lineup_s8c.sh` (after the crown layouts): rind_weaver and rind_thawed (party invisible; koi summoned at the pool's
   surface, z -430), islandback (summoned at the Lilymere view), archivist (kr_d02 actor 0), bank (kr_firstleaf actor
   8). Read each sheet; then C-10 and C-20 can close (README, lease release) once the Archivist v2 audit is clean.
3. `archivist_v2_chain.sh` (after the G1 renders and the Bloomstag chain): softer throw clips swapped into layout_v1,
   runtime, reinstall, detached audit `output/kore/C/audits/kr_archivist_detached_v2.md` (aim: only the designed tear).
4. C-13: read `output/kore/C/audits/kr_bloomstag_detached_v2.md` (rig_v2 installed 20:4x); `lineup.py run bloomstag`
   (now 650 away); README; release the lease.
5. C-21 G1: read `kr_warden_claude/work/g1/{lamp,shears}_*.png` and the four `probe.json`; write
   `kr_warden_claude/CLIP_CHOICE.md` (spear: 2HandSpearAttack3 spin-and-thrust or Attack1 lunge, RunForwardAttack1 as
   the charge; scythe: 2HandAxeAttack3 reap or Attack1; lamp: a StaffCast clip for KRSunbeam); then the Smart Topology
   (5) from `references_hd/00_three_quarter.png` and the rig-first route (CLAUDE_HUMANOID_NPC_PLAYBOOK.md).
6. C-25 blossom: `blossom_layout.sh` (after the Archivist chain), then the paint (`requests/retexture_blossom_v1.json`,
   10), `scripts/parts.py compose|export`, bind twelve times in `scripts/build.sh` (`parts.py` BONES, one model), set
   the body's crown-twig region to a quiet moss or bark (the clusters carry the tier colour), reinstall, line-up.
7. C-28: `tiller_v1.sh` (after the line-up batch): read the clay and clip frames; paint-over masters; the rest of the
   rigid route.
8. Line-ups still owed (C.md section 7): `mantis`, `flowers`, `insects` (groups exist, never run), `seedlight` again
   (Pollen Light is lichen now, reinstalled 20:5x), `treant` after the blossom.
9. (Done 22:0x: the Hatch Warden's `attack_timing: clip`, checked in real time and turn-based.) C-01: drop its
   bindings when lane W retires rows 12570-12580 (W-9).
10. Wave 4 hooks to bind when those bodies are built: C-43 `hatch` (`seed_pod.lua`, `husbandman.lua`), the
   Lamplighter's `cast` (`lamplighter.lua`; C-21's StaffCastLAttack3).
11. Wave 3 ahead, in order: C-29 Heliostat (rigid; attack 2.4 s, impact 2.0 s, the hub glowing from its start), C-30
   Miller, C-31 hydras (five crest attachments on Head1-5; `seven_crowned.lua` hooks), C-40 Sire (`the_sire.lua`
   performs `cast` for its 1.5 s tell; Sleep/Wake or a held Fidget for the dormant start).

## Requests

(dated, appended, never rewritten)

- 2026-12-05 12:45, to lane W (through the orchestrator): `world/tools/build_world.py` writes `until = 0` as a Lua
  table key in `events/common/kore_data.lua` (lines 750, 777, 800, 823, 846 of the copy in `output/kore/root`):
  `until` is a reserved word, so the file does not parse and every game load and actor validation fails ("Failed to
  load local event Lua: events/maps/kr_rind.lua:3370: unexpected symbol near 'until'"; the line number is inside the
  concatenated common scripts). Quote reserved words as keys (`['until'] = 0`) or rename the field. It reached the
  package when I ran `build.py` at 12:39 (C.md 6.2 step 7), from lane W's sources as they stood then; I have not run
  it again. Log: `output/kore/C/validate_actors_3.log`.
- 2026-12-05, to lanes D and O: slice 0's five rows have bodies and pass the actor validation (12:3x, 0 refused):
  12320 Rime Walker on Crystal Walker A (stand-in), 12010 Pruner on its own body `kr_pruner.glb` (C-02), 12280 Koi
  Serpent on Sea Monster A (stand-in), 12560 Hung Hive on its own body `kr_hung_hive_actor.glb` (C-03; its Death clip
  falls 512 units, the baseline's hang height), 12570 Thin Hedge Panel on the unseen box `kr_breakable_actor.glb`
  (C-01). Proofs P4, P5, P6, P12 and P13 can place them; please tell lane C what the proofs show of the box (P13:
  targeted, invisible?) and the hive (P12: tag, fall).
- 2026-12-05, to lane P: the Hung Hive's mesh exists (`assets_source/worlds/kore/models/kr_hung_hive_actor.glb`);
  static rest and fallen copies for D05 follow (Next 2). The hive wears your `kr_fault_tag_hung` as an attachment on
  `Socket_Tag`: if the tag's size or origin changes, the socket (1.92 m under the tip, scale 0.01) must change too.
- 2026-12-05, to the orchestrator: a plan 10.17 note for C_WORKLIST C-38: rows 12471 and 12472 now wear the MM6 wyrm
  stand-in at 0.45 (the Great Cull 524.9 after its size 1.2, applied once).

- 2026-12-05 13:20, to lane P (through the orchestrator): the Hung Hive's static copies are ready for D05:
  `level_generation/creatures/kr_hung_hive_actor_claude/export/kr_hung_hive.glb` (rest, stalk included, 1,462
  triangles, 101 x 160 x 94 game units, origin at the bottom tip, the stalk's ring 160 above it) and
  `export/kr_hung_hive_fallen.glb` (the Dead pose split open on its side, no stalk, 1,290 triangles, 131 x 112 x 159,
  origin on the floor under its middle). Skin baked into the base colour, amber glow and pulse kept, winding 0. You
  install and bind them (`tools/install_model.py ... --world kore`); `scripts/static_copies.py` re-makes them. Also:
  the actor's `Socket_Tag` now stands upright and turned so your `kr_fault_tag_hung` plate faces the hive's front
  (it lay on its side before); your tag itself is unchanged and fits.
- 2026-12-05 13:20, to lane E (finding, no change asked of lane C's files): `evt.PlayActorClip(actor, clip, 'hold')`
  from the console's `lua` on `kr_p0.blv` plays and holds on a summoned Hung Hive (12560, Stationary) but does
  nothing visible on a summoned Pruner (12010, a flier with Aggress AI, immobile, not hostile), actor index checked
  with `evt.GetMapActorMonsterId`. Lane W's scripts that perform clips on moving rows (the Winter Warden's `dock`, the
  Sire's `Sleep`/`Wake`) may meet it. Repro: `output/kore/C/lineup/debug/tour.yml` (menu input tour).
- 2026-12-05 13:20, to lanes T and W: `kr_p1.odm` does not load from `output/kore/root` ("missing
  engine/terrain_materials/kr_clover/albedo_height.oytex"), as lane O also reports; lane C's in-game sheets under
  Firstleaf's sky wait for it.
- 2026-12-05, note for the orchestrator: the 12:39 `until` incident was my `build.py` run on lane W's half-edited
  generator. From now on I run `build.py` only under `flock output/kore/locks/package.lock`, and only when W's state
  says the package loads.

- 2026-12-05 13:40, correction to my note above: `build.py` takes `output/kore/locks/package.lock` itself, so
  wrapping it in `flock` deadlocks (my 13:23 run waited on itself for 7 minutes and held lane O's `--maps p1` behind
  it; I stopped my own process at 13:31). I run `build.py` plainly and hold the lock only around my own
  `install_model.py` writes into the root.

- 2026-12-05 13:50, to lane W (orchestrator's W-10 note: outdoors a flyer placed above the ground stays up, a walker
  falls): on the decks only two rows hang above the ground, 12560 Hung Hive (Blossom Orchards, 512 up) and 12561 Hung
  Seed Pod (the Russetwood, 448 up). Both are already flying rows in the package (`Fly` Y, move Stationary, modifier
  `anchored`), so **no row needs a new flying flag**. If lane E's `immobile` is a different switch from the
  Stationary move type, add it to those two rows; lane C's bindings need no change. Their clips are hung clips
  (the hive: a sway on its stalk, no flight bob; its Death falls 512 by the clip and the anchored body stays put,
  seen in game on kr_p0: the pod lands on the floor once, no second drop). The Hung Seed Pod (C-42, wave 3) will be
  built the same way and its fall assumes 448. Every deck ambush starts on or under the ground: F-1, F-2, L-3
  (burst), F-3 (thaw), F-4, L-4 (reveal), L-1, L-2 (hatch); F-2's Pruners and L-3's Gleaners are flyers already.

- 2026-12-05 14:10, to lane E (finding, through the orchestrator; nothing asked of lane C's files): `evt.KillMapActor`
  is implemented only indoors (`IndoorWorldRuntime::killMapActor`); outdoors the `ISceneEventContext` default returns
  false and the actor lives (seen on `kr_p1.odm`: three summoned Pruners stayed up). No Kore script calls it today
  (grep of `world/`, `maps/`). Also: outdoors `SummonMonstersById{..., hostile=false}` only skips forcing hostility, so
  an aggressive row (Yeti, Rime Walker, Frost Weaver) still attacks on sight; the line-up uses `evt.TurnActor`.
- 2026-12-05 14:10, to lane D: C-08 (the Hatch Warden's rail turret) is built to the baseline's Pressure hall
  (`baseline/world/dungeons.yml` D01 room 3: ceiling 1,536, the rail beam at 1,280, its ends 2,560 apart, the floor
  under each end clear for the mast). Tell lane C if `kr_d01`'s rail is at another height.
- 2026-12-05 14:10, to the orchestrator: C-04's in-game sheet is on `kr_p1` too (`output/kore/review/C/lineup_weaver.png`;
  the Rind is not in the root yet). The Weaver's look is the viewer's (no painting).

- 2026-12-05 15:30, to lane W: bosses on copied bodies now die by their own clips: `KR Pale Lady` (C-12), `KR The
  Thawed` (C-09) and `KR First Griffin` (C-11) bind `dying: Death_Boss`, `dead: Dead_Boss` (1.4 s each, no
  death_rate). The Hatch Warden's Death is its own too (1.3 s, the pod torn from its mast). Scripts that perform a
  clip on these rows can name Death_Boss.
- 2026-12-05 15:30, to lane L (sounds): event times so far: Arborist chop impact 0.77 s of Attack (1.667 s), the disc
  leaves the left palm at 0.3 s of Throw (1.0 s); Death plays in 1.3 s. The Hatch Warden fires at 1.017 s of Charge
  (Hesper's turret clip). The copies keep their sources' events (`binding.yml` of each project).
- 2026-12-05 15:30, to the orchestrator: lane C's two layouts queue behind lane O's quiet window (all three slots,
  15:05 to 16:20 at the latest); lane C's installs (they cook textures) also wait for it.

- 2026-12-05 16:20, to the orchestrator: from about 15:50 the machine's swap was over half used, so `tools/heavy.sh`
  admitted no Blender job (it needs cap + 24 GB free and swap under half): lane C's C-08 layout held a Kore slot from
  15:12 without starting, the C-07 layout_v2 and the Rind line-up runs wait behind it. I stopped with them queued; they
  finish on their own. C-07 and C-08 each need four more Blender runs (layout, AO, LODs) before install.

- 2026-12-05 16:25, the orchestrator's answers (for the next worker):
  1. C-13 Bloomstag: take an own rig by the quadruped playbook (`level_generation/creatures/CLAUDE_QUADRUPED_PLAYBOOK.md`),
     not MM9's goat skeleton stretched to a stag's legs and neck, unless the fitted goat skeleton passes the floor and
     limb gates on the first try.
  2. The memory stall is the machine's (browser tabs outside Kore hold about 40 GB, swap at half): `tools/heavy.sh`
     admits a Blender job (16 + 24 GB reserve) only when other memory frees. The orchestrator tells the user.
  3. The boss-death bindings went to lane W; the event times to lane L's next stint.
  4. The ledger slip in the Mister's row stays as it is.
  This worker (C1, stint 4) stops once its queued jobs finish and their results are recorded here; a fresh worker
  continues from this file.

- 2026-12-05 16:55, worker C1 stops (stint 4). None of the three queued jobs had run: the machine held 29 to 31 GB
  free and swap at half from 15:50 to 16:55, under the 40 GB `tools/heavy.sh` asks of a Blender job (and the line-up's
  next game runs wait in the slot queue). They stay queued in the background and finish on their own; the next worker
  checks, in this order: (1) `output/kore/C/turret_layout_v1.log` (C-08; empty until it ends; it should end with a
  `LAYOUT layout_v1 ...` line and write `kr_rail_turret_claude/work/layout_v1/`), (2) `output/kore/C/arborist_layout_v2.log`
  (C-07; `kr_arborist_claude/work/layout_v2/`), (3) `output/kore/C/lineup_rind_run.log` and
  `output/kore/review/C/lineup_rind_{weaver,rime,thawed}.png` (the `sheet` step runs after the runs). If a job is gone
  without its output (a reboot), run it again: the layouts by `kr_shared/bl.sh <project> layout.py <repo>/level_generation/creatures/<project>/work/rig/<rig>_v2.glb <layout>`,
  the line-up by `kr_shared/lineup.py run rind_weaver rind_rime rind_thawed` then `sheet`. Then In flight's C-07 and
  C-08 rows say what follows (freeze and gate, paint, AO, compose, runtime.sh, install).

- 2026-12-05 17:0x, worker C1, last entry: the **C-08 layout finished** (`LAYOUT layout_v1 7736 painted 7565, PartUV,
  sparrow, no fallbacks`) and I froze it: **`layout_v1` PASS** (atlas 79.4 %, spread 1.13, 44 islands, fragments 0.1 %,
  stretch p90 1.18, no zero-area UVs; `kr_rail_turret_claude/work/layout_v1/paint.glb` and `quality.json`; locked: a paid
  paint will use it). Next for C-08: the paint (`python3 level_generation/creatures/kr_shared/meshy_job.py
  level_generation/creatures/kr_rail_turret_claude kr_rail_turret_retex_v1 retexture requests/retexture_v1.json 10 "C-08
  Hatch Warden pod: retexture meshy-7 4K PBR on layout_v1 (the four masters)"`), `bake_ao.py layout_v1` (bl.sh),
  `scripts/compose.py layout_v1 kr_rail_turret_retex_v1`, `scripts/runtime.sh`, install, build, validation, viewer,
  `lineup.py run warden`, the turn-based check. The C-07 `layout_v2` was still queued at 17:1x; the Rind line-ups finished at 17:10 (In flight's row).

- 2026-12-05 17:15, to lane D (through the orchestrator): C-10, the Archivist, is planned to the baseline's D02 room 8 (`baseline/world/dungeons.yml`: 3,840 x 3,584, ceiling 1,792, the rail under the ceiling with the Archivist fixed under its east end): the body (160 x 420) stands on the floor within reach, as the Hatch Warden does, and a hanger rises from its rail trolley to the rail. Tell lane C the rail's height and the east end's floor point in `kr_d02` if they differ, or if the room wants it hanging.
- 2026-12-05 17:15, to the orchestrator: `kr_shared/rigid_layout.py` has a new option `sample_small` (pieces under N triangles leave the paint and the islands and carry the paint of the surface beneath, a 1.5-texel footprint at the nearest laid-out face's UV). It is how C-07 passes the texture gate after two failed layouts (201 chips and tufts of 1-2 cm), and how the Mister's moss strands and the Bloomstag's 429 fur and moss shards will be painted. The gate's fragment figure then counts the laid-out surface only; the sampled pieces are listed in each layout.json.

- 2026-12-05 17:35, from the orchestrator (recorded): `sample_small` is accepted (keep N small and the sampled pieces listed in each `layout.json`); the Archivist placement question went to lane D; lane E published the held clip and `peaceful = true` summons (Next item 6). The Sower's masters are recorded (17:33); worker C1 (stint 5) stops here. A fresh worker continues from Next.

- 2026-12-05 18:0x, from the orchestrator (lane D's answer, recorded): D02's rail underside is at 1,536, the beam 192
  wide and deep, along y -4,544; the Archivist's floor point is (14,208, -4,544, 0): standing on the floor with a
  hanger up to the rail suits the room (C-10 builds to it: hanger from the trolley to 1,536). D01's rail is now 192
  deep, its underside still at 1,280: the Hatch Wardens' masts (to 1,280) stand as built.

- 2026-12-05 18:2x, to the orchestrator for lanes E and W (K-24 finding; lane C's clips are not the cause): on
  `kr_d01.blv` in turn-based mode the Hatch Wardens never fire. Headless (`output/kore/C/tb/warden_tb.yml`, party at
  lane W's route point (4600, -1000), three `turn_based_turns`): both Wardens' recovery shows they took actions each
  turn, but no Kore monster damaged the party and no 12109 projectile was live; in a window
  (`output/kore/C/tb/v3/`, five turns, 26 frames each) the Warden only traverses (Standing), never plays Charge. In
  real time they fire at once (the party lost HP within a second of arriving). What does hold in turn-based mode: the
  Warden's Standing and traverse play in the monsters' phases, and a Death started in the party's phase plays to its
  end (not frozen). Sheet `output/kore/review/C/tb_warden.png`. Also seen: a killed Warden with its relic drop turns
  into the loot satchel when its 1.3 s Death ends, and its mast goes with it, so the dead pod hanging under the mast is
  seen only during the death (the engine's corpse rule; fine by lane C unless the room wants the mast to stay).

- 2026-12-05 18:5x, to lane W (through the orchestrator): bodies installed this stint and their script hooks: the
  Bloomstag rows (12200-12203, 12209) bind `script_clips: {charge_strike: RunAttack}` (the charge modifier's strike,
  0.6 s from the contact); the Sower (12030-12032, 12090-12092) releases KRSeedPod from `Socket_Bowl` at 0.60 s of
  Attack; the Mister (12040-12042) releases its Water missile from `Socket_Muzzle` at 0.292 s. Coming with C-20: the
  banks will bind `script_clips: {decant: Decant}` (2.5 s: the six lids drop open by 0.7 s and close by 2.5 s) for
  `Kore.bankDecant` to perform when it summons the young; with C-10: the Archivist's canister leaves `Socket_Launch`
  at 0.708 s of Attack and its Ice Bolt `Socket_Eye` at 0.75 s of Cast.
- 2026-12-05 18:5x, to lane L (sounds): event times: Sower Attack 1.25 s, release 0.60 s, Death 1.29 s; Mister Attack
  0.75 s, release 0.292 s, Death 1.5 s at rate 1.25 (1.2 s); Bloomstag Attack 0.667 s, impact 0.42 s, RunAttack 0.6 s
  (contact at 0), Death 1.3 s; Arborist as before.
- 2026-12-05 18:5x, to the orchestrator: lane C's `lineup.py` now summons with `peaceful = true` and holds clips with
  `PlayActorClip(actor, clip, 'hold', true)` (lane E's 17:30 binary); the koi and weaver reruns are still to do.

- 2026-12-05 19:2x, from the orchestrator (recorded): lane W rebuilt `output/kore/root` (real folders, hard links of
  assets_dev outside `worlds/kore`). Lane C writes into the root only through `tools/install_model.py --root
  output/kore/root` (now with `--cooker output/kore/bin/openyamm_model_texture_cook`) and `build.py`; its line-up, viewer
  and audit tools write under `output/kore/C/` and the projects only. Lane W took the Bloomstag, Sower and Mister hooks.

- 2026-12-05 19:3x, lane E's K-24 answer (recorded from `E_STATE.md`): the Hatch Wardens fire and hit in turn-based
  mode (8 Lasers in 3 turns, `kore/tests/engine/k24_warden_tb_damage.yml`); lane C's check missed them because it ran
  the Immortal cheat and counted missiles only between turns. Not the one-second limit, so the Charge clip stays as
  built and C-08's K-24 item is closed.
- 2026-12-05 19:3x, to lane W (through the orchestrator; data, not urgent): row 12109 (the Hatch Warden) still takes its
  attack timing from its stand-in sprite MM8 `m389` (`contact_frame: 3` of a 0.875 s attack in
  `engine/rendering/sprite_attack_timing.yml`), so the Laser leaves at 0.367 s and the body's Charge wind-up (the glow,
  its shot key at 1.017 s of the 1.333 s clip) plays compressed into those 0.367 s, in real time too (lane E). If the
  row's sprite descriptor can be one with no contact frame and an action of at least 1.017 s (or Kore's own entry
  without a contact frame), the clip's own key times the shot and the tell reads. Lane C's binding needs no change.

- 2026-12-05 20:0x, to lane L (sounds): the Archivist (12121): Attack, the cold canister leaves at 0.708 s; Cast, the
  Ice Bolt at 0.75 s; Death 1.29 s. The Decanting Bank: `Decant` 2.5 s (the six lids drop open from 0.15 s, lie open
  0.7-1.75 s, close by 2.5 s), Hit 0.5 s, Death 1.29 s.
- 2026-12-05 20:0x, to lane W (through the orchestrator): installed this stint: the Archivist (`kr_archivist.glb`,
  `traverse_node: Turn`, launch `Socket_Launch`, cast at `Socket_Eye`); the griffins' tail plume and crest as
  attachments (no script hook); the Bloomstag antlers on B, C and the Hart. Coming with C-20 (installing now): the banks
  bind `script_clips: {decant: Decant}` for `Kore.bankDecant`.
- 2026-12-05 20:0x, to the orchestrator: a helper (C2) builds the four wave-2 copies C-23 to C-26; C1 started C-21 (the
  Wardens' body masters gated), C-22 and C-27 (masters gated, Smart Topology done, layouts queued). Your brief named the
  Islandback C-23: it is C-27 in the work list.

- 2026-12-05 21:1x, to lane E (finding, through the orchestrator; nothing asked of lane C's files): on `kr_rind.blv`
  summons made with `evt.SummonMonstersById{..., peaceful=true}` report `evt.IsMapActorHostile` true from the first
  capture, also in a group of their own (`group=7701`); and the console's `actor kill 40000` (108 actors) put the party
  straight into the defeat screen with `debug.immortal` on (immortal stops damage, not conditions such as paralysis).
  Logs: `output/kore/C/lineup/rind_weaver/game.log` (the `KRL` lines). The line-up now gives the party the Invisibility
  buff (`config set invisible true`) instead of killing anything.
- 2026-12-05 21:1x, to lane W and the orchestrator: the Islandback row (12299) is `fly: N`, a ground row; lane C put
  its swim clips on the floor key by key (it wades in the Lilymere's shallows, flippers on the bed, shell and meadow
  out of the water, as the concept). If the design wants it to swim (`S`), say so and lane C re-centres the clips as a
  swimmer. Its binding scale is by hand (1363.6445 for the row's 700: MM8's binding is sized by its sprite). It is not
  placed on `kr_firstleaf` yet (lane O). The Comb Queen (12229) releases KRHoney from the socket `honey` (the royal
  sting's tip, on Abdomen1) at 0.875 s of Attack; neither boss has script clips. C-18's Pollinators no longer carry
  MM8's sword and shield (`worlds/mm8/models/mm8_m556_*.glb` were bound as attachments; b02's Pollinator is a
  bumblebee).
- 2026-12-05 21:1x, to lane L (sounds): the Comb Queen: Attack 1.25 s, the honey glob leaves at 0.875 s, Death_Boss
  1.4 s; the Islandback: Bite 1.1 s, Death_Boss 1.4 s (its neck rears, it rolls).
- 2026-12-05 21:2x, from the orchestrator (recorded): lane E's per-actor `attack_timing: clip` (batch 7) is built; once
  `lanes/E_STATE.md` says batch 7 is published, set it on the Hatch Warden's binding (`kr_rail_turret_claude`) so the
  Charge clip times the shot, and check it in turn-based and real time. At 21:2x batch 7's proof was still running
  (E_STATE "In flight"): not yet used (PLAN.md rule 7). W-9's destructibles are published in Studio; the eleven deck
  stand-in rows (12570-12580) retire when lane W's build stops placing them (W_STATE: 12572 and 12580 still placed
  by Firstleaf's built.json; no built.json lists `destructibles` yet); C-01's bindings then go with the rows.
- 2026-12-05 21:3x, from the orchestrator (recorded): lane W's wave-4 scripts call a `hatch` clip on `kr_seed_pod.glb`
  (`seed_pod.lua`, `husbandman.lua`) and a `cast` clip on the Lamplighter's body (`lamplighter.lua`); until the bodies
  exist they fall back to `fidget`. Lane C binds them (`script_clips: {hatch: Hatch}` on C-43; the Lamplighter's
  `cast` is C-21's StaffCastLAttack3 per CLIP_CHOICE.md, bound as `animation.cast` and `script_clips: {cast: ...}`)
  when it builds C-43, C-44 and the Lamplighter's dressing.
- 2026-12-05 21:5x, from the orchestrator (recorded) and done: lane E published batch 7 (openyamm 21:46, `3c2795ec...`).
  `kr_rail_turret_claude/scripts/write_binding.py` now writes `attack_timing: clip` on `KR Hatch Warden`; binding
  rebuilt, `build.py` 21:5x (the root's actors.yml carries it). **Checked 22:0x** on the published binary
  (`output/kore/C/s8/warden_timing/`): real time, lane C's `c_warden_shot_timing.yml` (lane E's K-24 arena) passes: no
  Laser of 12109 is out 0.52 s and 0.92 s after the Warden's first attack_ranged decision, one is out at 1.12 s (the
  clip's 1.017 s key; the old sprite timing let it go at 0.37 s); lane E's `k24_warden_rt.yml` passes (3 decisions in
  6 s); turn-based, lane E's `k24_warden_tb_damage.yml` passes (the party is hurt within 3 turns).

## Stand-ins

Written by `level_generation/creatures/kr_standins/make_binding.py` between the markers at each run; do not edit
between them.

Missing rigid parts (C.md 6.4): none since stint 7 (the Bloomstag antlers and the griffins' plume and crest are
installed and bound).

<!-- standins:begin -->
57 rows wear a stand-in, 117 their own body, 0 none (generated by `level_generation/creatures/kr_standins/make_binding.py`; full table in `level_generation/creatures/kr_standins/STANDINS.md`).

- C-21 `kr_warden.glb`: KR Winter Warden (12112): Titan A `mm7_m414.glb` to height 420; KR Spring Warden (12113): Titan A `mm7_m414.glb` to height 420; KR Harvest Warden (12115): Titan A `mm7_m414.glb` to height 440; KR Lamplighter (12116): Titan A `mm7_m414.glb` to height 420
- C-22 `kr_comb_queen.glb`: KR Comb Queen (12229): Wasp Warrior C `mm8_m556.glb` x 2.4
- C-28 `kr_tiller.glb`: KR Tiller A (12050): Juggernaut A `mm8_m608.glb` to height 220; KR Tiller B (12051): Juggernaut A `mm8_m608.glb` to height 220; KR Tiller C (12052): Juggernaut A `mm8_m608.glb` to height 220; KR Old Share (12059): Juggernaut A `mm8_m608.glb` to height 520
- C-29 `kr_heliostat.glb`: KR Heliostat A (12060): Robot A `mm7_m386.glb` to height 300; KR Heliostat B (12061): Robot A `mm7_m386.glb` to height 300; KR Heliostat C (12062): Robot A `mm7_m386.glb` to height 300; KR Lamp Mirror (12063): Robot A `mm7_m386.glb` to height 300
- C-30 `kr_miller.glb`: KR Miller (12124): Robot A `mm7_m386.glb` to height 440
- C-31 `kr_hydra.glb`: KR Hydra A (12400): Hydra C `mm7_m266.glb` x 1; KR Hydra B (12401): Hydra C `mm7_m266.glb` x 1; KR Hydra C (12402): Hydra C `mm7_m266.glb` x 1; KR Seven-Crowned (12409): Hydra C `mm7_m266.glb` x 1.6
- C-32 `kr_furrowback.glb`: KR Furrowback A (12420): Thunder Lizard C `mm8_m516.glb` x 2.2; KR Furrowback B (12421): Thunder Lizard C `mm8_m516.glb` x 2.2; KR Furrowback C (12422): Thunder Lizard C `mm8_m516.glb` x 2.2
- C-33 `kr_greenwolf.glb`: KR Greenwolf A (12430): Dire Wolf C `mm8_wolf.glb` x 1; KR Greenwolf B (12431): Dire Wolf C `mm8_wolf.glb` x 1; KR Greenwolf C (12432): Dire Wolf C `mm8_wolf.glb` x 1; KR Greenwolf D (12433): Dire Wolf C `mm8_wolf.glb` x 1
- C-34 `kr_basilisk.glb`: KR Basilisk A (12440): Thunder Lizard A `mm8_m516.glb` to height 130; KR Basilisk B (12441): Thunder Lizard A `mm8_m516.glb` to height 130; KR Basilisk C (12442): Thunder Lizard A `mm8_m516.glb` to height 130
- C-35 `kr_mycoid.glb`: KR Mycoid A (12460): Gargoyle A `mm7_m234.glb` to height 190; KR Mycoid B (12461): Gargoyle A `mm7_m234.glb` to height 190; KR Mycoid C (12462): Gargoyle A `mm7_m234.glb` to height 190; KR Old Mould (12469): Gargoyle A `mm7_m234.glb` to height 620
- C-36 `kr_mould_carpet_actor.glb`: KR Mould Carpet (12463): Gargoyle A `mm7_m234.glb` to height 60
- C-37 `kr_cull.glb`: KR Cull A (12470): BHydra A `mm6_hyd.glb` x 1
- C-38 `kr_cull_wyrm.glb`: KR Cull B (12471): DragonLand A `mm6_wyrm.glb` x 0.45; KR Cull C (12472): DragonLand A `mm6_wyrm.glb` x 0.45
- C-39 `kr_crow.glb`: KR Shrike A (12360): Harpy A `mm7_m262.glb` to height 80; KR Shrike B (12361): Harpy A `mm7_m262.glb` to height 80; KR Shrike C (12362): Harpy A `mm7_m262.glb` to height 80; KR Gleaner A (12480): Harpy A `mm7_m262.glb` to height 60; KR Gleaner B (12481): Harpy A `mm7_m262.glb` to height 60; KR Gleaner C (12482): Harpy A `mm7_m262.glb` to height 60
- C-40 `kr_sire.glb`: KR The Sire (12539): Dragon C `mm8_m492.glb` x 1
- C-41 `kr_sensor_post_actor.glb`: KR Sensor Post 1 (12550): Gargoyle A `mm7_m234.glb` to height 360; KR Sensor Post 2 (12551): Gargoyle A `mm7_m234.glb` to height 360; KR Sensor Post 3 (12552): Gargoyle A `mm7_m234.glb` to height 360; KR Sensor Post 4 (12553): Gargoyle A `mm7_m234.glb` to height 360; KR Sensor Post 5 (12554): Gargoyle A `mm7_m234.glb` to height 360; KR Sensor Post 6 (12555): Gargoyle A `mm7_m234.glb` to height 360
- C-42 `kr_hung_seed_pod_actor.glb`: KR Hung Seed Pod (12561): Gargoyle A `mm7_m234.glb` to height 140
- C-43 `kr_seed_pod.glb`: KR Seed Pod (12130): Titan A `mm7_m414.glb` to height 120
- C-44 `kr_husbandman.glb`: KR Husbandman Boss (12139): Titan A `mm7_m414.glb` to height 1400
- C-45 `kr_bull.glb`: KR Brass Bull A (12450): Gorgon C `mm8_m564.glb` x 1; KR Brass Bull B (12451): Gorgon C `mm8_m564.glb` x 1; KR Brass Bull C (12452): Gorgon C `mm8_m564.glb` x 1; KR First Bull (12459): Gorgon C `mm8_m564.glb` x 1.6
- C-46 `kr_sunbird.glb`: KR Sunbird (12369): Phoenix C `mm8_m572.glb` x 1
<!-- standins:end -->
