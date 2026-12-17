#!/usr/bin/env bash
# T -> R phase, lane B1: t2r_b1_submit.sh for several tiers of one family in turn (body and head where a request
# exists), each tier's log in work/t2r_submit_<tier>.log.
# Usage: t2r_b1_submit_tiers.sh <family> "<tiers>" [kinds "body head"]
set -uo pipefail
f=$1; tiers=$2; kinds=${3:-body head}
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_${f}_claude
for t in $tiers; do
    echo "== $f tier $t $(date +%H:%M:%S)"
    bash "$S/t2r_b1_submit.sh" "$f" "$t" "$kinds" > "$P/work/t2r_submit_$t.log" 2>&1
    grep -E "retexture_|stop|missing|Error" "$P/work/t2r_submit_$t.log" | cut -c1-200
done
