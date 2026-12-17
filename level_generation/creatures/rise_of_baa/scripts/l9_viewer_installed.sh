#!/usr/bin/env bash
# Lane L9: rebuild an installed family's viewer from the engine copy (its row reads "installed"; the candidate GLBs
# are removed) and run check_viewer.mjs. Under the family lease (claimed and released here).
#   l9_viewer_installed.sh <family> [<tier>=<prop glb> ...]
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
fam=$1; shift
p=$repo/level_generation/creatures/rob_${fam}_claude
g=$p/review/gates/final
cw="python3 $repo/tools/creature_workspace.py"
tok=$($cw claim --project "$p" --identity "engine:rob_${fam}" --owner rob_L9 | python3 -c "import json,sys;print(json.load(sys.stdin)['token'])")
cd "$p"
python3 scripts/viewer_rob.py "$repo/assets_source/engine/models/rob_${fam}.glb" "$@" > "$g/viewer_installed.log" 2>&1
tail -1 "$g/viewer_installed.log"
for t in a b c; do
  f=$p/review/viewer/rob_${fam}_${t}_candidate.glb
  if [[ -f "$f" ]]; then rm -f "$f"; fi
done
ls review/viewer/
timeout 600 node "$repo/level_generation/creatures/claude_shared/check_viewer.mjs" \
    "http://127.0.0.1:8912/level_generation/creatures/rob_${fam}_claude/review/viewer/" 300 > "$g/check_viewer_installed.log" 2>&1 \
    && echo "viewer check passed" || echo "viewer check failed"
tail -2 "$g/check_viewer_installed.log"
$cw release --project "$p" --token "$tok"
echo "lease released"
