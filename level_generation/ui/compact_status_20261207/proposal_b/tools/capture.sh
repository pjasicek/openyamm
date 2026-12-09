#!/bin/bash
# Captures every state of proposal B with headless Chrome. Needs the study's http server on port 8932.
# Usage: capture.sh [out_dir]
OUT=${1:-/home/pjasicek/github/OpenYAMM/level_generation/ui/compact_status_20261207/proposal_b/previews}
URL=http://127.0.0.1:8932/proposal_b/index.html
mkdir -p "$OUT"
shot()
{
    local name=$1 w=$2 h=$3 query=$4
    google-chrome --headless=new --disable-gpu --hide-scrollbars --window-size=$w,$h \
        --virtual-time-budget=3000 --screenshot="$OUT/$name.png" "$URL?capture=1&$query" >/dev/null 2>&1
    echo "$OUT/$name.png"
}
for s in none typical all expiring hover hoverpc; do
    shot "b_${s}_2560" 2560 1440 "state=$s"
done
shot b_all_maw_2560 2560 1440 "state=all&maw=1"
shot b_all_guides_2560 2560 1440 "state=all&guides=1"
shot b_today_guides_2560 2560 1440 "state=all&guides=1&before=1"
shot b_typical_1600 1600 900 "state=typical&w=1600&h=900"
shot b_all_1600 1600 900 "state=all&w=1600&h=900&maw=1"
shot b_hover_1600 1600 900 "state=hover&w=1600&h=900"
