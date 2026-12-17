#!/usr/bin/env bash
# Manticore review rows 1 and 2. Remove whisker rods and the two redundant eyes below the painted eyes
# (claude_shared/drop_parts.py, spec scripts/f4_parts.json, with the dark band painted under them clone-filled), on
# the export and on its runtime LOD0 (the reduction audit's source); then the family checks (run_checks_ma.sh f4).
# The exports before F4: work/f4/*_before_f4.glb.
set -euo pipefail
M=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_manticore_claude
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared
G=$S/gltf_venv/bin/python
E=$M/export
[[ -f "$M/work/f4/rob_manticore_export_before_f4.glb" ]] || cp -p "$E/rob_manticore.glb" "$M/work/f4/rob_manticore_export_before_f4.glb"
[[ -f "$M/work/f4/rob_manticore_runtime_lod0_before_f4.glb" ]] || \
  cp -p "$E/rob_manticore_runtime_lod0.glb" "$M/work/f4/rob_manticore_runtime_lod0_before_f4.glb"
for f in rob_manticore rob_manticore_runtime_lod0; do
  if [[ $f == rob_manticore ]]; then src=$M/work/f4/rob_manticore_export_before_f4.glb; else src=$M/work/f4/${f}_before_f4.glb; fi
  "$G" "$S/drop_parts.py" "$src" "$E/$f.glb" "$M/scripts/f4_parts.json" --keep-shadows \
    --report "$M/work/f4/drop_report_$f.json"
done
bash "$M/scripts/run_checks_ma.sh" f4 > "$M/work/checks_f4.log" 2>&1
grep -m 30 -E "WINDING|escaping|stretch|atlas|PASS|FAIL" "$M/work/checks_f4.log"
sha256sum "$E/rob_manticore.glb"
