#!/usr/bin/env bash
# inst_lods.sh: LOD0 to LOD3 forced on the INSTALLED model -> review/installed_lod_heads.png, installed_lod_body.png; cooked_check before and after
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m428_opus; export TMPDIR=$P/work/tmp
check() { date +%H:%M:%S; python3 -B $P/../opus_wave/cooked_check.py; sha256sum /home/pjasicek/github/OpenYAMM/assets_dev/worlds/mm8/models/mm8_m428.glb | cut -c1-16; }
one() { local n=$1; shift; for k in 1 2 3; do timeout 420 python3 -B $P/scripts/ingame.py $P $n --world mm8 --ids 22,23,24 "$@" | tail -1 && return; done; echo "FAILED $n"; }
check
one inst; one inst_lod1 --lod 1; one inst_lod2 --lod 2; one inst_lod3 --lod 3
python3 $P/scripts/lod_sheet.py inst $P/review/installed_lod
check
