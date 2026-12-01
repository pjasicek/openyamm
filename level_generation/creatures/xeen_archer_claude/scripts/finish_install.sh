#!/usr/bin/env bash
# After build_runtime.sh: far-LOD ladder on the body (lodrepair/, r25_12 first; delete lodrepair/work/xeen_archer
# before a rerun), the bowstring copied into the far LODs (string_lods.py), the Death clip raised off the floor, winding on every GLB, then tools/install_model.py --world xeen
# for the body and its five attachments.
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"; repo="$(cd -- "$here/../../.." && pwd)"
V=$repo/level_generation/creatures/lod_repair_claude/venv/bin/python
cd "$here/lodrepair"
LOD_REPAIR_PYTHON=$V LOD_RENDER_CULL=1 "$repo/output/xeen_model_remake/heavyslot.sh" 16 $V scripts/repair.py --source ../export/xeen_archer.glb xeen_archer > ../logs/lodrepair.log 2>&1
tail -1 ../logs/lodrepair.log
step=$(python3 -c "import json;print(json.load(open('work/xeen_archer/result.json'))['chosen'])")
$V scripts/verify_far_only.py work/xeen_archer/installed.glb work/xeen_archer/$step.glb | tail -1
cd "$here"
cp lodrepair/export/xeen_archer.glb export/xeen_archer.glb
python3 scripts/string_lods.py export/xeen_archer.glb export/xeen_archer.glb
"$repo/output/xeen_model_remake/heavyslot.sh" 4 python3 ../claude_shared/floor/floor_fix.py export/xeen_archer.glb export/xeen_archer_ff.glb --raise Death | head -1
mv export/xeen_archer_ff.glb export/xeen_archer.glb
for f in xeen_archer xeen_archer_bow xeen_archer_arrow xeen_archer_hood xeen_archer_capetop xeen_archer_capelow; do
  python3 "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" export/$f.glb | tail -1
  (cd "$repo" && python3 tools/install_model.py level_generation/creatures/xeen_archer_claude/export/$f.glb --world xeen | tail -1)
done
