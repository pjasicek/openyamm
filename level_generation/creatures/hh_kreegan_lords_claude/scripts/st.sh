#!/usr/bin/env bash
# Smart Topology (5 credits) for each prop whose three-quarter master exists; parallel, logs in work/<prop>/st.log.
cd "$(dirname "$0")/.."
for p in "$@"; do
  (
    mkdir -p work/$p
    python3 scripts/kit.py st-request $p > /dev/null
    scripts/meshy_job.sh ${p}_st_v1 image-to-3d 5 "Smart Topology untextured from its Codex master" > work/$p/st.log 2>&1
    echo "ST $p rc=$?" >> work/st_all.log
  ) &
  sleep 3
done
wait
echo ST_BATCH_DONE >> work/st_all.log
