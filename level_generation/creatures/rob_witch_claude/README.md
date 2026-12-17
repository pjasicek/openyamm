# rob_witch_claude: Baa witch (Rise of Baa N4, rows 775-776)

## Fidget contact correction v10

At 1.4375 seconds, the wand's end intersected the gown by 13.45 mm. The correction rotates the upper
arm outward by up to four degrees from 0.70 to 2.60 seconds. Both sides of the motion ease in and out,
with a steady maximum from 1.30 to 1.80 seconds. These are 56 of the 136 keys for
`Bip01 L UpperArm`, the wand arm in MM9. No timing, other clips, finger poses, prop, mesh or materials
changed. The earlier, broader trial raised peak arm deformation from 5.3% to 5.6% and is kept
only in `work/fidget/wide/`. The final correction matches the original 5.3% arm and 1.24% overall
deformation peaks.

- Rebuild from the approved `work/floor_v9.glb` using `scripts/fidget_build.sh` under the project lease
  with `rise_of_baa/scripts/heavyslot.sh 16`. It writes a candidate in `work/fidget/` and checks the split
  body against the frozen `pre/` copy. Restoring the old rotation keys yields identical GLB content.
- `scripts/fidget_audit.py` compares `work/fidget/pre/gates.json` and `work/fidget/shared/gates.json`.
  All eight colour and shadow levels now show zero wand penetration. Six prop rows and two arm rows
  changed from FAIL to PASS, leaving 1,637 inherited failures, no new or worse failures and no differences
  outside Fidget. The LOD0 arm-body measurement still reaches 3.36 mm at 4.17 seconds.
- Grip at 48 Hz passes 763 of 763 samples with identical results, including the 81.4% front coverage.
  Arm and hand checks, floor, gait, UVs and texture layout remain unchanged. The thumb-index web stays
  pointed in close-ups. `scripts/fidget_web.py` checks 47 blended vertices and 146 adjacent edges in
  217 Fidget samples. Both versions stretch the worst edge 2.705 times its rest length, with less than
  0.000001 mm of hand-relative change. Altering the web would affect the other eight clips.
- `scripts/fidget_proof.py` uses the review server on 8912 and writes the comparison sheets
  `review/fidget/wi_a_before_after.jpg` and `review/fidget/wi_b_before_after.jpg`. All 32 captures passed.
  The viewer now includes the wand on both tiers and preserves its crystal emission mask. The game
  handles the glow pulse separately.
- Source sidecars for body and wand preserve full-size desktop normals, half-size Android normals
  and a target relief of 0.25, capped at threefold amplification. The wand source itself is unchanged.

### Installed 2026-12-12

`rise_of_baa/scripts/install_batch.sh` ran `tools/install_model.py --engine`, checked winding and source
identity, cooked Android and verified the desktop and Android cooks. Validation across all worlds
reported 1382 descriptors on 420 models, 0 refused. The viewer rebuilt from installed sources completed 18 clip
switches without a failure. The composite check passed. Receipts in `rob_wraith_claude/work/install_batch.RtEoKGnU/`.

| Model | Export and installed source SHA256 | Desktop SHA256 |
|---|---|---|
| `rob_witch.glb` | `65e4c3a452c51ed902c133c289f987cf12beedf95a3bcb09d199b05d521fe923` | `524e6e16864a56c186f1ff01df4de10af79cd99d3b7e6244ae3c0cf1ac99cc56` |
| `rob_witch_wand.glb` | `480b7ec1778a07709a9397f7403164d5557ec15228d814445410d7e2a0aa0ed0` | `67ddad50cada35d1fee641c1957399ba08e0c1cc74cebfee132692aa4eba64cf` |

The Rise of Baa bindings are still drafts. Earlier builds are recorded below.

## Earlier build history

