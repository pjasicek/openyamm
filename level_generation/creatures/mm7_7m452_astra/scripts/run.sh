#!/bin/bash
set -euo pipefail
S=$(dirname "$(realpath "$0")")
P=$(dirname "$S")
C=$(dirname "$P")
export TMPDIR="$P/work/tmp" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2
export BLENDER_USER_EXTENSIONS=/home/pjasicek/.config/blender/5.2/extensions
if [[ -z "${LANE_E:-}" ]]; then
    exec bash "$C/opus_wave/lane_e.sh" server "${CAP:-4}" bash "$S/run.sh" "$@"
fi
V="$C/claude_shared/gltf_venv/bin/python"
if [[ "$1" == motion && "$S/sculpt.py" -nt "$P/work/skin.npz" ]]; then
    set -- bl:sculpt shape "$@"
fi
for job in "$@"; do
 case "$job" in
    export) "$V" -B "$S/export.py"; "$V" -B "$S/export.py" bill ;;
    look) bash "$S/inspect.sh" look "$P" ;;
    sh:*) bash "$S/${job#sh:}.sh" "$V" "$P" "$C" ;;
    bl:*) /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python "$S/${job#bl:}.py" ;;
    *) "$V" -B "$S/$job.py" ;;
 esac
done
