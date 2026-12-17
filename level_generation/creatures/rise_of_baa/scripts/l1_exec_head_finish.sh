#!/bin/bash
# Lane L1, 2026-12-11: finish the Executioner head masters (references_hd/head/): scale to the input renders' 1024,
# conform the alpha to the input render exactly (conform_to_base.py; sources kept in head/raw/preconform/), RGB 0 under
# alpha 0, holes, interior alpha, 50 % overlays on the renders, and the gate sheet against Maestro's xm1024 heads.
#     l1_exec_head_finish.sh <view.png>...
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
R=$C/rob_executioner_claude/references_hd/head
V=$R/input_renders
python3 $S/l1_scale_to.py $R 1024 "$@"
python3 $S/conform_to_base.py --masters $R --base $V --views "$@" 2>&1 | grep -v "^$" | sed 's|.*references_hd/||'
for v in "$@"; do
    python3 $S/zero_clear_rgb.py $R/$v | grep -v "^  " | grep -v "clear 0" | sed 's|.*/||'
    python3 $S/alpha_holes.py $R/$v | head -3 | sed 's|.*/||'
done
ARGS=()
for v in "$@"; do ARGS+=("$R/$v"); done
python3 $S/l1_interior_alpha.py "${ARGS[@]}"
OV=()
for v in "$@"; do OV+=("$V/$v" "$R/$v"); done
python3 $S/l1_overlay.py $R/raw/overlay_on_render.png 0.3 "${OV[@]}"
python3 $S/gate_sheet.py --masters $R --native $R/raw/maestro_xm1024_heads_x4.png --base $V --fit \
    --title "rob_executioner head (Maestro xm1024), paint on L2's head renders" > /dev/null
echo "sheet $R/gate_sheet.png"
