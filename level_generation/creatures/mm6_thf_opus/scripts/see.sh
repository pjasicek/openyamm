#!/usr/bin/env bash
# see.sh: see_parts.py over all clips of the plain GLB, four processes; run it through any.sh. HITS=1 keeps the hit lists for cover.py
P=$(dirname "$(dirname "$(realpath "$0")")"); G=${1:-$P/export/mm6_thf_plain.glb}; C=("Standing Fidget Walk2 Jog Running" "Attack Attack2" "AttackRanged Hit" "Death Dead")
for s in "${C[@]}"; do /snap/bin/blender -b --factory-startup -t 2 -P $P/scripts/see_parts.py -- $G $s > "$P/work/logs/see_${s// /_}.log" 2>&1 & done; wait
for s in "${C[@]}"; do grep SEE "$P/work/logs/see_${s// /_}.log" | cut -c1-${W:-200} | head -${N:-7}; done; cat $P/work/logs/see_*.log | grep "SEE Thf" | awk '{r+=$4; h+=$6} END {print "ALL rays", r, "holes", h}'
