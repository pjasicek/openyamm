#!/usr/bin/env bash
# joints.sh <high|low>: shoulder, elbow, wrist and hand, hip, knee, foot of his left side in the bind pose, four views each -> work/tmp/j_<name>_<mesh>.png, together work/tmp/joints_<mesh>.png
D="$(cd "$(dirname "$0")" && pwd)"; P="$D/.."; W="$1"; A=s_ribs,s_spine,s_shoulder,s_pelvis,s_arm,s_leg,s_hand,s_foot; V=0:0,50:10,100:0,180:0
AT="$(python3 "$D/joint_points.py")"; set -- $AT
c() { "$D/clay.sh" "work/tmp/j_$1_$W.png" "$A" "which=$W" "view=$V" "at=$2" "size=$3" res=420 mirror=0 cull=1; }
c shoulder "$1" .17 & c elbow "$2" .13 & wait; c hand "$3" .21 & c hip "$4" .24 & wait; c knee "$5" .17 & c foot "$6" .27 & wait
python3 "$D/stack.py" "$P/work/tmp/joints_$W.png" "$P"/work/tmp/j_{shoulder,elbow,hand,hip,knee,foot}_$W.png
