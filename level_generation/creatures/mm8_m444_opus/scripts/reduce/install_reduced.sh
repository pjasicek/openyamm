#!/usr/bin/env bash
# install_reduced.sh LEAD_SAID_INSTALL: installs work/reduce/cand/final/mm8_m444.glb with tools/install_model.py and sets export/ to the same file. Refuses when the live source is not the file the candidate was made from or the backup in work/before_reduce/ does not hold it. No actors.yml, no sword.
set -euo pipefail; [[ ${1:-} == LEAD_SAID_INSTALL ]] || { echo "only on the lead's word"; exit 1; }
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_m444_opus; W=$P/work/reduce; M=worlds/mm8/models; N=$W/cand/final/mm8_m444.glb; export TMPDIR=$W/tmp
cmp $R/assets_source/$M/mm8_m444.glb $W/before/source_mm8_m444.glb; cmp $R/assets_source/$M/mm8_m444.glb $P/work/before_reduce/source_mm8_m444.glb; cmp $R/assets_dev/$M/mm8_m444.glb $P/work/before_reduce/runtime_mm8_m444.glb
A=$(sha256sum $R/assets_dev/$M/actors.yml); $P/../opus_wave/heavy3.sh 8 python3 $R/tools/install_model.py $N --world mm8 2>&1 | tail -n 3
cmp $N $R/assets_source/$M/mm8_m444.glb && echo "source = candidate"; cp $N $W/tmp/new.glb; mv $W/tmp/new.glb $P/export/mm8_m444.glb
echo "actors.yml before $A"; echo "actors.yml after  $(sha256sum $R/assets_dev/$M/actors.yml)"
