# rob_prophet: Prophet of Baa (Rise of Baa monsters 693, 697-699, Maestro xm1021)

## Distant cuff and normal maps after the release

The v6 bracers retain their paint and the left cuff stays convex at LOD3. Apply scripts/bracer_lod3.py to
work/pre_normal/rob_prophet.glb (28ca2493). The four corners of the left cuff plate now use the same twist
blend and form a 1.4 mm thick plate. Colour and shadow stayed convex for 1,378 samples per mesh at 96 Hz
across 10 clips. Maximum movement from v6 was 0.891 mm at rest and 1.212 mm over the clips. UVs, textures,
indices, other meshes and animation channels are unchanged. The halo is unchanged. Normal maps use full
resolution on desktop, half resolution on Android and a relief target of 0.25 (limit 3).

Source 3f8f4fdd. Runtime 2bbd647e.
Winding and desktop and Android textures checked. Active actor validation refused no models.
The viewer passed all 10 switches. The composite viewer passed. Logs under
`rob_wraith_claude/work/install_batch.RtEoKGnU/` in the creatures directory.

Earlier build notes refer to their individual revisions.

Lane L6 of the Rise of Baa asset job (rise_of_baa/ORCHESTRATOR.md §4.4, R route). Installed 2026-12-11 on the coordinator's word: assets_source/engine/models/rob_prophet.glb, assets_source/engine/models/rob_prophet_halo.glb (rob_prophet.glb sha256 aee8d448156c8012...).

## Route

