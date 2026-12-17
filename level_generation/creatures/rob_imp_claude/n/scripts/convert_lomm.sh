#!/usr/bin/env bash
# Convert the LoMM GARGOYLE.abc (extracted from MODELS.REZ into output/lomm_review/rez_models) to a reference GLB:
# a donor candidate for the Imp (N). The gltf venv has pygltflib, the system Python has yaml: both on the path.
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
out=$repo/level_generation/creatures/rob_imp_claude/n/donor/${OUTDIR:-lomm_gargoyle_m}
mkdir -p "$out"
PYTHONPATH=/usr/lib/python3/dist-packages "$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python" \
  "$repo/tools/mm9_import_discovery/convert_abc_model.py" --id lomm_gargoyle \
  --texture "$repo/reference/legends_of_mm/Data/SKINS/GARGOYLE.DTX" --scale ${SCALE:-0.0256} \
  "$repo/output/lomm_review/rez_models/MODELS/GARGOYLE.abc" "$out"
echo "exit $?"
ls -la "$out"
