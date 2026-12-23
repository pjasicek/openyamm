#!/usr/bin/env bash
# install_joined.sh [back]: the installed mm7_m246 body with the doubles of its shadow meshes joined (opus_wave/merge_shadow_doubles.py); backup in work/reduce/before_join/. "back" installs that backup again. No actors.yml.
set -euo pipefail; G=/home/pjasicek/github/OpenYAMM; P=$G/level_generation/creatures/mm7_m246_opus; W=$P/work/reduce; O=$W/before_join; S=$G/assets_source/worlds/mm7/models/mm7_m246.glb; D=$G/assets_dev/worlds/mm7/models/mm7_m246.glb; export TMPDIR=$P/work/tmp; PY="$P/../claude_shared/gltf_venv/bin/python -W ignore"
if [[ ${1:-} == back ]]; then n=$O/mm7_m246.glb; else
  echo "2832f5ec38a95eaea91f5fad007104c345a5b33e97ebdd5fa46d32fb14f898e6  $S" | sha256sum -c; mkdir -p $O/assets_dev; cp $S $O/mm7_m246.glb; cp $D $O/assets_dev/mm7_m246.glb; cmp $S $O/mm7_m246.glb; cmp $D $O/assets_dev/mm7_m246.glb; sha256sum $O/mm7_m246.glb $O/assets_dev/mm7_m246.glb > $O/SHA256SUMS
  n=$W/candidate/mm7_m246_joined.glb; $PY $P/../opus_wave/merge_shadow_doubles.py $S $n; $PY $P/scripts/reduce/samebytes.py $S $n; $PY $P/../opus_wave/check_glb.py $n | grep -i "tri\|FAIL\|RESULT" | cut -c1-220; fi
cp $n $P/export/mm7_m246.tmp; mv $P/export/mm7_m246.tmp $P/export/mm7_m246.glb; $P/../opus_wave/heavy3.sh 8 python3 $G/tools/install_model.py $P/export/mm7_m246.glb --world mm7; cmp $S $n; sha256sum $S $D; python3 $P/../opus_wave/cooked_check.py
