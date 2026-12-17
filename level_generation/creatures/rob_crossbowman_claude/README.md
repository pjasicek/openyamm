# rob_crossbowman: Crossbowman, Veteran Crossbowman and Marksman of Baa (Rise of Baa monsters 706-708, Maestro xm1004 / xm1005 / xm1006)

## F5 after the release

The tunic is clean under the quiver and the mail follows the edge of the pad. Retains the F2 fall. After the
paint and LOD1 pass, run scripts/quiver_parts.py on work/audit_uv.glb, then scripts/tunic_uv.py. The last
ten elongated faces now sample clean cloth. The rebuilt export matches work/xb6.glb. See work/xb6.uv and
work/xb6.lod.

Source 2c786b43. Runtime 9a72fadf.
Winding and desktop and Android textures checked. Active actor validation refused no models.
The viewer passed all 24 switches. The composite viewer passed. Logs under
`rob_wraith_claude/work/install_batch.RtEoKGnU/` in the creatures directory.

Earlier build notes refer to their individual revisions.

## Crossbow build 2026-12-11 (lane L6b, "helmets + crossbow")

Installed 2026-12-11 on the coordinator's "install rob_crossbowman" (`rise_of_baa/scripts/l6_install.sh` with the
crossbow, helm_a/b/c, shield_b, pltop_l_c and pltop_r_c into `assets_source/engine/models/`; actor-model validation of
every world: 1381 descriptors, 0 refused). 0 Meshy credits. Normal-map cook sidecar
`assets_source/engine/models/rob_crossbowman.cook.yml` (rob_normal_sidecars.py keys; the attachments have no normal maps),
body re-cooked with it.
Installed sha256: body `rob_crossbowman.glb` 44975de9b94e77a3…, crossbow efa1f48c…, helm_a 94ed7184…, helm_b 955e336d…,
helm_c a4dd46a0…, shield_b 7b78a01e…, pltop_l_c e2947de5…, pltop_r_c df4ca61a….
Scripts in `scripts/xb_*`; work in `work/l6b/`; the previous candidate is `work/before/rob_crossbowman_pre_xb.glb`
(bfeb9340…).

- **Body** `export/rob_crossbowman.glb`: clips rebuilt, the old horned helmet (head pieces 7, 5, 18, 14) and the bow
  string removed on every tier, the quiver hidden on B and C (`xb_hide.py`, transparent split primitives).
- **Clips** (`xb_build.sh`): `xb_clips.py` retargets "2Hand Crossbow" Idle, Walk, RunForward, Attack1, GetHitF1,
  Death1 to Standing, Walking, Running, Attack, Hit, Death; Dead holds Death's last pose; Fidget is the base's. Floor by
  the soles (Death by every solid vertex), left wrist kept within 90 deg of rest, right wrist within 25 deg in Death.
  Right thumb re-solved round the crossbow grip. Left support hand (fix round 2026-12-11): a first lock
  (`support_hand_rob.py`) shows where the clip's hand lands round the tiller; `xb_roll.py` turns the hand about its
  handle line so the palm lies under the stock; `xb_lgrip.py` fits the fingers to the octagonal tiller (curled under and
  round the far side, thumb along the near side, `work/l6b/fist_L_grip.json`); a second lock holds that hand;
  `xb_twist.py` rekeys the forearm twist bone from the final hand. (`xb_indexfix.py` is no longer used.)
  The bolt leaves at 0.567 s (the release frame).
- **Crossbow** `export/rob_crossbowman_crossbow.glb` (`xb_crossbow.py`, 864 tris, procedural; L1's Codex masters were
  refused by moderation). One prop for all tiers. No bolt case: B and C hide the quiver, A keeps it.
- **Helmets** `helm_a/b/c` on B_Head, painted from L1's masters (`xb_proj.py`). **C's plates** `pltop_l_c`/`pltop_r_c`
  on the clavicles (`xb_plates.py`, fix round 2026-12-11, after Maestro xm1006): broad, flat pauldrons of two lames
  each, straight out from the neck over the shoulder, the outer edge pointed and swept up, the front and back rims
  flared. The earlier deltoid domes on the upper arms (`pldr_*`, read blobby) are gone. **B's kite shield**
  `shield_b` on B_Spine2 (`xb_shield.py`, stand-in paint: blue border, white field, blue griffin as Maestro xm1005,
  the strap that crossed the griffin in the tier B master filled in from its edges).
