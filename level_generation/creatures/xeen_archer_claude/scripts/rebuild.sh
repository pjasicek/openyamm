#!/usr/bin/env bash
# Evil Archer replayable chain (m154's archer route: natm/bar1 rig-first, mirrored Mixamo archery; witch/sorc helpers).
# STAGE=rig: cleanup -> garments -> joints -> rig + fingers;  STAGE=anim: clips -> run fit -> feet -> clearances ->
# twist -> weights -> fingers -> reduction -> grip -> timing -> bow tracks. Every Blender step goes through
# scripts/step.sh (lease + the model-remake heavy slot); the chain stops at the first failure.
set -euo pipefail
export BLADE_T=${BLADE_T:--0.7,0.7}   # the bow along the grip axis (1.46 m) for sword_clear.py and g6_contacts.py
cd "$(dirname "$0")/.."
P=$(pwd)
. scripts/libpath.sh
run() { scripts/step.sh "$@" || exit 1; }
W=$P/work
STAGE=${STAGE:-all}
if [ "$STAGE" = all ] || [ "$STAGE" = rig ]; then
run step1_clean.py $W/st_v2_parts.blend $W/step1.blend
run garments.py $W/step1.blend $W/step1.blend
WRIST_FROM=${WRIST_FROM:-meshy} ELBOW_FROM=${ELBOW_FROM:-meshy} ANKLE_FROM=${ANKLE_FROM:-meshy} python3 scripts/compose_joints.py | grep ELBOW
rm -f work/finger_joints.json
run build_rig.py
run fit_fingers.py $W/rig_v1.blend
run finger_joints.py $W/rig_v1.blend
run build_rig.py
run hand_frame_check.py $W/rig_v1.blend
fi
if [ "$STAGE" = all ] || [ "$STAGE" = anim ]; then
mapfile -t SETC < <(sed -e "s|\$L|$L|" "${SET_LIST:-scripts/set_clips.txt}" | grep -v '^#' | grep .)
mapfile -t MXC < <(sed -e "s|\$MX|$MX|" "${MX_LIST:-scripts/mx_clips.txt}" | grep -v '^#' | grep .)
run retarget.py $W/rig_v1.blend $W/rig_v2s.blend "$L/Armed.glb:ArmedIdle:GripRef" "${SETC[@]}"
run retarget_mixamo.py $W/rig_v2s.blend $W/rig_v2m.blend "${MXC[@]}"
run concat_actions.py $W/rig_v2m.blend $W/rig_v2k.blend AttackRanged=Draw+Recoil
# the archer stands side-on for the shot (arrow and head ahead); the source's bow stance narrowed, legs by IK (m154)
run bow_stance.py $W/rig_v2k.blend $W/rig_v2r.blend AttackRanged
run run_fit.py $W/rig_v2r.blend $W/rig_v2f.blend
run foot_level.py $W/rig_v2f.blend $W/rig_v2.blend Standing Walking:const Hit Fidget FidgetFull Attack AttackRanged Death:until=${DEATH_UNTIL:-18} Running:rollonly
# bow out of the body where the source arms carry it through the legs (grip_pose.json from the previous grip solve)
[ -f work/grip_pose.json ] && run sword_clear.py $W/rig_v2.blend $W/rig_v2c.blend Fidget FidgetFull Death Running Hit Attack AttackRanged Walking Standing || cp $W/rig_v2.blend $W/rig_v2c.blend
FA=0.6 FA_RAMP=0.15,0.85 run twist_bones.py $W/rig_v2c.blend $W/rig_v2t.blend
run weights_fix.py $W/rig_v2t.blend $W/rig_v3.blend
SMOOTH_PASSES=${SMOOTH_PASSES:-3} run finger_weights.py $W/rig_v3.blend $W/rig_v4f.blend
run reduce_rigged.py $W/rig_v4f.blend $W/rig_v4.blend
SPREAD_MAX=${SPREAD_MAX:-60} GRIP_TILT=0 R_HANDLE=${R_HANDLE:-0.016} run grip_solve.py $W/rig_v4.blend GripRef 8
THUMB_CURL=${THUMB_CURL:-${LEFT_CURL:-1}} LEFT_CURL=${LEFT_CURL:-1} run apply_grip.py $W/rig_v4.blend $W/rig_v5g.blend
fi
if [ "$STAGE" = all ] || [ "$STAGE" = anim ] || [ "$STAGE" = tail ]; then
LEAD=${LEAD:-0.15} LEAD_R=${LEAD_R:-0.1} run clip_timing.py $W/rig_v5g.blend $W/rig_v5t.blend
run walk_bob.py $W/rig_v5t.blend $W/rig_v5t.blend
run arm_clear.py $W/rig_v5t.blend $W/rig_v5a.blend ${ARM_CLEAR:-Walking:L Walking:R Standing:R Fidget:R Hit:R Attack:R AttackRanged:R AttackRanged:L Death:R}
# wrist swing gate (<= 60 deg): the excess bend of the listed hands eased (sorc/witch wrist_ease.py) BEFORE the bow is
# cleared from the body (an eased hand moves the bow)
LIMIT=${WRIST_LIMIT:-50} run wrist_ease.py $W/rig_v5a.blend $W/rig_v5e.blend ${WRIST_EASE:-Attack:R AttackRanged:L AttackRanged:R Death:L Death:R Running:L Fidget:R}
# hand twist steps smoothed (twist_smooth.py): the draw hand turning the arrow out of the quiver (46 deg in one frame at 16), the release, the fall, the club blow
run twist_smooth.py $W/rig_v5e.blend $W/rig_v5e.blend ${TWIST_SMOOTH:-AttackRanged:L:8:26 AttackRanged:L:33:55 Death:L Death:R Attack:R:18:32}
SUB=0,0.5 run sword_clear.py $W/rig_v5e.blend $W/rig_v5b.blend Standing Walking Running Attack AttackRanged Fidget Hit
SUB=0,0.5 MAX_TURN=${DEATH_MAX_TURN:-75} run sword_clear.py $W/rig_v5b.blend $W/rig_v5c.blend Death
# a second pass: the first pass's smoothing left the Fidget's lower limb 4 cm in the body at a half frame
SUB=0,0.5 run sword_clear.py $W/rig_v5c.blend $W/rig_v5c.blend Fidget Attack
FA=0.6 run rebake_twist.py $W/rig_v5c.blend $W/rig_v5w.blend Attack AttackRanged Fidget Hit Death Walking Running Standing
run bow_tracks.py $W/rig_v5w.blend $W/rig_v5.blend
# the long cape of tiers B/C (make_cape.py once on the rest body): bones and the lower piece's swing per clip
[ -f work/cape_frame.json ] && run cape_tracks.py $W/rig_v5.blend $W/rig_v5.blend Standing Walking Running Attack AttackRanged Hit Death Fidget
fi
