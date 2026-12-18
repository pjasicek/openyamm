#!/usr/bin/env bash
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
p="$(dirname "$s")"
tools="$(dirname "$p")/claude_shared"
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
if (( $# == 0 )); then set -- head body; fi
for part in "$@"; do
    maps=()
    stem="$p/textures/pfem"
    if [[ $part == head ]]; then
        stem="${stem}_head"
    else
        maps+=("${stem}_region_mask.png")
    fi
    python3 "$tools/grade_basecolor.py" --ao "$p/work/${part}_ao.png" --ao-strength 0.50 \
        --local .20 --contrast 1.045 --saturation 1.06 --fine 1 "$p/work/${part}_base.png"
    cp "$p/work/${part}_base_graded.png" "${stem}_basecolor.png"
    python3 "$s/seam.py" "$part"
    python3 "$tools/gutter_fill.py" "$p/work/$part.glb" "${stem}_basecolor.png" "${stem}_orm.png" \
        "${stem}_normal.png" "${maps[@]}" --in-place
    if [[ $part == body ]]; then python3 "$s/tier_ramps.py"; fi
done
