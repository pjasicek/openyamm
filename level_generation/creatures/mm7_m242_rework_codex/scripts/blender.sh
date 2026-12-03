#!/usr/bin/env bash
set -euo pipefail
p=$(cd "$(dirname "$0")/.." && pwd)
repo=$(cd "$p/../../.." && pwd)
cd "$repo"
token=$(python3 -c 'import json;print(json.load(open("output/creature_3d_locks/mm7_m242.json"))["token"])')
# Keep the launcher's temporary log with the project.
mktemp() {
  if [[ ${1:-} == /tmp/openyamm-creature-blender-XXXXXXXX.log ]]; then
    command mktemp "$TMPDIR/openyamm-creature-blender-XXXXXXXX.log"
  else
    command mktemp "$@"
  fi
}
export -f mktemp
cap=$1
script=$2
shift 2
exec "$p/scripts/job.sh" "$cap" tools/run_creature_blender.sh --token "$token" "${p#"$repo/"}"/scripts/"$script" "$@"
