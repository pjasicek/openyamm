#!/bin/bash
# Lane L1, 2026-12-11: refresh the gate sheets (IoU, holes, overlay) of every master folder the coordinator's fix
# queue touched, measuring only (--no-fit: no view is refitted).
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
while read -r fam sub set; do
    [ -z "$fam" ] && continue
    echo "== $fam $sub"
    python3 $S/l1_r_finish.py $fam $sub $set --no-fit 2>&1 | grep -iE "iou|hole|sheet|error|Traceback" | head -8
done <<'EOF'
water_spirit . xm1046
water_spirit tier_b xm1047
water_spirit tier_c xm1048
swordsman tier_b xm1062
brute_goblin . xm1073
brute_goblin tier_b xm1074
plate_woman tier_b xm1056
plate_woman tier_c xm1057
recruit . xm1059
recruit tier_b xm1058
recruit tier_c xm1060
crossbowman . xm1004
corrupted_elf . xm1049
corrupted_elf tier_b xm1050
corrupted_elf tier_c xm1051
druid . xm1052
druid tier_b xm1053
druid tier_c xm1054
outlaw . xm1208
outlaw tier_b xm1209
outlaw tier_c xm1210
gorgon tier_c xm1102
dwarf tier_c xm1033
prophet . xm1021
troll tier_c xm1252
EOF
R=$C/rob_wolf_raider_claude/references_hd
python3 $S/alpha_holes.py --masters $R 2>&1 | tail -2
python3 $S/gate_sheet.py --masters $R --native $C/rise_of_baa/native/xm1075/standing_views.png \
    --title "rob_wolf_raider (03 arms fixed 2026-12-11)" > /dev/null && echo "wolf raider sheet $R/gate_sheet.png"
