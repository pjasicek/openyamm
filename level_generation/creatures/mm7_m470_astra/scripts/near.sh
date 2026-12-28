#!/usr/bin/env bash
# Painted near model of the Claude round: near.sh compose|pack|quality|ready|viewer ...  -> work/claude/near.glb, ready/, review/claude/compare_*.png
set -euo pipefail
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m470_astra; S=$P/scripts; C=$P/..; W=$P/work/claude; D=$P/review/claude/${STOP:-stopC2}; G=$W/near.glb
export STOP=${STOP:-stopC2} OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=4 PYTHONDONTWRITEBYTECODE=1 TMPDIR=$W/tmp
for job in "$@"; do echo "== $job"
    case "$job" in
        project) python3 "$S/paint_project.py" > "$W/project.txt"; grep -v "^  " "$W/project.txt" ;;
        compose) python3 "$S/paint_compose.py" | tee "$D/grade.txt" ;;
        pack) MODEL=$W/uncoloured_dummy.glb python3 "$S/export.py" --final; python3 "$C/claude_shared/region_variants.py" "$W/uncoloured.glb" "$G" "$W/maps/ramps.json"
              "$C/claude_shared/gltf_venv/bin/python" "$C/opus_wave/check_glb.py" "$G" | tee "$D/check_near.txt" ;;
        quality) python3 "$C/claude_shared/texture_quality.py" "$G" --json "$D/quality.json" | tee "$D/quality.txt" ;;
        ready) cp --remove-destination "$G" "$P/ready/mm7_m470.glb"; (cd "$P/ready"; sha256sum mm7_m470.glb actors_rows.patch > sha256.txt); cat "$P/ready/sha256.txt" ;;
        viewer) env -u TMPDIR bash "$C/opus_wave/compare_viewer.sh" mm7_m470 ;;
    esac
done
