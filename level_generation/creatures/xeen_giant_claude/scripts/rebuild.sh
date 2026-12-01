#!/usr/bin/env bash
# Giant replayable chain (adapted from xeen_sorc_claude). Run from anywhere with TOK=<lease token>;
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
run fit_giant_joints.py $W/step1.blend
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
run foot_level.py $W/rig_v2f.blend $W/rig_v2l.blend Standing Walking:const Hit AttackRanged Attack Fidget Death:until=24
[ "${UNTIL:-}" = feet ] && exit 0
# the D22 stance: both fists beside the belly, forearms forward, hooks up (carry.json); the right arm keeps its own
# chop and throw, the left carries through them
SIDE=R run author_carry.py $W/rig_v2l.blend $W/rig_v2c1.blend Standing:0.3 Walking:0.3 Running:0.15:Running \
  Hit:0.4:Standing:pelvis:ref Fidget:0.35:Standing:pelvis:ref Death:0.5:Death:chest:ref
SIDE=L run author_carry.py $W/rig_v2c1.blend $W/rig_v2c.blend Standing:0.3 Walking:0.3 Running:0.15:Running \
  Hit:0.4:Standing:pelvis:ref Fidget:0.35:Standing:pelvis:ref Death:0.5:Death:chest:ref \
  Attack:0.25:Standing:chest:ref AttackRanged:0.25:Standing:chest:ref
[ "${UNTIL:-}" = carry ] && exit 0
# G6 clearance on the previous build's final body (work/measure_ref.blend = a copy of rig_v5.blend), inside test confirmed
# by ray parity (polish pass): the chop's and the throw's follow-through cross the belly, both arms in the fall, the left
# forearm at the roar's start. The 14.7-14.9 cm left-forearm readings of Running/Fidget were normal-test-only (README)
CLEAR=${CLEAR-"Attack:R:both AttackRanged:R:both Death:R:both Death:L:both Fidget:L:forearm Walking:L:forearm:loop"}
if [ -f $W/measure_ref.blend ] && [ -n "${CLEAR:-}" ]; then
EASE=8 run elbow_clear.py $W/rig_v2c.blend $W/rig_v2sc.blend $W/measure_ref.blend $CLEAR
else cp -f $W/rig_v2c.blend $W/rig_v2sc.blend; fi
run wrist_ease.py $W/rig_v2sc.blend $W/rig_v2e.blend Standing:R Standing:L Walking:R Walking:L Running:R Running:L \
  Attack:R Attack:L AttackRanged:R AttackRanged:L Hit:R Hit:L Death:L Death:R Fidget:L Fidget:R
run forearm_hinge.py $W/rig_v2e.blend $W/rig_v2.blend
FA=0.6 FA_RAMP=0.15,0.85 run twist_bones.py $W/rig_v2.blend $W/rig_v2t.blend
run weights_fix.py $W/rig_v2t.blend $W/rig_v3.blend
FBLEND=0.4 FGROW=0.065 FRADIUS=0.03 run finger_weights.py $W/rig_v3.blend $W/rig_v4f.blend
run reduce_rigged.py $W/rig_v4f.blend $W/rig_v4.blend
# both fists closed on the hook handles (source grips: armed idle right, shield idle left, frame 0), one pose file per side
FIXED_CURL=${FIXED_CURL-"1:70,90,60"} KNUCKLE=${KNUCKLE:-35,60} SIDE=R R_HANDLE=0.017 run grip_solve.py $W/rig_v4.blend GripRef 0
FIXED_CURL=${FIXED_CURL-"1:70,90,60"} KNUCKLE=${KNUCKLE:-35,60} SIDE=L R_HANDLE=0.017 run grip_solve.py $W/rig_v4.blend GripRefL 0
run apply_grip.py $W/rig_v4.blend $W/rig_v5g.blend
run clip_timing.py $W/rig_v5g.blend $W/rig_v5.blend
run add_hooks.py $W/rig_v5.blend
fi
