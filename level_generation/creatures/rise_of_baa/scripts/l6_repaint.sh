#!/usr/bin/env bash
# Lane L6: re-run one family's paint from the Meshy result to the viewer and shots, with the head fixes:
# compose (uses textures/tp_ao_2k.png, see l6_ao_fix.py), chart levelling and skin smoothing per tier, build, viewer, shots.
# Usage: l6_repaint.sh <family> <lease token> "<paint tiers>" <skin a> <skin b> <skin c> "<shot letters>" [close]
#   e.g. l6_repaint.sh devotee <token> "a" a a a a 7
set -euo pipefail
f=$1; tok=$2; paints=$3; sa=$4; sb=$5; sc=$6; letters=$7; close=${8:-7}
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_${f}_claude
for t in $paints; do
    python3 "$S/l6_compose.py" "$f" "$t" "meshy/retexture_body_${t}_v1" | tail -1 | cut -c1-160
    for k in pretransfer prelevel crackle preskinmatch preeyes presteel; do
        if [ -f "$P/textures/rob_${t}_raw_graded_$k.png" ]; then
            mv "$P/textures/rob_${t}_raw_graded_$k.png" "$P/work/before/rob_${t}_raw_graded_${k}_prev.png"
        fi
    done
    # optional scripts/shell_transfer.txt: "<outer piece> <inner piece>" (l6_shell_transfer.py; the outer is cut later)
    if [ -f "$P/scripts/shell_transfer.txt" ]; then
        python3 "$S/l6_shell_transfer.py" "$f" "$t" $(grep -v '^#' "$P/scripts/shell_transfer.txt")
    fi
    python3 "$S/l6_chart_level.py" "$f" "$t"
    python3 "$S/l6_skin_smooth.py" "$f" "$t" --close "$close"
    # optional scripts/skin_match.json: limb skin matched to a reference part's tone and detail (l6_skin_match.py;
    # the devotee's pebbled forearms, audit F5 2026-12-12)
    if [ -f "$P/scripts/skin_match.json" ]; then
        python3 "$S/l6_skin_match.py" "$f" "$t" | grep -v '^SHEET'
    fi
    # optional scripts/eyes.txt: eyeball pieces Meshy painted as skin (l6_eyes.py)
    if [ -f "$P/scripts/eyes.txt" ]; then
        python3 "$S/l6_eyes.py" "$f" "$t" $(grep -v '^#' "$P/scripts/eyes.txt") | tail -1
    fi
    # optional scripts/steel.txt: lines "<tier> <l6_steel.py options>" (value vs Maestro, l6_value.py)
    if [ -f "$P/scripts/steel.txt" ] && grep -q "^$t " "$P/scripts/steel.txt"; then
        python3 "$S/l6_steel.py" "$f" "$t" $(grep "^$t " "$P/scripts/steel.txt" | cut -d' ' -f2-)
    fi
done
bash "$S/l6_build.sh" "$f" "$paints" "$sa" "$sb" "$sc" | tail -1
python3 "$S/rob_review_viewer.py" "$f" | tail -1
# a tighter head camera for the head sheet (the viewer's default frames head and shoulders from far)
python3 - "$P/review/viewer/review.js" <<'X'
import re, sys
p = sys.argv[1]
t = open(p).read()
t = re.sub(r'head: \[[-0-9.]+, ([0-9.]+), [-0-9.]+, [0-9.]+\]',
           lambda m: f'head: [0.0, {float(m.group(1)) + 0.01:.3f}, 0.05, 0.62]', t, count=1)
open(p, 'w').write(t)
X
bash "$S/l6_shots.sh" "$f" "$tok" "$letters" | tail -1
