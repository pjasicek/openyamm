#!/usr/bin/env bash
# Submit (once), poll and download one Meshy job of this project, then log it in the hive's SPENDING.md.
# Usage: scripts/meshy_job.sh <job> <kind image-to-3d|retexture> <credits> <what>
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
repo="$(cd -- "$here/../../.." && pwd)"
job=$1; kind=$2; credits=$3; what=$4
token="${CREATURE_3D_TOKEN:-$(cat "$here/work/LEASE.txt")}"
meshy=(flock "$here/work/meshy-command.lock" "$repo/tools/run_creature_meshy.sh" --project "$here" --token "$token")
cd "$repo"
# One V-C2-noble Meshy job in flight at a time across both projects (held from submit to download).
mkdir -p "$repo/output/hesper_hive/V-C2/noble"
exec 8>"$repo/output/hesper_hive/V-C2/noble/meshy_inflight.lock"
flock 8
if [[ ! -f "$here/meshy/$job/model_urls_glb.glb" ]]; then
    submitted=false
    for try in $(seq 1 90); do
        out=$("${meshy[@]}" submit --job "$job" --kind "$kind" --request "requests/$job.json" --credits "$credits" 2>&1) && { submitted=true; break; }
        echo "$out" | tail -2
        [[ $out == *"Another creature operation"* ]] || exit 1
        sleep 5
    done
    [[ $submitted == true ]] || exit 1
    echo "$out" | tail -1
    status=""
    for i in $(seq 1 200); do
        if response=$("${meshy[@]}" poll --job "$job" --wait-seconds 0 2>&1); then
            status=$(python3 -c 'import json,sys; print(json.load(sys.stdin)["status"])' <<< "$response")
            [[ $status == SUCCEEDED || $status == FAILED || $status == CANCELED || $status == EXPIRED ]] && break
            sleep 8
        else
            echo "$response" | tail -2
            sleep 5
        fi
    done
    echo "JOB $job $status"
    [[ $status == SUCCEEDED ]] || exit 1
    for try in 1 2 3; do "${meshy[@]}" download --job "$job" > /dev/null 2>&1 && break; sleep 10; done
    [[ -s "$here/meshy/$job/model_urls_glb.glb" ]] || exit 1
fi
spend="$repo/level_generation/projects/hesper_hive/SPENDING.md"
(
    flock 9
    python3 - "$spend" "$job" "$credits" "$what" <<'EOF'
import sys
path, job, credits, what = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
text = open(path).read()
if f'| V-C2 | {job}:' in text:
    sys.exit(0)
rows = [l for l in text.splitlines() if l.startswith('| 20')]
meshy = eleven = 0
if rows:
    cells = [c.strip() for c in rows[-1].strip('|').split('|')]
    meshy, eleven = int(cells[5] or 0), int(cells[6] or 0)
import datetime
line = f'| {datetime.date.today()} | V-C2 | {job}: {what} | {credits} |  | {meshy + credits} | {eleven} |'
open(path, 'a').write(('' if text.endswith('\n') else '\n') + line + '\n')
print('LOGGED', line)
EOF
) 9> "$repo/output/hesper_hive/locks/spending.lock"
ls "$here/meshy/$job" | head -3
