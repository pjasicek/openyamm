#!/usr/bin/env bash
# Install exports into the Hesper review root (decorations) or its world items (--item <glb>). Log: work/install.log
cd "$(dirname "$0")/../../../.."
kit=level_generation/props/hh_kit2_claude
slot=level_generation/projects/hesper_hive/tools/slot.sh
item=false
for m in "$@"; do
  if [[ $m == --item ]]; then item=true; continue; fi
  if $item; then
    $slot 6 python3 tools/install_model.py $kit/export/$m.glb --world-items --world hesper --root output/hesper_hive/root > $kit/work/install_$m.log 2>&1
  else
    $slot 6 python3 tools/install_model.py $kit/export/$m.glb --world hesper --root output/hesper_hive/root > $kit/work/install_$m.log 2>&1
  fi
  echo "INSTALL $m rc=$? $(tail -1 $kit/work/install_$m.log)" >> $kit/work/install.log
done
