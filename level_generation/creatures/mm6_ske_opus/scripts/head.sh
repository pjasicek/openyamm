#!/usr/bin/env bash
# head.sh: shape of the new head (head_geo.py) and its picture work/head/see_low.png
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_ske_opus; H=$P/work/head
bash $P/../opus_wave/wave_heavy.sh g 6 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python $P/scripts/head_geo.py 2>&1 | grep -v "^Blender\|Quit\|^$" | tail -20; [ -n "$SEE" ] || $P/scripts/hv.sh $H/see_low.png 640 .95 0:0,40:5,90:0,20:25 $H/v_high.npz $H/v_low.npz
