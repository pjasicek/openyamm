#!/usr/bin/env bash
# Lane L6: build, viewer and shots from the current graded paints (no compose): the tail of l6_repaint.sh, for a
# change made directly on textures/rob_<t>_raw_graded.png (e.g. a rerun of l6_eyes.py). Also the zoomed head sheets.
# NOBUILD=1 skips the build (an export already through the far-LOD repair).
# Usage: l6_reshoot.sh <family> <lease token> "<paint tiers>" <skin a> <skin b> <skin c> "<shot letters>"
set -euo pipefail
f=$1; tok=$2; paints=$3; sa=$4; sb=$5; sc=$6; letters=$7
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_${f}_claude
if [ -z "${NOBUILD:-}" ]; then bash "$S/l6_build.sh" "$f" "$paints" "$sa" "$sb" "$sc" | tail -1; fi
python3 "$S/rob_review_viewer.py" "$f" | tail -1
python3 - "$P/review/viewer/review.js" <<'X'
import re, sys
p = sys.argv[1]
t = open(p).read()
t = re.sub(r'head: \[[-0-9.]+, ([0-9.]+), [-0-9.]+, [0-9.]+\]',
           lambda m: f'head: [0.0, {float(m.group(1)) + 0.01:.3f}, 0.05, 0.62]', t, count=1)
open(p, 'w').write(t)
X
bash "$S/l6_shots.sh" "$f" "$tok" "$letters" | tail -1
for (( i=0; i<${#letters}; i++ )); do python3 "$S/l6_zoom.py" "$f" "${letters:$i:1}"; done
