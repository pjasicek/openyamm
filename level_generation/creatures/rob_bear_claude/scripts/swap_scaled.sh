#!/bin/bash
# Swap the height-matched 01/02 copies into references_hd (orchestrator, 2026-12-11); keep the unscaled redraws.
set -eu
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_bear_claude
R=$P/references_hd
cp -p "$R/01_front.png" "$R/raw/round2_01_front.png"
cp -p "$R/02_back.png" "$R/raw/round2_02_back.png"
cp "$P/work/scaled_alt/01_front.png" "$R/01_front.png"
cp "$P/work/scaled_alt/02_back.png" "$R/02_back.png"
python3 /home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts/zero_clear_rgb.py "$R/01_front.png" "$R/02_back.png"
python3 "$P/scripts/bear_gate_sheet.py" "$R"
sha256sum "$R"/0*.png "$R/raw/round2_01_front.png" "$R/raw/round2_02_back.png"
