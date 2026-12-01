#!/usr/bin/env bash
# Ogre replayable chain (the giant's, adapted from xeen_sorc_claude). Run from anywhere with TOK=<lease token>;
# every Blender step goes through scripts/step.sh (lane Blender wrapper, logs in logs/) and the chain stops at the
# first failure. STAGE=rig | anim | all.
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"; repo="$(cd -- "$here/../../.." && pwd)"
cd "$repo"
. "$here/scripts/libpath.sh"
W=$here/work
run() { "$here/scripts/step.sh" "$@" || exit 1; }
STAGE=${STAGE:-all}
if [ "$STAGE" = all ] || [ "$STAGE" = rig ]; then
run step1_clean.py $W/st_v1_parts.blend $W/step1.blend
run garments.py $W/step1.blend $W/step1.blend
run fit_ogre_joints.py $W/step1.blend
[ -f "$W/finger_joints.json" ] && mv -f "$W/finger_joints.json" "$W/finger_joints.prev.json"
run build_rig.py
run fit_fingers.py $W/rig_v1.blend
run finger_joints.py $W/rig_v1.blend
run build_rig.py
run hand_frame_check.py $W/rig_v1.blend
fi
if [ "$STAGE" = all ] || [ "$STAGE" = anim ]; then
mapfile -t SETC < <(sed -e "s|\$L|$L|" "$here/scripts/set_clips.txt" | grep -v '^#' | grep .)
mapfile -t MXC < <(sed -e "s|\$MX|$MX|" "$here/scripts/mx_clips.txt" | grep -v '^#' | grep .)
run retarget.py $W/rig_v1.blend $W/rig_v2s.blend "${SETC[@]}"
run retarget_mixamo.py $W/rig_v2s.blend $W/rig_v2r.blend "${MXC[@]}"
run inplace.py $W/rig_v2r.blend $W/rig_v2i.blend Walking
RUN_SRC="$MX/Mutant Run.fbx" RUN_STRIDE=${RUN_STRIDE:-1.6} run run_fit.py $W/rig_v2i.blend $W/rig_v2f.blend
run foot_level.py $W/rig_v2f.blend $W/rig_v2l.blend Standing Walking:const Hit Attack Fidget Death:until=24
[ "${UNTIL:-}" = feet ] && exit 0
# ogre: no props, open clawed hands. G6 clearance on the previous build's final body (work/measure_ref.blend = a copy of
# rig_v5.blend): the hands on the knees in the idle, the arms against the round fur belly (CLEAR list from the gates)
if [ -f $W/measure_ref.blend ] && [ -n "${CLEAR:-}" ]; then
EASE=8 run elbow_clear.py $W/rig_v2l.blend $W/rig_v2sc.blend $W/measure_ref.blend $CLEAR
else cp -f $W/rig_v2l.blend $W/rig_v2sc.blend; fi
KEEP=0.15 run wrist_ease.py $W/rig_v2sc.blend $W/rig_v2e.blend Standing:R Standing:L Walking:R Walking:L Running:R Running:L \
  Attack:R Attack:L Hit:R Hit:L Death:L Death:R Fidget:L Fidget:R
run forearm_hinge.py $W/rig_v2e.blend $W/rig_v2.blend
FA=0.6 FA_RAMP=0.15,0.85 run twist_bones.py $W/rig_v2.blend $W/rig_v2t.blend
run weights_fix.py $W/rig_v2t.blend $W/rig_v3.blend
FBLEND=0.4 FGROW=${FGROW:-0.04} FRADIUS=0.03 run finger_weights.py $W/rig_v3.blend $W/rig_v4f.blend
run reduce_rigged.py $W/rig_v4f.blend $W/rig_v4r.blend
FINGER_K=${FINGER_K:-0.25} run fingers_relax.py $W/rig_v4r.blend $W/rig_v4.blend
run clip_timing.py $W/rig_v4.blend $W/rig_v5.blend
fi
