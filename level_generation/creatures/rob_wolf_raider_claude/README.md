# rob_wolf_raider, N route (lane L3, Rise of Baa)

## F1 installation on 2026-12-12

Installed 941e6e64 over 16782ec3. The rider keeps the r7 swing and now closes his fist around the thinner grip.
The prop changed from 10ea55e7 to fb0dc54f. Rebuild with scripts/finish_audit.sh from the t75b solve and the prop in work/f1/. All clips pass the grip audit. Front coverage increased from 24.8% to 44.1%. See grip_audit/fixes/wolf_seat_sheet.png and work/f1/seat_shared. The comparison uses the installed r7 source and its matching prop. Shared failures fell from 875 to 851. No new failures and 96 unverified in both. Attack timing error 13 ms, blow speed fraction 0.971 and signed lead 0.901.
Winding clean on both copies. Desktop and Android textures checked. Actor validation refused no models.
The viewer switched 8 times with no failures. Composite viewer passed. Logs in
rob_recruit_claude/work/install_batch.pQanspp8/.

Earlier build notes below describe their individual revisions.

Wolf Raider (798, MonList row 797 "CGoblin C"), Maestro `xm1075`: a goblin rider with a scimitar on a dark
panther-like wolf. One model, one rig (rider and mount), the scimitar a prop. Masters from lane L1 in
`references_hd/` (03 fixed 2026-12-11: near hand on the saddle horn). Lease `engine:rob_wolf_raider`, owner rob_L3.

## Installed 2026-12-12 (r7, fix lane rob_fix_anim): AttackMelee as a real slash

The orchestrator accepted r7 from the sheets and gave the install word. Install script `scripts/install_r7.sh`, with
logs in `work/install_r7/`:
- `install_model.py --engine` through the priority heavy slot. The cook sidecar is kept; the scimitar is unchanged
  and was not reinstalled.
- Winding 0 on the export, the source and the runtime copy.
- Actor validation: 1382 descriptors on 420 models, 0 refused.
- Review viewer rebuilt from the engine copy: check_viewer switched 8, 0 failed; check_composite exit 0.
- Android cook done. r7 changes only the animation, so its 18 cooked textures are r6's: no stale textures to remove.
- `cook_models.py --verify`: 27 problems, all other sessions' textures, none of this model's.

| File | sha256 |
|---|---|
| `assets_source/engine/models/rob_wolf_raider.glb` (= `export/rob_wolf_raider.glb`) | `16782ec3603ab4916cdacd3eade405ec6695a57ec8c36f5eeb9dab5673fe1a81` |
| `assets_dev/engine/models/rob_wolf_raider.glb` (cooked) | `6989d00f9babef041161c4a8902e26e3df349ff2fbded70f9d20cf1e10a123e7` |
| `assets_source/engine/models/rob_wolf_raider.cook.yml` | `1ddccc8ce8889521cc3a28a1373841d2d1e1019a304ba4cf21999060d7c6f036` |

The binding header now carries the new sha256; impact (0.414 s) and strides are unchanged. The composite row is
updated (`scripts/row_r7.py`, then `publish_row.py`). The fist's front-cover failure goes to lane F1 (orchestrator).

The user's report on r6: "its not a swing, it curves or bends to bad angles". Cause: r6 solved the right arm per frame
to hand keys plus a blade direction, so the wrist turned the scimitar in the fist every frame and the hand stayed by
the shoulder. The tip path zig-zagged (`review/attack_fix/tip_trace_before_r6.png`).

r7 builds a new AttackMelee from key poses: `ATT_MODE=swing` in `scripts/rider_clips_solve.py`, with keys from
`scripts/swing_keys.py`.
- Each key is a planar arm pose: plane direction phi, upper-arm angle, elbow flex, and the blade's lag behind the
  forearm (85 deg cocked at the wind-up, 32 at the strike).
- A joint DP over elbow pole and forearm roll picks the poses; between keys the joint-space values follow Hermite
  curves.
- The motion is a wind-up over the helmet (0.25 s), an arm-driven downswing on the right of the wolf's head that is
  still fast at the bite, a follow-through out and down (0.52 s), and the carry again at 0.69-0.80 s.
- The wrist only cocks and snaps (swing at most 54 deg); forearm roll 34-74 deg; upper-arm roll at most 48 deg.
- Every other clip is r6's.

Build: `work/build_r7.sh`, which writes clips `work/rider_clips_v2_r7.npz`, master `work/rider_uv_v7i.blend` and LODs
through `lod_final` (lod_repair run `rob_wolf_raider_20261212_115919`, r25_12). Export sha256 `16782ec3…fe1a81`; the
scimitar is unchanged.

**gates.json fix.** The scimitar's `tip` and `grip_point` were given in Z-up mesh coordinates, but run_gates applies
them in the Sword node frame. In that frame the blade runs along +Y: the farthest prop vertex is (-0.403, 2.48, 0).
The values are now `[-0.4032, 2.48, 0]` and `[0, -0.05, 0]`; the old file is `work/gates_json_before_20261212.json`.
- r6's "blow at 0.28 s" was measured on a vector across the blade.
- Re-gated in the node frame (`work/gates_r6fix/`), installed r6 has its blow at 0.03 s with the edge trailing.
- The palm_grip_deg rows (66.5 deg, the static fist) now appear in every clip, the same on r6.

**AttackMelee run_gates, r6 (node frame) → r7:**
- blow time error 0.383 → 0.013 s (PASS)
- speed 0.38 → 0.97, edge lead -1.0 → 0.90 (PASS)
- hilt in the body 8.7 mm → none
- upper-arm roll 98 → PASS
- rotation step UA 34 / FA 31 / Hand 35 → PASS / PASS / 28.8 deg
- angular acceleration 56k / 47k / 52k → 27k / 27k / 45k deg/s²
- elbow plane R 6.5 → 8.7 deg

Static rows and the left-arm rows are unchanged, and the other clips' FAIL rows are identical.

Other gates:
- winding 0; check_viewer exit 0;
- rider_gates exit 0;
- offline check (`scripts/swing_check.py`, real scimitar mesh): blade at least 4.6 cm from the rider and 24 cm from
  the wolf.

`grip_audit_gate` FAILs `front_cover` on every held frame of every clip (24.8 against 35). This is the rule lane F1
added at 11:32 today; installed r6 fails it identically. The fist is the rider rig's and was not changed here.

Review images (`review/attack_fix/`):
- 12-frame sheets `sheet_r7_{quarter,right,front}.png` (before: `sheet_r6_*`);
- tip traces `tip_trace_before_r6.png` and `tip_trace_after_r7.png`;
- forearm close-ups `review/forearm_r7/wr_a_sheet.png` and grip `review/grip_r7/wr_a_sheet.png`.

## Installed 2026-12-11 (r6)

Installed on the orchestrator's "install rob_wolf_raider" with `scripts/install.sh` (log `work/install.txt`):

