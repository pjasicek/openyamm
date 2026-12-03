#!/usr/bin/env bash
set -euo pipefail
p="$(cd "$(dirname "$0")/.." && pwd)"
repo="$(cd "$p/../../.." && pwd)"
cd "$repo"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 TMPDIR="$p/work/tmp"
export CREATURE_3D_TOKEN="${CREATURE_3D_TOKEN:-$(python3 -c 'import json;print(json.load(open("output/creature_3d_locks/mm7_m398.json"))["token"])')}"
# The common Blender launcher requests an absolute /tmp log. Keep that log with this run.
mktemp() {
  if [[ "${1:-}" == /tmp/openyamm-creature-blender-XXXXXXXX.log ]]; then
    command mktemp "$TMPDIR/openyamm-creature-blender-XXXXXXXX.log"
  else
    command mktemp "$@"
  fi
}
export -f mktemp
entry=shared_gates
if [[ ${1:-} == focused ]]; then entry=focused; fi
exec output/xeen_model_remake/heavyslot.sh 16 tools/run_creature_blender.sh "${p#"$repo/"}"/scripts/"$entry".py "$p/export/mm7_m398.glb" --config "$p/gates.json" --out "$p/review/gates"
