#!/bin/bash
set -eu
project=$(cd "$(dirname "$0")/.." && pwd)
repo=$(cd "$project/../../.." && pwd)
cd "$repo"
export TMPDIR="$project/work/tmp" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 RAYON_NUM_THREADS=4 PYTHONDONTWRITEBYTECODE=1
common="$project/../claude_shared"
python3 "$common/detached_parts_audit.py" "$project/work/before_rework/mm6_spi1.glb" --json "$project/review/before/attachments.json" > "$project/review/logs/attachments-before.log" || test -s "$project/review/before/attachments.json"
python3 "$project/scripts/shoulder.py" "$project/work/repacked.glb" "$project/work/shoulder.glb"
python3 "$project/scripts/knees.py" "$project/work/shoulder.glb" "$project/work/knee-trial.glb"
python3 "$project/scripts/far_fit.py" "$project/work/knee-trial.glb" "$project/work/far-fit.glb"
python3 "$project/scripts/hip.py" "$project/work/far-fit.glb" "$project/work/rooted.glb"
tools/heavy.sh 16 bash "$project/scripts/editable.sh" > "$project/review/logs/blender.log" 2>&1
tools/heavy.sh 6 bash "$project/scripts/check_game.sh"
for side in before after; do tools/heavy.sh 6 python3 "$project/scripts/game.py" "$side"; done
bash "$project/scripts/evidence.sh" > "$project/review/logs/evidence.log" 2>&1
for side in before after; do
    for quality in 1 3; do tools/heavy.sh 6 python3 "$project/scripts/game_lods.py" "$side" "$quality"; done
done
python3 "$project/scripts/media.py"
python3 "$project/scripts/game_rates.py"
python3 "$project/scripts/report.py"
python3 "$project/scripts/shoulder_contacts.py"
python3 "$project/scripts/contact_sheet.py"
python3 "$project/scripts/receipt.py"
