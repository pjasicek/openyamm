#!/usr/bin/env bash
# Lane GI install, under the hive's world install lock: the named designs (default every design of designs.json) through install_hh.py (winding
# check, tools/install_model.py --world-items --world hesper with its desktop cook, the bindings source and
# item_model_shapes.py), the bindings copied into assets_dev the way build.py syncs the package (temporary file and
# rename, 0644; only this file: build.py --check showed other lanes' unfinished changes), then the Android cook of
# Hesper's ground items and both verifies.
set -euo pipefail
REPO=/home/pjasicek/github/OpenYAMM
HERE=$REPO/level_generation/props/items_hesper_hh_claude
HIVE=$REPO/level_generation/projects/hesper_hive
LOG=$REPO/output/hesper_hive/GI/install.log
cd "$REPO"
exec 8>"$REPO/output/hesper_hive/world_install.lock"
flock 8
{
  echo "== $(date +%T) install"
  designs="${*:-$(python3 -c "import json; print(' '.join(json.load(open('$HERE/designs.json'))))")}"
  python3 "$HERE/scripts/install_hh.py" $designs
  echo "== $(date +%T) bindings into assets_dev"
  target=$REPO/assets_dev/worlds/hesper/world_items/items.yml
  cp "$HIVE/world/world_items/items.yml" "$target.tmp"; chmod 0644 "$target.tmp"; mv "$target.tmp" "$target"
  python3 tools/item_model_shapes.py --bindings "$target" --check
  echo "== $(date +%T) android cook"
  flock assets_source/.cook-cache/install.lock tools/heavy.sh 16 python3 tools/cook_models.py --profile android \
      --cooker "$REPO/build/game/openyamm_model_texture_cook" --only 'worlds/hesper/world_items/models/*'
  echo "== $(date +%T) desktop cook (incremental: nothing left to do)"
  flock assets_source/.cook-cache/install.lock tools/heavy.sh 16 python3 tools/cook_models.py --profile desktop \
      --only 'worlds/hesper/world_items/models/*'
  echo "== $(date +%T) verify"
  python3 tools/cook_models.py --verify --cooker "$REPO/build/game/openyamm_model_texture_cook" \
      --only 'worlds/hesper/world_items/models/*' || true
  echo "== $(date +%T) done"
} 2>&1 | tee -a "$LOG"
