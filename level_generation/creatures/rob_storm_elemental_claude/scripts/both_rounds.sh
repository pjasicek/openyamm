#!/usr/bin/env bash
# Run the serpentfly and storm elemental review rounds one after the other, each into its work/round.log.
c=/home/pjasicek/github/OpenYAMM/level_generation/creatures
bash "$c/rob_serpentfly_claude/scripts/round.sh" > "$c/rob_serpentfly_claude/work/round.log" 2>&1; echo "serpentfly rc $?"
bash "$c/rob_storm_elemental_claude/scripts/round.sh" > "$c/rob_storm_elemental_claude/work/round.log" 2>&1; echo "storm rc $?"
