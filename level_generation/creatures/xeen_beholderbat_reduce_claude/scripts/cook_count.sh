#!/usr/bin/env bash
# Cook a candidate into a scratch root (tools/cook_models.py --source/--output: the runtime GLB the install would write) and print
# its runtime triangle counts per LOD and shadow LOD (the cook's back-face copies included). The tyrant's fit_cook.sh route.
# Usage: scripts/cook_count.sh <glb> <tag>   (work/cook/<tag> must not exist yet)
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"; repo="$(cd -- "$here/../../.." && pwd)"
glb=$(realpath "$1"); tag=$2; cd "$here"
stem=$(python3 -c "import sys; sys.path.insert(0,'scripts'); import cfg; print(cfg.STEM)")
[[ ! -e "work/cook/$tag" ]] || { echo "work/cook/$tag exists: delete it by hand first"; exit 1; }
src="work/cook/$tag/src/worlds/xeen/models"; mkdir -p "$src"; cp "$glb" "$src/$stem.glb"
(cd "$repo" && tools/heavy.sh 8 python3 tools/cook_models.py --profile desktop --source "$here/work/cook/$tag/src" \
    --output "$here/work/cook/$tag/out" --only "worlds/xeen/models/$stem*" | tail -1)
python3 ../hh_cerberus_reduce_mr/scripts/glb_info.py work/cook/$tag/out/worlds/xeen/models/$stem.glb | grep -E "NODE|openyamm"
