#!/usr/bin/env bash
# Ninja replayable chain (from the sorceress's). Run from anywhere with TOK=<lease token>; every Blender step goes
# through scripts/step.sh (heavy-job slot, logs in logs/) and the chain stops at the first failure. STAGE=rig | anim | all.
# UNTIL=grip stops before clip_timing (G1 candidate sheets on the solved grip).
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
run fit_ninja_joints.py $W/step1.blend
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
run run_fit.py $W/rig_v2r.blend $W/rig_v2f.blend
run foot_level.py $W/rig_v2f.blend $W/rig_v2l.blend Standing Walking:const Hit ${FOOT_EXTRA:-Attack AttackRanged Fidget} Death:until=24
cp -f $W/rig_v2l.blend $W/rig_v2st.blend
if [ -f $W/measure_ref.blend ] && [ -n "${CLEAR:-}" ]; then
EASE=8 run elbow_clear.py $W/rig_v2st.blend $W/rig_v2sc.blend $W/measure_ref.blend $CLEAR
else cp -f $W/rig_v2st.blend $W/rig_v2sc.blend; fi
run standing_carry.py $W/rig_v2sc.blend $W/rig_v2cc.blend Standing
run spear_clear.py $W/rig_v2cc.blend $W/rig_v2sp.blend ${BLADE_CLIPS:-Standing Running Attack AttackRanged Fidget Death}
run wrist_ease.py $W/rig_v2sp.blend $W/rig_v2e.blend ${EASE_CLIPS:-Attack:R Attack:L AttackRanged:L AttackRanged:R Death:L Death:R Walking:L Walking:R Fidget:L Fidget:R}
run forearm_hinge.py $W/rig_v2e.blend $W/rig_v2.blend
FA=0.6 FA_RAMP=0.15,0.85 run twist_bones.py $W/rig_v2.blend $W/rig_v2t.blend
KB=${KB:-1.3} run panel_bones.py $W/rig_v2t.blend $W/rig_v2p.blend
run weights_fix.py $W/rig_v2p.blend $W/rig_v3.blend
run finger_weights.py $W/rig_v3.blend $W/rig_v4f.blend
run reduce_rigged.py $W/rig_v4f.blend $W/rig_v4r.blend
SIDES=L run fingers_relax.py $W/rig_v4r.blend $W/rig_v4.blend
SIDE=R R_HANDLE=${R_HANDLE:-0.012} run grip_solve.py $W/rig_v4.blend GripRef ${GRIP_FRAME:-8}
run apply_grip.py $W/rig_v4.blend $W/rig_v4g.blend
[ "${UNTIL:-}" = grip ] && exit 0
run clip_timing.py $W/rig_v4g.blend $W/rig_v5t.blend
# the blends back to Standing (clip_timing) can carry a hand through a thigh: a last clearance on the final body
if [ -n "${CLEAR_POST:-}" ]; then
cp -f $W/rig_v5t.blend $W/rig_v5t_ref.blend
EASE=6 run elbow_clear.py $W/rig_v5t.blend $W/rig_v5.blend $W/rig_v5t_ref.blend $CLEAR_POST
else cp -f $W/rig_v5t.blend $W/rig_v5.blend; fi
# the leaning run and the hit push the thigh behind the rigid jacket tails: swing the tails bone clear (final weights)
cp -f $W/rig_v5.blend $W/rig_v5c.blend
run tails_clear.py $W/rig_v5c.blend $W/rig_v5.blend ${TAIL_CLIPS:-Running:loop Hit Walking:loop}
fi
