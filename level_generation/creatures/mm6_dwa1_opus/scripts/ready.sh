#!/usr/bin/env bash
# ready.sh: fills ready/ (final GLBs and the rows as a patch against the actors.yml of today). Installs nothing.
set -euo pipefail; R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm6_dwa1_opus; Y=assets_dev/worlds/mm6/models/actors.yml; mkdir -p $P/ready
cp --remove-destination $P/export/mm6_dwa1.glb $P/export/mm6_dwa1_axe_opus.glb $P/ready/
if grep -q mm6_dwa1_axe_opus $R/$Y; then echo 'rows are installed already, the patch stays'; sha256sum $P/ready/*; exit; fi
python3 -B $P/scripts/bind.py $R/$Y $P/work/tmp/actors_new.yml
diff -u --label a/$Y --label b/$Y $R/$Y $P/work/tmp/actors_new.yml > $P/ready/actors_rows.patch || true
grep -c '^[-+][^-+]' $P/ready/actors_rows.patch; sha256sum $P/ready/*