| File | sha256 |
|---|---|
| `assets_source/engine/models/rob_wolf_raider.glb` (= `export/rob_wolf_raider.glb`) | `7d5403592b05f7c98009e22830af179ecc1c0aa68999f6f4e92647732741a5f9` |
| `assets_dev/engine/models/rob_wolf_raider.glb` (cooked) | `c6667fc2eb809e96e767c5b23b26a4175179443ea3f1497fe0c793751a632bcc` |
| `assets_source/engine/models/rob_wolf_raider_scimitar.glb` (= `export/rob_wolf_raider_scimitar.glb`) | `10ea55e7743b3bfa6b857a19d4371a30c4710750c372ad34934fe9213e2791ce` |
| `assets_dev/engine/models/rob_wolf_raider_scimitar.glb` (cooked) | `b63159a69d71340327222d8a6ccd6f1907b9014438bb5b886cd2c258ab98e5c6` |

- Cook sidecar `assets_source/engine/models/rob_wolf_raider.cook.yml` (copy of `export/rob_wolf_raider.cook.yml`,
  rob_normal_sidecars.py keys), desktop cook OK; the scimitar has no normal map (no sidecar). Winding 0 on every copy.
- Binding: the `# >>> L3 wolf raider` block in `rise_of_baa/bindings_draft.yml` (row 798, scale 48.8, height 170,
  radius 60, the scimitar on node `Sword`). Composite row `wolf_raider` (`work/row.json`, published).
- Master `work/rider_uv_v7h.blend` (v7d + clips `work/rider_clips_v2_r6.npz`). Rollback: the r3 export is rebuilt by
  `scripts/build_runtime.sh work/rider_uv_v7e.blend`.

