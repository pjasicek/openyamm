# rob_devotee: Devotee / Worshipper of Baa (Rise of Baa monsters 686-688, Maestro xm1019)

## F1, F2 and F5 installation on 2026-12-12

Installed e83d8fe8 over 29c601d6. Both hands hold the staff in Attack. The robe settles over the legs and the staff rests beside the body.
The paint step produced work/corpse_fix/before.glb. From there run bash scripts/finish_audit.sh solve, or omit solve to reuse the hand keys. Recompute the final keys with corpse_fix.py solve and scripts/de15.json if the rig changes. Left grip holds from 0.608 to 1.8 s with 0.01 cm lock error. Eight transition frames fail the closed fist rule as the fingers open. Right hand passes throughout. Proof under fix_F1F2de24. Shared checks went from 454 to 430 FAIL, with 12 unverified. A dark patch remains on the MM6 staff. scripts/ease_support.py eases the approach and release outside the locked attack. Hand and finger steps stay below 25 degrees per sample at 48 Hz.
Winding clean on both copies. Desktop and Android textures checked. Actor validation refused no models.
The viewer switched 9 times with no failures. Composite viewer passed. Logs in
rob_recruit_claude/work/install_batch.pQanspp8/.

Earlier build notes below describe their individual revisions.

Lane L6 of the Rise of Baa asset job (rise_of_baa/ORCHESTRATOR.md §4.4, R route). Installed 2026-12-11 on the coordinator's word: assets_source/engine/models/rob_devotee.glb (rob_devotee.glb sha256 29c601d6643fa30c...).

## Route

