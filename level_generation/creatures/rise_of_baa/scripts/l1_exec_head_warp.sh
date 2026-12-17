#!/bin/bash
# Lane L1, 2026-12-11: warp one Executioner head master onto its input render, then finish it.
# The scaled Codex return (1024) is kept as head/raw/prewarp/<view>; conform's old preconform copy is moved there on
# the first run (conform_to_base restarts from raw/preconform/<view> if it exists, so it must not stay).
#     l1_exec_head_warp.sh <view.png> "<pairs>" "<exclude boxes>" ["<more warp options, e.g. --prealign>" ["<horn fix boxes>"]]
set -eu
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
R=$C/rob_executioner_claude/references_hd/head
v=$1
mkdir -p $R/raw/prewarp $R/raw/warp_debug
if [ ! -f $R/raw/prewarp/$v ]; then
    if [ -f $R/raw/preconform/$v ]; then
        mv $R/raw/preconform/$v $R/raw/prewarp/$v
    else
        python3 $S/l1_scale_to.py $R 1024 $v
        cp $R/$v $R/raw/prewarp/$v
    fi
fi
if [ -f $R/raw/preconform/$v ]; then
    mv $R/raw/preconform/$v $R/raw/warp_debug/last_conform_src_$v
fi
python3 $S/l1_exec_head_warp.py --src $R/raw/prewarp/$v --base $R/input_renders/$v --out $R/$v \
    --debug $R/raw/warp_debug/${v%.png}_pairs.png --pairs "$2" --exclude "$3" ${4:-}
cp $R/$v $R/raw/warp_debug/${v%.png}_warped.png
if [ -n "${5:-}" ]; then
    python3 $S/l1_horn_fix.py $R/$v $R/input_renders/$v "$5"
fi
bash $S/l1_exec_head_finish.sh $v
