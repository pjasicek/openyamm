#!/usr/bin/env bash
# Succubus runtime GLB (copy of rob_witch_claude/scripts/build_runtime.sh): the witch's chain with the horns (part 11,
# rigid on the head, in the body) and the staff (joint Staff, split into rob_succubus_staff.glb, its orb glowing violet)
# instead of the wand; one tier, so no tier variants. Never installs.
# Usage: TOKEN=<lease> scripts/build_runtime_su.sh <master blend> <tag>
# Env: LADDER=<repair.py --ladder spec> (default c0.2499/0.0999,c0.2499/0.1249)
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"; repo="$(cd -- "$here/../../.." && pwd)"
G="$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python"; S="$repo/level_generation/creatures/claude_shared"
blend="$1"; tag="$2"; W="$here/work"; X="$here/export"; mkdir -p "$X"
Q() { "$@" 2>&1 | grep -v "Unexpected value\|RuntimeWarning" ; }
"$here/scripts/B.sh" export_wi.py "$blend" "$W/wi_tex_$tag.glb" "$here/scripts/tex_su.json" | tail -1
# the fist solve places the staff by its own geometry, in the Staff joint's space (prop_ref.py; split_attachment.py
# needs the LODs)
Q "$G" "$here/scripts/prop_ref.py" "$W/wi_tex_$tag.glb" Staff "$W/staff_prop_ref.glb" | tail -1
Q "$G" "$here/scripts/clips_mm9.py" "$W/wi_tex_$tag.glb" "$W/wi_clips_$tag.glb" "$here/scripts/roles_wi.json" "$W/clips_$tag.json" | tail -1 | cut -c1-200
# die2 throws the legs up from 0.25 s: eased to straight from u 0.06 (v4: 0.22, legs still raised mid-fall)
Q "$G" "$here/scripts/death_legs.py" "$W/wi_clips_$tag.glb" "$W/wi_legs0_$tag.glb" 0.95 0.06 0.30 | tail -1
# die2's neck whips 19 -> 66 -> 24 deg as she lands: 13.1 % of the head surface bad in v3, 10.4 % softened
Q "$G" "$here/scripts/soften_joint.py" "$W/wi_legs0_$tag.glb" "$W/wi_legs_$tag.glb" --clip Death --joint "Bip01 Neck" \
  --window 0.5 0.85 --keep 0.45 | tail -1
