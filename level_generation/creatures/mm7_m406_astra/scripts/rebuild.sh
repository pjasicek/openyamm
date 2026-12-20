#!/usr/bin/env bash
# Offline replay. Reuse the two gated atlases and the signed-off Meshy inputs.
set -euo pipefail
s=$(dirname "$(realpath "$0")")
p=$(dirname "$s")
root=$(realpath "$p/../../..")
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 TMPDIR="$p/work"
step() {
    bash "$s/step.sh" "$@"
}
process_maps() {
    "$root/tools/heavy.sh" 8 python3 "$s/$1.py"
}
case "${1:-all}" in
    stage6) exec bash "$s/stage6.sh" ;;
    stage5b)
        mkdir -p "$p/work/s5b" "$p/review/s5b"
        bash "$s/solve5b.sh"
        bash "$s/check5b.sh"
        step packed5b
        candidate="$p/work/s5b/attack.glb"
        target="$p/export/mm7_m406_astra.glb"
        if ! cmp -s "$candidate" "$target"; then
            cmp "$p/work/s5/reviewed.glb" "$target"
            cp "$candidate" "$target"
        fi
        step reimport s5b
        bash "$s/review_viewer.sh" s5b
        process_maps receipt5b
        exit 0 ;;
    stage5) exec bash "$s/stage5.sh" ;;
    stage4b) exec bash "$s/stage4b.sh" ;;
    stage4c) exec bash "$s/stage4c.sh" ;;
    all|model|stage2b|stage2|stage3|stage4|review) ;;
    *) echo "Use model, stage2b, stage3, stage4, stage4b, stage4c, stage5, stage5b, stage6, review or all" >&2; exit 2 ;;
esac
g++ -std=c++20 -O3 -shared -fPIC "$s/clay.cpp" -o "$p/work/clay.so"
case "${1:-all}" in
    stage4) exec bash "$s/stage4.sh" ;;
    all|model|stage2b)
        python3 "$s/inputs.py"
        step stage1
        if [[ ${1:-} == model ]]; then exit; fi
        ;;
esac
case "${1:-all}" in
    all|stage2|stage2b)
        g++ -std=c++20 -O3 -shared -fPIC "$s/pairs.cpp" -o "$p/work/pairs.so"
        python3 "$s/donors.py"
        step actions
        python3 "$s/windup.py"
        for gate in joints grip arm; do bash "$s/gates.sh" "$gate"; done
        python3 "$s/prepaint.py"
        step plates
        if [[ ${1:-all} != all ]]; then exit; fi
        ;;
esac
if [[ ${1:-} != review ]]; then
    python3 "$s/uv_check.py" before
    step freeze
    process_maps paint
fi
process_maps tier_ramps
step materials
step static paint
python3 "$s/uv_check.py" after
process_maps paint_check
process_maps swatch
if [[ ${1:-all} == all ]]; then
    bash "$s/stage4.sh"
    bash "$s/stage4b.sh"
    bash "$s/stage4c.sh"
fi
