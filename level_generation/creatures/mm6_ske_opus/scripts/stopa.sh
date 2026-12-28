#!/usr/bin/env bash
# stopa.sh: the still pictures of review/stopA, gates, holes and limb table of the finished grey body (after export.py; films: films.sh)
S="$(cd "$(dirname "$0")" && pwd)"; P="$S/.."; W="$P/../opus_wave"; O="$P/review/stopA"; T="$P/work/tmp"; ALL=s_ribs,s_spine,s_shoulder,s_pelvis,s_skull,s_arm,s_leg,s_hand,s_foot; export OPENBLAS_NUM_THREADS=2
"$S/compare.sh" review/stopA/1_body.png
for w in high low; do "$S/clay.sh" work/tmp/1_$w.png $ALL which=$w view=0:0,45:5,90:0,135:5,180:0 size=1.66 res=1100 at=0,-.02,.755 asp=.5; done
python3 "$S/stack.py" "$O/1_detailed_and_game.png" "$T/1_high.png" "$T/1_low.png"
"$S/closeups.sh" work/tmp/cu; python3 "$S/gripview.py"; "$S/clay.sh" work/tmp/gripv.png s_gripview which=low view=0:0,90:0,180:0,-90:0 size=.24 res=640 at=.03,0,-.06 asp=1 mirror=0 cull=0
"$S/clay.sh" work/tmp/feetv.png s_foot,s_leg which=low view=0:10,55:20,90:0,-90:5 size=.27 res=640 "at=$(python3 "$S/joint_points.py" | cut -d" " -f6)" asp=1 mirror=0
convert "$T/gripv.png" "$T/cu/hand.png" "$T/feetv.png" -append "$O/3_hands_feet.png"
convert \( "$P/review/lead_native/head.png" -resize 2560x \) \( "$P/review/lead_native/masters.png" -resize 2560x \) "$T/cu/head.png" -append "$O/2_head.png"
"$S/gates.sh" > /dev/null; python3 "$S/limbtable.py" > /dev/null
for k in "Standing Walking Running Sprint" "Attack Hit Fidget" "Death Dead"; do LOCAL=1 "$W/wave_heavy.sh" g 4 /snap/bin/blender -b --factory-startup -t 2 -P "$W/see_through.py" -- "$P/work/tools/export/ske.glb" $k > "$T/see_${k%% *}.txt" 2>&1 & done; wait
grep -h SEE "$T"/see_*.txt > "$P/work/holes.txt"; echo done
