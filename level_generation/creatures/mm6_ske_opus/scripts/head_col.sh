#!/usr/bin/env bash
# head_col.sh [new]: paint of the new head and its picture work/head/see_paint.png; new = after a new bake (repairs normals, looks the paint up again)
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm6_ske_opus; W=$P/work; set -e
if [ "$1" = new ]; then cp $W/Head_normal.png $W/Head_normal_raw.png; python3 $P/scripts/flat.py Head; $C/claude_shared/partuv_venv/bin/python $P/scripts/head_look.py; fi
python3 $P/scripts/head_paint.py; python3 $P/scripts/dark_floor.py; python3 $P/scripts/tiermap.py; python3 $P/scripts/head_vw.py; H=$W/head; M=$W/maps
$P/scripts/hv.sh $H/see_paint.png 640 .92 0:0,40:5,90:0,20:25 $H/v_up.npz:$H/up.png $H/v_was.npz:$W/before_head/maps/tier_ske_head_a.png:$W/before_head/maps/ske_head_normal.png:$W/before_head/maps/ske_head_glow.png $H/v_new.npz:$M/tier_ske_head_a.png:$M/ske_head_normal.png:$M/ske_head_glow.png
