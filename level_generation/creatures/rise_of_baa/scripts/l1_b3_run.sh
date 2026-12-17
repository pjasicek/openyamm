#!/bin/bash
# Lane L1 batch 3: one Codex run (run1 or run2) for the given R specs (default: all of l1_b3_specs.sh).
#     l1_b3_run.sh <run1 | run2> [family:sub ...]
set -u
RUN=$1
shift
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
specs=()
while IFS= read -r line; do
    if [ $# -eq 0 ]; then
        specs+=("$line")
    else
        for want in "$@"; do
            IFS=: read -r f s _ <<< "$line"
            if [ "$want" = "$f:$s" ]; then
                specs+=("$line")
            fi
        done
    fi
done < <(bash $S/l1_b3_specs.sh)
bash $S/l1_r_batch.sh "$RUN" "${specs[@]}"
