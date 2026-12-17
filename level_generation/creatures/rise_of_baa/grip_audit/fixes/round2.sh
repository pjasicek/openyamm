#!/usr/bin/env bash
# Grip fixes, round 2: the same solves with the thumb's two outer joints curled at least 15 deg (--thumb-min-flex 15;
# round 1 left them hyperextended at the -10 deg bound, lying straight across the fist).
F=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/grip_audit/fixes
bash "$F/solve_fix.sh" corrupted_angel v2 corrupted_angel --radius 0.0108 --grip -0.07,0.07 --wrap --pack --keep-motion \
    --thumb-min-flex 15 2>&1 | grep -E "^thumb|^gate_|worst|exit"
bash "$F/solve_fix.sh" wraith v2 wraith --fingers 0 --radius 0.012 --grip -0.07,0.0 --keep-motion --thumb-min-flex 15 \
    2>&1 | grep -E "^thumb|^gate_|worst|exit"
bash "$F/solve_fix.sh" troll v3 troll --fingers 0,1 --near-hand 0.06 --radius 0.0258 --grip -0.04,0.04 --wrap \
    --keep-motion --thumb-min-flex 15 2>&1 | grep -E "^thumb|^finger|^gate_|worst|exit"
bash "$F/solve_fix.sh" crusader v2 crusader --fingers 0 --radius 0.0112 --grip -0.08,0.07 --keep-motion \
    --thumb-min-flex 15 2>&1 | grep -E "^thumb|^gate_|worst|exit"
