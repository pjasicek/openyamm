#!/usr/bin/env bash
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
p="$(dirname "$s")"
root="$(realpath "$p/../../..")"
mkdir -p "$p/work"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 TMPDIR="$p/work"
blender_job() {
    "$root/tools/heavy.sh" 16 timeout 900 /snap/bin/blender --background --factory-startup --threads 4 \
        --python-exit-code 1 --python "$s/$1.py" -- "${@:2}"
}
if [[ ${1:-} == s3 ]]; then
    "$root/tools/heavy.sh" 4 python3 -B "$s/raw_head.py"
    blender_job ao
    "$root/tools/heavy.sh" 12 python3 -B "$s/grade.py" head body
    "$root/tools/heavy.sh" 4 python3 -B "$s/ramps.py"
    "$root/tools/heavy.sh" 9 python3 -B "$s/plates.py"
    exit
fi
if [[ ${1:-} == s4 || ${1:-} == s5 || ${1:-} == s6 ]]; then
    bash "$s/stage${1#s}.sh" "${@:2}"
    exit
fi
if [[ ${1:-} == s2c ]]; then
    "$root/tools/heavy.sh" 4 python3 -B "$s/raw_body.py"
    "$root/tools/heavy.sh" 4 python3 -B "$s/crown.py"
    blender_job light
    bash "$s/uv.sh" clay
    bash "$s/stage2.sh" repose look look_walk aim s2c
    if [[ ! -f "$p/work/uv.blend" ]]; then
        bash "$s/uv.sh" freeze
    fi
    bash "$s/uv.sh" check prepare
    exit
fi
if [[ $# != 0 ]]; then
    blender_job "$@"
    exit
fi
blender_job company
blender_job stage1
blender_job trials
blender_job light
g++ -std=c++20 -O3 -fPIC -shared "$s/clay.cpp" -o "$p/work/clay.so"
"$root/tools/heavy.sh" 4 python3 "$s/poses.py"
"$root/tools/heavy.sh" 4 python3 "$s/review.py"
bash "$s/stage2.sh"
