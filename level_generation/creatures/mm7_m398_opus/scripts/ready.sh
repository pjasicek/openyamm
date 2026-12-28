#!/usr/bin/env bash
# ready.sh: export/ -> ready/ (candidate body, props, row patch, checksums); then the viewer's data for lead G
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m398_opus; A=assets_dev/worlds/mm7/models/actors.yml; Q=$P/ready; mkdir -p $Q
cp ${BODY:-$P/export/mm7_m398_opus.glb} $Q/mm7_m398.glb; for p in sword arrows arrows_flank; do cp ${HELD:-$P/export}/mm7_m398_${p}_opus.glb $Q/; done
python3 $P/scripts/bind.py $R/$A $P/work/tmp/actors_new.yml; diff -u --label a/$A --label b/$A $R/$A $P/work/tmp/actors_new.yml > $Q/actors_rows.patch || true
(cd $Q; sha256sum *.glb actors_rows.patch > sha256.txt); python3 -B $P/../opus_wave/viewer/build_leadg.py | grep m398
