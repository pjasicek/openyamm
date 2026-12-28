#!/usr/bin/env bash
# Steps of the Claude round, through leadf_heavy.sh mm7_m470 <GB>. Writes to work/claude and review/claude/$STOP.
set -euo pipefail
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m470_astra; S=$P/scripts; C=$P/..
export TMPDIR=$P/work/claude/tmp STOP=${STOP:-stopA} OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=4 PYTHONDONTWRITEBYTECODE=1
mkdir -p "$TMPDIR" "$P/review/claude/$STOP"
for job in "$@"; do
    echo "== $job"
    case "$job" in
        sculpt) /snap/bin/blender --background --factory-startup --threads 5 --python-exit-code 1 --python "$S/sculpt.py" | grep -vE '^(Blender|Read|$)' ;;
        shape) python3 "$S/shape.py" ;;
        fine) python3 "$S/shape.py" --fine ;;
        clips) python3 "$S/motion.py" ;;
        *) python3 "$S/$job.py" ;;
    esac
done