Lane L4 (`rise_of_baa/lanes/L4.md`). Maestro `xm1220` (tier A, Coven Witch) and `xm1221` (tier B, Witch of Baa) ->
`rob_witch.glb` + held attachment `rob_witch_wand.glb`. The Succubus (`xm1222`) is a later variant of this mesh with
horns on the head (the hair stays close on top). Earlier release **v9 installed 2026-12-12** (orchestrator's install word; the wand fist fix, section "v9: the wand fist"): `assets_source/engine/models/rob_witch.glb` (sha256 195445e8d983e7a185dec213de735d53ed2d73784e8c5cedcd6663e971abb2b6, = `export/`; runtime `assets_dev` c2ba2b50...) and `rob_witch_wand.glb` (480b7ec1..., unchanged, not reinstalled) through `tools/install_model.py --engine`, `scripts/install_v9.sh`, logs `work/install_v9/`; actor-model validation (all worlds) 1,382 descriptors on 420 models, 0 refused; check_viewer 18 switches 0 failed, check_composite 0; Android cooked; 0 stale cooked textures (the 24 texture URIs are unchanged); `cook_models.py --verify` 27 problems, none on this model's textures. v8 was installed 2026-12-11 (sha256 3738b4a3...; copy in `work/install_v9/rob_witch_v8_installed.glb`) (no descriptor names these models until the Rise of Baa layer exists). Binding draft: `rise_of_baa/bindings_draft.yml`, block `L4 witch`.

## Route

Donor rig MM9 EBORA (`mm9_ebora_claude/source/ebora/ebora.glb`), as the Archpriest (`rob_archpriest_claude`): the same
kind of body (a slim woman). The attacks come from MM9 EVILSORCERER (`mm9_evilsorcerer_claude/source/es1/es1.glb`, the
same Bip01 skeleton): AttackMelee `rAttack1Lame` x1.2 (wand overhead, then a crouching thrust), AttackRanged `rAttack1`
(a crouching two-hand cast). Measured against the MM9 biped attack median (`scripts/motion_summary.py`, the audit's
score.py formula): es hAttack1 0.51, EBORA Hattack1 0.74, EBORA Castspell 0.80 (the Archpriest's), es rAttack1Lame
0.94 at rate 1, es rAttack1 0.98. Smart Topology body (separate parts) over the multiview job (one fused mesh,
reference only).

| Step | What |
|---|---|
| Masters | L1's five per tier, passed by three reviewers (`references_hd/reviews/`). `clean_masters.py`: alpha < 16 -> 0, >= 240 -> 255, RGB zeroed under it, 04_right rescaled about the feet to the others' height (A x0.9348, B x0.9366); `00_three_quarter_geo.png` cuts the hair veil (alpha < 128) for Smart Topology |
| Mesh | `wi_smart_v1` (Smart Topology 15k) -> `components.py`, `assemble_wi.py` (parts: 1 body, 2 hair, 3 eyes, 4 pauldrons, 5 accessories, 6 skirt panels, 7 front flap) -> `clean_wi.py` (EBORA rig imported, torso depth to Spine2, right half mirrored, panels reopened at the back along one plane per side: the gap measured on 02_back, 0.12 at the hip to 0.17 at the hem) |
| Rig | `fit_wi.py` (`fit_wi.json`: spine, neck and head raised to her body, arms and legs posed onto EBORA's bone directions, pauldrons and accessories rigid with the skin under them) -> `rig_wi.py` (bands by structure; legs by segment; panels pelvis plus a capped thigh/calf share so the hems sway; flap pelvis plus a little of both thighs) -> `graft_hands.py graft_wi.json` (MPFB five-finger hands; her right hand, `Bip01 L` in MM9's raw space, grafted as a fist: config `grip`) |
| Wand | Maestro's attack frames: a short gold rod with a sparkling head in her right fist. No master: `add_wand.py` turns it round the rest fist's axis (circles through each finger's joints), own material and 256x512 texture (`wand_texture.py`), bone `Wand` under the hand; the butt ends 6.8 cm below the fist centre (11 cm in v1-v2 went 5.5 cm into the thigh); `tools/split_attachment.py` splits it out at build time and `emission.py` lights its crystal (gentle pulse). The clips keep the rest fist (`roles_wi.json` has no finger aliases for that hand) |
| UVs | `uv_wi.py` (uv_atlas: PartUV, seam pass, sparrow; head x1.6, hands x1.4): atlas 74.5 %. Frozen: the paints belong to it |
| Paint | `retexture_body_a_v1` / `_b_v1` (meshy-7, original UVs, 4K) from each tier's four clean side masters on the upload posed like the masters (`texturing/wi_body_upload.glb`). Tier B differs in pattern (plain purple suit, navy panels with pale swirls, against A's red suit with gold vines), so it bakes its own base colour (CLAUDE_CREATURE_TEXTURES.md) instead of ramps: `baked_variants.py` gives `Witch_A`/`Witch_B` one texture each, sharing normal and ORM |
| Textures | `bake_ao_wi.py` -> `compose_wi.py --stage raw --tier a|b` (4K -> 2K once; normal and ORM 1K from A) -> `grade_basecolor.py --fine 1.0 --local 0.15 --ao-strength 0.25 --contrast 1.04` -> `compose_wi.py --stage final` (hair-coloured blotches on the bare skin above the bust repainted; B's pauldrons, painted cream with a lime streak, replaced by A's turned to B's purple; gold trim of both tiers scaled to the masters' gold, Meshy's was paler) -> `gutter_fill.py` -> `hair_rim_wi.py` (the veil's inner side round the face: skin-coloured, off-hue, dark or pale flat texels and B's brown temple blotches take the nearest good strand colour; originals in `work/tex_v4_backup/`, restore before re-running) -> `gutter_fill.py` again |
| Head set | 1K (`WitchHead_A`, tier B through `variants_wi.json`). L1's item-18 masters (`references_hd/head/`, `head/tier_b/`): edits of renders of this model, cameras in `head/base_views/cameras.json`. `head_uv_wi.py` (HeadUV by PartUV, the jaw plane z 1.649 so the lips, chin and jaw are in the set: 1,804 tris) -> `face_weights_wi.py` -> `dump_head_wi.py` -> `project_head_wi.py` (per view weight (n.d)^3, z-buffered; skin and hair pixels by class, the eye shells from the front only; hairline texels take the master's hair graded to the body hair; the neck seam blends to the throat colour within 2.2 cm of the jaw plane). Alignment IoU front 0.983, back 0.944, sides 0.974. Review `review/head/render_ab_v5.png` |
| Reduction | `reduce_wi.py work/final_v2.blend work/final_v3r12.blend 12500` (batch page §4; v1-v3 were 17,988 with the wand): Blender collapse decimation with every UV chart border, open border, head, hand, eye and wand vertex protected (vertex group weight 0); body 6,224 -> 3,806, hair 4,916 -> 3,278, pauldrons 776 -> 428, accessories 1,210 -> 646, panels 1,246 -> 916, flap 310 -> 120; head 1,450, hands 1,400 and wand 456 unchanged. Clay sheet `review/reduce_clay.png` (17,988 / 13,500 / 12,500): the same silhouette |
| Runtime | `build_runtime.sh <blend> <tag>`: export, clips, death legs (`death_legs.py 0.95 0.06 0.30`: straight from 0.06 of the fall; v4 left them raised mid-fall), Death's neck whip softened (`soften_joint.py`: die2's neck goes 19 -> 66 -> 24 deg in 0.25 s as she lands), `panel_thigh.py --peak 0.5 --hem 0.4` (the gown panels follow the nearer thigh part of the way: none at the top, half from mid-thigh to the knee, 0.4 at the hem), `skirt_settle.py` (a leaf joint `Skirt` under the pelvis takes part of the panels' pelvis weight, capped by the legs' surface plus 1.5 cm, and scales its forward axis to 0.2 over Death 0.4-0.7 and in Dead: the corpse's panels lie down instead of a funnel round the boots), hand rests and arm separations (lists), the wand fist (`mirror_names.py` so the wand hand reads as R, `rise_of_baa/scripts/fist_solve_rob.py --socket Wand --side R --radius 0.0073 --grip=-0.046,0.07 --place --centre --wrap --pack --channel-back 2.2 --open 30 --palm-shift=-1.7` (v8: `--channel-back 3.0` only; see Fix candidate v9), `finger_topup.py` (a finger under 112 deg of wrap curls further at its middle and tip joints, sink at most 0.35 cm: the index 86 -> 107, the ring 101 -> 113), `thumb_close.py` (the thumb's distal laid on the fingers' backs and the handle, its tip over the index's middle phalanx: fist_solve left it straight out), names mirrored back), `web_smooth.py` (the thumb web's weights smoothed over the welded mesh: a spike from the thenar at the fist), `palm_sockets.py` (non-deforming joints `Socket_Palm_Left` under Bip01 R Hand, `Socket_Palm_Right` under the fist, `Socket_Wand_Tip` under Wand, local +Y out of the palm / along the wand), jitter gate, prepare, LOD1 on the chart borders (the build stops if it was not rebuilt), shadow fix, tier variants, lod_repair ladder, floor, `skirt_floor.py --clips Death` (the panels swung forward while she sits back), tiny shadow parts, wand split, wand glow, winding |

## Checks (v8: `export/rob_witch.glb` + `export/rob_witch_wand.glb`, built from `work/final_v5h.blend`)

v6-v8 (coordinator 2026-12-11: gown panels, grips by eye and by the validated gate): the panels follow the thighs part
of the way (`panel_thigh.py`), the wand fist goes through the gate's rule (handle 3 cm behind the knuckles, fingers
packed, `finger_topup.py`, `thumb_close.py`, `web_smooth.py`), and `skirt_floor.py` keeps the panels above the floor
in Death's first 0.2 s.

