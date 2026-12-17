#!/usr/bin/env bash
# T -> R phase, lane B1: the body layout of a family (texpass uv.py: uv_atlas defaults, PartUV + seam pass + sparrow at
# 2048) through heavyslot, then the layout numbers (layout_check.py) and the texture_quality.py gate on the upload GLB
# (placeholder material put back by glb_add_material.py). LOCK: skipped when work/uv_rob1.npz exists.
# The token is read from <project>/work/before_t2r/lease_t2r.txt. Usage: t2r_b1_uv.sh <family> [...]
set -uo pipefail
R=/home/pjasicek/github/OpenYAMM
C=$R/level_generation/creatures
for f in "$@"; do
  P=$C/rob_${f}_claude
  tok=$(awk '{print $5}' "$P/work/before_t2r/lease_t2r.txt")
  if [[ -f "$P/work/uv_rob1.npz" ]]; then
    echo "== $f: layout exists (locked), skipped"
  else
    echo "== $f: uv $(date +%H:%M:%S)"
    "$C/rise_of_baa/scripts/heavyslot.sh" 16 "$R/tools/run_creature_blender.sh" --token "$tok" \
        "level_generation/creatures/rob_${f}_claude/scripts/uv.py" out=uv_rob1 > "$P/work/uv_rob1.log" 2>&1
    echo "exit $? $(date +%H:%M:%S)"
    log=$(grep -o "/tmp/openyamm-creature-blender-[A-Za-z0-9]*.log" "$P/work/uv_rob1.log" | head -1)
    [[ -n $log && -f $log ]] && cp "$log" "$P/work/uv_rob1_blender.log"
    grep -h -E "UV_ATLAS FALLBACK|UPLOAD|Error|error" "$P/work/uv_rob1.log" "$P/work/uv_rob1_blender.log" 2>/dev/null \
        | cut -c1-300 | tail -8
  fi
  [[ -f "$P/work/uv_rob1_report.json" ]] || { echo "$f: no layout report"; continue; }
  python3 -c "import json; r = json.load(open('$P/work/uv_rob1_report.json')); print({k: r.get(k) for k in ('charts_used', 'packer_used', 'fallbacks', 'charts', 'use', 'size', 'head_factor')})"
  python3 "$P/scripts/layout_check.py" "$P/work/uv_rob1.npz" | tee "$P/work/uv_rob1_layout_check.txt"
  mkdir -p "$P/review/uv_t2r"
  python3 "$C/uv_research_20261111/scripts/layout/glb_add_material.py" "$P/texturing/uv_rob1_body_upload.glb" \
      "$P/review/uv_t2r/uv_rob1_body_upload_mat.glb" > /dev/null
  python3 "$C/claude_shared/texture_quality.py" "$P/review/uv_t2r/uv_rob1_body_upload_mat.glb" \
      --json "$P/review/uv_t2r/texq_uv_rob1.json" --heatmap "$P/review/uv_t2r/uv_rob1" \
      | tee "$P/review/uv_t2r/texq_uv_rob1.txt"
done
