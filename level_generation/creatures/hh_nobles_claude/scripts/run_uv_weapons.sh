#!/usr/bin/env bash
# Weapon UV layouts (tp kit), one Blender run each through the Hesper slot, serial.
cd /home/pjasicek/github/OpenYAMM
P=level_generation/creatures/hh_nobles_claude
export CREATURE_3D_TOKEN=$(cat $P/work/LEASE.txt)
for t in fang sidearm sfang cleaver rifle; do
  [ -f $P/work/uv_$t.npz ] && continue
  TP_CONFIG=texpass_$t.json level_generation/projects/hesper_hive/tools/vc2_heavy.sh 16 tools/run_creature_blender.sh \
    $P/scripts/tp_uv.py out=uv_$t > $P/work/uv_$t.log 2>&1
  echo "uv_$t exit $?"
done
