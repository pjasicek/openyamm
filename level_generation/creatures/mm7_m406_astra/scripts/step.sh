#!/usr/bin/env bash
set -euo pipefail
s=$(dirname "$(realpath "$0")")
p=$(dirname "$s")
root=$(realpath "$p/../../..")
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 TMPDIR="$p/work"
bake() {
    "$root/tools/heavy.sh" 16 timeout 500 /snap/bin/blender --background --factory-startup --threads 4 \
      --python-exit-code 1 --python "$s/$1.py" -- "${@:2}"
}
case "$1" in
actions)
    python3 "$s/motion.py"
    python3 "$s/candidate.py"
    bake rig
    bake bound
    python3 "$s/audit.py" actual
    python3 "$s/verify.py"
    ;;
plates)
    "$root/tools/heavy.sh" 4 python3 "$s/chop.py"
    bash "$s/encode.sh"
    ;;
*) bake "$@" ;;
esac
