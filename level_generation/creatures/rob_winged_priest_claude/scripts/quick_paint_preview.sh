#!/usr/bin/env bash
# Quick look at a candidate base colour: LOD0-only GLB with it (other maps of the tier), viewer shots of the head.
# Usage: scripts/quick_paint_preview.sh <basecolor.png> <tier maps prefix> <name>
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
repo="$(cd -- "$here/../../.." && pwd)"
G="$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python"
cd "$here"
cp "$1" "work/preview_basecolor.png"
cp "$2_normal.png" work/preview_normal.png
cp "$2_metal_rough.png" work/preview_metal_rough.png
"$G" ../claude_shared/gutter_fill.py work/body_bald_v4.glb work/preview_basecolor.png --in-place 2>&1 | grep GUTTER
"$G" scripts/splice_body.py work/base/mm6_cle.glb work/body_bald_v4.glb work/preview_lod0.glb a=work/preview 2>&1 | grep SPLICED
python3 "$repo/tools/prepare_actor_glb.py" work/preview_lod0.glb work/preview_runtime.glb | tail -1
python3 scripts/make_viewer.py "preview-$3" a=work/preview_runtime.glb@export/rob_winged_priest_crescents.glb
cd "$repo"
python3 tools/run_creature_review.py --project "$here" --token "$(cat /home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_winged_priest_claude/work/token)" shots \
  "p_$3_hf:Standing:1:front:head" "p_$3_hq:Standing:1:quarter:head" "p_$3_hr:Standing:1:right:head" \
  "p_$3_hb:Standing:1:back:head" "p_$3_af:Standing:1:front:arms" "p_$3_al:Standing:1:left:arms" "p_$3_aw:Walking:0.5:left:arms" "p_$3_aa:Attack:0.54:front:arms" | tail -1
cd "$here/review/shots"
python3 ../../scripts/sheet.py "../preview_$3.png" 4 500 "p_$3_hf.png" "p_$3_hq.png" "p_$3_hr.png" "p_$3_hb.png" "p_$3_af.png" "p_$3_al.png" "p_$3_aw.png" "p_$3_aa.png"