What changed after r3 (orchestrator's three items):
1. Far LODs: `scripts/lod_final.sh`: LOD1 by `build_actor_lods.py` with escape-sphere rounds (5 rounds, 32 spheres;
   after rob_bear_claude), then `lod_repair_claude/scripts/repair.py` (run `rob_wolf_raider_20261211_232847`,
   step r25_12, passes its gate: LOD2 outline 4 -> 3 %, colour 10 -> 8; LOD3 6 -> 4 %, 10 -> 8). LODs
   12,838 / 6,712 / 3,207 / 1,599; reduction_uv_audit (`work/reduction_uv_audit_final.json`): 0 faces off their charts
   at every LOD, body and head. Sheet `review/orchestrator/lod_repair_r6.png`.
2. AttackMelee forearm roll (r6): the rig has no twist bones, so `share_roll` in `rider_clips_solve.py` (WRIST_SHARE
   40, FOREARM_KEEP 80) hands the forearm's roll past 80 deg to the wrist; the hand, so the blade and the gesture,
   are unchanged (plan and blade error identical to r3). Gate forearm roll R 125 -> 85 deg (PASS), wrist roll R
   passes; angular acceleration 56-71k -> 47-56k deg/s2; grip PASS 8/8. Upper-arm roll stays 98 deg: pricing it in
   the plan (ROLL_COST) only moved it to 91 deg at 41 deg blade error; the rotation step (35 deg/frame) and the early
   blade peak are left. Close-ups `review/orchestrator/attack_forearm_r6.png` (0.30-0.50 s, no candy-wrap; the cuff
   follows the wrist at the blow, where r3's flared), grip `review/orchestrator/scimitar_grip_r6.png`.
3. Horn hand (r5, dropped): what enters the trunk is the left forearm (30 mm in Running, `scripts/larm_probe.py`),
   the fingers sit 3.8 mm in the horn. With the hand fixed on the horn the elbow pole is the only lever, and the hinge
   elbow rolls the upper arm with it: LARM_POLE 0.2 m gave L upper-arm roll 115-138 deg and wrist roll 68-103 deg in
   every clip and still 12.6 mm; 0.03 m already 52 deg (sweep `work/larm_sweep.sh`). Kept r3's left arm.

Gates r6 (`work/gates_r6/`): as r3 except the rows above (shared run_gates FAIL rows now: AttackMelee rotation step,
angular acceleration, upper-arm roll R 98, blow time 0.13 s, the hilt 8.7 mm into the right thigh at 0.73 s; the
horn forearm 4-18 mm; the static and seated-rider rows the orchestrator accepted). Viewer `review/viewer/` (r6):
check_viewer exit 0. Composite: check_composite exit 0 (59 families ready, 0 console errors). Validation after the
install and sidecar: 1382 descriptors on 420 models, 0 refused (`work/validate_actor_models.log`). Lease released.

## Handoff 2026-12-11

**State (before the install above):** a candidate in progress, nothing installed and nothing bound. The lease `engine:rob_wolf_raider` (rob_L3)
was released at handoff. The next owner claims it with
`python3 tools/creature_workspace.py claim --project <abs project> --identity engine:rob_wolf_raider --owner <you>`,
then writes the new token into `token`, which `scripts/B.sh` reads. `scripts/B.sh` is not executable, so run it as
`bash scripts/B.sh <script> [args]`. Blender runs through the heavy slot and can wait 10-30 minutes.

**Decisions:**
- User, via the coordinator: Maestro's size; the clipping is accepted (it clips only when it turns sideways in
  narrow corridors).
- Coordinator:
  - the wolf is painted darker grey to charcoal, as Maestro has it;
  - the wolf goes on the MM9 WOLF skeleton;
  - the rider goes on a humanoid chain attached to the saddle;
  - the scimitar is checked with `rise_of_baa/scripts/grip_audit_gate.py` plus by-eye close-ups;
  - the head set comes last.
- Carry pose: the blade points forward and up at 37°, as in Maestro's side view.

**Last good files (sha256):**

| File | sha256 |
|---|---|
| `work/rider_rig_v1.blend`, the master: wolf + rider rig, hands, scimitar, 8 actions | `52784c017f0d5681ddc412595c3c23eb9982340df901f7a62b81b4f9f6151bb2` |
| `export/check/rider_v1_check.glb` | `83b24e65b1211435e4b71547a8d34eb41540e102549a35fefc4c97322d73734b` |
| `export/check/rider_v1_scimitar.glb` | `1b3d5d31c57ccd131cb25f5356a29c1fc733e62bef213c1158f47f0d18861173` |
| `work/wolf_rig_v1.blend` / `work/wolf_anim_v1.blend`, the wolf stage | `1fb802ef…4b54d` / `42b22af0…f61b19` |
| `meshy/wolf_raider_st_v1/model_urls_glb.glb` | `c20cc5f6c78278c501d61115e3796cbe476ae4bea376f9b065815fc228bfdc31` |
| `meshy/scimitar_st_v1/model_urls_glb.glb` | `fcff29c8c491963a0b474aa7f7e5c5b28118eeeb27657b96d79eacf295f11674` |

**Meshy:** 10 credits in all; nothing is in flight.
- Smart Topology `wolf_raider_st_v1`: task `01a26592-8482-74a2-80ef-f311dffbf5b3`, 5 credits.
- Smart Topology `scimitar_st_v1`: task `01a265b5-9fcc-72db-a1e5-cd4392a0d4b6`, 5 credits.

Both are recorded in `creature_3d_progress.json`. Codex masters, at no credit cost, are in
`references_hd/prop_scimitar/` and `references_hd/head/`.

**Done:**
- Length gate.
- Smart Topology and groups.
- Wolf on the MM9 WOLF rig, with 8 MM9 clips; floor and strides match MM9.
- Rider rig:
  - 54 B_* bones under `B_Rider` on `Bone35`;
  - grafted MPFB five-finger hands;
  - weights by garment rules.
- Scimitar: 1,200 triangles, 2.754 long, on the `Sword` bone; the grip gate passes on all 8 clips.

Details are in the sections below.

**Open, in order:**
1. **Torn faces on the wolf's head, neck and chest.**
   - Cause: Meshy built the barding as overlapping layers whose plate rims sit 1-2 cm over the body, and the neck
     "X" is already in the raw mesh. `clean_wr.py` then deleted 372 hidden body faces under the plates. In poses the
     open slots gape and show back faces.
   - The repair is worked out offline but not applied: `scripts/zip_wr.py` plan(), with the plan in
     `work/diag_v2/zip_plan.npz`. It trims 125 more covered faces, fills the slots with 329 triangles and smooths
     the rim vertices by at most 1 cm. Boundary edges on the wolf body go from 365 to 0.
   - Bind renders: `work/diag_v2/soft/s_cmp.png` and `cmp_sheet.png`.
   - Still to do: apply it to the master, then re-weight with rig_wr's rule
     (`bash scripts/B.sh fixes_v2_dump2.py` reads the MM9 labels).
   - The map from fit-stage to rig vertices is `work/diag_v2/map_fit_to_rig.npz`.
2. **The rider has no left lower leg:** the Meshy leg ends in the wolf's left flank. Mirror the right lower leg
   (trouser cuff, anklet, foot) onto `B_L_Calf`/`B_L_Foot`/`B_L_Toe0`, with weights mirrored and the anklet rigid on
   the calf. Keep about 1 cm of clearance from the flank in every clip.
3. **The saddle horn is rigid on `Bone35` and sinks 4.9 cm into the neck in Hit** (about 0.6 s). Find the bone or
   blend that keeps it on the withers; the left hand follows it in the clips.
4. **Wolf AttackMelee:** use MM9 `Hattack2`, a grounded crouch-and-snap like Maestro's attack, not `Hattack1`, the
   rear-up leap now in `work/clips_v1.json`.
   - The bite event is at the first bite, 0.414 s (mm9_wolf_claude/README.md).
   - The raw clip is in `work/diag_v2/poses_v1.npz` as `AttackMeleeH2` (1.0 s, 30 frames, no floor pass yet).
   - `review/mm9_attacks/strip.png` compares the two clips.
5. **Rider clips**, library clips first (`anim_library`), the legs held in the seat:
   - Standing: the carry pose plus a little idle.
   - Walking and Running: the upper body damped against the wolf's bounce, the head steadied.
   - AttackMelee: Maestro's overhead diagonal slash to the right (`rise_of_baa/native/xm1075/attack_front.png`),
     with the blow at the wolf's bite. Candidates: meshy `219_right_hand_sword_slash`, Mixamo Stable Sword
     Inward/Outward Slash, Standing Melee Attack Downward.
   - Hit: an upper-body flinch.
   - Death: Maestro throws the rider off backwards (`review/maestro_die_side.png`, `maestro_die_front.png`).
     `B_Rider` falls off the saddle onto the floor, never below it.
   - Dead: Death's last pose.
   - Then the grip gate, the arm and hand gate, floor and contacts on every clip.
6. **Paint**, on the route of `rob_horned_demon_claude/scripts` (uv_hd.py, head_uploads.py, compose_hd.py,
   bake_ao_hd.py):
   - reduce after weighting (the body is now 15,688 triangles; aim for about 12-13k with the hands and head kept);
   - `uv_atlas` with a head set for faces mostly on `B_Head`;
   - Meshy retexture of the body at 4K (requests template `rob_horned_demon_claude/requests/retexture_body_v1.json`,
     multiview from uploads 01, 03, 02, 04; the masters' uploads are in `uploads/`), 10 credits;
   - the head from `references_hd/head/` (10 credits), with the skin darkened to Maestro's grey-olive;
   - the scimitar from `references_hd/prop_scimitar/` (`uploads/prop_scimitar/`, alpha haze already cleared);
   - the wolf graded to charcoal;
   - one tier only.
7. LODs, `run_gates`, the viewer and composite row, then the bindings: standing height about 180 game units
   (length-gate table), against the model's Standing height of 3.69. Install only on the coordinator's word.

## Progress after the handoff (rob_L3b, 2026-12-11)

Lease `engine:rob_wolf_raider` held by rob_L3b (token in `token`). This section supersedes "Open, in order" item by
item; the master is now **`work/rider_rig_v2.blend`** (`a452fe9d…`), check GLB `export/check/rider_v2_check.glb`.

1. **Torn faces: done.** `scripts/apply_zip_wr.py` (one Blender run, `bash scripts/B.sh apply_zip_wr.py`) applies
   the plan `work/diag_v2/zip_plan.npz`, re-made with `fixes_v2_zip_an.py 0.05 4 3 0.03` (reach 5 cm, fold weight 4,
   3 smoothing passes, rim moves capped at 3 cm: 87 bind folds against 125 at 1 cm). Results (`work/apply_zip_v2.json`):
   - rig_wr's weight rule recomputed on the unchanged v1 mesh matches the stored weights to 3e-8 (rule check);
   - 6,234 body faces replaced by the plan's 6,428 (5 isolated original triangles and their zip twins dropped,
     `scripts/zip_plan_check.py`), 356 rim vertices moved (max 3.0 cm), 60 loose body vertices deleted;
   - wolf body: 0 open and 0 non-manifold edges; 3,219 vertices; whole mesh 8,290 vertices, 15,882 triangles;
   - the wolf body re-weighted with rig_wr's rule on the new topology, eyes and studs re-copied; teeth, tack and
     rider untouched; at most 4 influences, none unweighted.
   - `scripts/render_tears.py <glb> <tag>` counts the wolf body's back faces that show, 8 poses x 10 views:
     v1 53,017 px, v2 2,532 px (`review/tears/v1_sheet.png`, `v2_sheet.png`, `cmp_v1_v2.png`). What is left is a
     few single fold triangles in the bind (one on the right haunch), the same in every pose.
   - Note: the `part` attribute is 0 on the grafted hands too; the wolf body is `group == 0`.
2. **Left lower leg: built** (`scripts/leg_wr.py`, `work/rider_rig_v3.blend`, `work/leg_v3.json`). The trousers
   piece is made symmetric about the rider midline x = 0.006 from its right half (bmesh symmetrize, the right half
   kept exactly; weights mirrored B_R_* <-> B_L_*), the right anklet copied mirrored as piece 55 rigid on
   `B_L_Calf`, and `B_L_Calf`/`B_L_Foot`/`B_L_Toe0` re-placed as the mirror of the right bones (rest frames re-cloned
   from the humanoid source; `rig_offsets` updated). 16,892 triangles now. The flank clearance is not met yet:
   `scripts/leg_clearance.py <glb>` gives both lower legs 1-22 cm inside the wolf in the wolf clips (the shoulders
   swing into the hanging calves and feet; Standing L -5.6, R -1.0 cm). It is solved per frame in the rider clips
   (item 5), not in the mesh.
3. **Saddle horn: re-weighted** Bone35 0.65 + Bone26 0.35 (in `clips_h2_wr.py`). `scripts/horn_fit.py` (env
   `HORN_WIND=1`: winding numbers against the closed wolf body, visible horn vertices only) compared rows and a
   withers stiffening; the visible horn inside the wolf, B35 -> chosen row: Hit 4.3 -> 2.9 cm, Fidget 3.2 -> 2.0,
   Walking 1.6 -> 0.8, Death 3.6 -> 0. The horn then moves against Bone35 by up to 4.5 cm in the gaits and the attack
   and about 17 cm in Hit, Fidget and Death: the rider's left hand follows it by IK in the rider clips.
   Stiffening the withers skin to the horn was rejected (it drags the neck skin up to 33 cm).
4. **Wolf AttackMelee from MM9 Hattack2: done** (`scripts/make_clips_h2.py` writes `scripts/clips_h2_wr.py` from
   `clips_wr.py`; master `work/rider_rig_v4.blend`, check `export/check/rider_v4_check.glb`, `work/clips_h2_v4.json`).
   0.8 s (24 frames at 30 fps), bite 0.414 s; tail lift Bone34 up to 10.9 deg on 11 keys, then 'raise' on 25 keys
   (max 0.10); the wolf's lowest point is 0.000 on every frame, a paw. Look: `review/leg_v3/attack_h2.png`.
5. **Rider clips: done** (checkpoint "clips done"). Solved offline, not from library clips: the 1Hand sword attacks
   are standing lunges (`review/rider_v2/src_sword_sheet.png`) and nothing seated fitted.
   - `scripts/rig_dump.py <blend> <npz>` dumps the master (rest, weights, every clip's wolf pose);
     `scripts/rider_fk.py` is the offline FK (Blender's pose rule, error 5e-7; env `RIG_DUMP` picks the dump).
   - `scripts/rider_clips_solve.py [clips]` writes `work/rider_clips_v2.npz` (per-frame basis of the 54 rider bones)
     and `work/rider_clips_v2.json`. Layers per frame: carry pose; trunk damped against Bone35's swing about its clip
     mean (0.25-0.55) and the head steadied (0.6); the clip's own motion; the left hand on the horn by two-bone IK
     (target = the horn's skinning blend applied to the bind hand, so it holds the grip exactly; the trunk leans up
     to 10 deg when the horn is out of reach); the legs: per side a thigh abduction / hip swing / knee grid with the
     smallest change that keeps the lower leg 1.2 cm off the wolf, smoothed in time (wrapped on loops), re-checked.
   - Elbows are hinges about their bind bend axis (the upper arm's roll follows); the forearm rolls at most 90 deg,
     the wrist only flexes (55 deg), never twists.
   - AttackMelee: Maestro's sequence (`attack_front.png`): raise upright, cock over the head, upright in front, the
     blow down to the right at the bite 0.414 s, follow-through, recover. Hand keys and blade directions in the rider
     frame; the elbow angle and forearm roll per frame by Viterbi over the clip (blade error 0-24 deg, mean 12).
   - Death: the rider leans back, arms flung up, lets go of the horn (0.05-0.2 s) and is thrown off backwards,
     landing on its back 2.8 m behind and 0.6 m to the dorsal side (searched clear of the wolf's whole fall), never
     below the floor (lift per frame), settled on it from 1.2 s; Dead holds Death's last pose.
   - `scripts/rider_clips_apply.py` keys it into the master (basis error <= 2e-5): `work/rider_rig_v5.blend`.
   - Looks: `scripts/rider_clips_look.py`, sheets `review/rider_v2/attack_c.png`, `death_b.png`, `misc_a.png`.
6. **Reduction: done.** `scripts/reduce_wr.py` (collapse, weights carried, labels voted per piece): rider head/neck,
   both arms, the grafted hands, the saddle horn and the wolf's small parts kept whole (decimating the arms and the
   horn had cost the elbow ring 0.81 -> 0.71 and let the left fingers sink 4 cm into the horn). 16,892 -> 12,838
   triangles (wolf body 6,428 -> 4,150, still closed: 0 open, 0 non-manifold edges), 6,768 vertices, <= 4 influences.
   Master **`work/rider_rig_v6.blend`**, check `export/check/rider_v6_check.glb`, dump `work/rig_dump_v6.npz`.
   Gates on v6 (`scripts/rider_gates_v2.py`, `work/rider_gates_v6.json`; `scripts/leg_verify.py`,
   `work/leg_verify_v6.json`; `scripts/render_tears.py`):
   - grip (`grip_audit_gate.py --side R`): PASS on all 8 clips;
   - legs against the wolf body (winding numbers, every frame): no frame inside in any clip, nearest 0.95 cm
     (Running R), 1.3-3.2 cm elsewhere; tack and small parts >= 2.2 cm;
   - left hand on the horn: nearest <= 0.8 cm in every seated clip; deepest 0.55 cm (fingers, Hit);
   - blade and arms against the wolf: blade never inside; arms 0.29 cm (Hit, 1 vertex);
   - self: blade/hilt never in the trunk, legs, helmet or the left arm; left forearm 2.3 cm into the trunk (Running
     0.2 s, 4 vertices);
   - arm and hand: elbow ring median ratio >= 0.81 (L Hit, R AttackMelee), wrist >= 0.955; wrist swing <= 55 deg;
     forearm roll <= 90 deg; finger capsules overlap <= 0.58 cm (L index-middle, as v1);
   - floor: the rider (and blade) never below 0 (Death/Dead lowest 0.000); the wolf as v4;
   - back faces that show: 2,708 px (v2 2,532).
7. **Scimitar paint: done, 0 credits.** `scripts/scimitar_tex.py` projects the flat-on master `01_profile` along the
   blade's thickness (guard top aligned: mesh 0.213, image 0.25 of the length; IoU 0.71) into
   `export/check/rider_scimitar_tex_v1.glb`; look `review/rider_v2/scimitar_tex_v1.png`.
8. **UVs and paint: done** (checkpoint "paint done"; Meshy 30 credits in all: Smart Topology 5 + scimitar 5 + body
   10 + head 10).
   - `scripts/uv_wr.py` (uv_atlas, PartUV + sparrow) on v6 -> `work/rider_uv_v7.blend`; `scripts/uv_head_wr.py`
     re-lays the head set (`partuv_threshold=1.12`) -> **`work/rider_uv_v7b.blend`** (the UV master; clips unchanged).
     Head faces: rider faces with B_Head weight >= 0.5 (1,119).
   - Meshy retexture 4K, meshy-7, original UVs: `retexture_body_v1` (`uploads/01..04`) and `retexture_head_v1`
     (`references_hd/head/`), requests in `requests/`, files in `meshy/`.
   - `scripts/bake_ao_wr.py` (Cycles AO, reach 0.06) -> `textures/wr_ao.png`, `wr_head_ao.png`;
     `scripts/dump_uv_wr.py` -> `work/uv_v7b_uv.npz`; `scripts/maestro_colours.py` measures Maestro
     (`work/maestro_colours.json`, boxes `review/maestro_colour_boxes.png`).
   - `scripts/compose_wr.py --stage raw` (4K -> 2K body / 1K head once, padded, gentle grade) then `--stage final`:
     wolf fur to Maestro's charcoal (luminance 0.048), chainmail kept bright, rider skin (piece 4 and the head set
     together, so the neck matches) to his grey-olive, trousers (piece 0, not the feet) to his dark brown; one tier.
     Report `work/compose_final.json`.
   - `work/finish_tex.sh`: gutter_fill last on every map, `scripts/export_wr.py` -> `work/wr_tex_v2.glb` (all 8
     clips, materials WolfRaider_A and WolfRaiderHead_A), texture_quality: body 2K atlas 74.8 %, spread 1.15,
     fragments 0.6 %, stretch p90 1.21; head 1K atlas 77.6 %, spread 1.16, stretch p90 1.18.
   - Look against Maestro: `review/paint/v2_sheet.png`.
9. **Candidate r3 (2026-12-11), waiting for the orchestrator; not installed.** Meshy 40 credits in all (a second head
   paint, `retexture_head_v2`, 10 cr).
   - Head set widened (`scripts/head_select_wr.py`): the first set (B_Head >= 0.5) cut across the face below the nose,
     so the jaw, cheeks and ears took the body paint (a seam and a dark hair band on the cheeks). Now also piece-4
     faces with B_Head + B_Neck >= 0.5 above the neck base: 1,347 head faces, `work/rider_uv_v7d.blend`, upload
     `texturing/head_upload_v3.glb`; head views in the body's order (front, left = mirrored profile, back, right =
     profile, `scripts/head_views.py`). compose_wr matches the skin per set (each to Maestro's grey-olive at its own
     median), so the neck meets.
   - AttackMelee r3 (`rider_clips_solve.py`, `F.cr_keyed`): C1 keys, faster raise, wind-up at 0.21 s with the hand
     right of the helmet (r2 put the hilt 7.3 cm into the helmet at 0.31 s), downswing over 0.2 s; keyed into
     **`work/rider_uv_v7e.blend`** (the master now). r4 (a mid-swing impact key) was tried and dropped.
   - Runtime `scripts/build_runtime.sh`: export (`export_wr.py`), prepare_actor_glb, LODs 12,838 / 6,418 / 2,281 / 734,
     shadow LODs tucked in, winding 0 inverted -> **`export/rob_wolf_raider.glb`** (sha256 18c666ee...); the prop
     `export/check/rider_scimitar_tex_v1.glb` (10ea55e7...) goes on joint `Sword`. Draft binding in
     `rise_of_baa/bindings_draft.yml` (">>> L3 wolf raider": scale 48.8, height 170, radius 60).
   - Texture: body 2K atlas 74.6 %, spread 1.15, stretch p90 1.21; head 1K 73.7 %, 1.16, 1.15. reduction_uv_audit:
     LOD0 0 faces off the charts; LOD2/3 162-168 body faces (far LODs: lod_repair_claude's pass is still to run).
   - Viewer `review/viewer/` (r3, scimitar attached, focuses rider head / sword arm / horn hand / wolf head / legs):
     check_viewer exit 0. Shots `review/shots/`, sheets in `review/orchestrator/` (vs_maestro, clip_<clip>,
     head_front_full / head_left_full, scimitar_grip_sheet).
   - Gates (`work/gates_r3b/`): grip_audit_gate PASS 8/8; rider gates: blade and hilt never in the trunk, legs,
     helmet or arms, blade never in the wolf, arms/hands in the wolf <= 0.46 cm, left fingers in the horn <= 1.1 cm,
     elbow rings >= 0.81, wrist >= 0.956; legs (v6) never inside the wolf, >= 0.95 cm; floor: every clip's lowest
     point 0.000, Death/Dead -0.007 (0.2 % of height); winding 0.
   - Shared run_gates (`gates.json`, `work/gates_r3b/run_gates/gates.md`): FAIL. Not applicable to a seated rider:
     rest sole height/tilt, foot yaw (the feet hang 1 m up), palm-thigh (the left hand holds the horn). Static rows
     (the same in every clip, from the hand build): hand stretch max 4.67/4.95 (limit 4.5), grip gap palm 7 mm /
     penetration 4.5 mm by its stricter surface test, elbow plane 6-14 deg; L elbow "hyperextension" 33-59 deg in
     every clip with flexion never positive: the L arm's frame reads mirrored (the renders show a normal elbow-out
     bend, `review/rider_v2/elbow_check.png`). Real and open, all in AttackMelee: rotation step 35 deg per 1/48 s
     (25), angular acceleration 56-71k deg/s2 (20k), forearm roll 125 (90), upper-arm roll 98 (60), blow peak 0.13 s
     before the impact, the hilt 0.9 cm into the right thigh as it returns to the carry (0.73 s); left arm into the
     body 4-18 mm in the gaits (the horn hand).

## Length gate (ORCHESTRATOR §4.2, N5), 2026-12-11

Measured before any modelling (`work/length_gate/measure.py`, `corridors.py`).

- Scale: SFT 35000 for all 35 xm1075 rows (`reference/hotn_mods/rise_of_baa_2.0/.../Data/Tables/SFT.txt`), so
  game units = px x 35000 / 65536 = px x 0.534.
- Opaque extent in the profile view (direction 2):

| Frames | Length px (units) | Height px (units) |
|---|---|---|
| stand `xm1075s?2` (8) | 339-367 (181-196) | 326-347 (174-185) |
| walk `xm1075w?2` (7), gallop, tail out | 383-465 (205-248) | 318-357 (170-191) |
| attack `xm1075a?2` (7), tail to blade tip | 396-501 (211-268) | 292-447 (156-239) |

- Front view (direction 0): 97-126 units wide. MonList: height 170, radius 60. MONSTERS.txt velocity 400.
- Side-on against a wall it pokes through by L/2 - radius: about 35 units standing, 64 at the gallop, 74 in the
  attack (the rule matches the Xeen mounted knight: 250-300 long at radius 57 gave 68-93, 60-86 measured).
- Where it spawns: Rise of Baa's density script (`zzzHOTN-PseudoSpawnMonster.lua`) spawns family 796 (Brute,
  Raider, Wolf Raider) beside goblins and picks tier C (798) 15 % of the time. Maps: oute3 New Sorpigal (outdoor),
  7out02 Harmondale (outdoor), and indoors 6d01 Goblinwatch (median corridor 1377, 11 % of the floor under 384),
  6d04 Hall of the Fire Lord (a quarter of it 256-wide corridors), 7d29 Castle Harmondale (12 % under 384).

**Decision (user, via the coordinator, 2026-12-11):** Maestro's size; the clipping is accepted (it clips only when
it turns sideways in narrow corridors). Go ahead on the N route.

