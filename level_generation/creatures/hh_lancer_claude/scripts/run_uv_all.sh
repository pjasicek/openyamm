#!/usr/bin/env bash
# UV layouts for the three Overseer sets, one Blender run each through the Hesper slot.
cd /home/pjasicek/github/OpenYAMM
P=level_generation/creatures/hh_overseer_claude
for c in texpass.json:uv_body texpass_head.json:uv_head texpass_gear.json:uv_gear; do
  cfg=${c%%:*}; out=${c##*:}
  TP_CONFIG=$cfg level_generation/projects/hesper_hive/tools/slot.sh 16 tools/run_creature_blender.sh \
    $P/scripts/tp_uv.py out=$out > $P/work/$out.log 2>&1
  echo "$out exit $?"
done
