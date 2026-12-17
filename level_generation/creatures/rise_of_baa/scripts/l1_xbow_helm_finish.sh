#!/bin/bash
# Lane L1, 2026-12-11 (crossbowman helmet paint masters, item 4): conform each finished folder to L6's renders, gate
# sheet helmets/<folder>/gate_sheet.png (Maestro heads, NEW, L6 renders), sha256.
#     l1_xbow_helm_finish.sh <folder>...
set -eu
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
H=$C/rob_crossbowman_claude/references_hd/helmets
V="00_three_quarter 01_front 02_back 03_left 04_right"
for f in "$@"; do
    case $f in
        a_head) X=xm1004 ;;
        b_head) X=xm1005 ;;
        *) X=xm1006 ;;
    esac
    python3 $S/l1_xbow_helm_finish.py $H/$f
    new=""; old=""
    for v in $V; do new="$new,$H/$f/$v.png"; old="$old,$H/$f/base_views/$v.png"; done
    python3 $S/l1_gate_rows.py $H/$f/gate_sheet.png 330 \
        "Maestro $X standing views 0-4 (heads)|$H/maestro_${X}_heads.png" \
        "NEW $f: 00 3/4, 01 front, 02 back, 03 left, 04 right (shells painted, rest = L6 render, alpha = render)|${new#,}" \
        "L6 renders_v2 (grey shells)|${old#,}"
    sha256sum $H/$f/0*.png
done
