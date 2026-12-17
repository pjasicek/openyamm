#!/bin/bash
# Orchestrator's targeted fix after reviewer round 2 (no Codex): 02_back loses the extra outer legs, 03_left is
# rescaled to the others' height and floor line. Previous files are kept in raw/.
set -eu
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_bear_claude
R=$P/references_hd
PY=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
cp -p "$R/02_back.png" "$R/raw/round2_02_back_scaled.png"
cp -p "$R/03_left.png" "$R/raw/round1_03_left_unscaled.png"
$PY "$P/scripts/fix_02_outer_legs.py" "$R/raw/round2_02_back_scaled.png" "$R/02_back.png" "$P/work/02_back_before_after.png"
# 03 matched to its mirror twin 04 (784 px tall, floor y 902).
python3 "$P/scripts/rescale_view.py" "$R/raw/round1_03_left_unscaled.png" "$R/03_left.png" 784 902
python3 /home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts/zero_clear_rgb.py "$R/02_back.png" "$R/03_left.png"
python3 "$P/scripts/bear_gate_sheet.py" "$R"
sha256sum "$R"/0*.png