- The B/C nose speck in the helmet renders was Blender drawing the `M154_Shadow` mesh over the face, not paint.
- C's pads: the body's grey fur pads (tunic piece 4) are painted as mail in C's own textures, LOD0-3
  (`xb_padpaint.py`: the coif's mail tiled at the coif's ring size, region mask cleared there; painted plain steel they
  read as a white-grey cape from behind). The plates cover their top.
- Binding: `rise_of_baa/bindings_draft.yml` L6 block (`xb_binding.py`): attachments per tier, impact 0.567, stride
  1.426, run stride 2.905 (`xb_stride.py`).
- Rebuild: `bash scripts/xb_build.sh work/l6b/clips_final.glb`, then `bash scripts/xb_round.sh <T>` (finish, grip
  and head sheets, shield close-up); after a plate change `bash scripts/xb_plates_round.sh <T>` (parts, Blender UVs,
  round).

**Gates (final export sha256 44975de9…, fix round 2026-12-11):**
- Grip gate PASS on both hands: R 8/8 clips; L on the five holding clips (Death lets go, Fidget is the base's
  one-handed carry), wraps index 103-104, middle 115, ring 114 deg, sink at most 0.14 cm.
- Hands in the tiller (`xb_handclear.py`): at most 0.12 cm. Quaternion flips: 0.
- Parts against the body (`xb_partgate.py`, every clip at 30 fps; the plates seen from their own axis): helmets,
  plates and shield PASS, 0.0 cm.
