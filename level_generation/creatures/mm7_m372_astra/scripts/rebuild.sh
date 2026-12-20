#!/usr/bin/env bash
set -euo pipefail
s=$(dirname "$(realpath "$0")")
p=$(dirname "$s")
heavy="$p/../../../tools/heavy.sh"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
export TMPDIR="$p/work"
blender_job() {
    "$heavy" 16 timeout 300 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python "$s/$1.py" -- "${@:2}"
}
g++ -O3 -shared -fPIC "$s/clay.cpp" -o "$p/work/clay.so"
if [[ ${1:-} == stage6 ]]; then export ASTRA_STAGE=6; exec bash "$s/stage4.sh"; fi
if [[ ${1:-} == stage5 ]]; then export ASTRA_STAGE=5; exec bash "$s/stage4.sh"; fi
if [[ ${1:-} == stage4 ]]; then exec bash "$s/stage4.sh"; fi
if [[ ${1:-} == stage3 ]]; then exec bash "$s/stage3.sh"; fi
if [[ ${1:-} == stage2 ]]; then exec bash "$s/stage2.sh"; fi
blender_job stage1 raw
if [[ ${1:-} == raw ]]; then exit; fi
"$heavy" 4 python3 "$s/smooth.py"
python3 "$s/hairline.py"
blender_job stage1 finish
if [[ ${1:-} == smooth ]]; then exit; fi
python3 "$s/review.py" cameras
blender_job studio 6 7 8
blender_job studio 9 10
blender_job studio 0 1 2
blender_job studio 3 4
"$heavy" 4 python3 "$s/review.py"
"$heavy" 4 python3 "$s/landmarks.py"
"$heavy" 4 python3 "$s/company.py"
"$heavy" 4 python3 "$s/donors.py"
bash "$s/stage2.sh"
"$heavy" 4 python3 "$s/check.py" --rigged
