#!/usr/bin/env bash
# Blender is BLENDER=<path>, else `blender` on PATH; the heavy steps go through tools/heavy.sh where this machine can
# satisfy it (HEAVY=off: never, HEAVY=<cap GB>: always): ../../claude_shared/toolpath.sh.
set -euo pipefail
scripts="$(dirname "$(realpath "$0")")"
root="$(realpath "$scripts/../../../..")"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
. "$scripts/../../claude_shared/toolpath.sh"
run_blender() {
    oy_heavy 16 "$OY_BLENDER" --background --factory-startup --threads 4 --python-exit-code 1 \
        --python "$scripts/$1.py" -- "${@:2}"
}
p="$(dirname "$scripts")"
shared="$(dirname "$p")/claude_shared"
stage3() {
    # Never re-pack the two static uploads. Replay the downloaded Meshy maps without spending credits.
    run_blender static fitted
    python3 "$scripts/uv_check.py" before
    run_blender freeze
    for part in head body; do
        size=1024
        if [[ $part == body ]]; then size=2048; fi
        oy_heavy 16 "$OY_BLENDER" --background --factory-startup "$p/work/bake.blend" \
            --threads 4 --python-exit-code 1 --python "$shared/bake_creature_ao.py" -- \
            "$part" "$p/work/${part}_ao.png" 0.035 "$size"
    done
    oy_heavy 16 python3 "$scripts/paint.py"
    oy_heavy 16 bash "$scripts/finish.sh"
    run_blender materials
    run_blender static paint
    python3 "$scripts/uv_check.py" after
    python3 "$scripts/maps_check.py"
    python3 "$scripts/tailor_check.py"
    for tier in a b c; do
        run_blender lit "$tier"{01,00,02,06,07,10,11,14}
    done
    run_blender lit a05 a08 a09 a12 a13
    python3 "$scripts/compare.py"
}
if [[ ${1:-} == stage4 ]]; then
    exec bash "$scripts/build_runtime.sh"
fi
if [[ ${1:-} == stage3 ]]; then
    stage3
    exit 0
fi
if [[ $# == 0 ]]; then
    for batch in {1..8}; do
        run_blender stage1 "batch$batch"
    done
    python3 "$scripts/gate.py"
elif [[ $1 != stage2 ]]; then
    run_blender stage1 "$@"
    if [[ $1 == gate || $1 == batch8 || $1 == bust ]]; then
        python3 "$scripts/gate.py" "$@"
    fi
    exit 0
fi
python3 "$scripts/audition.py"
python3 "$scripts/motion.py"
run_blender rig
run_blender contacts
python3 "$scripts/gate2.py"
TMPDIR="$scripts/../work" g++ -std=c++20 -O3 -fPIC -shared "$scripts/clay.cpp" -o "$scripts/../work/clay.so"
python3 "$scripts/xray.py"
python3 "$scripts/review.py"
python3 "$scripts/hem.py"
if [[ $# == 0 ]]; then
    stage3
    bash "$scripts/build_runtime.sh"
fi
