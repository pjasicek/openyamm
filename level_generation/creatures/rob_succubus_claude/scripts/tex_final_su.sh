#!/usr/bin/env bash
# The Succubus base colour from the graded raw (textures/su_raw_graded.png) to the shipped textures/su_basecolor.png:
# compose final -> hair_clean_su -> hair_sheen_su (v7) -> neck_blend_su 0.10 -> gutter_fill. The previous base colour
# is kept in work/tex_backup/su_basecolor_<stamp>.png.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM/level_generation/creatures
G=$R/claude_shared/gltf_venv/bin/python; H=$R/rob_succubus_claude
mkdir -p "$H/work/tex_backup"
cp "$H/textures/su_basecolor.png" "$H/work/tex_backup/su_basecolor_$(date +%Y%m%d_%H%M%S).png"
"$G" "$H/scripts/compose_su.py" --stage final | tail -1
"$G" "$H/scripts/hair_clean_su.py" | tail -1
"$G" "$H/scripts/hair_sheen_su.py" | tail -1
"$G" "$H/scripts/neck_blend_su.py" 0.10 | tail -1
"$G" "$R/claude_shared/gutter_fill.py" "$R/rob_witch_claude/work/uv_v1_gltf.npz" "$H/textures/su_basecolor.png" \
  --in-place | tail -1
