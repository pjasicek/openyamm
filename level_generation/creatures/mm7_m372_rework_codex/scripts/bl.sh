#!/usr/bin/env bash
set -eu
proj=$(cd -- "$(dirname -- "$0")/.." && pwd)
repo=$(cd -- "$proj/../../.." && pwd)
cd "$repo"
token=${CREATURE_3D_TOKEN:?}
script=$1
shift
export TMPDIR="$proj/work/tmp" BLENDER_USER_EXTENSIONS="$HOME/.config/blender/5.2/extensions"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4 PYTHONDONTWRITEBYTECODE=1
mktemp() {
  if [[ $# == 1 && $1 == /tmp/openyamm-creature-blender-XXXXXXXX.log ]]; then
    command mktemp "$TMPDIR/openyamm-creature-blender-XXXXXXXX.log"
  else
    command mktemp "$@"
  fi
}
export -f mktemp
rc=0
out=$(output/xeen_model_remake/heavyslot.sh 16 tools/run_creature_blender.sh --token "$token" "level_generation/creatures/mm7_m372_rework_codex/scripts/$script" "$@") || rc=$?
log=${out#Blender log: }
if [[ -f "$log" ]]; then cp "$log" "$proj/work/${script%.py}.log"; tail -12 "$log"; else echo "$out"; fi
exit "$rc"
