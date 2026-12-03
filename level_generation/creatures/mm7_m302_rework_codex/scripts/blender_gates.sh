#!/usr/bin/env bash
set -euo pipefail
p=$(cd "$(dirname "$0")/.." && pwd)
repo=$(cd "$p/../../.." && pwd)
cd "$repo"
# Keep the wrapper's mktemp log in this worker's scratch directory.
mktemp() {
    if [[ "$1" == /tmp/openyamm-creature-blender-XXXXXXXX.log ]]; then
        command mktemp "$TMPDIR/openyamm-creature-blender-XXXXXXXX.log"
    else
        command mktemp "$@"
    fi
}
export -f mktemp
extra=()
case "${1:-}" in
    before) file=work/before_rework; config=before_gates; out=before_gates ;;
    dense) file=export; config=gates; out=dense_gates; extra=(--all-frames) ;;
    "") file=export; config=gates; out=gates ;;
    *) exit 2 ;;
esac
exec tools/run_creature_blender.sh level_generation/creatures/mm7_m302_rework_codex/scripts/gates.py \
    "$p/$file/mm7_m302.glb" --config "$p/$config.json" --out "$p/review/$out" "${extra[@]}"
