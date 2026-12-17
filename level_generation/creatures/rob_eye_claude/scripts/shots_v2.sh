#!/usr/bin/env bash
# Viewer shots of the three Eye tiers (candidate v2): sheets review/sheet_<a|b|c>_v2.png.
set -euo pipefail
E=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_eye_claude
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_blooddrinker_claude/scripts/shots.sh
for t in ${TIERS:-a b c}; do
  bash "$S" "$E" 645fdcfaa36040cfa3c8b02f1a75256d "$t" ${REV:-v2} sf:Standing:0:front:body sq:Standing:0.6:quarter:body \
    sr:Standing:1.2:right:body sb:Standing:0:back:body am:AttackMelee:0.5:quarter:shoulders ar:AttackRanged:0.6:front:body \
    hi:Hit:0.4:quarter:skirt de:Death:1.2:quarter:feet dd:Dead:0.5:quarter:feet wk:Walking:1.0:right:body \
    hd:Standing:0:quarter:head
done
