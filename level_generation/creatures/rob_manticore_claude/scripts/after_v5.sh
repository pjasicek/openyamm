#!/usr/bin/env bash
# Checks, viewer and sheets of candidate v5 (grown wings, squares painted out). The reduction UV audit compares the
# LODs with the v4 LOD0 source grown the same way (wing_scale.py), so positions match.
set -uo pipefail
M=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_manticore_claude
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared
"$P" "$M/scripts/fill_holes.py" "$M/export/rob_manticore_runtime_lod0.glb" "$M/work/runtime_lod0_filled.glb" \
  "$M/work/runtime_lod0_quads.json" 2>&1 | grep FILLED
"$P" "$M/scripts/wing_scale.py" "$M/work/runtime_lod0_filled.glb" "$M/work/runtime_lod0_v5.glb" 1.7 \
  "$M/work/wscale/g4.json" 2>&1 | grep "WING SCALE" | cut -c1-40
{
  bash "$M/scripts/run_checks_ma.sh" v5 | grep -v "reduction uv\|^M278 LOD"
  echo "== reduction uv (against the grown v4 LOD0)"
  "$P" "$S/reduction_uv_audit.py" "$M/export/rob_manticore.glb" "$M/work/runtime_lod0_v5.glb" \
    --json "$M/review/gates/reduction_uv_audit_v5.json" 2>&1 | grep "LOD"
  echo "== wing gate, all clips"
  "$P" "$M/scripts/wing_gate.py" "$M/export/rob_manticore.glb" "$M/review/wing_strip_v5.png" 2>&1 | grep -v "Unexp\|frozen"
  echo "== wing against wing"
  "$P" "$M/scripts/wing_cross.py" "$M/export/rob_manticore.glb" 2>&1 | grep -v "Unexp\|frozen"
  echo "== wing size (Maestro xm1097: tip above back 1.72 x withers in view 2, span 2.52-2.6 x withers in view 0)"
  "$P" "$M/scripts/wing_size.py" "$M/export/rob_manticore.glb" Standing 2>&1 | grep -v "Unexp\|frozen"
  "$P" "$M/scripts/wing_size.py" "$M/export/rob_manticore_v4.glb" Standing 2>&1 | grep -v "Unexp\|frozen"
  echo "== holes (boundary loops of the wing primitives)"
  "$P" "$M/scripts/wing_holes.py" "$M/export/rob_manticore.glb" 0 1 2 3 2>&1 | grep "^mesh"
  echo "== height"
  "$P" /home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_water_spirit_claude/scripts/measure_height.py \
    "$M/export/rob_manticore.glb" Standing 2>&1 | grep -v "Unexp\|frozen"
} > "$M/work/checks_v5.log" 2>&1
bash "$M/scripts/viewer_v5.sh" > "$M/work/viewer_v5.log" 2>&1
tail -3 "$M/work/viewer_v5.log"
ls -la "$M/review/"sheet_*_v5.png
