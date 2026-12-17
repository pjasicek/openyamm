# rob_succubus_claude: Succubus (Rise of Baa, row 777)

## Normal maps after the release

The viewer shows the staff with emission confined to the orb. The body and staff retain their source
geometry, textures and motion from v10. Both models have normal map sidecars. Earlier runtime hashes and
measurements describe the previous cook. Normal maps use full resolution on desktop, half resolution on
Android and a relief target of 0.25 (limit 3).

Source 46dc8128, 6634ab46. Runtime 46ed9cb5, 1feab959.
Winding and desktop and Android textures checked. Active actor validation refused no models.
The viewer passed all 9 switches. The composite viewer passed. Logs under
`rob_wraith_claude/work/install_batch.RtEoKGnU/` in the creatures directory.

Earlier build notes refer to their individual revisions.

Lane L4 (`rise_of_baa/lanes/L4.md`). Maestro `xm1222` -> `rob_succubus.glb` + held attachment `rob_succubus_staff.glb`.
A variant of the Baa witch (`rob_witch_claude`, N4): the witch's mesh, rig, clips and fixes, with lyre horns on the head,
her own paint and a staff instead of the wand. Status: **v10 installed 2026-12-12** (orchestrator's install word; the staff fist and the staff clearance, section "v10"): `assets_source/engine/models/rob_succubus.glb` (sha256 46dc8128abb6417f16d2db642d3878086991d86d5b0899f2c054454cc3ce45e2, = `export/`; runtime `assets_dev` 567dbdbf...) and `rob_succubus_staff.glb` (6634ab46..., unchanged, not reinstalled) through `tools/install_model.py --engine` (cook sidecar kept), `scripts/install_v10.sh`, logs `work/install_v10/`; winding 0 on source and runtime; actor-model validation (all worlds) 1,382 descriptors on 420 models, 0 refused; check_viewer 9 switches 0 failed, check_composite 0; Android cooked; 0 stale cooked textures (the 27 texture URIs are unchanged); `cook_models.py --verify` 48 problems, none on this model's textures. v7 was installed 2026-12-11 (sha256 63136b0b...; copy in `work/install_v10/rob_succubus_v7_installed.glb`) (no descriptor names these models until the Rise of Baa layer exists). Binding draft: `rise_of_baa/bindings_draft.yml`, block `L4 succubus`.

## Route

| Step | What |
|---|---|
| Masters | L1's five (`references_hd/`, passed by three reviewers; 04 and the hair step in 03 fixed by L1). `clean_masters_su.py`: alpha < 16 -> 0, >= 240 -> 255, RGB zeroed under it, then each view fitted onto the witch's clean master of the same view (scale and shift about the feet by the best alpha IoU below the head top): 00-03 x0.996-1.0, 04 x0.926; IoU 0.949-0.995 (`review/clean_fit.png`) |
| Base | `rob_witch_claude/work/final_v5h.blend` (the witch v5 master: reduced mesh, head UVs, the head attribute) copied to `work/witch_base_v5h.blend` |
| Horns | `horn_curve.py` (the horn centreline read from 01 and 04) -> `horn_mesh.py` (centreline set by hand from the front and three-quarter views: the side views put the roots behind the head, where no root could be; the coordinator: place them from the front and three-quarter views; `review/horn_preview.png`): a tapering tube per horn, 28 rings x 10 sides, root 2.5 cm inside the scalp at x +-0.055, z 1.83 (rest, floor 0), tips curling in at z 2.11 -> `add_horns.py`: part 11, rigid on Bip01 Head, own material `SuccubusHorn_A` and 256 x 512 texture (`horn_texture.py`: near-black glossy horn, 14 painted ring ridges in the base colour and normal map, smooth tips). 1,140 triangles for both |
| Staff | Maestro's xm1222 frames: a silver staff about 0.9 m long, knob at the butt, a coil above the grip, a violet orb in a cage. No master. `add_staff.py` (after the witch's `add_wand.py`): the wand out, a turned solid round the same rest fist axis, 0.15 m below the fist centre and 0.70 m above it (orb widest at 0.61, radius 5.3 cm), bone `Staff` under Bip01 L Hand (her right in MM9's raw space), 456 triangles, own material and texture (`staff_texture.py`: silver, the coil, six prongs over the orb, the glow mask) |
| Paint | `su_retex_body_v1` (meshy-7, original UVs, 4K) from the four clean side masters on the witch's own upload (`texturing/su_body_upload.glb` = `rob_witch_claude/texturing/wi_body_upload.glb`, same mesh and UVs, posed like the masters) |
| Textures | `compose_su.py --stage raw` (4K -> 2K once; normal and ORM 1K from this paint, AO from the witch's bake) -> `grade_basecolor.py --fine 1.0 --local 0.15 --ao-strength 0.25 --contrast 1.04` (the witch's grade) -> `compose_su.py --stage final` -> `hair_clean_su.py` (the pale lace net out of the black hair; on the scalp above the jaw also the darker grey lattice, v4) -> `hair_sheen_su.py` (v7, coordinator: the hair read as a black cap: strand highlights from the Witch A hair paint on the same UVs, Meshy's strands along the hair's flow, added as a near-neutral lift at the gain that matches the Witch's hair contrast, L* high-pass std 4.65 -> 9.58; mean L* 6.5 -> 10.6) -> `neck_blend_su.py 0.10` (the body's neck skin within 10 cm of the head set shifted to the head set's tone: her body paint is a light peach, the face a fair olive) -> `gutter_fill.py`; the chain from the graded raw is `scripts/tex_final_su.sh` |
| Head set | L1's item 21 masters (`references_hd/head/01-04`, base views rendered from this model with the witch's cameras) -> `project_head_su.py` (the witch's `project_head_wi.py`: outline IoU 0.98/0.94/0.97/0.97; the jaw band and the jaw's underside are filled with the face's own skin, not the body's throat, which read as a flat peach jaw) -> `su_head_a_basecolor.png` + normal and ORM 1K, material `SuccubusHead_A` in `tex_su.json` (head faces through HeadUV). Renders `review/head/render_su_v4.png`, `render_su_v4_jaw.png` |
| Runtime | `build_runtime_su.sh <blend> <tag>` (the witch's `build_runtime.sh`): export (`tex_su.json`), the witch's clips (`roles_wi.json`), death legs, neck softening, `panel_thigh.py --peak 0.5 --hem 0.4`, `skirt_settle.py`, hand rests and arm separations, the staff fist as the witch's (`prop_ref.py` gives fist_solve_rob.py the staff in its joint's space; `mirror_names.py`, `fist_solve_rob.py --side R ... --wrap --pack --channel-back 2.2 --open 30 --palm-shift=-1.7` (v7: `--channel-back 3.0`; see Fix candidate v8), `finger_topup.py`, `thumb_close.py`, names back, `web_smooth.py`), `staff_tilt.py` (Standing, Walking, Running, Fidget: the hand's keys turned so the staff pitches 35 deg further down; EBORA's idle holds the fist's axis level, so the staff stuck straight forward; now it slants to the knees as in Maestro's standing frames), `staff_drop.py` (the staff turns flat in the fist over Death 0.45-0.85, the orb resting on the floor in Dead), `palm_sockets.py` (`Socket_Palm_Left`, `Socket_Palm_Right`, `Socket_Staff_Orb` at the orb's centre), jitter gate, prepare, LOD1 on the chart borders, shadow fix, lod_repair ladder, floor, `skirt_floor.py --clips Death`, tiny shadow parts, staff split, orb glow (`emission.py`, violet), winding |

## Checks (v7: `export/rob_succubus.glb` + `export/rob_succubus_staff.glb`, from `work/staff_v1.blend`)

v4-v6 (coordinator 2026-12-11): the witch's panel, grip and floor fixes, and the 1K head set from L1's item 21 masters.
v7: only the base colour changed (`hair_sheen_su.py`); mesh, rig, clips and the grip are v6's (the gate's numbers are identical).

| Check | Result |
|---|---|
| Triangles LOD0/1/2/3 | 13,184 (body 12,044 + horns 1,140) + staff 456 / 7,117 + 246 / 3,293 + 114 / 1,314 + 46 |
| texture_quality | Succubus_A 2K atlas 71.4 % (the face moved to the head set), stretch p90 1.23, 128 islands; SuccubusHead_A 1K atlas 60.4 %, stretch p90 1.24; horns 256 x 512 (stretch p90 2.59 from the taper) |
| reduction_uv_audit | 0 faces off the charts on every LOD and material |
| Grip gate (`grip_audit_gate.py`, mirrored names; `review/grip_audit/v7.*`) | PASS by the audit's rule (`scripts/grip_verdict.py`, as `grip_audit_table.py`): 690 held frames pass (axis 1.8 cm, 11 deg, depth -2.9 cm, sink 0.6 cm, wrap 106 / 189 / 111 / 84 deg, gaps at most 0.08 cm, thumb 0.01 cm); Death from 0.53 s and Dead are let go (`staff_drop.py` turns the staff flat as she falls), which the gate script itself lists as FAIL |
| Grip by eye | `review/grip_eye/v7/su_a_v7g_sheet.png` (free arm hidden; idle, walk, melee contact, cast) and `review/grip_eye/v6_more/su_a_v6g_sheet.png` (Fidget 1.1/2.25/3.4 s, both attacks' wind-ups and follow-throughs, Running, Hit; `scripts/grip_more.sh`): the staff in the palm channel, every finger round it, the thumb closed over (its root turns 53 deg); accepted by eye by the coordinator 2026-12-11. The back views in Fidget and Running and the walk are inside the gown; in the attacks' follow-throughs the lace cuff pinches into the palm at the wrist |
| Gown panels (`panel_eval.py` against v3) | as the witch: at most 4.5 % bad (Death 6.0 in the swing; v3 26.5 %), panels into the legs unchanged, `review/shots_v7/panels_sheet.png` |
| Head set | `review/head/render_su_v4.png`, `render_su_v4_jaw.png`: outline IoU 0.98/0.94/0.97/0.97; the neck blended to the face's tone (`neck_blend_su.py`); with the hair highlights `review/head/render_su_v5_hair.png` |
| Texture detail (`rob_witch_claude/scripts/detail_check_l4.py`, the method of `rise_of_baa/audit_detail_20261211`) | fine band of the shipped body against Meshy's raw 4K -> 2K: 1.27 (v6 1.15); hair 1.44 (v6 0.96 after the pale net came out); the rest 1.13-1.24, the final compose keeping 1.00 of the grade |
| Motion ratio | AttackMelee 0.95, AttackRanged 0.92 |
| Worst region beyond Standing | attacks spine +10.0 %, Death head 7.5 % |
| Arm and hand gate | casts: the free hand 2.6-2.8 cm into the staff forearm for 4-6 frames (the witch's); the free forearm's 6 cm at AttackMelee 0.19 s and the staff hand's 3.2 cm in Fidget are thin-shell readings: against the staff's turned profile (`hand_staff_depth.py`) the forearm is 6.5 cm clear and the fingers at most 0.26 cm in |
| Staff | `staff_probe.py` (v3): idle clips 122-135 deg from up, Dead lies on the floor, the orb 5.5 cm above it |
| Horns | `horn_clear.py` (v3): arms and staff never in a horn except AttackMelee 1.3 cm for 1 frame |
| Floor | Death 3.4 cm at most (v5 13.9 before `skirt_floor.py`); attacks 1.3-2.2 cm, Running 1.1 cm |
| run_gates.sh | FAIL, 1,530 rows (installed MM9 Ebora 1,691): source clip motion as on the witch |
| Winding / check_viewer | 0 inverted on both GLBs / exit 0, 9 clip switches, 0 console errors |

## v10: the staff fist (v8), the staff out of the waist (v9, v10) (2026-12-12, installed the same day)

v10 is v9 plus `staff_clear.py` in Walking and Running. The orchestrator accepted v9's Standing and Fidget, then asked
for the travel clips too: the staff arm opens 8 deg there (trials on the v9 export, `work/clear_trials/t8`, `t12`,
`t18`: 8 deg gives Walking 0 and Running 6.6 mm). A constant angle per clip, so the walk's and the run's own arm swing
stays. Build `scripts/build_v10_clear.sh`; export sha256 46dc8128abb6417f16d2db642d3878086991d86d5b0899f2c054454cc3ce45e2,
staff 6634ab46... unchanged.

- prop_body (run_gates) per clip: Standing 0, Fidget 6.0, Walking 0 (v9 37.7), Running 6.6 (v9 67.0), AttackMelee
  17.1, AttackRanged 13.5, Hit 6.7, Death 14.5, Dead 14.5 mm. The installed v7 had 5.1 / 21.5 / 29.5 / 49.4 / 11.0 /
  11.4 / 3.7 / 14.5 / 13.5 mm.
- run_gates: FAIL 1,518 (v9 1,531, installed v7 1,530). The 18 rows new against v9 are the same rows at other worst
  times, with lower values. The staff arm's arm_body in Running goes from 15.1 to 3.9 mm.
- Grip gate: as v9, with only the accepted Death 0.60 s frame. Winding 0 on both GLBs; check_viewer exit 0, 9 clip
  switches, 0 console errors.
- Close-ups at the frames of the most contact, Walking 0.79 s and Running 0.31 s, front and side (free arm hidden;
  `scripts/contact_shots.sh`): before `review/travel_contact_20261212/su_a_v9/`, after `su_a_v10/`. The knob stands
  clear of the gown.

v9 is v8 plus `scripts/staff_clear.py` (after `staff_tilt.py` in `build_runtime_su.sh`). v8's deeper fist moved the
staff's butt knob (vertex 16, 14.7 cm below the fist centre; `scripts/staff_vertex.py`) into the waist. The
orchestrator found Fidget's 34 mm visible and asked for less than about 15 mm, from moving the arm or wrist out a little
in those clips only. `staff_clear.py` turns the staff arm's upper-arm keys by a constant 6 deg about the body's forward
axis in Standing and Fidget. The arm opens from the body, and the fist and the clips' own sway are untouched.
Trials on the v8 export (`scripts/staff_clear_trial.sh`, `work/clear_trials/`): 6 deg gives Fidget 6 mm and
Standing 0; 10 deg gives 0 and 0.

| Check | v9 (export sha256 2b8b884f4211adfa62603d7510ff415ff068e721735b4e5117621b59ec185b24, staff 6634ab46... unchanged) |
|---|---|
| prop_body (run_gates, against the installed v7 in `review/gates_v7_baseline/`) | Fidget 34.2 (v8) -> 6.0 mm (v7 21.5); Standing 11.8 (v8) -> 0 (v7 5.1). Not asked for, and the same as v8: Walking 37.7 (v7 29.5), Running 67.0 (v7 49.4), AttackMelee 17.1 (v7 11.0), AttackRanged 13.5 (v7 11.4) |
| run_gates rows | FAIL 1,531 against v7's 1,530. Gone: finger_curl_min (72 rows). New: palm_grip_deg 70.5 deg (limit 60), run_gates' own grip rows, which the audit replaces. The staff arm's arm_body in Fidget goes from 12.0 (v7) to 3.9 mm, and in Running from 20.4 to 15.1 mm |
| Grip gate (`review/grip_audit/v9.*`) | the same as v8 (below): every held frame passes except the accepted Death 0.60 s frame at the staff drop |
| Winding / check_viewer | 0 inverted on both GLBs / exit 0, 9 clip switches, 0 console errors |
| Fidget 1.44 s, the frame of the most contact (free arm hidden; `scripts/fidget_contact_shots.sh`) | before `review/fidget_contact_20261212/su_a_v8/su_a_v8g_fidget144_front.png`, `..._side.png`; after `su_a_v9/su_a_v9g_fidget144_front.png`, `..._side.png`. In the side view v8's knob is inside the gown, and v9's stands clear of it |

### v8: the staff fist

The witch's "what is the finger" (see `rob_witch_claude/README.md`, "v9: the wand fist") applied here, because the hand
and the fist route are the same. On the bound closed fist, `--place` left the staff on the palm pads in front of the
curled fingers. v7's close-ups show the same fault: the staff passes in front of the fingers, and index, ring and little
reach into the shaft (vertices up to 0.41 / 0.27 / 0.40 cm inside). The fix is the same fist line in
`build_runtime_su.sh`: `--channel-back 2.2 --open 30 --palm-shift=-1.7`.

| Check | v8 (export sha256 0f7ac2a9ba911df29d285ec23bc8835848146281841caf5600dbe7962eafed57, staff unchanged 6634ab46...) |
|---|---|
| Grip gate (`review/grip_audit/v8.*`) | 7 clips pass on every frame: axis 1.9 cm, 11 deg, depth -1.2 cm, sink 0.41 cm, wrap 159 / 193 / 172 / 162 deg, gaps at most 0.09 cm, thumb 0.04 cm. `grip_verdict.py`: FAIL on 1 of 690 held frames, Death 0.6019 s (channel). That is the staff drop's first frame out of the 2 cm channel, where the offset reads 2.00 cm. The JSON rounds it to 2.00, so the verdict's let-go test (> 2.0) keeps the frame as held. v7 crossed one frame later (0.6226 s), from a rest offset of 1.77 cm against 1.91 now |
| Digits in the staff (`rob_witch_claude/scripts/fix_digit_probe.py`, Standing, shaft radius read as 0.81 cm, so these are upper bounds) | index 0.07, middle 0.10, ring 0.08, little 0.07, thumb 0.09 cm (v7 0.41 / 0.08 / 0.27 / 0.40 / 0.05). The palm reaches 0.31 cm in (9 vertices), inside the fist |
| Grip by eye | before `review/grip_eye/v7/su_a_v7g_sheet.png`, after `review/grip_eye/v8/su_a_v8g_sheet.png` and `v8_more/su_a_v8g_sheet.png`: the staff behind all four fingers, the thumb across. Wide shots of run_gates' worst prop frames: `review/fix_finger_20261212/wide_su_a_v7/`, `wide_su_a_v8/` |
| run_gates against the installed v7 (`review/gates_v7_baseline/`, `scripts/fix_gates_v7_baseline.sh`) | FAIL 1,530 -> 1,544 rows. Gone: finger_curl_min (v7 -52.3 deg, v8 57.7). New: palm_grip_deg 50.8 -> 70.5 deg (limit 60), the grip rows that the audit replaces, as on the witch. prop_body grows: Standing 5.1 -> 11.8 mm, Fidget 21.5 -> 34.2 mm, AttackMelee 11.0 -> 17.1 mm. That is the staff's butt knob in the waist (fixed in v9 for Standing and Fidget). The other changed rows are the same rows at other worst times |
| Winding / check_viewer | 0 inverted on both GLBs / exit 0, 9 clip switches, 0 console errors |
| Other gates (`work/gates_all_v8.log`) | reduction_uv_audit 0 faces off the charts; texture_quality as v7 |

## Open

- v10 (installed): the attacks' staff into the body (AttackMelee 17.1, AttackRanged 13.5 mm,
  v7 11.0 / 11.4) were not asked for and are unchanged (AttackMelee accepted by the orchestrator). The grip verdict's single Death frame at the drop is accepted
  by the orchestrator.
- Head set v1: no reviewer round on L1's item 21 masters. Close up a faint line stays under the lower lip (the jaw
  plane); the scalp's dark lattice is under the v7 strand highlights.
- A sharp point at the thumb-index web from the thumb side (the thumb root turned 53 deg by `thumb_close.py`). One try, not shipped: `web_smooth.py` with Index1 counted, two rings, 8 rounds moved the worst web triangle only from 2.25x to 2.17x its bind length and sharpened a thumb vertex (see the witch's README).
- The binding (`rise_of_baa/bindings_draft.yml`, block `L4 succubus`) is live only once the Rise of Baa layer exists:
  facing, scale 96.8 (the witch's: the horns stand above the 180 height), strides and the orb socket want a tour then.

## Meshy credits

| Job | Kind | Task | Credits |
|---|---|---|---|
| `su_retex_body_v1` | retexture | 01a26500-9e11-71a2-baa7-21ef7fbc3164 | 10 |
