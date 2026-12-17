#!/usr/bin/env bash
# Lane L6: install one wave-1 R family on the coordinator's word (2026-12-11: "Install Servant, Devotee, Prophet and
# Recruit, one at a time: bindings statuses, composite rows (publish), check_composite, READMEs ... Release each lease
# after its install."): winding check, install_model.py --engine (the family's model and its own props), install record,
# row (installed) + publish, review viewer from the installed copy + check_viewer, composite check of the family,
# binding status, README, lease release.
# Usage: l6_install.sh <family> <lease token> [<own prop export name> ...]
set -euo pipefail
f=$1; tok=$2; shift 2
repo=/home/pjasicek/github/OpenYAMM
C=$repo/level_generation/creatures
S=$C/rise_of_baa/scripts
P=$C/rob_${f}_claude
echo "== $f install $(date +%T)"
files=("$P/export/rob_$f.glb")
for prop in "$@"; do files+=("$P/export/$prop"); done
for g in "${files[@]}"; do
    python3 "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$g" | tail -2
done
installed=()
for g in "${files[@]}"; do
    python3 "$repo/tools/install_model.py" "$g" --engine | tail -3
    installed+=("$repo/assets_source/engine/models/$(basename "$g")")
done
sha256sum "${files[@]}" "${installed[@]}"
ls -la "$repo/assets_dev/engine/models/rob_$f.glb"
python3 "$S/l6_install_record.py" "$f" 2026-12-11 "${installed[@]}"
echo "== $f row + viewer $(date +%T)"
python3 "$S/l6_row_fill.py" "$f"
python3 "$S/publish_row.py" "$f"
python3 "$S/rob_review_viewer.py" "$f" | tail -1
python3 "$S/l6_install_record.py" --focus "$f"
node "$C/claude_shared/check_viewer.mjs" "http://127.0.0.1:8912/level_generation/creatures/rob_${f}_claude/review/viewer/" \
    > "$P/work/check_viewer_installed.log" 2>&1 || true
tail -2 "$P/work/check_viewer_installed.log"
python3 "$S/publish_row.py" "$f"
ONLY=$f timeout 600 node "$S/check_composite_only.mjs" "http://127.0.0.1:8912/level_generation/creatures/rise_of_baa/viewer/" 60 \
    > "$P/work/check_composite_installed.log" 2>&1 || true
tail -4 "$P/work/check_composite_installed.log"
echo "== $f records $(date +%T)"
python3 "$S/l6_bindings.py" "$f" | tail -1
python3 "$S/l6_readme.py" "$f"
python3 "$repo/tools/creature_workspace.py" release --project "$P" --token "$tok" | tail -2
echo "== $f installed $(date +%T)"