## Route

- Masters' notes (reviewers r1-r3, coordinator): grade the wolf darker grey to charcoal in the paint, as Maestro
  has it; the left hand round the saddle horn may fuse in Smart Topology, so plan to split it; the hanging right
  fist touches the thigh in 00; Maestro's rider holds the scimitar in the right hand (a prop on a socket).
- Mesh: Meshy Smart Topology from `00_three_quarter` (uploads cleaned by `scripts/prep_uploads.py`: faint haze and
  specks out, RGB zeroed under alpha 0).
- Cost estimate: Smart Topology 5, body paint 4K 10, head paint 10, scimitar 5-15, one retry 10: about 40-50
  credits, under the coordinator's 60-credit report line.

## Smart Topology v1 (2026-12-11, `wolf_raider_st_v1`, 5 credits)

`meshy/wolf_raider_st_v1/model_urls_glb.glb`; `scripts/comp_wr.py` (pieces, `work/components_v0.json`,
`review/pieces_v0_*.png`): 7,789 vertices after welding, 55 pieces, 1.0 m long, 0.99 m tall.
- The rider is separate from the mount: torso, arms and head one piece (1,629 vertices), trousers another (1,142),
  helmet, pauldrons, chest disc, belt, anklets and hair strips their own pieces. The wolf (3,377) carries the front
  barding as raised shapes; the rear barding is its own piece on each flank. The saddle horn is its own piece.
