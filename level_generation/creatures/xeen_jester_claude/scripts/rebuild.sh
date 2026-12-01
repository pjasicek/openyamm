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
run fit_jester_joints.py $W/step1.blend
run garments.py $W/step1.blend $W/step1.blend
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
run foot_level.py $W/rig_v2f.blend $W/rig_v2l.blend Standing Walking:const Hit Attack Fidget Death:until=24
# jester: the cascade arms (beat s : dwell s [: source cycles]); work/juggle.json for juggle_balls.py
run author_juggle.py $W/rig_v2l.blend $W/rig_v2j.blend ${JUGGLE:-Standing:0.3333:0.36:2 Walking:0.3333:0.36:2 Fidget:0.5:0.6}
run wrist_ease.py $W/rig_v2j.blend $W/rig_v2e.blend ${EASE_CLIPS:-Attack:R Attack:L Death:L Death:R Hit:L Hit:R}
run forearm_hinge.py $W/rig_v2e.blend $W/rig_v2.blend
FA=0.6 FA_RAMP=0.15,0.85 run twist_bones.py $W/rig_v2.blend $W/rig_v2t.blend
run weights_fix.py $W/rig_v2t.blend $W/rig_v3.blend
run finger_weights.py $W/rig_v3.blend $W/rig_v4f.blend
run reduce_rigged.py $W/rig_v4f.blend $W/rig_v4.blend
run clip_timing.py $W/rig_v4.blend $W/rig_v5t.blend
# the juggling balls: bones Ball_R/G/B keyed per clip from the posed palms (cascade, held, tossed, dropped)
# G6 repair after the blends to Standing (the kick's wind-up swings the left hand through the raised knee): needs
# work/measure_ref.blend (a previous rig_v5 copy, the final weights)
if [ -n "${CLEAR_POST:-}" ] && [ -f $W/measure_ref.blend ]; then
EASE=6 run elbow_clear.py $W/rig_v5t.blend $W/rig_v5c.blend $W/measure_ref.blend $CLEAR_POST
else cp -f $W/rig_v5t.blend $W/rig_v5c.blend; fi
run juggle_balls.py $W/rig_v5c.blend $W/rig_v5.blend
fi
