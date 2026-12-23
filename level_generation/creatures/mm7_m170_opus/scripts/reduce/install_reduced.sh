#!/usr/bin/env bash
# install_reduced.sh <sha256 of the new file> | back: installs work/reduce/mm7_m170_final.glb (GLB only, never actors.yml); "back" installs the source of work/reduce/before/ again.
set -euo pipefail; G=/home/pjasicek/github/OpenYAMM; P=$G/level_generation/creatures/mm7_m170_opus; B=$P/work/reduce/before; S=$G/assets_source/worlds/mm7/models; D=$G/assets_dev/worlds/mm7/models; m=mm7_m170; export TMPDIR=$P/work/tmp; from=$B/source_$m.glb
if [[ $1 != back ]]; then
  from=$P/work/reduce/${m}_final.glb; echo "$1  $from" | sha256sum -c
  (cd $B && sha256sum --quiet -c SHA256.txt); cmp $S/$m.glb $B/source_$m.glb; cmp $D/$m.glb $B/cooked_$m.glb; cmp $P/export/$m.glb $B/export_$m.glb
  python3 -B $P/scripts/reduce/backup_textures.py $D $m $B/cooked_textures
fi
cp $from $P/export/$m.tmp; mv $P/export/$m.tmp $P/export/$m.glb; $P/../opus_wave/heavy3.sh 8 python3 $G/tools/install_model.py $P/export/$m.glb --world mm7
sha256sum $S/$m.glb $D/$m.glb; python3 $P/../opus_wave/cooked_check.py
