#!/usr/bin/env bash
# AO bakes of every set on its locked layout (after all UV runs; Blender through the Hesper slot).
cd /home/pjasicek/github/OpenYAMM
P=level_generation/creatures/hh_overseer_claude
export CREATURE_3D_TOKEN="${CREATURE_3D_TOKEN:-$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["token"])' "$P/work/LEASE.txt")}"
for c in texpass.json:body:2048 texpass_head.json:head:1024 texpass_gear.json:gear:1024 texpass_rod.json:rod:1024 texpass_pistol.json:pistol:1024; do
  IFS=: read cfg s size <<< "$c"
  [ -f $P/textures/$s/ao.png ] && continue
  mkdir -p $P/textures/$s
  for try in 1 2 3 4 5; do
    TP_CONFIG=$cfg level_generation/projects/hesper_hive/tools/slot.sh 16 tools/run_creature_blender.sh \
      $P/scripts/tp_bake_ao.py $PWD/$P/work/uv_$s.npz $PWD/$P/textures/$s/ao.png 0.035 $size > $P/work/ao_$s.log 2>&1
    [ -f $P/textures/$s/ao.png ] && break; sleep 20
  done
  echo "ao $s $([ -f $P/textures/$s/ao.png ] && echo ok || echo FAILED)"
done
