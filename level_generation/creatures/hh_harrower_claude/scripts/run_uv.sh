#!/usr/bin/env bash
# UV layouts (tp_uv.py) for the given config:out pairs, one Blender run each through the Hesper slot, sequential.
cd /home/pjasicek/github/OpenYAMM
P=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd); P=${P#/home/pjasicek/github/OpenYAMM/}
export CREATURE_3D_TOKEN="${CREATURE_3D_TOKEN:-$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["token"])' "$P/work/LEASE.txt")}"
for c in "$@"; do
  cfg=${c%%:*}; out=${c##*:}
  TP_CONFIG=$cfg level_generation/projects/hesper_hive/tools/slot.sh 16 tools/run_creature_blender.sh \
    $P/scripts/tp_uv.py out=$out > $P/work/$out.log 2>&1
  echo "$out exit $?"
done
