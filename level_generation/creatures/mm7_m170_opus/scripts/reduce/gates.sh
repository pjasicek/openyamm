#!/usr/bin/env bash
# gates.sh <project dir> <before.glb> <new.glb>: the quick gates on a candidate (normals, weights, winding, UVs against before, what else changed)
C=$(cd "$(dirname "$0")/../../.." && pwd); V=$C/claude_shared/gltf_venv/bin/python; L=$C/lod_repair_claude/venv/bin/python
echo "== check_glb"; $V $C/opus_wave/check_glb.py $3
for f in $2 $3; do echo "== winding $(basename $f)"; $L $C/../decorations/mm8_3d/animated/scripts/check_winding.py $f | grep -i -E "invert|bad|fail|total|closed" | tail -14; done
echo "== UV audit"; $V $C/claude_shared/reduction_uv_audit.py $3 $2 --json $1/work/reduce/uv_audit.json | cut -c1-230
echo "== unchanged"; $L $C/mm7_m170_opus/scripts/reduce/same.py $2 $3
