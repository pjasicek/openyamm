#!/usr/bin/env bash
# L6 head route: request masters for every family and tier from L1's head masters (l6_prep_head_masters.py).
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
python3 $S/l6_prep_head_masters.py servant a
python3 $S/l6_prep_head_masters.py devotee a
python3 $S/l6_prep_head_masters.py prophet a --zero-grey
python3 $S/l6_prep_head_masters.py recruit a b c
python3 $S/l6_prep_head_masters.py crossbowman a b c
