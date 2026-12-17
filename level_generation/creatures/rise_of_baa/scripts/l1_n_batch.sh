#!/bin/bash
# Lane L1 batch 3: one Codex run for several N families in parallel through the shared Codex slots.
#     l1_n_batch.sh <run1 | run2> <family:set> ...
set -u
RUN=$1
shift
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
pids=()
names=()
for spec in "$@"; do
    IFS=: read -r fam set <<< "$spec"
    bash $S/l1_n_run.sh "$fam" "$set" "$RUN" > /dev/null 2>&1 &
    pids+=($!)
    names+=("$fam")
    sleep 2
done
for i in "${!pids[@]}"; do
    wait "${pids[$i]}"
    echo "${names[$i]} $RUN exit $?"
done
