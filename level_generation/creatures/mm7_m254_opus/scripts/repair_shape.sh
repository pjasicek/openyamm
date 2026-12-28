#!/usr/bin/env bash
# repair_shape.sh: the shape and weights after the panels, from work/before_panel2/ -> work/ and work/frozen/ (LOD0 rig and geo). Then clips, compose, candidate, far levels, ready (README).
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m254_opus
$P/scripts/run.sh panel2_shape.py && $P/scripts/run.sh panel2_weights.py && $P/scripts/run.sh panel3.py