- Hands: the left hand rests on the horn without fusing into it; the right hand hangs open beside the thigh, clear.
- Small pieces: the wolf's teeth (about 25 under 30 vertices at the muzzle), studs.
- Next: clean-up (teeth and studs kept as rigid pieces), the rig (mount on the MM9 WOLF skeleton, rider on a
  humanoid chain parented to the saddle), the scimitar prop on a right-hand socket, clips, UVs, paint (wolf graded
  to charcoal), head set.

## Prop and head masters (2026-12-11, Codex through `rise_of_baa/scripts/l1_codex.sh`)

- **Scimitar** (`references_hd/prop_scimitar/`, brief there): three views, tip up: `00_three_quarter`,
  `01_profile` (flat-on) and `02_edge`. The look is Maestro's (`maestro_scimitar_crops.png`, `scripts/scimitar_crops.py`):
  a narrow pale-steel blade whose curve grows toward the tip, and a dull gold hilt with a claw crossguard, a ringed grip
  and a claw-pronged pommel. `01_profile` came back with a faint alpha haze (55 % of the canvas at alpha 1-15).
  `prep_uploads.py` cleared it in `uploads/prop_scimitar/`.
- **Scimitar mesh:** Meshy Smart Topology `scimitar_st_v1` from `00` (5 credits). It has 2,162 vertices and 4,275
  triangles, and is 1.0 long. `scripts/scimitar_profile.py` writes `work/scimitar_profile.json`. In Meshy units:
  - pommel y -0.50 to -0.46;
  - grip y -0.46 to -0.34, centre (-0.0375, -0.400, 0), axis +Y, median radius 0.0114;
  - claw guard y -0.335 to -0.285, 0.17 wide;
  - blade from y -0.25, at most 0.004 thick.
