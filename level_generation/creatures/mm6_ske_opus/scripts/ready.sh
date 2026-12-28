#!/usr/bin/env bash
# ready.sh: export/ -> ready/ (candidate body, props, row patch, checksums); VIEWER=1 also rebuilds the shared viewer's data (lead G's)
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm6_ske_opus; A=assets_dev/worlds/mm6/models/actors.yml; Q=$P/ready; mkdir -p $Q
cp ${BODY:-$P/export/mm6_ske.glb} $Q/mm6_ske.glb; cp $P/export/mm6_ske_sword_opus.glb $Q/
python3 $P/scripts/bind.py $R/$A $P/work/tmp/actors_new.yml; diff -u --label a/$A --label b/$A $R/$A $P/work/tmp/actors_new.yml > $Q/actors_rows.patch || true
(cd $Q; sha256sum *.glb actors_rows.patch > sha256.txt)
[[ -z ${VIEWER:-} ]] || python3 -B $P/../opus_wave/viewer/build_leadg.py | grep ske
