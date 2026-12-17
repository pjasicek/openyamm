#!/usr/bin/env bash
# Lane L9: install an approved R family (coordinator: "install rob_<family>"): the export must still be the gated one
# (review/gates/final/sha256.txt), then tools/install_model.py --engine, the engine source compared byte for byte,
# the family viewer rebuilt from the engine copy (its row reads "installed"), check_viewer.mjs, and the family lease
# released. Props stay the base's installed attachments (bindings_draft.yml), as L7's.
#   l9_install.sh <family> [<tier>=<prop glb> ...]   (prop paths relative to the project, for the viewer)
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
fam=$1; shift
p=$repo/level_generation/creatures/rob_${fam}_claude
g=$p/review/gates/final
exp=$p/export/rob_${fam}.glb
want=$(grep " .*export/rob_${fam}.glb\$" "$g/sha256.txt" | cut -c1-64)
have=$(sha256sum "$exp" | cut -c1-64)
[[ "$want" == "$have" ]] || { echo "export changed since the final gates: $have vs $want" >&2; exit 1; }
echo "== install rob_$fam ($have)"
python3 "$repo/tools/install_model.py" "$exp" --engine
sha256sum "$exp" "$repo/assets_source/engine/models/rob_${fam}.glb" | tee "$g/install_sha256.txt"
a=$(sha256sum "$repo/assets_source/engine/models/rob_${fam}.glb" | cut -c1-64)
[[ "$a" == "$have" ]] || { echo "engine source differs from the export" >&2; exit 1; }
ls -la "$repo/assets_dev/engine/models/rob_${fam}.glb"
cd "$p"
python3 scripts/viewer_rob.py "$repo/assets_source/engine/models/rob_${fam}.glb" "$@" > "$g/viewer_installed.log" 2>&1
tail -1 "$g/viewer_installed.log"
ls review/viewer/

timeout 600 node "$repo/level_generation/creatures/claude_shared/check_viewer.mjs" \
    "http://127.0.0.1:8912/level_generation/creatures/rob_${fam}_claude/review/viewer/" 300 > "$g/check_viewer_installed.log" 2>&1 \
    && echo "viewer check passed" || { echo "viewer check failed"; tail -5 "$g/check_viewer_installed.log"; }
tail -2 "$g/check_viewer_installed.log"
tok=$(python3 -c "import json;print(json.load(open('$p/work/LEASE.txt'))['token'])")
python3 "$repo/tools/creature_workspace.py" release --project "$p" --token "$tok"
echo "lease released"