| Check | Result |
|---|---|
| Triangles LOD0/1/2/3 | 12,500 (body 12,044, of it 1,804 in the head set, + wand 456) / 6,749 / 3,123 / 1,247 |
| texture_quality | Witch_A 2K: atlas 71.4 %, stretch p90 1.23, 128 islands; WitchHead_A 1K: atlas 60.4 %, 11 islands, stretch p90 1.24 |
| reduction_uv_audit | LOD0, LOD2, LOD3 0 faces off the charts; LOD1 2 body faces (colour error up to 27, 13.8 cm2) left after nine protection rounds |
| Grip gate (`rise_of_baa/scripts/grip_audit_gate.py`, names mirrored so the wand hand reads as R; `review/grip_audit/v8.*`) | PASS on all 763 frames of 9 clips: axis 1.7 cm from the palm channel, 12 deg; depth -3.0 cm; sink 0.6 cm; wrap index 105 / middle 191 / ring 111 / little 85 deg, gaps at most 0.05 cm; thumb 0.03 cm. v5 failed every clip on the index (74 deg) |
| Grip by eye | `review/grip_eye/v8/wi_a_v8g_sheet.png` (free arm hidden; palm, back, side, below at idle, walk, melee contact 0.72 s, cast 0.83 s): the handle in the palm channel, every finger round it, fingers together, the thumb closed over the handle (v6 showed it straight out: fist_solve's thumb rests on the index knuckle and passes the gate). Close up a sharp crease shows where the low-poly palm folds, and the wrist pinches in the attacks (clip wrist bend). The other idle and attack moments (Fidget 1.1/2.25/3.4 s, both attacks' wind-ups and follow-throughs, Running, Hit): `review/grip_eye/v8_more/wi_a_v8g_sheet.png` (`rob_succubus_claude/scripts/grip_more.sh`). Accepted by eye by the coordinator 2026-12-11 |
| Texture detail (`scripts/detail_check_l4.py`, the method of `rise_of_baa/audit_detail_20261211`; `work/detail_check/`) | fine band (log luminance, G1-G4) of the shipped body against Meshy's raw 4K -> 2K: A 1.15 (median 1.16, corr 0.99), B 1.15 (1.26, 0.94); the grade adds 1.19-1.25, the final compose and clean-ups keep 0.92-0.97 of it. B's pauldrons (1.4 % of the atlas) are A's recoloured, not B's paint |
| Gown panels (`panel_eval.py`, the 272 triangles weighted to `Skirt`, against v5) | bad share at most 4.5 % (AttackRanged; AttackMelee 3.7, Death 6.0 in the swing, Running 0.4, Hit 0.2; v5 26.5 / 25.7 / 12.6 / 16.8 / 19.1 %); panels into the legs unchanged (5-6 cm where the waistband meets a raised thigh in the attacks and under the calves in Dead); the corpse's panels within 5 cm of v5 (`review/shots_v8/panels_sheet.png`) |
| Motion ratio (MM9 biped attack median) | AttackMelee 1.01, AttackRanged 0.98 |
| Worst region beyond Standing | attacks spine +10.0 %, Death head 9.4 % (the cloth region no longer leads) |
| Arm and hand gate (`--outer-only`, 48 fps) | wand hand 0.2 cm in its wand; the casts' free hand 2.9-3.1 cm into the wand forearm for 3-6 frames (rAttack1's hands meet); Fidget hand on hip 4.4 cm is the hollow-shell reading (`radial_inside.py`: 0.0 cm) |
| Floor (model space) | Standing/Fidget/Dead on the floor; dips between keys: Walking 0.6 cm, attacks 1.3-2.2 cm, Hit 2.3, Running 1.1, Death 3.4 cm (v7 13.9 cm: she sits back faster than the thighs fold; `skirt_floor.py` swings the panels forward up to 31 deg for 0.23 s) |
| Gait | Walking both feet off 0 %; Running 68 % airborne frames (EBORA run) |
| Sockets | `Socket_Palm_Left` (under Bip01 R Hand), `Socket_Palm_Right` (under the fist), `Socket_Wand_Tip` (under Wand) |
| run_gates.sh | FAIL, 1,800 rows (installed mm9_ebora.glb fails 1,691): rotation steps and accelerations from the MM9 source clips, foot yaw, upper-arm roll, the casts' crossing hands, its own grip rows (joint-to-surface gaps; the grip audit above is the gate for grips) |
| Winding / check_viewer | 0 inverted on both GLBs / exit 0, 18 tier and clip switches, 0 console errors |
| Shots | `review/grip_eye/v8/wi_a_v8g_sheet.png`, `review/shots_v8/panels_sheet.png`, `review/sheet_v5_a.png`, `sheet_v5_b.png`, `review/head/render_ab_v5.png` |

