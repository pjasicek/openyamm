#!/usr/bin/env bash
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
p="$(dirname "$s")"
tools="$(dirname "$p")/claude_shared"
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
if (( $# == 0 )); then set -- head body; fi
for part in "$@"; do
    stem="$p/textures/pman"
    mask=("${stem}_region_mask.png")
    if [[ $part == head ]]; then
        mask=()
        stem="${stem}_head"
    fi
    python3 "$tools/grade_basecolor.py" --ao "$p/work/${part}_ao.png" --ao-strength 0.50 \
        --local .17 --contrast 1.035 --saturation 1.04 --fine 1 "$p/work/${part}_base.png"
    python3 "$s/neck.py" "$part" "${stem}_basecolor.png"
    python3 "$tools/gutter_fill.py" "$p/work/$part.glb" "${stem}_basecolor.png" "${stem}_orm.png" \
        "${stem}_normal.png" "${mask[@]}" --in-place
done

python3 "$s/tier_ramps.py"