- Base: mm6_sor1 (MM6 Sorcerer): skin, sockets, clips, LODs and the staff kept; the short-hair cap (LOD0 piece 14) cut from every mesh (cut_pieces.txt), its paint moved to the scalp first (shell_transfer.txt).
- New body layout: claude_shared/uv_atlas.py (PartUV, seam pass, sparrow), whole LOD0 at 2048, head 1.5x (texpass.json); masters from L1 (requests/masters_<t>/, alpha < 16 cleared before upload).
- Meshy retexture per tier (meshy-7, original UV, PBR, 4K, multiview): retexture_body_a_v1 (10 credits).
- Paint: one tier: turquoise robe, gold ankh, white sash with a sun medallion, flames at the hem, bald; head AO lifted (l6_ao_fix.py), charts levelled and skin smoothed.
- Head set (1K, its own primitive per LOD and material per tier): level_generation/creatures/rise_of_baa/scripts/l6_head_split.py, own layout (texpass_head.json, work/uv_head1.npz, locked), head masters from L1 (requests/head_masters_<t>/), Meshy head retexture per tier (retexture_head_a_v1), level_generation/creatures/rise_of_baa/scripts/l6_compose_head.py (skin matched to the body paint's own skin on the face, Lab or luminance; head_split.json lists the body regions allowed on the head), l6_head_paint.sh; the body base colour drops to 1K.
- Grip: scripts/grip_fix.sh: a constant 30 deg tip curl on the little finger (70 -> 77 deg; further would enter the shaft; coordinator: accepted). grip_audit_gate: PASS.
- Pipeline: level_generation/creatures/rise_of_baa/scripts/l6_repaint.sh (compose 4K -> 2K, chart levelling, skin smoothing, optional eyes and steel grade, regions and ramps, build, viewer, shots); far LODs by l6_lod.sh (repair.py, fix_variant_maps.py --all); gates by l6_gates.sh and l6_gates_base.sh.

## Numbers

- Triangles LOD0-3: 7,355 / 3,853 / 1,827 / 907.
- Body layout (1024 px): atlas 71.0 %, stretch p90 1.18, fragments 0.1 %.
- Head layout (1024 px): atlas 77.6 %, stretch p90 1.2, fragments 0.6 %.
- Meshy credits: 20 (body and head retextures).
- Value against Maestro (maestro / ours, target 0.9-1.1): a 0.98.
- WINDING rob_devotee.glb inverted closed parts: 0
- Shared gates against the base run: R fails 454, base fails 424, R fails not matched by the base: 56.
- Review gates: review/gates/final/ (winding, texq, lod_check, reduction_uv, shared, check, check_viewer).

## Review

- Viewer: http://127.0.0.1:8912/level_generation/creatures/rob_devotee_claude/review/viewer/
- Sheets: review/shots_sheet_<t>.png, review/shots_head_<t>.png, review/paint/head_zoom_<t>.png, review/vs_maestro_<t>.png; grip: review/gates/grip/.

## Open

- Head paint touch (coordinator 2026-12-11, one try, scripts/head_touch.json, level_generation/creatures/rise_of_baa/scripts/l6_head_touch.py): the skin ramp's top stops are gold, so the head's skin highlights (nose tip, lips, brow ridge, lids) are held below them on a soft knee and the eye whites leave the skin region; no yellow is left on the face. The irises, also under the skin region, turn from amber to brown with it.
- Installed with its head set and grip fix (2026-12-11); the pre-heads export is work/before/rob_devotee_pre_heads.glb.

## Audit F5 (paint, 2026-12-12)

Close-up audit rows 3 and 4 (rise_of_baa/audit_20261212/devotee/REVIEW.md). Export sha256 ae674a45ecbc03d1... (not installed; the pre-fix export and maps are in work/before_f5/).

- Face cracks (row 3): the region masks carried their weights only on centre-covered texels, so chart-border texels kept 0.2-0.4 skin weight (2K -> 1K box average on the body, gutter fill keeping every touched texel on the head) and every bilinear lookup at a chart edge mixed unramped paint into the ramped skin: thin dark lines along the face, temple, forehead and hand charts. l6_regions.py and l6_head_regions.py now pad each weight from the nearest covered texel before writing the mask; l6_finalize.py and l6_finalize_head.py re-pad the base colour from the covered texels before the downsample and gutter fill (the compose step's pad was left under later paint edits). Border ring skin weight 69 -> 253 (head), 90 -> 244 (body).
- Forearm tone step (row 4): Meshy carried the robe's pebble pattern onto the bare forearms and l6_skin_smooth.py (head and hands only) left it, so the skin ramp stretched it into a lighter, pebbled forearm against smooth dark hands. New step l6_skin_match.py with scripts/skin_match.json (hooked into l6_repaint.sh after the skin smoothing; input kept as textures/rob_a_raw_graded_preskinmatch.png): each forearm takes its own hand's median tone and the hand's detail amplitude (x0.17; shading kept at power 0.4), faded across the wrist by the per-texel bone share (smoothstep 0.25-0.75), so both sides of the wrist seam meet on one tone. Sheets review/paint/a_skin_match_forearm_{L,R}.png.
- Head flaps: scripts/head_touch.json gains two "carry" ops (new op in l6_head_touch.py): the inward-facing temple flap (head triangle 138, folded onto 139) and the nose-bridge flap chart (1340-1345, 1394, 1399) take the skin paint and mask under them. Their dark look in the viewer is not paint: they are base-mesh flaps drawn double-sided with normals pointing away (see Open), so this only makes the paint right for when the mesh is fixed.
- Gates: texture_quality LOD0 body atlas 71.0 % / stretch p90 1.18 / fragments 0.1 %, head 77.6 % / 1.2 / 0.6 %, far LODs unchanged (LOD2 52.5 / 20.4 %, LOD3 40.6 / 10.9 %); winding 0 inverted; lod_check and reduction_uv as before (0 escaping); far LODs repaired (lod_repair run rob_devotee_20261212_130016, r25_12 accepted, fix_variant_maps --all); shared gates R fails 454, base 424, not matched by the base 56 (identical to the pre-fix run); check and check_viewer pass.
- Open (mesh, not paint): the black collar triangle (body LOD0 triangle 1013, from mm6_sor1) has its winding reversed against its forward vertex normals and lies 0.6 mm in front of triangle 762; the double-sided material draws it as a back face with its normal flipped away from the light, so it renders black whatever the paint. Same cause for the remaining dark streaks at the right temple (138) and between the brows (1394, 1399). Fix: flip 1013's winding and drop or flip the inward flaps (mesh lane).
