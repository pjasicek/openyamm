# c_bake.sh: all bakes on the frozen UVs (Body in four shards), joined and cleaned -> work/uv/{Head,Body}_{normal,id,cav,ao}.png. On this PC through heavy3.sh
D=$(dirname $(readlink -f $0)); if [ -z "$IN" ]; then IN=1 exec $D/../../opus_wave/heavy3.sh 14 bash $D/c_bake.sh; fi
source $D/env.sh; one() { /snap/bin/blender --background $P/work/high.blend --threads 5 --python-exit-code 1 --python $D/bake.py -- "$@" > $P/work/tmp/bake_$1_${2%/*}.txt 2>&1; grep -E "BAKED|Error" $P/work/tmp/bake_$1_${2%/*}.txt; }
for i in 0 1 2 3; do one Body $i/4 & done; one Head 0/2 & one Head 1/2 & wait
GP=$P/../claude_shared/gltf_venv/bin/python; $GP $D/bake_join.py Body 4; $GP $D/bake_join.py Head 2; exit 0
