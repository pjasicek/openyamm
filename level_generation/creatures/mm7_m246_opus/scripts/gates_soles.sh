#!/usr/bin/env bash
# gates_soles.sh: gate.py on every clip of the present work/rig.npz and work/clips.npz (clips are not rebuilt) -> work/logs/gate_final.txt
D=$(dirname "$(realpath "$0")"); L=$D/../work/logs; PY=$D/../../claude_shared/gltf_venv/bin/python; export TMPDIR=$D/../work/tmp OPENBLAS_NUM_THREADS=2
C="Attack Standing Walking Jog Sprint Hit Hit2 Look Fidget Aware Death Dead"; p=; for c in $C; do $PY $D/gate.py $c > $L/gf_$c.txt 2>&1 & p="$p $!"; done; for i in $p; do wait $i || echo "gate failed: $i"; done
for c in $C; do sed 's/np.str_//g' $L/gf_$c.txt; done > $L/gate_final.txt; cat $L/gate_final.txt
