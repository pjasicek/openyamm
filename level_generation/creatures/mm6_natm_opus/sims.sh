#!/bin/bash
# sims.sh [clips]: the hanging parts for all clips, Standing first, the others three at a time with one thread each (as fast as four); then merged
N=$(dirname "$(readlink -f "$0")"); L=$N/work/logs; mkdir -p "$L"; export T=1; A=("$@"); [[ $# -gt 0 ]] || A=(Standing Walk2 Jog Sprint Attack Cast Hit Fidget Death)
if [[ " ${A[*]} " == *" Standing "* ]]; then "$N/py" sim.py Standing > "$L/sim_Standing.out" 2>&1; fi
for c in "${A[@]}"; do
    [[ $c == Standing ]] && continue
    while (( $(jobs -rp | wc -l) >= 5 )); do sleep 1; done
    "$N/py" sim.py "$c" > "$L/sim_$c.out" 2>&1 &
done
wait; for c in "${A[@]}"; do grep -E "short|Error" "$L/sim_$c.out"; done | cut -c1-170; "$N/py" sim.py merge && "$N/py" relax.py Loin && "$N/py" cover.py
