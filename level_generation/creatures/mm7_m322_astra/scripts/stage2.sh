#!/usr/bin/env bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
S="$(dirname "$(realpath "$0")")"
P="$(dirname "$S")"
R="$(realpath "$P/../../..")"
run_blender() {
    "$R/tools/heavy.sh" 16 "$R/tools/run_creature_blender.sh" "level_generation/creatures/mm7_m322_astra/scripts/$1.py" "${@:2}"
}
python3 -B "$S/motion.py"
python3 -B "$S/preview.py"
python3 -B "$S/sample.py" "$@"
if [[ "${1:-}" != quick ]]; then run_blender rig; fi
run_blender contact "$@"
if [[ "${1:-}" == quick ]]; then exit; fi
python3 -B "$S/plates.py"
run_blender look
bash "$S/audit.sh"
