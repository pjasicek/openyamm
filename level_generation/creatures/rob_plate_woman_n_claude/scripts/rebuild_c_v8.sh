#!/usr/bin/env bash
# C visor fix (head_set_pw.py C SPLIT): the v8 C head set again into textures/, the C runtime build as v8 again, the
# viewer for v8, C's shots, gates and grip audit, the death and C neck sheets, the viewer check.
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_plate_woman_n_claude
W=$P/work
cp $P/textures/pw_head_c_basecolor.png $W/probe/pw_head_c_basecolor_v8nosplit.png
cp $P/textures/pw_head_c_metal_rough_1k.png $W/probe/pw_head_c_metal_rough_1k_v8nosplit.png
cp $P/textures/pw_head_c_normal_1k.png $W/probe/pw_head_c_normal_1k_v8nosplit.png
V8=1 python3 $P/scripts/head_set_pw.py c 2>&1 | grep -E "CSPLIT|HEADSET|Error|Traceback"
TOKEN=$(cat $P/scripts/l10_lease_token.txt) bash $P/scripts/build_tiers_pw.sh $W/uv_v1.blend v8 c
echo "build exit $?"
grep -hE "NECKTUCK|LOD1UVFIX|escaping|Error|Traceback" $W/build_c_v8.log | cut -c1-160 | tail -6
bash $P/scripts/review_pw.sh v8 c > $W/review_c_v8s.log 2>&1
echo "review exit $?"
bash $P/scripts/death_shots_pw.sh v8 > $W/death_v8s.log 2>&1; echo "death exit $?"
bash $P/scripts/neck_shots_pw.sh v8 > $W/neck_v8s.log 2>&1; echo "neck exit $?"
bash $P/scripts/check_viewer_pw.sh v8
echo ALLDONE
