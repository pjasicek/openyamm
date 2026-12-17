#!/usr/bin/env bash
# Run one tier_c Blender script headless under the rob_zombie lease and the heavy slot; print the log's key lines.
# Usage: blend.sh <script name in tier_c/scripts> [args...]   (env GREP: extra pattern)
R=/home/pjasicek/github/OpenYAMM
C=$R/level_generation/creatures/rob_zombie_claude/tier_c
s=$1; shift
cd $R
$R/level_generation/creatures/rise_of_baa/scripts/heavyslot.sh 16 $R/tools/run_creature_blender.sh --token 4c153d8fe8f944efa1fd11a404328a7b \
    level_generation/creatures/rob_zombie_claude/tier_c/scripts/$s "$@" > $C/work/run_$s.txt 2>&1
rc=$?
log=$(grep -o "/tmp/openyamm-creature-blender-[A-Za-z0-9]*.log" $C/work/run_$s.txt | head -1)
cp "$log" $C/work/log_$s.txt 2>/dev/null
grep -E "^[A-Z_]{3,} |Traceback|Error|${GREP:-NOMATCHXYZ}" -A4 $C/work/log_$s.txt | grep -v "^Blender quit" | head -${LINES_OUT:-40}
echo "EXIT $rc"
