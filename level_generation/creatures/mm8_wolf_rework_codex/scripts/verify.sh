#!/usr/bin/env bash
set -eu
p=$(cd "$(dirname "$0")/.." && pwd)
repo=$(cd "$p/../../.." && pwd)
export TMPDIR="$p/work/tmp" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
cd "$repo" || exit 1
python3 "$p/scripts/contracts.py" > "$p/work/contracts.log" 2>&1
for side in before after; do
  model="$p/export/mm8_wolf.glb"; if [[ $side == before ]]; then model="$p/work/before_rework/mm8_wolf.glb"; fi
  python3 "$p/scripts/proof.py" "$side" > "$p/work/proof-$side.log" 2>&1
  python3 "$p/../audit_mm678_20261111/lod_audit/shadow_check.py" 320.4766210711113 "$model" > "$p/review/$side/shadow.json"
done
bash "$p/scripts/browser.sh" "$p/../claude_shared/check_viewer.mjs" 'http://127.0.0.1:8912/level_generation/creatures/mm8_wolf_rework_codex/review/viewer/?t=0.596&role=attack_melee&view=side#mm8_wolf' 120 > "$p/review/viewer-check.json" 2>&1
echo "viewer $?"
bash "$p/scripts/browser.sh" "$p/scripts/shots.mjs" > "$p/work/shots.log" 2>&1
echo "shots $?"
for side in before after; do
  model="$p/export/mm8_wolf.glb"; if [[ $side == before ]]; then model="$p/work/before_rework/mm8_wolf.glb"; fi
  python3 "$p/../claude_shared/detached_parts_audit.py" "$model" --json "$p/review/$side/attachment.json" > "$p/review/$side/attachment.txt" 2>&1
done
python3 tools/xeen/build_world.py --check > "$p/review/after/xeen-check.txt" 2>&1