## v9: the wand fist (2026-12-12, installed the same day)

The user's close-up of the wand hand asked "what is the finger". It was the middle finger. The grafted hand is bound as
a closed MPFB fist whose fingertips sink into the palm, so the fist has no hollow for a rod. `fist_solve_rob.py --place`
slid the handle palmar until it cleared the hand-bone skin, which left it on the thenar and hypothenar pads in front of
the curled fingers. The fingers could only flex further from the closed rest, so index, ring and little stayed behind
the wand, and only the long middle finger looped round its front. Its distal phalanx stood up past the shaft, and its
low-poly faces cut through the wand. `grip_audit_gate.py` passed it: the gate builds its palm channel from the bind
palm surface, which on a fist-bound hand lies 2.3 cm palmar of the knuckles, so its channel was the wrong place too.

The fix is in `build_runtime.sh`'s fist line: `--channel-back 2.2 --open 30 --palm-shift=-1.7`. The new options of
`rise_of_baa/scripts/fist_solve_rob.py` are off by default. `--palm-shift` moves the handle 1.7 cm back into the
fist's curl, near the curl centres that `scripts/fix_curl_centres.py` fits through each finger's joints. `--open`
lets the fingers open up to 30 deg from the bound fist to close round the handle. The trials (`work/fix_finger/`) were:

