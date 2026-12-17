#!/bin/bash
# Lane M2: run one Codex run (run1 or run2) for several tiers in parallel (at most six: lane M2's share of the 16
# shared Codex slots), wait for all, print each exit status.
#     m2_batch.sh <run1 | run2> <family:sub:set:tier name> ...
set -u
RUN=$1
shift
if [ $# -gt 6 ]; then
    echo "at most 6 runs per batch (lane M2 share)"
    exit 2
fi
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
pids=()
names=()
for spec in "$@"; do
    IFS=: read -r fam sub set tier <<< "$spec"
    bash $S/m2_run.sh "$fam" "$sub" "$set" "$RUN" "$tier" > /dev/null 2>&1 &
    pids+=($!)
    names+=("$fam/$sub")
    sleep 2
done
for i in "${!pids[@]}"; do
    wait "${pids[$i]}"
    echo "${names[$i]} $RUN exit $?"
done
