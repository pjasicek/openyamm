source $(dirname $0)/env.sh      # c_clips.sh fast|full [names]: every clip in its own process, five at a time. fast = skeleton only (work/fast.npz), full = everything (work/clips.npz)
GP=$P/../claude_shared/gltf_venv/bin/python; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1; T=$P/work/tmp; M=$1; [ $M = fast ] && export FAST=1
L=${2:-"Standing Attack Death Fidget Run2 Walk2 Hit Sprint"}
for k in $L; do OUT=tmp/part_$k ONLY=$k $GP $P/scripts/clips.py > $T/part_$k.log 2>&1 & while [ $(jobs -rp | wc -l) -ge 5 ]; do wait -n; done; done; wait
python3 $P/scripts/merge_clips.py $M $L; [ $M = full ] && $GP $P/scripts/corpse_skirt.py > $T/corpse.log 2>&1; grep -h 'death skirt\|rror' $T/corpse.log; for k in $L; do grep -E "^(Standing|Attack|Death|Fidget|Run2|Walk2|Hit|Sprint) |settle 2|pushout|death|elbow|Error|error" $T/part_$k.log | grep -v "^$([ $k = Standing ] && echo none || echo Standing)" | cut -c1-420; done; exit 0
