#!/usr/bin/env bash
# Lane F1: the swordsman's project gates (as rob_swordsman_claude/scripts/final_gates.sh) on a candidate GLB against
# the current export: winding, texture quality, reduction UV audit, shared Blender gates. Logs in
# rob_swordsman_claude/review/gates/f1/. Usage: swordsman_gates.sh <candidate abs> <lease token>
set -uo pipefail
R=/home/pjasicek/github/OpenYAMM
P=$R/level_generation/creatures/rob_swordsman_claude
C=$1; T=$2
G=$P/review/gates/f1
mkdir -p "$G/base" "$G/cand"
sha256sum "$C" "$P/export/rob_swordsman.glb" > "$G/sha256.txt"
python3 "$R/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$C" > "$G/winding.log" 2>&1
echo "winding rc $? $(tail -1 "$G/winding.log")"
python3 "$R/level_generation/creatures/claude_shared/texture_quality.py" "$C" --json "$G/texq.json" > "$G/texq.log" 2>&1
echo "texq rc $? $(tail -1 "$G/texq.log")"
timeout 1500 python3 "$R/level_generation/creatures/claude_shared/reduction_uv_audit.py" "$C" "$C" \
    --json "$G/reduction_uv.json" > "$G/reduction_uv.log" 2>&1
echo "reduction_uv rc $? $(tail -1 "$G/reduction_uv.log")"
WHICH="cand base"
[ -n "${SKIP_BASE:-}" ] && WHICH=cand  # the installed export's own rows: review/gates/final/cand/shared
for W in $WHICH; do
    GLB=$C; [ $W = base ] && GLB=$P/export/rob_swordsman.glb
    "$R/level_generation/creatures/rise_of_baa/scripts/heavyslot.sh" 16 "$R/tools/run_creature_blender.sh" --token "$T" \
        level_generation/creatures/rob_swordsman_claude/scripts/gates_blender.py \
        "$GLB" --config "$P/gates.json" --out "$G/$W/shared" > "$G/$W/shared.log" 2>&1
    echo "shared $W rc $?"
done