- palm shifts -1.5 to -2.25 cm;
- channel-back 1.2 to 3.0;
- `--enclose`.

-1.9 cm and deeper failed the gate's channel, and -1.5 left the thumb straight out.

| Check | v9 (export sha256 195445e8d983e7a185dec213de735d53ed2d73784e8c5cedcd6663e971abb2b6, wand unchanged 480b7ec1...) |
|---|---|
| Grip gate (`review/grip_audit/v9.*`) | PASS on 763 frames of 9 clips, 0 failing: axis 1.9 cm from the channel, 12 deg; depth -1.45 cm; sink 0.40 cm (v8 0.6); wrap index 162 / middle 193 / ring 169 / little 154 deg (v8 105/191/111/85), gaps at most 0.10 cm; thumb 0.06 cm |
| Digits in the wand (`scripts/fix_digit_probe.py`, vertices inside the shaft, Standing) | index 0.01, middle 0.03, ring 0.01, little 0.00, thumb 0.02 cm (v8 0.34 / 0.01 / 0.19 / 0.33 / 0). The palm's skin now reaches 0.23 cm into the shaft (5 vertices), hidden inside the fist |
| Grip by eye | before `review/grip_eye/v8/wi_a_v8g_sheet.png`, after `review/grip_eye/v9/wi_a_v9g_sheet.png` and `v9_more/wi_a_v9g_sheet.png` (`scripts/fix_grip_more.sh`): the wand passes behind all four fingers, which close round it, and the thumb lies across the index. The web spike (Open) is unchanged |
| run_gates against `review/gates/gates_v8.json` (`scripts/fix_gate_diff.py`, `fix_gate_worst.py`) | FAIL 1,800 -> 1,645 rows. Gone: grip_gap (216 rows), finger_curl_min (72; v8 -49.6 deg, v9 57.7 deg). New: palm_grip_deg 47.9 -> 71.2 deg (limit 60) and grip_penetration 0.6 -> 5.6 mm (limit 3), both on every clip. These are the joint-and-surface grip rows that the grip audit replaces: the palm surface they read is now the skin round the handle, inside the fist. arm_body on the free hand is better, 4.44 -> 3.36 mm. prop_body: Fidget 5.0 -> 13.5 mm at 1.44 s, the wand's upper end in the gown at the hip; AttackRanged 9.8 -> 3.3 mm, AttackMelee 2.9 -> 1.7 mm |
| Winding / check_viewer | 0 inverted on both GLBs / exit 0, 18 tier and clip switches (tiers A and B), 0 console errors |
| Other gates (`work/gates_all_v9.log`) | texture_quality, reduction_uv_audit and floor/gait the same as v8 |

