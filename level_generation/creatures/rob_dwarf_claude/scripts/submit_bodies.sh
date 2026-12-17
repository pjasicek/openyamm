#!/usr/bin/env bash
# Submit each tier's body retexture once (10 credits each), then poll each to the end and download.
# Never resubmits: a job already in creature_3d_progress.json is only polled. Run only after the orchestrator says the
# family's masters passed. Usage: scripts/submit_bodies.sh <token> <tier> [<tier> ...]
set -uo pipefail
M=/home/pjasicek/github/OpenYAMM/tools/run_creature_meshy.sh
P=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
TOKEN=$1; shift
A="--project $P --token $TOKEN"
$M $A balance 2>&1 | tail -3 | cut -c1-300
for t in "$@"; do
    job=retexture_body_${t}_v1
    if grep -q "\"$job\"" "$P/creature_3d_progress.json"; then
        echo "$job already recorded: poll only"
    else
        $M $A submit --job "$job" --kind retexture --request "requests/retexture_body_$t.json" --credits 10 2>&1 | tail -2 | cut -c1-300
    fi
done
for t in "$@"; do
    job=retexture_body_${t}_v1
    OUT=$P/work/poll_body_$t.txt
    for i in $(seq 1 60); do
        $M $A poll --job "$job" --wait-seconds 40 2>&1 | tail -1 > "$OUT"
        if grep -q -E '"(SUCCEEDED|FAILED|CANCELED|EXPIRED)"' "$OUT"; then
            break
        fi
    done
    echo "$job: $(cut -c1-200 "$OUT")"
    if grep -q SUCCEEDED "$OUT"; then
        $M $A download --job "$job" 2>&1 | tail -1 | cut -c1-200
    fi
done
