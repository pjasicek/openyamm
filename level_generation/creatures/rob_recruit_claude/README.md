# rob_recruit: Recruit, Footman and Militia of Baa (Rise of Baa monsters 700-702, Maestro xm1059 / xm1058 / xm1060)

## F5 installation on 2026-12-12

Installed 5a2fd894 over df81905c. The scabbard now reads as leather and steel, and B has clean skin below the harness.
Run bash work/f5.sh. This repeats the F4 split after painting the sheath, chest and trousers, keeps the F4 shadows and fits the LOD1 texture coordinates. Body and head flags 225 + 7 to zero. LOD1 mean error 6.8 to 6.0. All 1,710 channels, 8 meshes and skin bindings preserved apart from LOD1 texture coordinates and the necessary vertex splits. Proof under fix_F5v2. The sleeve loops now stay hidden at all levels on A and C. Whole-part selection adds 62 faces to the hidden set at LOD1 and 2 at LOD3. Every triangle attribute still matches the pre-split build.
Winding clean on both copies. Desktop and Android textures checked. Actor validation refused no models.
The viewer switched 30 times with no failures. Composite viewer passed. Logs in
rob_recruit_claude/work/install_batch.pQanspp8/.

Earlier build notes below describe their individual revisions.

Lane L6 of the Rise of Baa asset job (rise_of_baa/ORCHESTRATOR.md §4.4, R route). Installed 2026-12-11 on the coordinator's word: assets_source/engine/models/rob_recruit.glb (rob_recruit.glb sha256 411fc7e36347b124...).

## Route

