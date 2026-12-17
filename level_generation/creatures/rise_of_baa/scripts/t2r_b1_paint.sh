#!/usr/bin/env bash
# T -> R phase, lane B1: a body paint from its Meshy result to rob_<t>_raw_graded.png, every step from the start:
# l6_compose.py (4K -> 2K, gentle grade), the optional panel fix, l6_chart_level.py, l6_skin_smooth.py and
# t2r_body_touch.py. The kept inputs of earlier runs (rob_<t>_raw_graded_{prelevel,crackle,prepanel,premirror,
# pretouch}.png) go to work/before/ first, so each step reads this run's image.
# Optional project fixes: scripts/panel_recolour.txt, lines "<tier> <t2r_panel_recolour.py options>" (a panel Meshy
# painted in the wrong colour on one side); scripts/body_touch.json (t2r_body_touch.py: colour touch-ups, last).
# Usage: t2r_b1_paint.sh <family> <tier> [close]
set -euo pipefail
f=$1; t=$2; close=${3:-7}
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_${f}_claude
mkdir -p "$P/work/before"
python3 "$S/l6_compose.py" "$f" "$t" "meshy/retexture_body_${t}_v1" | tail -1 | cut -c1-160
for k in prelevel crackle prepanel premirror pretouch; do
    if [ -f "$P/textures/rob_${t}_raw_graded_$k.png" ]; then
        mv "$P/textures/rob_${t}_raw_graded_$k.png" "$P/work/before/rob_${t}_raw_graded_${k}_prev.png"
    fi
done
if [ -f "$P/scripts/panel_recolour.txt" ]; then
    grep "^$t " "$P/scripts/panel_recolour.txt" | cut -d' ' -f2- | while read -r opts; do
        python3 "$S/t2r_panel_recolour.py" "$f" "$t" $opts
    done
fi
python3 "$S/l6_chart_level.py" "$f" "$t"
python3 "$S/l6_skin_smooth.py" "$f" "$t" --close "$close"
python3 "$S/t2r_body_touch.py" "$f" "$t"
