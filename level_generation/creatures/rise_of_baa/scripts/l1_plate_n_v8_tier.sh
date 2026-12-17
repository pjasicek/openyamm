#!/bin/bash
# Lane L1, 2026-12-11 (plate woman N head_v8): after a tier's Codex run, keeps Codex's selected views as
# raw/codex_<view>.png (once), fits each onto the v7 render (l1_plate_n_v8_finish.py) and writes the tier's gate sheet
# head_v8/<t>/gate_sheet.png and face close-ups gate_faces.png; prints sha256.
#     l1_plate_n_v8_tier.sh a|b|c [view "finish options"]...
set -eu
t=$1; shift
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
B=$C/rob_plate_woman_n_claude/references_hd
D=$B/head_v8/$t
case $t in
    a) OLD=$B/head; X=xm1055 ;;
    b) OLD=$B/tier_b/head; X=xm1056 ;;
    c) OLD=$B/tier_c/head; X=xm1057 ;;
esac
declare -A OPT
while [ $# -ge 2 ]; do OPT[$1]=$2; shift 2; done
V="01_front 03_left 04_right 02_back"
for v in $V; do
    [ -f $D/raw/codex_$v.png ] || cp $D/$v.png $D/raw/codex_$v.png
    eval python3 $S/l1_plate_n_v8_finish.py $D $v $D/raw/codex_$v.png ${OPT[$v]:-}
done
row() {
    local d=$1 list=""
    for v in $V; do list="$list,$d/$v.png"; done
    echo "${list#,}"
}
python3 $S/l1_gate_rows.py $D/gate_sheet.png 420 \
    "Maestro $X standing views|$C/rise_of_baa/native/$X/standing_views.png" \
    "NEW head_v8 ${t^^}: 01 front, 03 left, 04 right, 02 back (alpha = v7 render)|$(row $D)" \
    "v7 model renders (base_views)|$(row $D/base_views)" \
    "earlier head masters (look authority; did not fit the head)|$(row $OLD)"
python3 $S/l1_crop.py $D/gate_faces.png 330 330 930 930 0.75 $D/01_front.png $D/base_views/01_front.png \
    $D/03_left.png $D/04_right.png
sha256sum $D/0*.png
