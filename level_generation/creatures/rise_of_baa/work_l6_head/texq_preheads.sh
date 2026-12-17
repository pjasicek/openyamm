#!/usr/bin/env bash
# Texture-quality line of the body material in each family's pre-heads export (work/before/rob_<f>_pre_heads.glb),
# beside the promoted export's body and head lines (review/gates/final/texq.log).
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
for f in servant devotee prophet recruit crossbowman; do
    P=$C/rob_${f}_claude
    echo "== $f"
    timeout 600 python3 $C/claude_shared/texture_quality.py "$P/work/before/rob_${f}_pre_heads.glb" 2>/dev/null \
        | grep -E "^rob_${f}_pre_heads.glb [A-Za-z0-9]+_A " | sed 's/^/pre-heads /' | cut -c1-230
    grep -E "^rob_$f.glb [A-Za-z0-9]+_A |Head_A " "$P/review/gates/final/texq.log" | sed 's/^/heads     /' | cut -c1-230
done
