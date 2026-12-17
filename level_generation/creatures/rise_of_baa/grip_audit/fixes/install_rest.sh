#!/usr/bin/env bash
# Grip fixes: the remaining installs, one after another: zombie A/B (fist and thinned club), then install_round3.sh
# (troll resumed at the validation, fallen angel, corrupted angel, crusader). Do not edit install_grip_fix.sh while
# this runs (bash reads a running script as it goes).
c=/home/pjasicek/github/OpenYAMM/level_generation/creatures
echo "=== zombie A/B (fist_ab_v5 + rob_zombie_forearm)"
bash "$c/rise_of_baa/grip_audit/fixes/install_zombie_ab.sh"
echo "exit $?"
bash "$c/rise_of_baa/grip_audit/fixes/install_round3.sh"
