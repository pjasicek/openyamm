#!/usr/bin/env bash
# Submit or resume one named 10-credit retexture and record its provider charge once.
set -euo pipefail
project=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
repo=$(cd -- "$project/../../.." && pwd)
job=$1
request=$2
description=$3
cd "$repo"
if [[ -z ${CREATURE_3D_TOKEN:-} ]]; then
  CREATURE_3D_TOKEN=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["token"])' "$project/work/LEASE.txt")
  export CREATURE_3D_TOKEN
fi
has_task() {
  python3 -c 'import json,sys; state=json.load(open(sys.argv[1])); sys.exit(not state.get("meshy", {}).get("jobs", {}).get(sys.argv[2], {}).get("task_id"))' "$project/creature_3d_progress.json" "$job"
}
if ! has_task; then
  for attempt in {1..60}; do
    if output=$(tools/run_creature_meshy.sh --project "$project" submit --job "$job" --kind retexture --request "$request" --credits 10 2>&1); then
      break
    fi
    if [[ $output != *'Another creature operation'* ]] && ! has_task; then
      echo "$output" >&2
      exit 1
    fi
    if has_task; then break; fi
    sleep 20
  done
  has_task || { echo "No provider job was recorded for $job" >&2; exit 1; }
fi
ledger="$repo/level_generation/projects/hesper_hive/SPENDING.md"
mkdir -p "$repo/output/hesper_hive/locks"
(
  flock 9
  if ! grep -Fq "| V-C2 | $(basename "$project") $job:" "$ledger"; then
    read -r meshy_total audio_total < <(awk -F'|' '/^\| 20/ {meshy=$7; audio=$8} END {print meshy+0, audio+0}' "$ledger")
    printf '| %s | V-C2 | %s %s: %s | 10 |  | %d | %d |\n' "$(date +%F)" "$(basename "$project")" "$job" "$description" "$((meshy_total + 10))" "$audio_total" >> "$ledger"
  fi
) 9>"$repo/output/hesper_hive/locks/spending.lock"
exec "$project/scripts/tp_meshy_wait.sh" "$project" "$job"
