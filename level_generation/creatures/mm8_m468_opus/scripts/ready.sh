#!/usr/bin/env bash
# ready.sh: export/ -> ready/ (candidate body, row patch, checksums), written like mm6_ske_opus/ready; then proves that the patch applies to a scratch copy. Installs nothing.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_m468_opus; A=assets_dev/worlds/mm8/models/actors.yml; Q=$P/ready; mkdir -p $Q
# BODY=<glb with the far levels>; without it the file with LOD0 only would replace the finished one, so it is asked for
: "${BODY:?set BODY=$P/work/reduce/mm8_m468.glb (LOD0 to LOD3) or BODY=$P/export/mm8_m468.glb (LOD0 only)}"
cp --remove-destination "$BODY" $Q/mm8_m468.glb
python3 $P/scripts/bind.py $R/$A $P/work/tmp/actors_new.yml; diff -u --label a/$A --label b/$A $R/$A $P/work/tmp/actors_new.yml > $Q/actors_rows.patch || true
(cd $Q; sha256sum mm8_m468.glb actors_rows.patch > sha256.txt; sha256sum -c sha256.txt)
patch -s -o $P/work/tmp/actors_patched.yml $R/$A $Q/actors_rows.patch; cmp $P/work/tmp/actors_patched.yml $P/work/tmp/actors_new.yml && echo "patch applies"
