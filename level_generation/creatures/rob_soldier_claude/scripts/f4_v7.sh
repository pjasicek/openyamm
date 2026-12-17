#!/usr/bin/env bash
# Build from the archived Sparrow layouts and the v6 coif without new paints or repacking.
set -euo pipefail
s=$(dirname "$(realpath "$0")")
p=$(dirname "$s")
c=$(dirname "$p")
w=$p/work/f4/pack
python3 "$s/f4_restore_head.py" "$w" "$w/before_fit.glb"
python3 "$c/rise_of_baa/lanes/b2/b2_lod1.py" soldier "$w/before_fit.glb" "$p/export/rob_soldier_v7.glb" --colour-only
sha256sum "$p/export/rob_soldier_v7.glb"

