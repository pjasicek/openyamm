#!/usr/bin/env bash
# Lane L8 (2026-12-10, user's decisions): restart Serpentfly on a copy of mm9_dfly and Storm Elemental on mm6_djn.
# The flagged run's lease record and base files are kept under old_* names; start_family.sh then claims a new lease
# and records the new base (sha256, summary, preview).
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
c=$repo/level_generation/creatures
s=$c/rise_of_baa/scripts
for f in serpentfly storm_elemental; do
  w=$c/rob_${f}_claude/work
  for n in lease.txt base_sha256.txt base_summary.txt base_preview.png check_viewer.json; do
    if [ -f "$w/$n" ]; then mv "$w/$n" "$w/old_flagged_$n"; fi
  done
done
bash "$s/start_family.sh" serpentfly worlds/mm9/models/mm9_dfly.glb
bash "$s/start_family.sh" storm_elemental worlds/mm6/models/mm6_djn.glb