- Base: mm7_m226 (MM7 Fighter Leather): mesh, skin, sockets, clips, LODs and the curved sword kept.
- New body layout: claude_shared/uv_atlas.py (PartUV, seam pass, sparrow), whole LOD0 at 2048, head 1.5x (texpass.json); masters from L1 (requests/masters_<t>/, alpha < 16 cleared before upload).
- Meshy retexture per tier (meshy-7, original UV, PBR, 4K, multiview): retexture_body_a_v1, retexture_body_b_v1, retexture_body_c_v1 (30 credits).
- Paint: three tiers, one 4K paint each: A leather vest and blond ponytail, B bare chest with a harness and studded sleeves, C steel helmet, pauldrons and leg plates; skin ramped from the masters (master_value 0.68 / 0.6 / 0.72), eyes painted (pieces 54, 61), steel graded.
- Head set (1K, its own primitive per LOD and material per tier): level_generation/creatures/rise_of_baa/scripts/l6_head_split.py, own layout (texpass_head.json, work/uv_head1.npz, locked), head masters from L1 (requests/head_masters_<t>/), Meshy head retexture per tier (retexture_head_a_v1, retexture_head_b_v1, retexture_head_c_v1), level_generation/creatures/rise_of_baa/scripts/l6_compose_head.py (skin matched to the body paint's own skin on the face, Lab or luminance; head_split.json lists the body regions allowed on the head), l6_head_paint.sh; the body base colour drops to 1K.
- Grip: the base sword grip, unchanged. grip_audit_gate: the thumb is 0.83 cm off against a 0.8 limit; it reads right on the sheet and the coordinator accepted it.
- Pipeline: level_generation/creatures/rise_of_baa/scripts/l6_repaint.sh (compose 4K -> 2K, chart levelling, skin smoothing, optional eyes and steel grade, regions and ramps, build, viewer, shots); far LODs by l6_lod.sh (repair.py, fix_variant_maps.py --all); gates by l6_gates.sh and l6_gates_base.sh.

## Numbers

- Triangles LOD0-3: 8,233 / 4,096 / 2,056 / 1,016.
- Body layout (1024 px): atlas 56.4 %, stretch p90 1.21, fragments 0.9 %.
- Head layout (1024 px): atlas 72.4 %, stretch p90 1.16, fragments 0.0 %.
- Meshy credits: 60 (body and head retextures).
- Value against Maestro (maestro / ours, target 0.9-1.1): a 0.93, b 0.92, c 1.03.
- WINDING rob_recruit.glb inverted closed parts: 0
- Shared gates against the base run: R fails 1402, base fails 1401, R fails not matched by the base: 3.
- Review gates: review/gates/final/ (winding, texq, lod_check, reduction_uv, shared, check, check_viewer).

## Review

- Viewer: http://127.0.0.1:8912/level_generation/creatures/rob_recruit_claude/review/viewer/
- Sheets: review/shots_sheet_<t>.png, review/shots_head_<t>.png, review/paint/head_zoom_<t>.png, review/vs_maestro_<t>.png; grip: review/gates/grip/.

## Open

- Accepted departure (coordinator 2026-12-11): C keeps the base's open helmet, now painted by its head set; Maestro's C has a closed face plate.
- Body atlas 56 %: the body layout gave the face extra density, and those charts are unused now that the head has its own set. No repack (coordinator 2026-12-11: a resample of the existing paint adds no detail).
- Installed with its head set (2026-12-11); the pre-heads export is work/before/rob_recruit_pre_heads.glb.

## Audit fix F4 (2026-12-12): fringe strands and sleeve lacing

Close-up audit (`../rise_of_baa/audit_20261212/recruit/REVIEW.md` rows 1-2). A post-step on the finished export, so
no LOD rebuild: `claude_shared/drop_parts.py` with `scripts/f4_parts.json` and `--repaint 0.012`:

- The base's two fringe-strand cards in front of the face (head primitive, 28 and 29 triangles) are dropped on every
  tier and LOD (LOD1-3 faces found by their distance to the LOD0 strands). The shadow meshes keep them
  (`--keep-shadows`): dropping them there moved the shadow chain's LOD2 ratio from 0.2497 to 0.2510, a gate FAIL.
- The laced-sleeve loops (four islands down each outer upper arm and one above each bracer, 322 triangles) move to
  their own primitive that tiers A and C draw with a copy of their material that draws nothing (alpha 0, MASK); B
  keeps them as part of its studded sleeves. Shadow meshes keep them.
- The paint under the loops (Meshy painted their shadow and colour onto the arm under them) is clone-filled in A's
  and C's maps at every LOD (`claude_shared/clone_fill.py`): each patch of texels within 12 mm of a loop takes the
  texels a fixed UV shift away in the same chart and the same region-mask label (skin from skin), all four maps
  together; patches with no clean shift (small far-LOD charts) take the nearest same-label texel.

Order: an export rebuilt by `l6_repaint.sh`/`l6_lod.sh` needs this step again (`work/f4/rob_recruit_export_before_f4.glb`
→ `work/f4/rob_recruit_f4.glb` = `export/rob_recruit.glb`; report `work/f4/drop_report.json`). Proof:
`../rise_of_baa/audit_20261212/recruit/fix_f4/`.

Gates (`work/f4/gates.log`, comparison `work/f4/gates_vs_pre_f4.txt` against
`review/gates/final_pre_f4/`): winding, texture quality, LOD check and reduction UV rc 0, check_viewer rc 0; the shared
gates 1402 FAIL against 1402 before F4, no new FAIL (the 16 changed rows are the new loop primitive's own PASS rows).
Export sha256 df81905c1b15c9ac... The F5 sheath and chest pass starts from this model.

## F4 installation on 2026-12-12

Installed df81905c over 411fc7e3. Removed dangling fringe on all tiers. Only B keeps the raised sleeve loops.
All 1,402 inherited failures match the base. The viewer now respects the hidden sleeve geometry when baking a variant. The sheath and chest paint still need attention.
Winding clean on both copies. Desktop and Android textures checked. Actor validation refused no models.
The viewer switched 30 times with no failures. Composite viewer passed. Logs in
rob_crimson_lord_claude/work/install_batch.o1fFyJTC/.
