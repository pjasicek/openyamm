#!/usr/bin/env bash
set -eu
p=level_generation/creatures/mm7_m246_rework_codex
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH=level_generation/creatures/claude_shared/gltf_venv/lib/python3.14/site-packages
python3 tools/mm9_import_discovery/convert_abc_model.py "$p/work/LoMM_GOBLIN.abc" "$p/work/donor" --id goblin --scale 1
python3 level_generation/creatures/mm9_imp_claude/scripts/mirror_glb.py "$p/work/donor/goblin.glb" "$p/work/donor/true.glb"
