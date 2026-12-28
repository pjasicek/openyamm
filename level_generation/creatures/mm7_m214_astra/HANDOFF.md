# mm7_m214 handoff: final candidate (27 December 2026, Claude worker of lead E)

**State.** `ready/` holds the final candidate: GLB e36afca9bd1e0272d6443f989b73e4e9d35472502eae50cadb0c620692fa4cf7, `actors_rows.patch` 6a6ba70f..., `sha256.txt`, `INSTALL.md`. Near model, three far levels, four shadows. Not installed, nothing committed. LOD0, clips and paint are accepted by the lead (27 December) and stay; the accepted file, whose far levels had holes, is `work/ready_accepted_5dc21191/`; only LOD1 to LOD3 differ from it (`gates/same_as_accepted.txt`). The file the reviewers saw is in `work/ready_reviewed_f9dda058/`, the state before this round in `work/stop_b2/`.
**Next.** The lead checks and installs by `ready/INSTALL.md`, after the user has said so.

**Rebuild.** `cr/last.sh` (mesh `refit.py`, clips `shot.py` with `steps.py`) -> `pt/relay.py` (under the frozen UVs) -> `pt/build.sh` (LOD0) -> `lod/far.sh` (far levels, shadows, whole GLB, see-through test, lining; for the far levels alone `far.sh 1 2 3`) -> `tex/gates_c.sh`; boards `BOARDS=stop_c B="body head f_shot f_death looks" tex/stop_b.sh`; game `SPOTS="day dark" NOSPR=1 tex/game.sh`, afterwards delete `work/private_game` by its full path. All heavy steps through `lane_e.sh`.
**Caution.** `cr/again.sh` and `cr/anim.sh` still end at `clear.py`. After them copy the rig to `work/cr/rig_tall.npz` and the clips to `work/cr/clips_clear.npz`, then `refit.py`, `hook.py pinch`, `hook.py`, `swing.py <seed>` (best one to `work/cr/swing.json`), `shot.py`. The settings EASE, OPEN and GRIP in `steps.py` belong to the present `swing.json`. The old `far.py` and `farmaps.py` belong to the old mesh.

**Review points.** Done: 1 string, 2 bow, 3 arrow, 4 Death foot, 5 neck, 6 elbow and bracer, 8 throat (wrists not), 9 strap, 12 weave, 14 teeth; the dark oval on the trousers is gone in the game at 2 m and 5 m. Not done, all Low: 7, 10, 11, 13.
**Remaining flaws**: arrow up to 4.6 mm in the closing hand at frames 15 to 18, one vane point 4 mm at 28 and 29; hips of the corpse 4 cm above the floor (7); arrow beside the quiver mouth at .40 s (10); Fidget fingertips short of the bow (11); pale lines along the locks in look C (13); a thin pale line on the skin just above the collar at the back; fur edges a little toothed at one metre; head atlas 63.4 % (bar 65); LOD2 51 see-through rays, all at one place of the quiver; LOD3 shows skin where LOD0 has cloth on 4.0 cm2 a view (before 9.8), at most 17.9 in Running; thumb 3.4 mm in the bow in one frame of Death; elbows 1.3 % of her height wider than the sprite.

**A gate value that is wrong**: `touch_Death.txt` says "quiver inside closed shell" 69 mm in the corpse. One ray of that test slips past the collar; by winding number (`scripts/cr/quiver_inside.py`) it is 3 points, 9.1 mm at the seat, as at STOP B2.

---

# mm7_m214 handoff: STOP B2, corrected near model (27 December 2026, Claude worker of lead E)

**State.** The six corrections of the STOP B review are in the candidate: trouser folds, arms, hair outline, round studs and quiver mouth, linings and armpits, skin through cloth. LOD0 only, no far levels, no shadows, not installed. `ready/` holds GLB, rows and checksums. The accepted STOP B state is `work/stop_b1/` (never write there).
**After STOP B2**: `ready/` is frozen for the reviewers (sha256 f9dda058...). `work/cand/mm7_m214.glb` is newer: it has the stain at crotch and seat evened out (F45) and goes into `ready/` with the last round.
**Next** (`../opus_wave/lead_messages/leade_shorter_20261227.md`): one review pass; then High and Medium findings together with LOD1 to LOD3 and shadows by `REDUCTION_BATCH4.md`, gates once, `INSTALL.md` into `ready/`.
**Route.** `scripts/cr/again.sh` (mesh and clips; last steps `carry`, `tall`, `clear`) -> `scripts/pt/freeze.py force`, `hidden.py`, `uv.sh again`, `repack.py <set> 100 6` (longer packing search, copy `work/pt/geo_<set>_packed.npz` over `work/frozen/geo_<set>.npz` if it covers more), `dense.py`, `views.sh` -> `reframe.py <old frozen folder> <sets>` for pictures that stay, `codex_repaint.sh <sets>` for the others -> `build.sh paint`. Any change of the mesh makes UVs, bakes and projection new.
**Boards and gates.** `BOARDS=stop_b2 scripts/tex/stop_b.sh`, `BOARDS=stop_b2 scripts/tex/gates_b.sh` (`touch.py` now reads `work/cand/` and `work/frozen/`), `../opus_wave/work/forearm_turn.py`; game: `SPOTS="day dark" NOSPR=1 scripts/tex/game.sh`, then `game_board.py`; delete `work/private_game` by its full path afterwards.
**Do not change without testing Death**: the quiver keeps its depth towards her back, the corpse is solved against it (F41).
**Remaining flaws, not repaired**: head atlas 63.4 % (bar 65); fur edges at collar and armhole still a little toothed at one metre; elbows 1.1 % of her height wider than the sprite; faint chart lines in the armpit in Attack; thumb 3.4 mm in the bow in one frame of Death.
**Keep**: bracers on both arms (user), vest opening, two cords, clip lengths, release key 33, rows 247 to 249, scale 119.54, strides 1.537 and 2.341, look limits 30 and 15.

