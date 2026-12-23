#!/usr/bin/env bash
# install_two.sh <mm7_m190|mm7_m274> <mm7_m190_axe|mm7_m274_staff_opus> <sha256 of the body> <sha256 of the weapon> | <body> <weapon> back: installs work/reduce/<body>_final.glb and <weapon>_final.glb (GLB only, never actors.yml);
# "back" installs the two sources of work/reduce/before/ again. install_reduced.sh does the same for the monk, who holds nothing.
set -euo pipefail; m=$1; w=$2; G=/home/pjasicek/github/OpenYAMM; P=$G/level_generation/creatures/${m}_opus; B=$P/work/reduce/before; S=$G/assets_source/worlds/mm7/models; D=$G/assets_dev/worlds/mm7/models; H=$(cd "$(dirname "$0")" && pwd); export TMPDIR=$P/work/tmp; mkdir -p $TMPDIR
if [[ $3 != back ]]; then
  echo "$3  $P/work/reduce/${m}_final.glb" | sha256sum -c; echo "$4  $P/work/reduce/${w}_final.glb" | sha256sum -c; (cd $B && sha256sum --quiet -c SHA256.txt)
  for n in $m $w; do cmp $S/$n.glb $B/source_$n.glb; cmp $D/$n.glb $B/cooked_$n.glb; [[ ! -f $B/export_$n.glb ]] || cmp $P/export/$n.glb $B/export_$n.glb; python3 -B $H/backup_textures.py $D $n $B/cooked_textures; done
fi
for n in $m $w; do from=$B/source_$n.glb; [[ $3 == back ]] || from=$P/work/reduce/${n}_final.glb
  cp $from $P/export/$n.tmp; mv $P/export/$n.tmp $P/export/$n.glb; $P/../opus_wave/heavy3.sh 8 python3 $G/tools/install_model.py $P/export/$n.glb --world mm7; sha256sum $S/$n.glb $D/$n.glb; done
python3 $P/../opus_wave/cooked_check.py