## Open items inherited from v9

- A sharp point at the thumb-index web, seen from the thumb side in the grip close-ups (the thumb root turned 23 deg by `thumb_close.py` pinches the low-poly web). One try (coordinator: at most one), not shipped: `web_smooth.py` with Index1 counted and two rings, 8 rounds, on a copy of the Succubus viewer GLB moved the worst web triangle only from 2.25x to 2.17x its bind length and sharpened a thumb vertex. A fix wants the web's rest positions or one more edge loop there.
- The veil's inner side beside the cheeks keeps a flat paint without strands (no master shows it; A pale, B fixed
  by `hair_rim_wi.py`); visible only close up from below.
- The binding (`rise_of_baa/bindings_draft.yml`, block `L4 witch`) is live only once the Rise of Baa layer exists: its
  facing, scale 96.8, strides and the palm and wand-tip sockets want a game tour then.
- Accepted differences left unsettled by the reviews (coordinator: acceptable): A's fur boot cuffs and pauldrons, B's tiara. The model follows the masters (no fur cuffs, small pauldrons, no tiara).

## Meshy credits

| Job | Kind | Task | Credits |
|---|---|---|---|
| `wi_smart_v1` | image-to-3d, Smart Topology 15k | 01a26402-8364-7592-828a-df7d3f3a04e6 | 5 |
| `wi_multiview_v1` | multi-image-to-3d (reference) | 01a26402-95b8-7720-97e5-bae38ea3e531 | 20 |
| `wi_retex_body_a_v1` | retexture, tier A | 01a2643e-e560-72d4-9a7d-8d6a9b0e6d7c | 10 |
| `wi_retex_body_b_v1` | retexture, tier B | 01a2643f-0a9b-7509-b9c5-ed95adc56c59 | 10 |
