#!/usr/bin/env bash
# ready.sh: the hand-over package in ready/ (GLBs, rows, patches, checksums). Reads assets_dev, writes only here.
set -euo pipefail; R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_m520_opus; T=$P/work/tmp; mkdir -p $P/ready
cp --remove-destination $P/export/mm8_m520.glb $P/ready/mm8_m520.glb; cp --remove-destination $P/export/mm8_m520_boulder.glb $P/ready/mm8_m520_boulder_opus.glb
for w in mm8 xeen; do f=assets_dev/worlds/$w/models/actors.yml; INSTALL=1 python3 -B $P/scripts/bind.py $w $R/$f $T/rows_$w.yml; diff -u --label a/$f --label b/$f $R/$f $T/rows_$w.yml > $P/ready/actors_rows_$w.patch || true; git -C $R apply --check $P/ready/actors_rows_$w.patch && echo "patch $w applies"; done
cd $P/ready; sha256sum mm8_m520.glb mm8_m520_boulder_opus.glb actors_rows_*.patch > SHA256SUMS; ls -la
