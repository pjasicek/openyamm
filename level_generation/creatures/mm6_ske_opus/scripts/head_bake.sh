#!/usr/bin/env bash
# head_bake.sh [quick]: new head into frozen, UVs, normals and AO. log work/tmp/head_bake.log
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_ske_opus; B="/snap/bin/blender --background --factory-startup --threads 5 --python-exit-code 1"; H="bash $P/../opus_wave/wave_heavy.sh g"
python3 $P/scripts/head_in.py && $H 6 $B --python $P/scripts/uv.py -- Head $1 | grep "UV\|GEO\|Error" && cp $P/work/geo_Head.npz $P/work/frozen/geo_Head.npz && { $H 10 $B --python $P/scripts/bake.py -- Head normal | grep "STEP\|BAKED\|Error" & $H 8 $B --python $P/scripts/bake.py -- Head ao | grep "BAKED\|Error"; wait; echo BAKE DONE; }
