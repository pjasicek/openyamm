#!/usr/bin/env bash
# Lane B2 (T->R): the layout gate (layout_gate.py) and the toolkit's layout_check.py on each family's new layout,
# plus a UV heatmap of the upload (texture_quality.py on a copy with a placeholder material).
# Usage: gates_layouts.sh <family>[@<texpass config>]:<layout> [...]
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
c=$repo/level_generation/creatures
b2=$c/rise_of_baa/lanes/b2
for arg in "$@"; do
  spec=${arg%%:*}; name=${arg#*:}; f=${spec%%@*}; cfg=texpass.json
  [[ $spec == *@* ]] && cfg=${spec#*@}
  p=$c/rob_${f}_claude
  dumpf=$(python3 -c "import json; print(json.load(open('$p/$cfg')).get('before', 'work/lod0_before.npz'))")
  echo "== $f $name"
  python3 "$b2/layout_gate.py" "$p" "$name" "$dumpf"
  mkdir -p "$p/review/uv_t2r"
  python3 "$c/uv_research_20261111/scripts/layout/glb_add_material.py" "$p/texturing/${name}_body_upload.glb" \
      "$p/review/uv_t2r/${name}_measure.glb" > /dev/null
  python3 "$c/claude_shared/texture_quality.py" "$p/review/uv_t2r/${name}_measure.glb" \
      --heatmap "$p/review/uv_t2r/${name}" --json "$p/review/uv_t2r/${name}_texq.json" 2>&1 | tail -n 2 | cut -c1-260
done
