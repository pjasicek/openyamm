#!/usr/bin/env bash
# Orc: the whole runtime from the gated master to the installed files: build_runtime.sh (export, LODs, skins, attachments,
# head merge) -> far LOD repair (lodrepair/, r25_12 ladder) -> floor_fix --raise Death -> install (body + 5 attachments).
# Usage: TOK=<lease token> scripts/finish_runtime.sh [--no-install]
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"; repo="$(cd -- "$here/../../.." && pwd)"
cd "$here"
scripts/build_runtime.sh
cp export/xeen_orc.glb export/xeen_orc_prerepair.glb
(cd lodrepair && LOD_REPAIR_PYTHON=$repo/level_generation/creatures/lod_repair_claude/venv/bin/python \
  python3 scripts/repair.py --source ../export/xeen_orc_prerepair.glb xeen_orc | tail -2)
$repo/level_generation/creatures/lod_repair_claude/venv/bin/python lodrepair/scripts/verify_far_only.py \
  export/xeen_orc_prerepair.glb lodrepair/export/xeen_orc.glb | tail -1
mkdir -p work/floor_fix_base && cp lodrepair/export/xeen_orc.glb work/floor_fix_base/xeen_orc.glb
python3 ../claude_shared/floor/floor_fix.py work/floor_fix_base/xeen_orc.glb export/xeen_orc.glb --raise Death | tail -2
python3 "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" export/xeen_orc.glb | tail -1
if [[ "${1:-}" != "--no-install" ]]; then
  for name in xeen_orc xeen_orc_spear xeen_orc_sword xeen_orc_staff xeen_orc_shield xeen_orc_helm; do
    python3 "$repo/tools/install_model.py" "export/$name.glb" --world xeen | tail -1
  done
fi
