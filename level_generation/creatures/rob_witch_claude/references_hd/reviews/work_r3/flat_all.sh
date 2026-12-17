#!/bin/bash
# flat_all.sh <tool.py> <src_dir> <dst_dir> [prefix]
TOOL="$1"
SRC="$2"
DST="$3"
PFX="${4:-}"
mkdir -p "$DST"
for f in "$SRC"/0*.png; do
    b=$(basename "$f")
    python3 -I "$TOOL" flat "$f" "$DST/${PFX}flat_$b" 128,128,128
done
