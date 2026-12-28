#!/usr/bin/env bash
# solve_all.sh [clips]: control clips side by side (log work/tmp/solve_<clip>.txt), then the final skeleton and work/body.glb.
P=$(dirname "$(dirname "$(realpath "$0")")"); V=$P/../claude_shared/gltf_venv/bin/python; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
C=("$@"); [ $# = 0 ] && C=(Standing Walk Run Attack Hit Death Fidget)
for c in "${C[@]}"; do if [ $c = Attack ]; then $V $P/scripts/attack.py > $P/work/tmp/solve_$c.txt 2>&1 & else $V $P/scripts/clips.py $c > $P/work/tmp/solve_$c.txt 2>&1 & fi; done; wait
for c in "${C[@]}"; do cat $P/work/tmp/solve_$c.txt; done
for c in "${C[@]}"; do $V $P/scripts/final.py $c > $P/work/tmp/final_$c.txt 2>&1 & done; wait; for c in "${C[@]}"; do grep -v "hook finger" $P/work/tmp/final_$c.txt; done; $V $P/scripts/final.py Dead | grep -v "hook finger"; $V $P/scripts/glb_grey.py | tail -1
