#!/bin/bash
# The first V fit of tiers B and C (window from 45 % of the base height) let the banners, which hang to the knees,
# drive the fit (B 01 came out at scale 0.69). Put the pre-fit masters back and drop that record; refit with a
# window below the banners (see finish_round1_bc.sh).
set -eu
W=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_winged_priest_claude/references_hd
for t in tier_b tier_c; do
    for v in 00_three_quarter 01_front 02_back 03_left 04_right; do
        cp "$W/$t/raw/prefit/$v.png" "$W/$t/$v.png"
    done
    mv "$W/$t/outline_fit.json" "$W/$t/raw/outline_fit_window045_rejected.json"
done
sha256sum $W/tier_b/0*.png $W/tier_c/0*.png | cut -c1-8
