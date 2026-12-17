#!/bin/bash
# Lane L1, 2026-12-11: scale the Executioner head returns to 1024, keep them as head/raw/prewarp/<view>, and draw
# each one's outline against its input render (raw/warp_debug/<view>_fit_pre.png) and with the render outline over
# the paint and a coordinate grid (raw/warp_debug/<view>_outline_pre.png).
#     l1_exec_head_prewarp.sh <view.png>...
set -eu
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
R=$C/rob_executioner_claude/references_hd/head
mkdir -p $R/raw/prewarp $R/raw/warp_debug
python3 $S/l1_scale_to.py $R 1024 "$@"
for v in "$@"; do
    if [ ! -f $R/raw/prewarp/$v ]; then
        cp $R/$v $R/raw/prewarp/$v
    fi
    python3 $S/l1_fit_overlay.py $R/raw/prewarp/$v $R/input_renders/$v $R/raw/warp_debug/${v%.png}_fit_pre.png
    python3 $S/l1_overlay_grid.py $R/raw/prewarp/$v $R/input_renders/$v $R/raw/warp_debug/${v%.png}_outline_pre.png
done
