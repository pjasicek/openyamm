#!/usr/bin/env bash
# One serial queue for every add-on part of both V-C2-noble projects (one Meshy job in flight, one heavy job):
# wait for the part's five Codex views, Smart Topology (5), then run_prop.sh (layout gate, 4K paint 10, finish).
# Usage: queue_parts.sh <project dir>:<part> ...
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
for item in "$@"; do
  proj=${item%%:*}; p=${item##*:}; d=$C/$proj
  until [ "$(ls $d/meshy/$p/references_hd 2>/dev/null | grep -c '^0[0-4]_[a-z_]*\.png$')" -ge 5 ]; do sleep 20; done
  if [ ! -s $d/meshy/${p}_st_v1/model_urls_glb.glb ]; then (cd $d && scripts/st_serial.sh $p); fi
  (cd $d && scripts/run_prop.sh $p > work/$p/run_prop.log 2>&1); echo "PROP $proj $p rc=$? $(grep -E 'GATE_|RUN_PROP_DONE' $d/work/$p/run_prop.log | tail -2 | tr '\n' ' ')"
done
echo QUEUE_DONE
