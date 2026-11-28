#!/usr/bin/env bash
# V-P: one prop end to end after its Codex master: Smart Topology (unless st.sh already started it) -> run_prop.sh
# (prep UVs, layout gate, 4K paint, finish). Parallel per prop. Log: work/pipeline.log.
# Usage: scripts/pipe.sh <prop>...
cd "$(dirname "$0")/.."
for p in "$@"; do
  (
    mkdir -p work/$p
    if [[ ! -s meshy/meshy/${p}_st_v1/model_urls_glb.glb ]]; then
      if [[ -f work/$p/st.log ]] && ! grep -q "ST $p rc=" work/st_all.log 2>/dev/null; then
        until grep -q "ST $p rc=" work/st_all.log; do sleep 10; done
      else
        python3 scripts/kit.py st-request $p > /dev/null
        scripts/meshy_job.sh ${p}_st_v1 image-to-3d 5 "Smart Topology untextured from its Codex master" > work/$p/st.log 2>&1
        echo "ST $p rc=$?" >> work/st_all.log
      fi
    fi
    [[ -s meshy/meshy/${p}_st_v1/model_urls_glb.glb ]] || { echo "PIPE $p rc=ST_FAILED" >> work/pipeline.log; exit 1; }
    scripts/run_prop.sh $p > work/$p/run.log 2>&1
    echo "PIPE $p rc=$?" >> work/pipeline.log
  ) &
  sleep 2
done
wait
