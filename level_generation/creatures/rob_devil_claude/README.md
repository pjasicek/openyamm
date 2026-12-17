# rob_devil (Rise of Baa N1 Baa devil: Pit Fiend 664, 665, 680 and Pit Lord 666; Maestro xm1023)

## Audit F5: region weights f5b (2026-12-12, audit lane F5, audit row 2; on F1's fist and F2's corpse)

Tier C showed thin bright red hairlines along every UV chart border (cheeks, forehead, neck, chest, hands) and a red
rim at each horn base. Cause: `compose_dv.py` and `compose_head_dv.py` blurred the region weights with the empty
gutter counted as 0, so chart-border skin texels kept a weight of 0.5-0.7 and C's raw red paint showed through its
dark maroon ramp (`gutter_fill.py` keeps every texel a triangle touches, so it never repaired them). Both now use
`blur_in` (a normalised blur inside the charts) with full weight on every skin texel; in the head set the red texels
of horn faces (the body paint at each horn root; the horn class is per face) take the skin weight too. Partial skin
texels: body 170k -> 14k, head 312k -> 2.4k; base colour unchanged. `scripts/whip_cfg.json` gains F2's whip damping
(`roles.Death.damp` 0.97, run by `corpse_fix.sh`): the whip lies on the floor at the Death end. Rebuilt with
`scripts/f3_rebuild_dv.sh f5b`; far LODs r25_12 accepted; GRIPGATE PASS, graft seam PASS, winding 0, bone stretching
0, texq atlas 72.0 % / 59.1 %, arm gate equal to F1's f6dcf6c1 (Death/Dead hands 2-3 cm as before). Export sha256
c73cb075. Pre-F5 scripts, masks, textures and export are in `work/before_f5/`. Proof
`rise_of_baa/audit_20261212/devil/fix_F5/dv_c_head.jpg`, `dv_c_hands.jpg`, `dv_c_motion_misc.jpg`.

## Wrist graft fix f3a (2026-12-12, audit lane F3; INSTALLED 2026-12-12 by rise_of_baa/scripts/f3_install.sh, work/install/)

The audit's torn wrist ring (sawtooth Meshy forearm flaps over the MPFB hand's base, differing weights) is closed by
`scripts/wrist_bridge_dv.py` (uv_v1 -> `work/uv_v2.blend`): the body forearm (part 1 only, so the whip stays) is
bisected at t 0.84 and the hand stub at 0.90, the planar rings are zipped with a band in the hand's own wrist UVs,
and both pieces take one weight profile over t 0.55-1.02. `rise_of_baa/scripts/seam_tone.py` retones the formerly
hidden, AO-dark base to the skin either side (r6 base colour kept as `work/f3/dv_basecolor_r6.png`). Run all with
`scripts/f3_rebuild_dv.sh <rev>` (bridge, dump, tone, gutter fill, runtime build with the far LOD ladder, viewer,
gates); r6 export kept as `work/f3/rob_devil_r6.glb`. `gates_py.sh` now runs the graft seam gate
(`review/gates/graft_seam.txt`): PASS, 0 open edges in every clip. Whip GRIPGATE PASS. Export sha256 d8f6bcb1.
The Magog King carries the same script (`rob_magog_claude/scripts/f3_rebuild_mg.sh`).

## Handoff 2026-12-11 (L2 stopped by the coordinator; the job moves to a new orchestrator)

**State: installed r6 (2026-12-11), with its 1K head set from L1's head masters (r5). Nothing is in progress.**
- The known gaps are listed under "Open" below:
  - the attack motion ratio is 0.65;
  - foot_yaw and head penetration read above MM9;
  - the head set's horns use the body paint.
- None of them is being worked on.
- Lease `engine_rob_devil` was released 2026-12-11 (token `60cc70c0...`).
- The Magog King (`../rob_magog_claude/`, installed) had its lease `engine_rob_magog` released at the same time (token `0ea1f301...`).


