#!/usr/bin/env bash
# install_reduced.sh LEAD_SAID_INSTALL: ONLY on the lead's word. Backup of the live model -> work/before_reduce/, then tools/install_model.py for work/reduce/cand/final/mm7_m422.glb; export/ and work/lod/ become the same state. No actors.yml.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m422_opus; W=$P/work/reduce; M=worlds/mm7/models; G=$W/cand/final/mm7_m422.glb; export TMPDIR=$W/tmp
[[ ${1:-} == LEAD_SAID_INSTALL ]] || { echo "needs the lead's word"; exit 1; }
[[ ! -e $P/work/before_reduce/sha256.json ]] || { echo "a backup exists"; exit 1; }
cmp $R/assets_source/$M/mm7_m422.glb $W/before/source_mm7_m422.glb      # the live file is the one the candidate was made from
A=$(sha256sum $R/assets_dev/$M/actors.yml); python3 -B $P/scripts/reduce/backup_model.py mm7 mm7_m422 $P/work/before_reduce $P/export/mm7_m422.glb; cp -r $P/work/lod $P/work/before_reduce/lod
$P/../opus_wave/shared.sh $P/../opus_wave/heavy3.sh 8 python3 $R/tools/install_model.py $G --world mm7
cmp $G $R/assets_source/$M/mm7_m422.glb; cp $G $W/tmp/new.glb; mv $W/tmp/new.glb $P/export/mm7_m422.glb; cp $W/cand/h/lod1.npz $W/cand/h/lod2.npz $W/cand/h/lod3.npz $W/cand/h/far2_*.png $W/cand/h/far3_*.png $P/work/lod/
echo "actors.yml before $A"; echo "actors.yml after  $(sha256sum $R/assets_dev/$M/actors.yml)"; bash $P/scripts/validate.sh
