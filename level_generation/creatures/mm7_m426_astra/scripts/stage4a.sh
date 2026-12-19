#!/usr/bin/env bash
set -euo pipefail
s=$(dirname "$(realpath "$0")")
p=$(dirname "$s")
heavy="$p/../../../tools/heavy.sh"
export TMPDIR="$p/work" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
"$heavy" 4 python3 "$s/preview.py" Standing Walking Jog Attack Cast Hit Death Dead Fidget
"$heavy" 16 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python "$s/wrist.py" -- "$p/work/m426_astra_preview.glb" "$p/review/s3/wrist.csv" "$p/work/m426_astra_rig.blend" | tee "$p/review/s3/wrist.txt"
test "$(grep -c 'ok 0/' "$p/review/s3/wrist.txt")" = 18
"$heavy" 16 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python "$s/contact2.py" --
bash "$s/finish2b.sh"
"$heavy" 4 python3 "$s/audit2.py"
for task in freeze materials grip3; do
    "$heavy" 16 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python "$s/$task.py" --
done
bash "$s/check3.sh"