Lane L2 pilot (`../rise_of_baa/lanes/L2.md`), the job's first N pilot. **Installed 2026-12-11** (user approved the
route on r4; r5 adds the coordinator's open items and the 1K head set): `scripts/install.sh` ->
`assets_source/engine/models/rob_devil.glb` (sha256 `8cd4c32b...`, the export) and its cooked copy in
`assets_dev/engine/models/`; winding 0 inverted on the export and both installed files; `--headless-validate-actor-models
--all-worlds` 1378 descriptors, 0 refused (`work/install.txt`, `work/validate_actor_models.log`). Draft binding: `../rise_of_baa/bindings_draft.yml` (L2 devil block,
skins dv_a/dv_b/dv_c, scale 115.4). The Archdevil, Executioner and Magog King follow on this rig.
Output: `export/rob_devil.glb`. Review viewer: `review/viewer/` (http://127.0.0.1:8912/level_generation/creatures/rob_devil_claude/review/viewer/).

## Route: donor rig MM9 STAGE1DEMON (`mm9_lesserdemon`), MM9 clips, own whip

Why STAGE1DEMON: of the named candidates it is the MM9 humanoid demon with an upright two-legged body, a single head
chain (`Xneckbase`..`Xhead`, jaw and tongue), a full clip set (stand, walk, run, fidgets, taunt, block, three
attacks, dodges, winces, die, backpedals) and a tail chain left unweighted, so the Magog King (family 4) can weight
its tail on the same rig and the Archdevil (family 2) can add armour pieces on the same bones. GREATERDEMON is
winged and quadruped-leaning; the source-frame rig would need library clips (the rework's lesson: MM9 clips first).
The devil's plantigrade feet keep their own direction on the donor's semi-digitigrade foot (`KEEP_OUR_FOOT`).

1. Masters `references_hd/` (passed, reviews round 2 and 3). `scripts/prep_uploads.py` -> `uploads/`: alpha >= 240 ->
   255, < 8 -> 0, RGB zeroed under transparency; 03/04 graded to 01's skin median (gain 0.906/0.857/1.111), ripple
   blurred out, the white sigil fleck on the edge-on front panel filled with panel brown (`uploads/prep_report.json`).
2. Meshy Smart Topology `devil_smart_v1` (5 cr) -> `clean_dv.py` (part labels, head symmetry, mirror) ->
   `fit_dv.py` (joints translated onto the mesh, MM9 rest rotations kept; loincloth panels blended by height) ->
   `rig_dv.py` (bone heat on a voxel proxy, rigid head and loose pieces) -> `graft_hands.py` (MPFB five-finger hands
   mapped to the donor's four-digit hands) -> `finish_dv.py` (half-rotation helpers, reduction by region).
3. `fist_dv.py calc`: the right fist curled about the across-palm axis, the thumb searched over the index finger; the
   grip line through the fist. `fist_dv.py keys` holds the fist in every clip (the left hand keeps MM9's motion).
   **Superseded in r6** (user feedback 2026-12-11, `review/user_feedback/20261211_whip_not_in_hand.png`: the handle lay
   across the back of the hand, 13.6 cm from the wrist and 1.3 cm on the dorsal side, the fingers half open below it):
   `grip_solve_dv.py solve` (after mm6_bar1 `grip_solve.py`) puts the handle across the palm channel under the
   proximal phalanges (axis = index -> pinky, off the palm skin by its 2.3 cm radius; butt 1.8 cm past the little
   finger's knuckle, the lash leaving on the thumb-index side; the handle turned end for end about the vertical so the
   bind coil still hangs) and solves the fist around it per finger (three flex angles by grid search, skin at handle
   radius + finger half-thickness + 2 mm; the thumb searched to wrap the handle with its pad on the index), writing
   `work/grip_v2.json`. `grip_solve_dv.py apply` moves the whole whip rigidly into that grip in the bind pose (whip
   vertices, inverse binds, `Whip_Grip` rest); `build_runtime_dv.sh` runs it on the textured export and keys the new
   fist. Gate `grip_gate_dv.py` (in `gates_py.sh`, every clip at 48 fps): the handle axis within 1.2 cm and 20 deg of
   the palm channel, no handle vertex above the back-of-hand skin, finger gaps <= 1 cm, skin into the handle <= 8 mm.
   Close-ups: `hand_closeups.sh` (viewer, idle / walk / attack contact / death start, front / side / below).
   L7's `grip_sheet.py` (copied, `--fingers` added) runs beside it: it samples the handle and fist surfaces and reads
   0 mm over the back of the hand on every frame. It also read 0 mm on the broken r5, so `grip_gate_dv.py` is the
   gate that catches the original fault (r5: axis 7.1 cm off the channel, handle 4.2 cm above the back of the hand).
   The AO was baked with the old handle lying on the back of the hand, and its shadow showed as a dark band there:
   `bake_ao_dv.py` with `GRIP=work/grip_v2.json` moves the whip faces into the new grip before the bake, then the
   textures are composed again (`r6b.sh` / `r6c.sh`; r5 maps kept in `work/textures_r5/`, r5 GLB in
   `export/rob_devil_r5_installed.glb`). r6 results: GRIPGATE PASS on 18 clips (axis 0.39 cm / 1.1 deg off the
   channel, handle 1.6 cm below the back of the hand, finger gaps <= 0.57 cm); grip_sheet 0 mm on every clip, wrap
   index 145 / middle 156 / ring 151 / pinky 57 deg, thumb 99 deg (the pinky is short; the thumb, 15.4 cm against
   the 19.2 cm reach to the index middle phalanx, meets the index fingertip); right hand arm_hand 0.1 cm (r5 1.7);
   run_gates 944 FAIL against MM9's 927 (r5 921; above MM9 in elbow hyperextension 104/80, foot yaw 64/20, elbow
   flexion 96/88, head penetration 4/0); check_viewer exit 0. Reinstalled 2026-12-11.
4. `whip_dv.py` (0 credits): the burning whip of `references_hd/prop_whip/`, a bound grip (bone `Whip_Grip` under
   `Bip01 R Hand`) and a 1.75 m tapered lash on 24 bones (`Whip01`..`Whip24`) in a hanging coil (Maestro's standing
   loop), `Socket_WhipTip` at the tip. 1,632 triangles, in the body atlas.
5. `whip_keys.py` + `whip_cfg.json`: a rope simulation per clip (Verlet, gravity, pull toward the coil turned with the
   pelvis yaw, follow-the-leader lengths, floor, leg and hip capsules). AttackMelee lets the coil go at 0.08-0.14 s,
   the lash flies over the head with the arm (0.2 s), cracks forward onto the floor (tip 1.61 m from the fist at
   0.45-0.5 s, Maestro's frames 6-7 of 10) and recoils into the coil by the end. Loops are simulated three times
   (seamless); one-shots start and end on Standing's whip pose; Death lets it fall and Dead keeps it.
6. Clips (`clips_mm9.py`, `roles_dv.json`): every MM9 STAGE1DEMON clip by role; AttackMelee = Hattack1 (contact
   0.45 s). `half_keys.py` (helpers found in the GLB), `arm_bump.py Death:L` (left hand 10.5 cm into the body -> 0.1).
7. UVs `uv_dv.py` (uv_atlas PartUV + sparrow; the whip in the atlas, left out of the upload): body 2K, atlas 74.5 %,
   stretch p90 1.2. Head layout HeadUV (59 %) made for the 1K head set.
8. Meshy retexture `retexture_body_v1` (10 cr, meshy-7, 4K, multiview 01/03/02/04) -> `compose_dv.py --stage raw`
   (4K -> 2K once, AO `bake_ao_dv.py`, the whip's texels baked from `03_strand.png` by `whip_tex.py`, braid relief
   normal) -> grade -> `--stage final` (skin half way toward Maestro's lit median, region mask R leather, G whip,
   B skin; tiers; emission mask = whip cracks + eyes) -> `fill_dv.sh` (gutter fill on `work/layout_v1.glb`).
9. Head set (r5): L1's head turnaround `references_hd/head/` (04 = 03 mirrored, original in `head/raw/`) ->
   `head_prep.py` -> `uploads/head/` (alpha clamp, profiles scaled to the front by crown and chin, one skin tone,
   skull highlights compressed) -> Meshy `retexture_head_v1` (10 cr, on `uploads/meshy/head_v1.glb`, HeadUV) ->
   `bake_ao_dv.py` head AO -> `compose_head_dv.py --stage raw|final`: 1K colour graded, skin matched to the body
   paint's median on the same faces, horns taken from the body set (the head masters' horns are shorter and turned),
   neck seam feathered over 3 cm to the body paint, eyes to `dv_head_emission_mask.png`, region mask skin only with the
   body's ramps (second material entry in `dv_ramps.json`); `fill_dv.sh` fills both sets.
10. `build_runtime_dv.sh`: export (BaaDevil_A + BaaDevilHead_A), clips, `posture_dv.py` (upright layer toward the bind,
   knees 18 deg straighter with hip and foot compensation, feet 20 deg toe-in in every clip), helpers, fist, floor
   pre-pass with the whip hidden (`prefloor.py`: the corpse grounds on its body, then the lash lies on that floor),
   `head_bump.py` (Death 0.4-1.25 s: the thrown-back head 25 deg less, out of the nape), whip, `arm_bump.py`,
   `hand_weights.py` (thumb-web vertex pairs 1-3 mm apart share one skin), prepare, LODs, shadow fix, tiers, floor,
   winding, emission (body, then head eyes), then `lods_ladder_dv.sh` (lod_repair ladder: LOD2/LOD3 with their own
   unwrap and maps, 0 faces off their charts; shadow feet). `final_r5.sh`: viewer, shots, gates, run_gates, check.

Tiers (all four MonList rows share xm1023, one palette and one tint, `references_hd/TIERS.md`): A = Maestro's red and
orange fire; B (665, 680) oxblood skin, black leather, crimson fire; C (666 Pit Lord) dark maroon skin, pale leather,
white-gold fire (the viewer label said charcoal; it is dark maroon). B and C are our choice.

Rebuild: `scripts/tex.sh compose_dv.py --stage final`, `scripts/tex.sh compose_head_dv.py --stage final`,
`scripts/fill_dv.sh`, `scripts/build_runtime_dv.sh`, `scripts/final_r5.sh`,
`scripts/viewer.sh <rev>`, `scripts/all_shots.sh`, `scripts/gates_py.sh` (summary `review/gates/summary.txt`).
Untextured clip check: `scripts/quick_dv.sh <blend> <tag>` and `clay_frames.py`.

## Numbers (r5, installed)

LOD0 9,887 tris (body 7,465 + head 2,422 incl. the whip's 1,632; LODs 4,942 / 2,466 / 1,229 after the ladder);
body 2K atlas 73.7 %, stretch p90 1.2; head 1K atlas 59.1 %, stretch p90 1.22; winding 0 inverted; bone stretching 0;
reduction UV audit LOD2/LOD3 0 escaping (r4: 117/136), LOD1 9 (colour error 6); check_viewer exit 0 (3 tiers, 18
clips). Credits 25 (devil_smart_v1 5, retexture_body_v1 10, retexture_head_v1 10).

Whip (`whip_keys.py`, r5): Mueller's dynamic follow-the-leader velocity correction, a fold limit (neighbouring
segments turn at most ~106 deg), inelastic floor and leg contacts with floor friction, coil pulls that keep only part
of their move as velocity (the stiff-spring ringing made hairpins), parallel-transported bone frames with a twist
relaxed toward the rest frame (no 180-degree flips between keys), and per-clip density (AttackMelee and Death keys at
180 and 360 fps) and floor gap (Death 2.5 cm while it falls, 8 mm at rest). Lowest lash vertex at a 4 ms step:
AttackMelee +8 mm, Death +2 mm (r4: -30 / -41 mm). Death lets the coil go limp (pull 0 after 2 s).

run_gates (`review/gates/run/`, MM9 STAGE1DEMON's own run with the same config in `run_mm9/`): FAIL 921 against
MM9's 927 (r4: 1,049 against 954). gates.json now names the MPFB fingers and the whip as the right limb (the grip
inside the fist was counted as arm-body penetration). Above MM9: elbow flexion/hyperextension (96/104 against 88/80,
the gate's 180-degree hinge-sign reading on both arms where MM9 shows it on one), foot_yaw (64 against 20: Standing
21 deg after the toe-in, Maestro's own feet turn out; the loops read 37-120 deg on the lifted plantigrade sole) and
head_penetration (4 rows: Death 2.15 s and Dead, 12-19 mm, the lying head against the arm). Arm-body penetration
11 against 49, floor 0 against 5.

Motion against MM9 STAGE1DEMON (`review/motion/`): Standing 0.58 (proportions), AttackMelee 0.65, Walking 1.0,
Running 0.9; worst region beyond Standing: head 6.9 % (AttackRanged).

Arm and hand gate: left hand 0 frames over 1 cm in every clip but Dead (1.1 cm); right hand a constant 1.7 cm (the
whip grip inside the fist, by design).

## Open

- Attack motion ratio 0.65 against the 0.9 target (Standing's own 0.58 shows proportions, not timing).
- foot_yaw and head_penetration above MM9 (see Numbers); elbow rows are the gate's hinge-sign reading.
- The head set's horns use the body paint at the body atlas density (softer rings than the head retexture's own).

## Audit fix lane F2 (2026-12-12): corpse on the floor

REVIEW row 3 (the corpse froze in a push-up on one knee, torso 39 cm and pelvis 28 cm up, legs 10 cm up, the left
arm popping 17 cm from Death end to Dead). `scripts/corpse_fix.sh`, run by `scripts/build_runtime_dv.sh` after the
emission step: the keys of `scripts/corpse_fix_keys.json` (`rise_of_baa/scripts/corpse_fix.py solve` on the pre-fix
export with `scripts/corpse_fix_spec.json`): Dead swings the left thigh back, lowers the body onto its chest, lifts the
legs out of the floor and straightens the knees onto it; Death eases every Bip01/X joint into it from 1.6 to 2.5 s
(helpers `*_h` left out) and stays above the floor. Then `half_keys.py` (HALF_CLIPS=Death,Dead) keys the helpers again
and `whip_keys.py` (WHIP_CLIPS=Death; Dead holds its last frame) simulates the whip again; the other clips keep their
keys. Idempotent. Export db49f145 (pre-fix d8f6bcb1 in `work/corpse_fix/rob_devil_pre_corpse.glb`). corpse_check
PASS: torso 1.5 cm, pelvis 3.3, legs 0, pop 0, whip tip lowest 1.3 cm in Death. Proof:
`rise_of_baa/audit_20261212/devil/fix_F2/`. Included in the installed F5 build c73cb075 with the additional whip damping.

## Audit fix lane F1 (2026-12-12): a tighter whip fist

The grip gate's new front-cover rule (35 %, `rise_of_baa/scripts/grip_audit_gate.py`) failed r6's fist at 31.4 %: the
index, middle and ring fingers hooked over the handle (wraps 118 / 137 / 129 deg). `grip_solve_dv.py solve` with
`FINGER_GAP=-0.003` (the fingers' bone line 3 mm inside radius + half-thickness; r6 used +0.002) gives
`work/grip_v3.json`: its finger quaternions, r6's pinky kept, every handle placement field equal to `grip_v2.json`
(the whip is not moved, so no AO bake). `build_runtime_dv.sh` keys that fist in every clip again after the corpse fix
(the corpse keys carry r6's fist into Death and Dead; env `FIST` picks another json). Applied to F2's export db49f145
with `fist_dv.py keys` (`rise_of_baa/audit_20261212/fix_f1/devil_final.sh`); export f6dcf6c1, not installed.
- Grip gate (every clip): front 31.4 -> 40.0 %, wraps 126 / 147 / 133, sink 0.73 cm (limit 0.8), PASS (r6 FAIL).
- grip_gate_dv PASS (skin into the handle 0.69 cm, was 0.23); grip_sheet back 0 mm, wraps 159 / 178 / 172 (were
  145 / 156 / 151), thumb gap 1.1 mm (3.8); graft seam PASS; winding 0; LODs untouched (clip keys only).
- Arm and hand, right: hand into body 0.4 cm at frame 0 of the idle clips (was 0.1; a fingertip on the palm), Death
  3.1 cm (F2's 2.8), every other clip within 0.2 cm; finger stretch max 1.97 (1.6).
- Proof: `rise_of_baa/audit_20261212/devil/fix_F1/` (grip sheets before/after, gates/).
