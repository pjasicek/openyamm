#!/usr/bin/env bash
# Donor probe for the Imp (N): LoMM GARGOYLE (winged, flight clips) and MM9 IMP (ground clips, trident); clay strips.
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
n=$repo/level_generation/creatures/rob_imp_claude/n
L=$n/work/probe.txt; mkdir -p "$n/work"; : > "$L"
CUT=4000 bash "$n/scripts/B.sh" donor_probe.py "$n/donor/lomm_gargoyle/lomm_gargoyle.glb" "$n/review/donor/garg" \
  Stand,Standair,Flap,Fidgetair1,HAttackair1,HAttackair2,Winceair1,DieAir1,FallDown1,Land,Launch >> "$L" 2>&1
echo "garg exit $?" >> "$L"
CUT=4000 bash "$n/scripts/B.sh" donor_probe.py "$repo/assets_source/worlds/mm9/models/mm9_imp.glb" "$n/review/donor/imp9" \
  Standing,Walking,AttackMelee,AttackRanged,Fidget,Hit,Death >> "$L" 2>&1
echo "imp9 exit $?" >> "$L"
echo END >> "$L"
