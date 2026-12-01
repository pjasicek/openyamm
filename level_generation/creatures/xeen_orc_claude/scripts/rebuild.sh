#!/usr/bin/env bash
# Orc replayable chain (natm's spear-and-shield chain on the witch/sorceress step wrapper). Run with TOK=<lease token>;
# every Blender step goes through scripts/step.sh (heavyslot) and the chain stops at the first failure.
# STAGE=rig | grip | anim | all. 'grip' is the first-pass that writes work/grip_pose.json (author_carry/author_attack
# need it): retarget, twist, weights, fingers, reduce, grip_solve.
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"; repo="$(cd -- "$here/../../.." && pwd)"
cd "$repo"
. "$here/scripts/libpath.sh"
W=$here/work
run() { "$here/scripts/step.sh" "$@" || exit 1; }
export CAP=${CAP:-6}
STAGE=${STAGE:-all}
if [ "$STAGE" = all ] || [ "$STAGE" = rig ]; then
run step1_clean.py $W/st_v1_parts.blend $W/step1.blend
run garments.py $W/step1.blend $W/step1.blend
run fit_orc_joints.py $W/step1.blend
[ -f "$W/finger_joints.json" ] && mv -f "$W/finger_joints.json" "$W/finger_joints.prev.json"
run build_rig.py
run fit_fingers.py $W/rig_v1.blend
run finger_joints.py $W/rig_v1.blend
run build_rig.py
run hand_frame_check.py $W/rig_v1.blend
fi
mapfile -t SETC < <(sed -e "s|\$L|$L|" "$here/scripts/set_clips.txt" | grep -v '^#' | grep .)
mapfile -t MXC < <(sed -e "s|\$MX|$MX|" "$here/scripts/mx_clips.txt" | grep -v '^#' | grep .)
if [ "$STAGE" = grip ]; then
run retarget.py $W/rig_v1.blend $W/rig_v2s.blend "$L/Armed.glb:ArmedIdle:GripRef" "${SETC[@]}"
FA=0.6 FA_RAMP=0.15,0.85 run twist_bones.py $W/rig_v2s.blend $W/rig_v2t.blend
run weights_fix.py $W/rig_v2t.blend $W/rig_v3.blend
run finger_weights.py $W/rig_v3.blend $W/rig_v4f.blend
run reduce_rigged.py $W/rig_v4f.blend $W/rig_v4.blend
GRIP_TILT=0 R_HANDLE=0.015 SIDE=R run grip_solve.py $W/rig_v4.blend GripRef 8
fi
if [ "$STAGE" = all ] || [ "$STAGE" = anim ]; then
run retarget.py $W/rig_v1.blend $W/rig_v2s.blend "$L/Armed.glb:ArmedIdle:GripRef" "${SETC[@]}"
run retarget_mixamo.py $W/rig_v2s.blend $W/rig_v2r.blend "${MXC[@]}"
run run_fit.py $W/rig_v2r.blend $W/rig_v2f.blend
run foot_level.py $W/rig_v2f.blend $W/rig_v2l.blend Standing Walking:const Hit Cast Fidget Death:until=24
SIDE=R run author_carry.py $W/rig_v2l.blend $W/rig_v2c.blend Standing:0.3 Walking:0.3 Running:0.35:Running Hit:0.4:Standing:pelvis:ref Fidget:0.3:Standing:pelvis:ref
[ "${UNTIL:-}" = carry ] && exit 0
run author_attack.py $W/rig_v2c.blend $W/rig_v2a.blend
SPEAR_RANGE=${SPEAR_RANGE:--0.95,0.99} run spear_clear.py $W/rig_v2a.blend $W/rig_v2sp.blend Death Cast Hit Attack
# G6 on the final body (work/measure_ref.blend = a previous build's rig_v5): the left forearm/hand out of the big belly
# and hips, the spear shaft out of the body (wrist moved along the outward normal, eased +-8 frames)
if [ -f $W/measure_ref.blend ]; then
EASE=8 run elbow_clear.py $W/rig_v2sp.blend $W/rig_v2ec.blend $W/measure_ref.blend ${CLEAR:-Standing:L:forearm:loop Walking:L:forearm:loop \
  Running:L:forearm:loop Attack:L:forearm Cast:L:forearm Hit:L:forearm Fidget:L:forearm Death:L:forearm Death:R:forearm \
  Running:R:staff:loop Walking:R:staff:loop Attack:R:staff Fidget:R:staff Hit:R:staff Death:R:staff Cast:R:staff}
else cp -f $W/rig_v2sp.blend $W/rig_v2ec.blend; fi
run wrist_ease.py $W/rig_v2ec.blend $W/rig_v2.blend Cast:L Hit:R Death:R Death:L Attack:L
FA=0.6 FA_RAMP=0.15,0.85 run twist_bones.py $W/rig_v2.blend $W/rig_v2t.blend
run weights_fix.py $W/rig_v2t.blend $W/rig_v3.blend
run finger_weights.py $W/rig_v3.blend $W/rig_v4f.blend
run reduce_rigged.py $W/rig_v4f.blend $W/rig_v4r.blend
SIDE_ONLY=L FINGER_K=0.5 run fingers_relax.py $W/rig_v4r.blend $W/rig_v4.blend
GRIP_TILT=0 R_HANDLE=0.015 SIDE=R run grip_solve.py $W/rig_v4.blend GripRef 8
run apply_grip.py $W/rig_v4.blend $W/rig_v5g.blend
run clip_timing.py $W/rig_v5g.blend $W/rig_v5.blend
fi
