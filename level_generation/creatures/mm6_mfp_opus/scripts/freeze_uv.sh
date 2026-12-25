#!/bin/bash
# freeze_uv.sh: the one unwrap, bake and set of paint views of the frozen mesh, into work/frozen (uv.py refuses to run there twice)
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_mfp_opus; L=$P/work/logs; export UVDIR=frozen TMPDIR=$P/work/tmp BLENDER_USER_EXTENSIONS=/home/pjasicek/.config/blender/5.2/extensions; B="/snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python"
for s in Head Body; do
  $B $P/scripts/uv.py -- $s > $L/fz_uv_$s.log 2>&1; echo "uv $s $?"; grep -E "^UV|^GEO|Error|fallback" $L/fz_uv_$s.log | cut -c1-900
  $B $P/scripts/bake.py -- $s > $L/fz_bake_$s.log 2>&1; echo "bake $s $?"; grep -E "^no bake|^BAKED|Error" $L/fz_bake_$s.log | cut -c1-200
  $P/py clean_normal.py $s
done
$B $P/scripts/repaint_views.py > $L/fz_views.log 2>&1; echo "views $?"; grep -E "^SET|Error" $L/fz_views.log
