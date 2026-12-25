#!/bin/bash
# freeze_uv.sh [trial]: the one unwrap, bake and set of paint views of the frozen mesh, into work/frozen (uv.py refuses to run there twice); trial: quick, into work/tmp/dry
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_bar1_opus; L=$P/work/logs; export TMPDIR=$P/work/tmp BLENDER_USER_EXTENSIONS=/home/pjasicek/.config/blender/5.2/extensions; B="/snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python"
if [[ ${1:-} == trial ]]; then n=dr; q=quick; z=size=600; else export UVDIR=frozen; n=fz; q=; z=; fi
Y="$P/../claude_shared/gltf_venv/bin/python -u -W ignore"
one() { s=$1
  $B $P/scripts/uv.py -- $s $q > $L/${n}_uv_$s.log 2>&1 || { echo "uv $s FAILED"; tail -5 $L/${n}_uv_$s.log; return 1; }; grep -E "^UV|^GEO|Error|fallback" $L/${n}_uv_$s.log | cut -c1-900
  $B $P/scripts/bake.py -- $s $q > $L/${n}_bake_$s.log 2>&1; echo "bake $s $?"; grep -E "^no bake|^BAKED|Error" $L/${n}_bake_$s.log | cut -c1-200; $Y $P/scripts/clean_normal.py $s; }
one Head & one Body & wait; $Y $P/scripts/idmap.py | tail -2
$B $P/scripts/repaint_views.py -- $z > $L/${n}_views.log 2>&1; echo "views $?"; grep -E "^SET|Error" $L/${n}_views.log