- Base: mm7_m174 (MM7 Cleric Sun): sun crown cut from every mesh (scripts/cut_crown.py v2: shadow LODs take their colour LOD's cut), skin, sockets, clips and LODs kept.
- New body layout: claude_shared/uv_atlas.py (PartUV, seam pass, sparrow), whole LOD0 at 2048, head 1.5x (texpass.json); masters from L1 (requests/masters_<t>/, alpha < 16 cleared before upload).
- Meshy retexture per tier (meshy-7, original UV, PBR, 4K, multiview): retexture_body_a_v1 (10 credits).
- Paint: one tier: red-orange star robe, gold feather capelet and stole, laurel; the robe ramp excludes the arm, hand and head bones (exclude_bones) so the bare arms keep skin colour. Halo: export/rob_prophet_halo.glb (scripts/build_halo.py), a 64-segment disc 0.155 m in radius on B_Head, 15 mm behind the skull, 1K texture from the front master's halo (six-fold, folded), no emission (an emissive version washed it out).
- Head set (1K, its own primitive per LOD and material per tier): level_generation/creatures/rise_of_baa/scripts/l6_head_split.py, own layout (texpass_head.json, work/uv_head1.npz, locked), head masters from L1 (requests/head_masters_<t>/), Meshy head retexture per tier (retexture_head_a_v1), level_generation/creatures/rise_of_baa/scripts/l6_compose_head.py (skin matched to the body paint's own skin on the face, Lab or luminance; head_split.json lists the body regions allowed on the head), l6_head_paint.sh; the body base colour drops to 1K.
- Pipeline: level_generation/creatures/rise_of_baa/scripts/l6_repaint.sh (compose 4K -> 2K, chart levelling, skin smoothing, optional eyes and steel grade, regions and ramps, build, viewer, shots); far LODs by l6_lod.sh (repair.py, fix_variant_maps.py --all); gates by l6_gates.sh and l6_gates_base.sh.

## Numbers

- Triangles LOD0-3: 5,195 / 2,776 / 1,559 / 829.
- Body layout (1024 px): atlas 72.3 %, stretch p90 1.19, fragments 0.0 %.
- Head layout (1024 px): atlas 68.2 %, stretch p90 1.09, fragments 0.0 %.
- Meshy credits: 20 (body and head retextures).
- Value against Maestro (maestro / ours, target 0.9-1.1): a 0.97.
- WINDING rob_prophet.glb inverted closed parts: 0
- Shared gates against the base run: R fails 1082, base fails 1080, R fails not matched by the base: 2.
- Review gates: review/gates/final/ (winding, texq, lod_check, reduction_uv, shared, check, check_viewer).

## Review

- Viewer: http://127.0.0.1:8912/level_generation/creatures/rob_prophet_claude/review/viewer/
- Sheets: review/shots_sheet_<t>.png, review/shots_head_<t>.png, review/paint/head_zoom_<t>.png, review/vs_maestro_<t>.png; grip: review/gates/grip/.

## Open

- Maestro's prophet wears no gold face mask (bare face, curls, laurel, halo): the face paint lies on the base's face, whose shape is the mask's; the eyes stare a little and a faint line runs down the chin (both in the head paint).
- Eye touch (coordinator 2026-12-11: tone the sclera down to the Servant's value, at most one try): the sclera already measures darker than the Servant's (head texture value 0.55 against 0.73-0.82, rendered 0.66 against 0.83). The one try, an eyelid shadow over the top of the eye shells (l6_head_touch.py lid_shadow), left the render unchanged (0.654 against 0.656): the visible eyes are painted on the face, not on the eye shells. Installed without a touch (scripts/head_touch.json keeps the tried op).
- Hair is painted on the base's smooth skull (no curl geometry).
- The head split makes the neck a material border the decimator keeps, so the far-LOD repair chose r30_16: LOD2 1,297 -> 1,559 and LOD3 647 -> 829 triangles (the only gate change the head set caused). Accepted (coordinator 2026-12-11).
- Monster 696 in the brief is Harbinger C (Xm1017) in the MonList; the draft binds 693, 697-699.
- Installed with its head set (2026-12-11); the pre-heads export is work/before/rob_prophet_pre_heads.glb.

## Wrist cuff painted as a gold bracer (2026-12-12, lane rob_fix_fa; installed)

- **Fault.** mm7_m174's bracer geometry was painted as skin: a cuff cylinder at each wrist plus a narrower stepped
  ring down to the hand. It read as a grafted forearm piece, the same fault the user reported on the Fallen Angel.
  The user's call: "I would be fine if we made it a 'bracer' to hide it".
- **Route.** Bracer paint, not a deflate: the costume already has a gold capelet and stole, and the forearms stay
  bare above the bracer. The method is in `rob_fallen_angel_claude/README.md` ("Forearm graft fix") and the command
  is `rob_fallen_angel_claude/scripts/prophet_bracer.sh v6 0.75 1.25`.
  - The base colour is gold (205,150,40), with darker trim (140,92,22) at the elbow end and at the hand join, over
    t 0.75..1.25 of each forearm: the whole cuff assembly down to the hand, 10912 texels in all.
  - Metal/rough is set to metal 0.85, rough 0.4.
  - The region mask's G channel is set on 11230 texels: the capelet's gold region, so every tier gives the bracer
    the capelet's ramp.
  - v4 (t1 1.045) left the stepped ring as skin, and the orchestrator rejected it.
- **Far LODs.** `lod_repair_claude/scripts/fix_variant_maps.py --all --param
  lod_repair_claude/work/rob_prophet_20261211_183656/rob_prophet/r30_16.built.glb` carried the change to the LOD2
  and LOD3 base colour and mask.
- **Candidate** `work/forearm_fix/rob_prophet_bracer_v6.glb` (sha256 `28ca2493cb9c…`): winding 0 inverted closed
  parts. Geometry, UVs, skin and clips are unchanged.
- **Sheets.**
  - `rob_fallen_angel_claude/review/forearm_fix/prophet/v6_sheet.png` (before/after, ramps applied as the engine
    does);
  - `v6_clay.png`.
- **Installed** 2026-12-12 (orchestrator: "install rob_prophet v6") with
  `rob_fallen_angel_claude/scripts/install_prophet_bracer.sh`. The old export is kept in
  `work/forearm_fix/before_fix/`.
  - Model: sha256 `28ca2493cb9c5787…` in `export/` and `assets_source/engine/models/rob_prophet.glb`; the desktop
    cook ran in install_model.py.
  - Review viewer rebuilt from the engine copy: `check_viewer` 10 switched, 0 failed; `check_composite` exit 0.
  - Android: `--profile android --only engine/models/rob_prophet.glb` cooked 9 textures. The 9 Android textures of
    the old model, matched by source PNG hash with `rob_fallen_angel_claude/scripts/stale_textures_of.py`, were
    removed. `--verify` lists nothing of this model; its remaining problems belong to other lanes' installs in
    progress.
  - Actor validation: the first run failed on another session's work in progress (`could not load base game data`:
    advanced_classes layer, Barbarian trait `{bar_damage_per_point}`). The retry passed: 1382 descriptors,
    0 refused.