- **Rider head turnaround** (`references_hd/head/`, brief there):
  - Four views: `00_front`, `01_three_quarter`, `02_profile` (faces image right) and `03_back`.
  - Shape follows the body masters; colours follow Maestro (`head_inputs/rider_heads_maestro.png`, `scripts/head_crops.py`).
  - The helmet is dull gold with Maestro's copper rope rim and crest band, not the masters' rivets.
  - The hair is black, with a teal cord at the nape.
  - The skin came back a lighter grey-taupe than Maestro's dusky grey-olive: darken it in the head grade.
- Credits so far: 10 (body and scimitar Smart Topology).

## Wolf rig v1 (2026-12-11, lane L3)

The wolf is on the MM9 WOLF skeleton with the MM9 wolf clips, the route of `mm9_wolf_claude`. The rider rides
along rigidly. No UVs, paint, rider rig or scimitar yet.

Rebuild: `scripts/B.sh run_wr.py groups clean interior fit rig clips` (one Blender run; `TACK_BONES` overrides the
tack bones, default `2:Bone35`), then `python3 scripts/gait_measure.py work/wolf_anim_v1_check.glb`,
`scripts/lowest_parts.py` and `scripts/pose_dims.py` on the same GLB, `scripts/summary_wr.py`. Source rig:
`mm9_wolf_claude/work/mm9_wolf_rig.blend`, opened read-only.

**Groups** (`work/groups_v1.json`, `scripts/groups_wr.py`, `review/groups_v1_*.png`):
- wolf body: piece 1, 3,377 vertices.
- wolf small, 20 pieces, 385 vertices: 15 teeth, 2 eyes (19, 46), 3 studs (43, 48, 52).
- tack, 2 pieces, 258 vertices: 24 is one saddle blanket and rear barding over both hind flanks; 2 is the saddle
  horn.
- rider, 32 pieces, 3,769 vertices: torso, arms and head (4), trousers, legs and feet (0), helmet, pauldrons,
  chest disc, belt, bracers, anklets, hair strips, tusks and beads.
- The final mesh keeps int attributes `piece` and `group` (0 body, 1 small, 2 tack, 3 rider).

**Clean-up** (`scripts/clean_wr.py`, `interior_regions_wr.py`, `review/interior_v1_*.png`):
- The body had an inner layer about 1 cm under the raised barding plates: 372 hidden faces, 11.9 % of its area.
  They sat under the haunch plates (181 faces), the shoulder plates (46 + 34) and the neck and chest (45 + 32).
- They are deleted, leaving the body at 3,279 vertices. No voxel remesh was needed.
- The rider pieces are untouched. The final mesh has 7,691 vertices and 14,439 triangles.

**Fit** (`scripts/fit_wr.py`, `work/fit_v1.json`, `review/fit_v1_*.png`):
- A global similarity is fitted by ICP on the wolf and applied to every piece: scale 3.6404, rotation 4.08°,
  translation (-0.080, 0.223, 0.075).
- Then a head ICP and the leg and tail chains posed into the MM9 bind, on the wolf body only. Small pieces and
  tack follow the nearest body vertex. The rider gets the global transform only.
- Bind size in MM9 units: the whole model is 1.48 wide, 3.50 long and 3.76 tall. The wolf alone is
  1.25 × 3.50 × 2.41; the MM9 wolf is 0.92 × 3.53 × 2.43.
- Wolf to MM9 mesh distance: mean 0.105, p90 0.198.
- After the floor pass, Standing measures 3.32 long, 1.48 wide and 3.69 tall (`work/pose_dims_v1.txt`).

