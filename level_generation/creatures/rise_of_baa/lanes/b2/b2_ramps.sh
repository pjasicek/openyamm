#!/usr/bin/env bash
# Lane B2 (T->R): regions and ramps of a family in the one safe order: b2_regions.py per paint (fresh identity ramps),
# then the grade notes on each paint's own skin (scripts/tier_<p>.json, b2_tier_ramps.py <f> <p> <p>), then each
# colour-only skin on its paint's (graded) ramps (scripts/tier_<s>.json, b2_tier_ramps.py <f> <s> <paint>).
# Usage: b2_ramps.sh <family> "<paints>" <a paint> <b paint> <c paint>
set -euo pipefail
B=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/lanes/b2
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_${1}_claude
f=$1; PAINTS=$2
declare -A SKIN=([a]=$3 [b]=$4 [c]=$5)
for p in $PAINTS; do python3 "$B/b2_regions.py" "$f" "$p" | tail -n 1; done
for p in $PAINTS; do
  if [[ -f $P/scripts/tier_$p.json ]]; then python3 "$B/b2_tier_ramps.py" "$f" "$p" "$p" | cut -c1-200; fi
done
for s in a b c; do
  p=${SKIN[$s]}
  if [[ $p != "$s" ]]; then
    if [[ -f $P/scripts/tier_$s.json ]]; then
      python3 "$B/b2_tier_ramps.py" "$f" "$s" "$p" | cut -c1-200
    else
      rm -f "$P/textures/rob_${s}_ramps.json"; echo "skin $s: paint $p's ramps"
    fi
  fi
done
