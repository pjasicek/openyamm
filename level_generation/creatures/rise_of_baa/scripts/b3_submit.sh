#!/usr/bin/env bash
# Lane B3 (T2R builds): submit a family's prepared retextures once each (10 credits each), then poll each to the end and
# download. Job name = <request>_v1 from requests/<request>.json (made by b3_prep_request.py). Balance first; never
# resubmits: a job already in creature_3d_progress.json is only polled (an unknown outcome is polled, not resent).
# Token from <project>/work/lease_t2r.txt.
# Usage: b3_submit.sh <family> <request> [<request> ...]   e.g. b3_submit.sh drake retexture_body_a
set -uo pipefail
M=/home/pjasicek/github/OpenYAMM/tools/run_creature_meshy.sh
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
f=$1; shift
P=$C/rob_${f}_claude
tok=$(python3 -c "import json; print(json.load(open('$P/work/lease_t2r.txt'))['token'])")
A="--project $P --token $tok"
for r in "$@"; do
    [[ -f $P/requests/$r.json ]] || { echo "$f $r: no request, stop"; exit 1; }
done
echo "== $f balance"
$M $A balance 2>&1 | tail -4 | cut -c1-300
for r in "$@"; do
    job=${r}_v1
    if grep -q "\"$job\"" "$P/creature_3d_progress.json"; then
        echo "$f $job already recorded: poll only"
    else
        echo "== $f submit $job"
        $M $A submit --job "$job" --kind retexture --request "requests/$r.json" --credits 10 2>&1 | tail -2 | cut -c1-300
    fi
done
for r in "$@"; do
    job=${r}_v1
    OUT=$P/work/poll_$r.txt
    for i in $(seq 1 60); do
        $M $A poll --job "$job" --wait-seconds 40 2>&1 | tail -1 > "$OUT"
        grep -q -E '"(SUCCEEDED|FAILED|CANCELED|EXPIRED)"' "$OUT" && break
    done
    echo "$f $job: $(cut -c1-300 "$OUT")"
    if grep -q SUCCEEDED "$OUT"; then
        $M $A download --job "$job" 2>&1 | tail -1 | cut -c1-200
    fi
done
