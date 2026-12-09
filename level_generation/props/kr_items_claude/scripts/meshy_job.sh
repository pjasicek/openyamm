#!/usr/bin/env bash
# Lane P (Kore): log one Meshy job in kore/SPENDING.md, then submit (once), poll and download it.
# Usage: scripts/meshy_job.sh <job> <kind image-to-3d|retexture> <credits> <what>
#
# PLAN.md section 4 and rule 18: the ledger row goes in BEFORE the job, under output/kore/locks/spending.lock;
# a job that would take lane P past four fifths of its split (1,520 of 1,900 Meshy credits) stops here until the
# orchestrator has answered (rerun with KR_P_MESHY_APPROVED=1 once it has). Jobs go through tools/run_creature_meshy.sh
# (tools/creature_meshy.py: the backup account when the primary runs dry; a job stays with the account that made it).
# A rerun of a logged job resumes it without a second row.
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
repo=/home/pjasicek/github/OpenYAMM
job=$1; kind=$2; credits=$3; what=$4
token="${CREATURE_3D_TOKEN:-$(cat "$here/work/LEASE.txt")}"
meshy=(flock "$here/work/meshy-command.lock" "$repo/tools/run_creature_meshy.sh" --project "$here/meshy" --token "$token")
spend="$repo/level_generation/projects/web_world2/kore/SPENDING.md"
mkdir -p "$repo/output/kore/locks"
cd "$repo"
if [[ ! -f "$here/meshy/meshy/$job/model_urls_glb.glb" ]]; then
    (
        flock 9
        python3 - "$spend" "$job" "$credits" "$what" "${KR_P_MESHY_APPROVED:-0}" <<'EOF'
import datetime
import sys
path, job, credits, what, approved = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4], sys.argv[5] == '1'
text = open(path).read()
if f'| P | Meshy | {job}:' in text:
    sys.exit(0)   # logged before: a resumed job
lane = grand = 0
for line in text.splitlines():
    cells = [c.strip() for c in line.strip().strip('|').split('|')]
    if len(cells) >= 5 and cells[0][:2] == '20' and cells[2] == 'Meshy':
        n = int(cells[4].replace(',', '') or 0)
        grand += n
        lane += n if cells[1] == 'P' else 0
if lane + credits > 1520 and not approved:
    sys.exit(f'STOP: lane P would reach {lane + credits} of 1,900 Meshy credits (four fifths is 1,520): '
             'tell the orchestrator, then rerun with KR_P_MESHY_APPROVED=1')
row = f'| {datetime.date.today()} | P | Meshy | {job}: {what} | {credits} | {lane + credits} | {grand + credits} |'
open(path, 'a').write(('' if text.endswith('\n') else '\n') + row + '\n')
print('LOGGED', row)
EOF
    ) 9> "$repo/output/kore/locks/spending.lock"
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
    [[ -s "$here/meshy/meshy/$job/model_urls_glb.glb" ]] || exit 1
fi
ls "$here/meshy/meshy/$job" | head -3