# the corpse's skirt panels kept their standing cone round the boots: a Skirt joint flattens them in Death/Dead
# the panels follow the nearer thigh part of the way (0 at the top, 0.5 from mid-thigh to the knee, 0.4 at the hem; no
# calf): v5 had 26.5 % of the 272 pelvis-led panel triangles bad in the attacks (squash across the knee line)
Q "$G" "$here/scripts/panel_thigh.py" "$W/wi_legs_$tag.glb" "$W/wi_panel_$tag.glb" --peak 0.5 --hem 0.4 | tail -1
Q "$G" "$here/scripts/skirt_settle.py" "$W/wi_panel_$tag.glb" "$W/wi_skirt_$tag.glb" | tail -1
cur="$W/wi_skirt_$tag.glb"; k=0
for list in hand_rest_wi.txt:hand_rest.py arm_separate_wi.txt:arm_separate.py; do
  f="${list%%:*}"; tool="${list##*:}"
  [[ -f "$here/scripts/$f" ]] || continue
  while IFS= read -r line; do
    [[ -z "$line" || "$line" == \#* ]] && continue
    k=$((k + 1)); nxt="$W/wi_rest${k}_$tag.glb"
    eval "$G $here/scripts/$tool $cur $nxt $line" 2>&1 | grep -v "Unexpected value\|RuntimeWarning" | tail -1 | cut -c1-200
    cur="$nxt"
  done < "$here/scripts/$f"
done
# staff fist (coordinator 2026-12-11: the handle deep in the palm, every finger curled round it; the validated gate
# rise_of_baa/scripts/grip_audit_gate.py): names mirrored so the staff hand (MM9's raw Bip01 L) is the right hand that
# fist_solve_rob.py and the gate read; the handle 3 cm behind the knuckles (v5: 1.5, index wrap 74 deg), fingers packed,
# then finger_topup.py curls a finger still under 112 deg further at its middle and tip joints (sink at most 0.35 cm).
# 2026-12-12 (v8, the witch's "what is the finger", same hand): the hand is bound as a closed fist, so --place's palm
# clearance put the handle on the palm pads in front of the curled fingers and only the middle finger looped round it,
# its tip through the shaft. Now the handle goes 1.7 cm back into the fist's curl (--palm-shift=-1.7), 2.2 cm behind
# the knuckles, and the fingers may open up to 30 deg from the bound fist (--open 30) to close round it
Q "$G" "$here/scripts/mirror_names.py" "$cur" "$W/wi_fistin_$tag.glb" | tail -1
Q "$G" "$repo/level_generation/creatures/rise_of_baa/scripts/fist_solve_rob.py" "$W/wi_fistin_$tag.glb" \
  "$W/staff_prop_ref.glb" "$W/wi_fistb_$tag.glb" --socket Staff --side R --radius 0.0073 --grip=-0.046,0.07 --place --centre \
  --wrap --pack --channel-back 2.2 --open 30 --palm-shift=-1.7 | grep -E "PLACE|skin clearance|WROTE" | cut -c1-200
Q "$G" "$here/scripts/finger_topup.py" "$W/wi_fistb_$tag.glb" "$W/staff_prop_ref.glb" "$W/wi_fistt_$tag.glb" --socket Staff \
  --radius 0.0073 --max-sink 0.35 --share=0,0.55,0.45 | grep "TOPUP WROTE" | cut -c1-300
# the thumb closed over the handle (v6 close-ups: fist_solve_rob.py rested the thumb's base on the index knuckle and left
# it straight out, 3-6 cm off the handle axis, while the gate's contact test passed): its distal lies on the fingers'
# backs or the handle, the tip over the index's middle phalanx
Q "$G" "$here/scripts/thumb_close.py" "$W/wi_fistt_$tag.glb" "$W/staff_prop_ref.glb" "$W/wi_fistc_$tag.glb" --socket Staff \
  --radius 0.0073 | grep -E "AFTER|WROTE" | cut -c1-300
Q "$G" "$here/scripts/mirror_names.py" "$W/wi_fistc_$tag.glb" "$W/wi_fist_$tag.glb" | tail -1
# the thumb web's weights smoothed (a web vertex 0.40 Thumb2 + 0.38 Thumb1 beside vertices 0.75 on the hand made a skin
# spike from the thenar in the palm close-ups; its worst triangle stretched 3.6x at the fist, 2.3x after)
Q "$G" "$here/scripts/web_smooth.py" "$W/wi_fist_$tag.glb" "$W/wi_fistw_$tag.glb" --side L | tail -1
mv "$W/wi_fistw_$tag.glb" "$W/wi_fist_$tag.glb"
# the idle and travel clips hold the fist's axis level: the staff pitched 35 deg down there (Maestro's slant)
Q "$G" "$here/scripts/staff_tilt.py" "$W/wi_fist_$tag.glb" "$W/wi_tilt0_$tag.glb" 35 | tail -1
# 2026-12-12 (v9): v8's deeper fist put the staff's butt knob into the waist, run_gates prop_body 34 mm in Fidget and
# 12 mm in Standing (orchestrator: under about 15 mm, arm or wrist out a little in those clips only): the staff arm
# opens 6 deg from the body there (trials on the v8 export, work/clear_trials/: 6 deg Fidget 6 mm, Standing 0); v10
# (orchestrator: Walking 37.7 and Running 67.0 mm too) 8 deg in Walking and Running (trials on v9: 0 and 6.6 mm)
Q "$G" "$here/scripts/staff_clear.py" "$W/wi_tilt0_$tag.glb" "$W/wi_tilt_$tag.glb" Standing=6 Fidget=6 Walking=8 Running=8 | grep -E "CLEAR"
# the staff slips flat as she falls (Death 0.45-0.85) and lies on the floor in Dead
Q "$G" "$here/scripts/staff_drop.py" "$W/wi_tilt_$tag.glb" "$W/wi_drop_$tag.glb" | grep -E "^DROP fist" | tail -1
Q "$G" "$here/scripts/palm_sockets.py" "$W/wi_drop_$tag.glb" "$W/wi_sock_$tag.glb" | tail -1
cur="$W/wi_sock_$tag.glb"
"$G" "$here/scripts/jitter_compare.py" "$W/wi_legs_$tag.glb" "$cur" Fidget,AttackRanged,AttackMelee,Death,Dead \
  "Bip01 L Hand,Bip01 R Hand,Bip01 L Forearm,Bip01 R Forearm" 2>&1 | grep -E "SPIKE|JITTER (PASS|FAIL)" || true
Q "$G" "$repo/tools/prepare_actor_glb.py" "$cur" "$X/rob_succubus_lod0.glb" | tail -1
bash "$here/scripts/lod1_seam_loop.sh" "$X/rob_succubus_lod0.glb" "$X/rob_succubus_lods.glb" | grep -E "ROUND" || true
# a failed LOD1 build leaves the previous build's file: stop rather than ship stale LODs
[[ "$X/rob_succubus_lods.glb" -nt "$X/rob_succubus_lod0.glb" ]] || { echo "LOD1 FAILED: rob_succubus_lods.glb not rebuilt"; exit 1; }
Q "$G" "$here/scripts/shrink_shadow_lods.py" "$X/rob_succubus_lods.glb" "$X/rob_succubus_lods_shadowfix.glb" Succubus | tail -1
cp "$X/rob_succubus_lods_shadowfix.glb" "$W/tiers_$tag.glb"   # one tier: no variants
run="rob_succubus_${tag}_$(date +%Y%m%d_%H%M%S)"; lr="$repo/level_generation/creatures/lod_repair_claude"
(cd "$lr" && LOD_REPAIR_RUN="$run" LOD_REPAIR_PYTHON="$lr/venv/bin/python" LOD_RENDER_CULL=1 \
  python3 "$lr/scripts/repair.py" --source "$W/tiers_$tag.glb" --ladder "${LADDER:-c0.2499/0.0999,c0.2499/0.1249}" \
  rob_succubus 2>&1 | grep -E "RESULT|rob_succubus c|rob_succubus r")
step=$(python3 "$here/scripts/ladder_step.py" "$lr/work/$run/rob_succubus/result.json")
echo "LADDER $run $step"
cp "$lr/work/$run/rob_succubus/$step.glb" "$W/ladder_$tag.glb"
Q "$G" "$S/floor/floor_fix.py" "$W/ladder_$tag.glb" "$W/floor_$tag.glb" $(cat "$here/scripts/floor_ops.txt") --ground-death Death Dead | tail -2 | cut -c1-200
# Death's first 0.2 s: she sits back faster than the thighs fold and the panels' hem went 13.9 cm under the floor (v7):
# the Skirt joint swings them forward about the pelvis just enough (31 deg at most) to keep them at -0.5 cm
Q "$G" "$here/scripts/skirt_floor.py" "$W/floor_$tag.glb" "$W/floorsk_$tag.glb" --clips Death | tail -1
mv "$W/floorsk_$tag.glb" "$W/floor_$tag.glb"
Q "$G" "$here/scripts/shadow_tiny_parts.py" "$W/floor_$tag.glb" "$W/floor_$tag.glb" | tail -1
Q "$G" "$repo/tools/split_attachment.py" "$W/floor_$tag.glb" --joint Staff --body "$X/rob_succubus.glb" --attachment "$W/staff_$tag.glb" | tail -1
Q "$G" "$S/emission.py" "$W/staff_$tag.glb" "$X/rob_succubus_staff.glb" --material SuccubusStaff --mask "$here/textures/staff_glow.png" \
  --color "0.75,0.35,1.0" --strength 2.0 --pulse 0.25,0.9 | tail -1
for f in rob_succubus.glb rob_succubus_staff.glb; do
  Q "$G" "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$X/$f" | tail -1
done
ls -la "$X/rob_succubus.glb" "$X/rob_succubus_staff.glb"
