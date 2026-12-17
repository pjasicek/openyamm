#!/usr/bin/env bash
# Tier ramps retuned: compose final -> rebuild (neck-softened blend) -> all tiers' shots. Log: work/r6.txt
set -uo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
L="$here/work/r6.txt"; : > "$L"
bash "$here/scripts/tex.sh" compose_hd.py --stage final 2>&1 | grep -E "FIT|FINAL|SEAM|DONE|Trace|Error" >> "$L"
BLEND="$here/work/uv_v2.blend" bash "$here/scripts/rebuild_all.sh" r6 >> "$L" 2>&1
bash "$here/scripts/all_shots.sh" >> "$L" 2>&1
echo END >> "$L"