**Weights** (`scripts/rig_wr.py`, `work/rig_v1.json`):
- The wolf body is weighted as in `rig_body.py` (diffuse 10, hinge 2).
- Teeth go to Bone28 or Bone30 by the mouth plane. Eyes and studs copy their nearest body vertex.
- The blanket is rigid on Bone33. The horn is rigid on Bone35 with the saddle and the rider's hand; its own vote
  was the neck (Bone26), which swings up to 56°.
- The rider is rigid on Bone35 and in the vertex group `RIDER` (1.0).
- Bone35 never turns against Bone33 in any MM9 clip, so saddle, blanket and rider move as one block.

**Clips** (`scripts/clips_wr.py`, `work/clips_v1.json`, 30 fps):
- Standing 2.0 s, Walking 0.9 s, Running 0.4 s (0.1 s loop cross-fade), Fidget 3.0 s, Hit 0.867 s,
  Death 1.467 s, Dead 1.0 s (Death's last pose).
- AttackMelee is 1.0 s and keeps the bite at 0.414 s.
- Skinning check: Blender against numpy, 4e-7.

**Floor:**
- The tail lifts first on Bone34: AttackMelee 30.7°, Hit 12.7°, Fidget 1°, Death and Dead 35° (the cap).
- Standing, Walking and Fidget are ground-looped; Running, AttackMelee and Hit are raised (up to 0.107); Death
  and Dead are grounded as a death.
- The wolf's lowest point is 0.000 in every clip. A paw is lowest in every living clip; in Dead it is the
  shoulder.
- `lowest_parts.py` on the GLB agrees. In Death and Dead the lowest point overall is the rider, 0.022 below the
  floor.

**Gait** (`work/gait_v1.txt`): the median stride is 2.02 for Walking and 4.23 for Running. The MM9 wolf has
1.96 and 4.18.

**Rider in the clips** (`review/rider_contact_v1.png`, `review/wolf_clips_v1.png`):
- The seat stays on the back. In Walking and Running the trouser contact opens at most 0.060 and 0.063, with no
  visible gap.
- The only new overlap there is the hanging right anklet touching the front-right shoulder (Bone16): 0.048 in
  Walking, 0.046 in Running.
- The tack sinks at most 0.024 in Walking and Running.
- The seat opens more in Fidget (0.10), AttackMelee (0.11) and Hit (0.13).
- In AttackMelee the wolf rears 34° at the hips and the rigid rider leans back with it.
- In Death the wolf rolls onto its side and the rider lies across its flank and the floor, at most 0.022 below
  the floor (`Bone35` vertices, the end of Death and all of Dead).

**Open issues:**
- The rider's right foot clips the wolf's shoulder slightly in the gaits.
- The rider needs its own rig: leaning against the wolf's rear in AttackMelee and Hit, a fall in Death and Dead.
- The deleted inner layer can show small holes if a plate rim lifts in a pose; none were seen in the clip
  renders.
- `mm9_wolf`'s fold fix (`refine_weights`) is not applied.
- Object names follow the reference pipeline: armature `MM9_Rig`, mesh `Body`.
- Files:
  - `work/wolf_rig_v1.blend` (bind, no actions)
  - `work/wolf_anim_v1.blend`
  - `work/wolf_anim_v1_check.glb` (check only, no materials)
  - `work/wolf_fit_v1.json` (summary)

## Rider rig v1 (2026-12-11, lane L3)

The goblin rider has its own humanoid rig inside `MM9_Rig`, so the model stays one skin. It has five-finger hands
and holds the scimitar in its right fist. The rider pose is constant in every wolf clip. The clip agent replaces
it with rider clips. Nothing is installed.

**Skeleton** (`scripts/rider_joints.py`, `rider_rig.py`):
- 85 joints in all: the wolf's 31 and 54 rider bones. The rider bones are `B_Rider`, 52 `B_*` bones with
  mm7_m246's names (pelvis, three spine bones, neck, head, clavicles, arms, five fingers with three joints each,
  legs to Toe0) and the socket `Sword`. There are no twist bones.
- `B_Rider` sits at the seat and is parented to `Bone35`, the bone under the saddle. `B_Pelvis` is its child.
  `Sword` hangs on `B_R_Hand`.
- Joints come from the rider mesh in its own seated pose (source-frame route), as the mean of two estimates: ring
  centres and landmarks. Shoulders and hips are mirrored about the midline and averaged.
- The Meshy mesh has no left foot: the left leg ends in the wolf's flank. `B_L_Foot` continues the left calf at the
  right calf's length, and the left toe mirrors the right one.
- Rest frames are cloned from the humanoid set as `build_rig.py` does (largest frame error 0.04°), so library clips
  can be retargeted by world-rotation copy. `scene['rig_offsets']` holds the offsets.
- Joint X-rays: `review/rider_v1/xray_joints_{front,right,left,top}.png`.

**Hands:**
- MPFB (CC0) relaxed hands are grafted on both arms, as `graft_hands.py` does.
- The old mitten hands were cut by geometry just past the wrist: 392 faces on the right and 557 on the left.
- The new hands are scaled ×1.88 (right) and ×1.91 (left) to the mesh's hand length of 0.308. The palms are
  13.6 and 13.8 cm wide. Each hand has 1,099 triangles.
- The stub is conformed into the forearm, and the hands are weighted per finger and blended into the arm over 3 cm.
- The rider has 7,092 triangles before the graft and 8,341 after. The whole body has 15,688. Nothing is reduced.
- MPFB is installed for Blender 5.2 and the snap Blender is now 5.3. `scripts/mpfb_load.py` loads it from the 5.2
  extension folder.

**Weights** (rider vertices only; `scripts/rider_weight_audit.py` checks them on the GLB):
- Torso, arms and head: bone heat on the trunk and arm bones. Trousers and legs: bone heat on the pelvis, `B_Spine`
  and leg bones.
- On the trousers, `B_Spine` keeps a share only on the waistband, ramped between the `B_Spine` and `B_Spine1`
  joints. Heat had put up to 0.73 of `B_Spine` on the seat; that weight is now on `B_Pelvis`.
- Helmet, eyes, tusks and the other small head pieces are rigid on `B_Head` (284 vertices at 1.0). The anklets
  are rigid on their calves (59 vertices at 1.0).
- The pauldrons copy the skin, with the arm share capped at 0.5 (measured maximum 0.50). The excess goes to the
  clavicle.
- The hair strips copy the skin with no arm weight (measured 0.0) and are smoothed 20 passes along their own edges.
  The chest disc, beads and belt copy the skin with no arm weight. The belt also has no thigh weight.
- The wolf's weights are untouched: no wolf vertex has a rider bone and no rider vertex has a wolf bone. There are at
  most four influences per vertex.
- The `RIDER` group and the `piece` and `group` attributes are kept.
- The mesh has no bracers, so there was nothing to make rigid on the forearms.

