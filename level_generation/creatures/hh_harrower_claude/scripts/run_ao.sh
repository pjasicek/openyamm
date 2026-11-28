#!/usr/bin/env bash
# AO bakes (tp_bake_ao.py) for config:set:size triples on their locked layouts work/uv_<set>.npz, sequential, slot 16.
P=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
cd /home/pjasicek/github/OpenYAMM
R=${P#/home/pjasicek/github/OpenYAMM/}
export CREATURE_3D_TOKEN="${CREATURE_3D_TOKEN:-$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["token"])' "$P/work/LEASE.txt")}"
for c in "$@"; do
  IFS=: read cfg s size <<< "$c"
  [ -f $P/textures/$s/ao.png ] && continue
  mkdir -p $P/textures/$s
  for try in 1 2 3; do
    TP_CONFIG=$cfg level_generation/projects/hesper_hive/tools/slot.sh 16 tools/run_creature_blender.sh \
      $R/scripts/tp_bake_ao.py $P/work/uv_$s.npz $P/textures/$s/ao.png 0.035 $size > $P/work/ao_$s.log 2>&1
    [ -f $P/textures/$s/ao.png ] && break; sleep 20
  done
  echo "ao $s $([ -f $P/textures/$s/ao.png ] && echo ok || echo FAILED)"
done
