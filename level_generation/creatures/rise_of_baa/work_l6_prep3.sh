#!/usr/bin/env bash
# Lane L6: upload masters for the masters released 2026-12-11 (crossbowman A, recruit A/B/C, prophet A).
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
python3 $S/l6_prep_masters.py crossbowman a references_hd | tail -2
python3 $S/l6_prep_masters.py recruit a references_hd | tail -2
python3 $S/l6_prep_masters.py recruit b references_hd/tier_b | tail -2
python3 $S/l6_prep_masters.py recruit c references_hd/tier_c | tail -2
python3 $S/l6_prep_masters.py prophet a references_hd | tail -2