- Winding: all attachments positive (plates' normals agree 0.998). check_viewer exit 0.

**Sheets:** `review/vs_maestro_{a,b,c}.png`, `review/shots_sheet_<t>.png`, `review/shots_head_<t>.png`,
`review/grip_xb/grip_R.png`, `grip_L.png` (16 panels each; the left one in the crossbow's frame, `xb_grip_l_sheet.sh`),
`grip_L_hand.png` (the left hand in its own frame), `review/grip_xb/head_{a,b,c}.png`, `review/shield/shield_b_close.png`.

**Open:**
- No bolt case. Maestro B and C wear a red one on the hip; `xb_boltcase.py` builds one and gates it, and every place on
  the right hip fails on an arm or the thigh (3.2-3.9 cm; its docstring). A case would need a strap and its own swing.
- The shield's griffin is a stand-in from the tier B master (the strap's gap filled from its edges; the tongue is lost).
- Maestro stands with the crossbow hanging at his side. Ours is the set's two-handed ready idle.
- In Blender renders of `work/l6b/view3` the quiver still shows on B and C, because the importer takes the default
  material. The engine and the viewer hide it.
- After `rob_review_viewer.py crossbowman` (as `l6_install.sh` runs it) run `scripts/xb_viewer_extra.py installed`:
  the shared viewer attaches only the crossbow.
- `rise_of_baa/scripts/l6_bindings.py crossbowman` rebuilds the block from the base (bow, base strides): run
  `scripts/xb_binding.py` after it.
- The earlier HOLD handoff is kept in `work/handoff_hold_20261211.md`.

Lane L6 of the Rise of Baa asset job (rise_of_baa/ORCHESTRATOR.md §4.4, R route). Installed 2026-12-11 on the coordinator's word: assets_source/engine/models/rob_crossbowman.glb, assets_source/engine/models/rob_crossbowman_crossbow.glb, assets_source/engine/models/rob_crossbowman_helm_a.glb, assets_source/engine/models/rob_crossbowman_helm_b.glb, assets_source/engine/models/rob_crossbowman_helm_c.glb, assets_source/engine/models/rob_crossbowman_shield_b.glb, assets_source/engine/models/rob_crossbowman_pltop_l_c.glb, assets_source/engine/models/rob_crossbowman_pltop_r_c.glb (rob_crossbowman.glb sha256 44975de9b94e77a3...).

## Route

- Base: mm7_m154 (MM7 Archer): mesh, skin, sockets and LODs kept; clips rebuilt from the humanoid set's "2Hand Crossbow"; the bow, the horned helmet and the string removed, the quiver hidden on B and C (crossbow build above).
- New body layout: claude_shared/uv_atlas.py (PartUV, seam pass, sparrow), whole LOD0 at 2048, head 1.5x (texpass.json); masters from L1 (requests/masters_<t>/, alpha < 16 cleared before upload).
- Meshy retexture per tier (meshy-7, original UV, PBR, 4K, multiview): retexture_body_a_v1, retexture_body_b_v1, retexture_body_c_v1 (30 credits).
- Paint: three tiers, one 4K paint each; eyes painted (pieces 12, 15), steel graded per tier (steel.txt).
- Head set (1K, its own primitive per LOD and material per tier): level_generation/creatures/rise_of_baa/scripts/l6_head_split.py, own layout (texpass_head.json, work/uv_head1.npz, locked), head masters from L1 (requests/head_masters_<t>/), Meshy head retexture per tier (retexture_head_a_v1, retexture_head_b_v1, retexture_head_c_v1), level_generation/creatures/rise_of_baa/scripts/l6_compose_head.py (skin matched to the body paint's own skin on the face, Lab or luminance; head_split.json lists the body regions allowed on the head), l6_head_paint.sh; the body base colour drops to 1K.
- Grip: scripts/xb_build.sh: right fist on the crossbow grip (thumb re-solved), left support hand under the tiller (xb_roll.py, xb_lgrip.py, support_hand_rob.py, xb_twist.py). grip_audit_gate: right PASS in 8/8 clips, left in the five holding clips.
- Pipeline: level_generation/creatures/rise_of_baa/scripts/l6_repaint.sh (compose 4K -> 2K, chart levelling, skin smoothing, optional eyes and steel grade, regions and ramps, build, viewer, shots); far LODs by l6_lod.sh (repair.py, fix_variant_maps.py --all); gates by l6_gates.sh and l6_gates_base.sh.

## Numbers

- Triangles LOD0-3: 8,383 / 4,191 / 2,094 / 1,042.
- Body layout (1024 px): atlas 56.1 %, stretch p90 1.2, fragments 0.1 %.
- Head layout (1024 px): atlas 71.0 %, stretch p90 1.19, fragments 0.0 %.
- Meshy credits: 60 (body and head retextures).
- Value against Maestro (maestro / ours, target 0.9-1.1): a 1.09, b 0.91, c 0.92.
- WINDING rob_crossbowman.glb inverted closed parts: 0
- Shared gates against the base run: R fails 984, base fails 985, R fails not matched by the base: 19.
- Review gates: review/gates/final/ (winding, texq, lod_check, reduction_uv, shared, check, check_viewer).

## Review

- Viewer: http://127.0.0.1:8912/level_generation/creatures/rob_crossbowman_claude/review/viewer/
- Sheets: review/shots_sheet_<t>.png, review/shots_head_<t>.png, review/paint/head_zoom_<t>.png, review/vs_maestro_<t>.png; grip: review/gates/grip/.

## Open

- Maestro holds the crossbow hanging at his side; ours holds it in the set's two-handed ready idle (accepted). No bolt case on B and C (skip accepted: an arm or the thigh meets it).
- Tier A's head masters were graded to the light skin of its corrected body masters (scripts/head_skin_grade.py, references_hd/head/clean/) before upload.
- Body atlas 56 %, as the recruit (unused face charts); no repack (coordinator 2026-12-11).
- The mail coif pattern is noisy.
- Installed with its head set and grip fix (2026-12-11); the pre-heads export is work/before/rob_crossbowman_pre_heads.glb.

## F2 installation on 2026-12-12

Installed 8391670d over 44975de9. The shield settles on the back and the crossbow comes down to the floor.
All three tiers pass corpse_check with zero pose change at the transition. The shield uses Socket_Shield under B_Spine2. Left wrist motion and the pre-existing low front coverage of the left grip remain unchanged.
Winding clean on both copies. Desktop and Android textures checked. Actor validation refused no models.
The viewer switched 24 times with no failures. Composite viewer passed. Logs in
rob_crimson_lord_claude/work/install_batch.o1fFyJTC/.
