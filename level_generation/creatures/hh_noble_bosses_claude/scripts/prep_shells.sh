#!/usr/bin/env bash
# Shell (+ add-on) UV layouts and rest-pose guides of the Conductor and the Hierarch, serial in the Hesper slot.
cd /home/pjasicek/github/OpenYAMM
P=level_generation/creatures/hh_noble_bosses_claude
export CREATURE_3D_TOKEN=$(cat $P/work/LEASE.txt)
S=level_generation/projects/hesper_hive/tools/vc2_heavy.sh
for b in conductor hierarch; do
  [ -f $P/work/uv_${b}_shell.npz ] || TP_CONFIG=texpass_${b}_shell.json $S 16 tools/run_creature_blender.sh \
    $P/scripts/tp_uv.py out=uv_${b}_shell > $P/work/uv_${b}_shell.log 2>&1
  echo "uv $b $?"
  g=$P/references_hd/$b/guides
  [ -f $g/mesh_tq.png ] || $S 16 /snap/bin/blender -b --factory-startup --python $P/scripts/render_views.py -- \
    $P/work/${b}_bodyhead.glb $g/mesh 1024 > $P/work/guides_$b.log 2>&1
  echo "guides $b $(ls $g | wc -l)"
done