**Scimitar** (`scripts/rider_pose.py`, prop GLB by `scripts/make_prop_glb.py`):
- The Meshy sword is reduced from 4,273 to 1,200 triangles. The claw guard and the claw pommel still read clearly
  (`review/rider_v1/scimitar_*.png`).
- Origin at the grip centre, +Y along the grip toward the tip, +X toward the convex cutting edge.
- Scale ×2.75 from Meshy units, so the sword is 2.754 long: 0.274 behind the grip centre and 2.480 in front of it.
  Maestro gives 2.68 to 2.86 (side view: 269 px against the rider; front view: 172 px; about 0.0104 units per px).
- The grip is 0.33 long with a radius of 3.1 cm (the gate measures 3.26 cm). The grafted palm is 13.6 cm wide, so
  the grip is 2.43 palm widths long; the target was at least 1.15.
- Object `Scimitar` with material `scimitar`, parented to the `Sword` bone.
- `export/check/rider_v1_scimitar.glb` follows `split_attachment.py`: one node `Sword` holding mesh `Scimitar`, in
  joint space through the `Sword` inverse bind. Round trip error 7e-7.

**Carry pose** (`scripts/rider_solve.py` solves it offline on the skinned GLB; `rider_pose.py` applies it):
- The trunk leans forward 4° on each spine bone, and the neck and head tilt back 6° each to keep the face level.
- Right arm: the fist is front-right of the belly at waist height.
  - The blade points forward and up at 37°, edge forward and down, as in Maestro's side view.
  - The brief said "upright"; I followed Maestro, which is the look authority.
  - Forearm twist 34.5°, wrist swing 1.4°.
- Right fist: solved per finger round the fixed handle with real skin (linear blend skinning of the grafted
  vertices) and the gate's own handle radius.
  - Index, middle and ring wrap 119°, 136° and 128°. The short MPFB little finger wraps 54° and is tucked.
  - The thumb crosses over the index, 1.3 cm from the index's outer line.
- Left hand: on the saddle horn at (0.20, -0.31, 2.08).
  - The clavicle comes 8° forward so the forearm clears the trunk. Forearm twist -39.5°.
  - The horn is an open shell (35 boundary edges), so its inside is taken from the nearest face's side. The palm is
    placed by marching along the palm normal to the real surface.
  - Index and middle hook round the horn (189° and 125°). Ring and little rest on its front (58° and 38°). The thumb
    lies behind it.
- The rider bones are keyed at the first and last frame of all eight wolf actions. Applied against the solve, the
  error is 0.0.

**Gates** (`scripts/rider_gates.py`, `work/rider_gates_v1.json`, `work/rider_grip_v1.json`):
- `grip_audit_gate.py --side R` passes on all eight clips with 0 failing frames:

  | Clips | Frames |
  |---|---|
  | AttackMelee | 49 |
  | Dead | 49 |
  | Death | 71 |
  | Fidget | 145 |
  | Hit | 43 |
  | Running | 20 |
  | Standing | 97 |
  | Walking | 44 |

  Every frame has the same numbers, because the rider pose is constant:

  | Measure | Value | Limit |
  |---|---|---|
  | channel offset | 0.20 cm | 2 cm |
  | channel angle | 1.6° | 40° |
  | depth | -3.49 cm | ≤ 0 |
  | sink | 0.42 cm | 0.8 cm |
  | handle radius R | 3.26 cm | |
  | wrap index / middle / ring / little | 119° / 136° / 128° / 54° | index to ring ≥ 100° |
  | gap index / middle / ring / little | 0.07 / 0.12 / 0.08 / 0.20 cm | 0.6 cm (little 1.0) |
  | thumb | 0.15 cm | 0.8 cm |

  Death and Dead did not need the "let go" exception.
- Contacts in the carry pose (Standing 0 s):
  - Blade, hilt and both forearms and hands are not inside the trunk, the legs, the helmet or the other arm
    (0 vertices).
  - The left fingers touch the horn: 11 vertices up to 0.38 cm inside it. The left palm is not inside it.
- Contacts against the wolf in every clip (10 fps):
  - The blade never enters the wolf.
  - In Hit at 0.6 s the left fingers are 3.4 cm inside the wolf's neck (`Bone26`). The cause is the horn itself: it
    is rigid on `Bone35` and goes 4.9 cm into the rising neck.
  - Small touches: AttackMelee 0.75 cm (three fingertip vertices), Walking 0.34 cm.
- Arm and hand gate:
  - Wrist rings keep their size (median ratio 1.01 left, 1.00 right), so there is no candy wrap.
  - The elbows narrow to 0.86 (left) and 0.98 (right).
  - Edge stretch p1 to p99: 0.58 to 1.52 left, 0.71 to 1.33 right.
  - No finger passes through another. The left index and middle touch side by side (0.58 cm capsule overlap).

**Close-ups I looked at** (`review/rider_v1/`):
- `handR_{front,back,palm,radial}`: the grip lies across the finger roots. Index, middle and ring close round it,
  the little finger tucks under, and the thumb crosses over the index. Nothing pokes through the handle.
- `handL_*`, `handL_*_bare` (rider and horn only): the palm rests on the top and back of the horn. The index and
  middle fingertips curl under its front, and the ring and little fingers lie on its front face. Nothing sinks.
- `carry_*`: the pose reads as Maestro's views 0 and 2.
- The band behind the hand in some close-ups is the forearm cut by the crop sphere, not geometry.
- Offline previews with the same per-finger colours are in `review/rider_v1/preview/`.

**Open issues:**
- In Hit the saddle horn sinks 4.9 cm into the wolf's neck, and the left hand goes with it. This is the tack's
  weighting on `Bone35`, from the wolf rig; the rider clip for Hit can also lift the hand.
- The left ring and little fingers rest on the horn rather than closing round it, and the right little finger is
  short (MPFB proportions on a goblin palm).
- The blade elevation (37°, from Maestro) differs from the brief's "upright".
- The left foot is extrapolated: the mesh has none.
- `B_Spine1` sits in the gap between the belt and the torso skin.
- The right thumb bones are named `B_R_Finger0.001` and `.002`, as in the humanoid set and mm7_m246. Keep the names
  for retargeting.
- The rider pose is a placeholder in the wolf clips until the clip agent replaces it.

**Files:**
- `work/rider_rig_v1.blend` (rig, prop, all eight actions with the rider pose) and `work/rider_rig_v1.json`
  (joints, graft, weights and their audit, scimitar, prop transform, pose, gates).
- `work/rider_solve_v1.json`: the pose as per-bone deltas.
- `export/check/rider_v1_check.glb` and `export/check/rider_v1_scimitar.glb`.
- Scripts:
  - `scripts/run_rider.py` runs the Blender stages: mpfb, source, prep, rig, pose, shots.
  - `scripts/rider_solve.py` is the offline pose solve.
  - `work/post_rider.sh` runs the prop GLB, the gates, the report and the weight audit.

## Audit lane F1 (2026-12-12): stopped half done

Work in `work/f1/` (not in export/, nothing installed). State, candidates and the next commands: `rise_of_baa/handoff_20261212/F1.md`.