---

# mm7_m214 handoff: STOP B, painted near model (27 December 2026, Claude worker of lead E)

**State.** STOP B is on the table: LOD0 painted, no far levels, no shadows, not installed. Candidate in `ready/` (GLB, rows, checksums); the rejected head is in `work/ready_codex_rejected/`. Mesh, weights and clips are those of the accepted grey GLB, to 0.0 mm (`review/claude/stop_b/gates/same_as_grey.txt`).
**Route** (all in `scripts/pt/`): `views.sh` (raster, bake, renders for the painter `work/pt/in/`) -> `codex_repaint.sh <sets>` (`references_repaint/`, 60 pictures, brief `CODEX_BRIEF.md`) -> `build.sh paint [sets]` (project, merge, grade with `tune.json`, GLB `work/cand/mm7_m214.glb`); `build.sh` alone = grade and GLB. Live UVs: `work/frozen/` (`work/frozen2/` came out worse, not used).
**Boards**: `scripts/tex/stop_b.sh` (or `stop_b.py <board>`), doubtful places `scripts/tex/dbg.py`, gates `scripts/tex/gates_b.sh`, texture table `bar.py`. Game: `scripts/tex/game.sh`, then `game_board.py` and `game_colour.py`; it makes `work/private_game` (delete it by its full path afterwards). Everything heavy through `lane_e.sh`.
**Pictures replaced**: `references_repaint/old/hair_1/` (outlined locks), `old/face_1/` (stroke and scars twice).
**Next**: review of STOP B; then the three reviewers, then far levels and shadows from this LOD0.
**Keep**: bracers on both arms (user), vest opening, two cords, clip lengths, release key 33, rows 247 to 249, scale 119.54, strides 1.537 and 2.341, look limits 30 and 15.
**Open**: list in the STOP B report: body atlas 67.5 % (target 68), thumb 3.3 mm and palm 3.1 mm in the grip in all clips, thumb 3.9 mm in Death (asked: 3), skin samples in Attack and Running (armpit, not visible).

---

# mm7_m214 handoff: Claude round, STOP A2 (26 December 2026)

**State.** The ten corrections of the STOP A review and the check of the lengths are done, in grey. Waiting for the lead's review; no new UVs and no paint before the lead releases them. Not installed, nothing staged. Read `CLAUDE_FIXES.md` (F14 to F24 are this round) and the first section of `README.md` (script order, limb table, heights, gates).

**What is live**
- `work/rig.npz` (mesh and bones), `work/stance.npz` = `work/cr/clips.npz` (clips), `review/stop_a/mm7_m214_astra.glb` (grey). `work/clips.npz` is an old Codex file and is not read any more.
- `work/stop_a1/`: the accepted STOP A state, "before" of the pairs F14 to F24. Codex state: `work/bind_c6/` (read by `scripts/cr/`, never overwrite) and `work/before_claude/` (never write).
- After any change: `scripts/cr/stop_a.sh`. Clips alone: `scripts/cr/anim.sh`. `tall.py` always runs last and lifts the legs once; `carry.py` holds the stance, the direction of the bow, the free hand and the corpse.
- `work/geo_Body.npz`, `geo_Head.npz`, both UV files, `detailed.npz`, `ao.npy` and `references_repaint/` belong to the OLD mesh. Codex's `prefreeze.sh`, `rebuild.sh`, `bake.sh`, `distance.sh`, `finalchecks.sh` and `scripts/stop_a.sh` must not run on the new one.
- `ready/` is the painted Codex candidate with the rejected head.

**Next, after the lead's yes**
1. New UVs with `claude_shared/uv_atlas.py`: body 2048 at least 68 %, head 1024 at least 65 %, stretch p90 at most 1.5, body density median at least 1,000 px/m. The skin under the clothes and the lids get a smaller scale.
2. Detailed mesh for the bake from the same generators: `skin.py` level 2, `hair.dense()`, `dress.py`. The arm, deltoid and leg shapes of `build.py` must be applied to it too, and it carries the furrows beside the deltoid.
3. 28 or more paintings, one part and one view each. Skin measured on the sprite: warm and tanned. Leather, wool and linen must differ. No strands painted on forehead or cheek, no blank fringe. Nails, knuckle creases and the cheek stroke are paint.
4. STOP B with LOD0 only, then the three reviewers, far levels and shadows last.

