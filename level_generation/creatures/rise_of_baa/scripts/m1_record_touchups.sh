#!/bin/bash
# Lane M1 (2026-12-12): record the masters' hashes after the review touch-ups and the head-front registration.
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures
R="python3 $P/rise_of_baa/scripts/l1_record_masters.py"
N="R masters 2026-12-12 (lane M1), after review r1-r3: head fronts registered to the base features (m1_landmarks.py), touch-ups m1_touchups.json"
$R $P/rob_corrupted_angel_claude tier_a=. head_a=head --note t2r_m1_fix="$N" | tail -1
$R $P/rob_titan_claude tier_a=. tier_b=tier_b tier_c=tier_c head_a=head head_b=head/tier_b head_c=head/tier_c --note t2r_m1_fix="$N" | tail -1
$R $P/rob_ghoul_claude tier_a=. tier_b=tier_b tier_c=tier_c head_a=head head_b=head/tier_b head_c=head/tier_c --note t2r_m1_fix="$N" | tail -1
$R $P/rob_harpy_claude tier_a=. tier_b=tier_b tier_c=tier_c head_a=head head_b=head/tier_b head_c=head/tier_c --note t2r_m1_fix="$N" | tail -1
$R $P/rob_djinn_claude tier_a=. tier_b=tier_b tier_c=tier_c head_a=head head_b=head/tier_b head_c=head/tier_c --note t2r_m1_fix="$N" | tail -1
$R $P/rob_storm_elemental_claude tier_a=. tier_c=tier_c --note t2r_m1_fix="$N" | tail -1
$R $P/rob_skeleton_claude tier_a=. tier_b=tier_b tier_c=tier_c head_a=head head_b=head/tier_b head_c=head/tier_c --note t2r_m1_fix="$N" | tail -1
$R $P/rob_zombie_claude tier_a=tier_a tier_b=tier_b head_a=head/tier_a head_b=head/tier_b --note t2r_m1="R masters 2026-12-12 (lane M1): edits of mm7_m438_claude/references_hd, conformed to the base alpha; head fronts registered (m1_landmarks.py, zombie A eye and nose moved by LOCAL)" | tail -1
