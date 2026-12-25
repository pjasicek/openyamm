#!/bin/bash
# uv_trial.sh: a quick trial of unwrap, bake and paint views in work/tmp/dry (nothing is frozen by it); logs in work/logs/uv_*.log
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_mfp_opus; L=$P/work/logs; export TMPDIR=$P/work/tmp BLENDER_USER_EXTENSIONS=/home/pjasicek/.config/blender/5.2/extensions; B="/snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python"
for s in ${1:-Head Body}; do
  $B $P/scripts/uv.py -- $s quick > $L/uv_$s.log 2>&1; echo "uv $s $?"; grep -E "^UV|^GEO|Error|fallback" $L/uv_$s.log | cut -c1-600
  $B $P/scripts/bake.py -- $s quick > $L/uv_bake_$s.log 2>&1; echo "bake $s $?"; grep -E "^no bake|^BAKED|Error" $L/uv_bake_$s.log | cut -c1-200
  $P/py clean_normal.py $s
done
$B $P/scripts/repaint_views.py -- size=500 > $L/uv_views.log 2>&1; echo "views $?"; grep -E "^SET|Error" $L/uv_views.log
