#!/bin/bash
# Lane L1, 2026-12-10: record the review-round-1 regenerations and the Imp in the projects L1 holds the lease of.
# (rob_soldier_claude is leased by L6 and rob_horned_demon_claude by L3: their selections are in generation_runs.json,
# outline_fit.json and the report, not in their progress files.)
set -eu
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
R=$C/rise_of_baa/scripts/l1_record_masters.py
python3 $R $C/rob_devil_claude tier_a=. prop_whip=prop_whip --note round1="review round 1 regeneration (open hands, smooth skin, teeth); RGB under alpha 0 zeroed"
python3 $R $C/rob_archpriest_claude tier_a=. --note round1="review round 1 regeneration (35-45 deg turn, swept wings, halo over hair in 02); 01-04 margin resample to 48 px; RGB zeroed"
python3 $R $C/rob_imp_claude n_masters=. --note kind="N (user 2026-12-10); 00 margin resample 0.972, 01/03/04 margin resample; RGB zeroed"
