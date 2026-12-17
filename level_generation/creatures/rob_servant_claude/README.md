# rob_servant: Servant of Baa (Rise of Baa monster 685, Maestro xm1094)

Lane L6 of the Rise of Baa asset job (rise_of_baa/ORCHESTRATOR.md §4.4, R route). Installed 2026-12-11 on the coordinator's word: assets_source/engine/models/rob_servant.glb (rob_servant.glb sha256 863ea429d5b332cb...).

## Route

- Base: mm7_m274 (MM7 Mage): mesh, skin, sockets, clips, LODs and the staff attachment kept.
- New body layout: claude_shared/uv_atlas.py (PartUV, seam pass, sparrow), whole LOD0 at 2048, head 1.5x (texpass.json); masters from L1 (requests/masters_<t>/, alpha < 16 cleared before upload).
- Meshy retexture per tier (meshy-7, original UV, PBR, 4K, multiview): retexture_body_a_v1 (10 credits).
- Paint: one tier: red check coat, cream front panel, brown belt, braided beard; value grade steel.txt (body 0.72) and master_value 0.8 on the ramped regions (value vs Maestro 0.74 -> 0.98).
- Head set (1K, its own primitive per LOD and material per tier): level_generation/creatures/rise_of_baa/scripts/l6_head_split.py, own layout (texpass_head.json, work/uv_head1.npz, locked), head masters from L1 (requests/head_masters_<t>/), Meshy head retexture per tier (retexture_head_a_v1), level_generation/creatures/rise_of_baa/scripts/l6_compose_head.py (skin matched to the body paint's own skin on the face, Lab or luminance; head_split.json lists the body regions allowed on the head), l6_head_paint.sh; the body base colour drops to 1K.
- Grip: the base's left hand had no finger skinning and stood open beside the staff. scripts/grip_fix.sh (idempotent; l6_build.sh and l6_lod.sh run it last): left finger joints moved onto the mesh fingers and finger weights by connectivity on all 8 meshes (grip_fix_rig.json), the hand turned 57.7 deg onto the staff, the staff seated on the gate's palm channel (still upright) and a fist solved round it (grip_fix_keys.json, l6_fist_gate.py), and the bell sleeve moved to a new joint B_L_HandSleeve so it keeps its pre-fix pose (129 joints, two palette rows). grip_audit_gate: PASS in 9/9 clips, offset 0.0 cm, wraps 120/111/111/95 deg (review/gates/grip/servant_hand_before_after_audit.png).
- Pipeline: level_generation/creatures/rise_of_baa/scripts/l6_repaint.sh (compose 4K -> 2K, chart levelling, skin smoothing, optional eyes and steel grade, regions and ramps, build, viewer, shots); far LODs by l6_lod.sh (repair.py, fix_variant_maps.py --all); gates by l6_gates.sh and l6_gates_base.sh.

## Numbers

- Triangles LOD0-3: 8,124 / 4,093 / 2,030 / 1,011.
- Body layout (1024 px): atlas 72.9 %, stretch p90 1.15, fragments 0.1 %.
- Head layout (1024 px): atlas 71.4 %, stretch p90 1.21, fragments 0.0 %.
- Meshy credits: 20 (body and head retextures).
- Value against Maestro (maestro / ours, target 0.9-1.1): a 1.01.
- WINDING rob_servant.glb inverted closed parts: 0
- Shared gates against the base run: R fails 999, base fails 983, R fails not matched by the base: 75.
- Review gates: review/gates/final/ (winding, texq, lod_check, reduction_uv, shared, check, check_viewer).

## Review

- Viewer: http://127.0.0.1:8912/level_generation/creatures/rob_servant_claude/review/viewer/
- Sheets: review/shots_sheet_<t>.png, review/shots_head_<t>.png, review/paint/head_zoom_<t>.png, review/vs_maestro_<t>.png; grip: review/gates/grip/.

## Open

- In Walking the staff's lower shaft passes 5.4 cm through a robe flap (the base: 4.8 cm); hand and sleeve stay clear. Accepted (coordinator 2026-12-11).
- Installed with its head set and grip fix (2026-12-11); the pre-heads export is work/before/rob_servant_pre_heads.glb.

## F2 installation on 2026-12-12

Installed 00a8c6e6 over 863ea429. The left hand releases the staff as the body falls. Its tip settles on the floor.
Both legs and the staff clear the floor by 0.23 cm. The left grip releases only in Death and Dead. Recovered the baseline report from work/corpse_fix/shared_pre/gates.json despite the runner's failure exit. Both reports have 999 failures and 4 unverified rows. The only four changed failure measurements differ by less than 0.001 mm.
Winding clean on both copies. Desktop and Android textures checked. Actor validation refused no models.
The viewer switched 9 times with no failures. Composite viewer passed. Logs in
rob_crimson_lord_claude/work/install_batch.o1fFyJTC/.