**Keep**: bracers on both arms (user), vest opening (`gap.py`), two cords, slim trouser legs, release at key 33 = 1.100 s, all clip lengths, three palettes. Rows 247, 248, 249, scale 119.54, strides 1.537 and 2.341, look limits 30 and 15 degrees.

---

# History: Codex round 6

**STOP C.** Codex round 6 ends here. The B3 body is accepted. Review 5 requested work on the head and the slope of the shoulder. The lead has a separate section for the subsequent Claude round at the end of ../opus_wave/lead_messages/mm7_m214.md. Follow that section for the new mesh. This pass retains the existing topology apart from the nine retired hair pieces. No installation, staging or commit.

## Check the delivery

- Read README.md and review/stop_b/REPORT.md for the answers, measurements, limitations and absolute proof paths. Start with head, b_front, b_angle, b_profile, c_angle and game_groups beside review/lead_native/head and the installed columns. The three compare_* pictures alone are historical A2 and B clay. The installed camera references are under review/stop_b/game/old*.
- The current GLB in ready/mm7_m214.glb hashes to `2790c34a3c0c7d7822a9439694d66f43c01fa2c3df786d0d5e326f158e5c7fb4`. ready/actors_rows.patch hashes to `6a6ba70f2e4ffbd9edcb4629c9c949b2793f2d48cce1d6d385e7461c112f473a`. Verify ready/sha256.txt and review/stop_b/bind.txt with sha256sum --check, then run `python3 -B /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m214_astra/scripts/verify_b.py`. The row patch is a proposal only. The private game tree was removed after capture.
- Preserve work/ready_stop_b3, whose original manifest names the live paths. Compare its two checksums by filename. The B3 GLB digest starts b9cc043d. Keep work/bind_b3/{rig,geo_Body,geo_Head}.npz for rebuilding this delivery. The earlier work/ready_stop_b2 and work/bind_b2 relate to the previous round only. The old Blender UV files predate the change to the quiver studs. Never rerun stop_a.sh or prefreeze.sh against the painted inputs.

## Preserve the accepted work

- Keep the paired bracers by user direction, the coverage between both white edges of the vest, two ties, slim green legs on tier B, side pockets and brown studded quiver. The native image overrides the extra strap, gems and missing markings in the HD master. The right hand draws, the left holds the bow. Preserve work/clips.npz and work/stance.npz and their 68-joint order. The release socket and live arrow coincide at key 33, 1.100 seconds. The shaft scales to zero at 34. Preserve the low recovery, two aliases, fall, final knee and grip. All 411 keys and the nodes and channels match B3.
- Only Elf Archer ids 247, 248 and 249 are affected. Read palettes 215, 216 and 217 from m215s through m217s. The patch removes two old attachments per row. Keep scale 119.54, strides 1.537 and 2.341, ±30° yaw and ±15° pitch. The case sits on the back. Keep the four flex joints, full string on the visible levels and independent release socket. Leave assets_source and assets_dev alone.
- scripts/head_c.py reads the frozen B3 bind, removes the nine new shingles and preserves the surviving weights and UV corners. The shoulders and jaw are sculpt changes in this script. Current inputs include work/rig.npz, geo_Body.npz, geo_Head.npz, detailed.npz, ao.npy, work/repaint/input.png and references_repaint/head.png. The last file is the only generated painting. The camera order and landmarks for that sheet are in scripts/views.py and scripts/project.py. The landmarks fit this head only. The prompt and all three references are in references_repaint/CODEX_BRIEF.md. Keep the original guide. The front tips and jaw changed slightly after the guide was sent.
- For reproducing STOP C only, scripts/rebuild.sh runs the contact precheck, sculpt subdivision, existing-layout audit, projection, bake, reduction and packaging. The proof and capture entry points are scripts/finalchecks.sh and scripts/capture_c.sh. Each uses lane E. Use absolute paths and work/tmp within this project. Heavy jobs only through ../opus_wave/lane_e.sh for this round. Check the exit of the launcher as well as gates.txt, especially the four hole counts. Review the shot pair indices for each new run. Delete only the private hardlink tree by absolute literal path after all captures. Keep VSync on, HUD off and game windows minimized.

## Remaining concerns

The painted brows and eyes read best at eye level and during Attack. Check the upward corners and a_body from below. Her eyes still look too widely spaced, her mouth small and low, and her chin narrow. The neck is full under the jaw. The nape has a shading step above the collar. Some painted wisps run onto the skin and stay grey in C. The outer fringe tip has a flat end in profile. Use the user’s rejected B3 closeup and the lead's comparison sheet in review/user1 and review/claude/lead for the next round.

All-world validation succeeded on retry after interrupted launchers. The final gate file ends in exit 0. The projected arm test still flags 274 side and frame combinations. Direct triangle tests found no separate chest or armhole collision beyond 90 mm from the shoulder. The binding and neck have short high-stretch edges in Attack. See the table in the report for the distances, angle and coverage limits. The skirt test does not apply.
