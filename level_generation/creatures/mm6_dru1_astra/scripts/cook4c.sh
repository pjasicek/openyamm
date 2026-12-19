#!/usr/bin/env bash
set -euo pipefail
p="$(realpath "$(dirname "$0")/..")"
root="$(realpath "$p/../../..")"
export TMPDIR="$p/work/${3:-s4c}" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
source_dir="$TMPDIR/$1/source"
mkdir -p "$source_dir/worlds/mm6/models"
cp "$2" "$source_dir/worlds/mm6/models/mm6_dru1.glb"
"$root/tools/heavy.sh" 16 python3 -B "$root/tools/cook_models.py" --source "$source_dir" \
    --output "$TMPDIR/$1/cooked" --profile desktop
