#!/usr/bin/env bash
# Smart Topology (5 credits) for each named part, one Meshy job in flight at a time.
cd "$(dirname "$0")/.."
for p in "$@"; do
  mkdir -p work/$p
  [ -s meshy/${p}_st_v1/model_urls_glb.glb ] && { echo "ST $p already"; continue; }
  python3 scripts/kit.py st-request $p > /dev/null
  scripts/meshy_job.sh ${p}_st_v1 image-to-3d 5 "$(basename $PWD) ${p}: Smart Topology untextured from its Codex master" > work/$p/st.log 2>&1
  echo "ST $p rc=$?"
done
