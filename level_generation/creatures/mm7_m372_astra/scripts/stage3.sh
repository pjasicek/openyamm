#!/usr/bin/env bash
# Offline replay of the approved uploads and saved paint. Never repack or submit.
set -euo pipefail
s=$(dirname "$(realpath "$0")")
p=$(dirname "$s")
w="$p/work"
heavy="$p/../../../tools/heavy.sh"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR="$p/work"
blender_job() {
    "$heavy" 16 timeout 720 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python "$s/$1.py" -- "${@:2}"
}
python3 "$s/prepare.py" --verify
"$heavy" 4 python3 "$s/uv_check.py"
python3 "$s/ramps.py"
"$heavy" 8 python3 "$s/paint.py"
"$heavy" 6 python3 "$s/dyes.py"
"$heavy" 5 python3 "$s/grain.py"
"$heavy" 5 python3 "$s/regions.py"
"$heavy" 5 python3 "$s/colour_sheets.py"
blender_job proof > "$w/s3/proof.log"
python3 "$p/../claude_shared/texture_quality.py" "$w/s3/standing.glb" --json "$p/review/s3/texture_quality.json"
"$heavy" 16 timeout 360 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python "$p/../claude_shared/look_check.py" -- "$w/s3/standing.glb" "$p/review/s3/look.png" --size 448 --turns '0,0;60,0;-60,0;0,20;0,-20;60,20;-60,20;60,-20;-60,-20' --cols 3 > "$w/s3/look.log"
