#!/bin/bash
# Lane L1 batch 2: run one Codex run (run1 or run2) for many R tiers in parallel through the shared Codex slots,
# wait for all, print each exit status.
#     l1_r_batch.sh <run1 | run2> <family:sub:set:tier name> ...
set -u
RUN=$1
shift
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
pids=()
names=()
for spec in "$@"; do
    IFS=: read -r fam sub set tier <<< "$spec"
    bash $S/l1_r_run.sh "$fam" "$sub" "$set" "$RUN" "$tier" > /dev/null 2>&1 &
    pids+=($!)
    names+=("$fam/$sub")
    sleep 2
done
for i in "${!pids[@]}"; do
    wait "${pids[$i]}"
    echo "${names[$i]} $RUN exit $?"
done
