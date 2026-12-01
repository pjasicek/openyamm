#!/usr/bin/env bash
# Jester: after build_runtime.sh and the LOD2/3 repair (lodrepair/export/xeen_jester_merged.glb when present, else
# export/xeen_jester_merged.glb): blend order and primitive split (finish_blend.py) -> winding check -> export/xeen_jester.glb; --install: tools/install_model.py --world xeen.
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
repo="$(cd -- "$here/../../.." && pwd)"
cd "$here"
SRC=export/xeen_jester_merged.glb
[ -f lodrepair/export/xeen_jester_merged.glb ] && SRC=lodrepair/export/xeen_jester_merged.glb
# no floor_fix: clip_timing.py already floors every frame of the death on the whole body, and floor_fix moves every
# root joint, which here includes the three ball bones (they would leave the floor with the body)
python3 scripts/finish_blend.py "$SRC" export/xeen_jester.glb | cut -c1-600
python3 "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" export/xeen_jester.glb | tail -1
if [[ "${1:-}" == "--install" ]]; then
  python3 "$repo/tools/install_model.py" export/xeen_jester.glb --world xeen
fi
ls -la export/xeen_jester.glb
